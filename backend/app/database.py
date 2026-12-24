from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import settings
from app.utils.text_cleaner import clean_scraped_text
from app.utils.region import extract_region

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Import tous les modeles pour enregistrer les relations SQLAlchemy
from app.models import (  # noqa: E402,F401
    category, collection, collection_result, document, document_note,
    keyword, source, user, user_settings,
)

# Colonnes ajoutees apres la premiere version du schema.
_USER_ID_TABLES = [
    "documents",
    "categories",
    "keywords",
    "collections",
    "user_settings",
]

_USER_SETTINGS_DDL = """
CREATE TABLE user_settings_new (
    id INTEGER NOT NULL,
    key VARCHAR(100) NOT NULL,
    value VARCHAR(1000),
    user_id INTEGER,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    FOREIGN KEY(user_id) REFERENCES users (id)
)
"""

_COLLECTIONS_DDL = """
CREATE TABLE collections_new (
    id INTEGER NOT NULL,
    status VARCHAR(50),
    results_count INTEGER,
    started_at DATETIME,
    finished_at DATETIME,
    user_id INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    FOREIGN KEY(user_id) REFERENCES users (id)
)
"""


def _table_columns(conn, table: str) -> set[str]:
    return {row[1] for row in conn.execute(text(f'PRAGMA table_info("{table}")'))}


def _has_unique_key(conn, table: str) -> bool:
    for idx in conn.execute(text(f'PRAGMA index_list("{table}")')):
        name, unique = idx[1], idx[2]
        if not unique:
            continue
        cols = [row[2] for row in conn.execute(text(f'PRAGMA index_info("{name}")'))]
        if cols == ["key"]:
            return True
    return False


def _rebuild_user_settings(conn) -> None:
    """Reconstruit user_settings sans contrainte unique globale sur `key`, avec user_id."""
    old_cols = _table_columns(conn, "user_settings")
    shared = [c for c in ("id", "key", "value", "updated_at") if c in old_cols]
    conn.execute(text("DROP TABLE IF EXISTS user_settings_new"))
    conn.execute(text(_USER_SETTINGS_DDL))
    if shared:
        cols_sql = ", ".join(shared)
        conn.execute(text(f"INSERT INTO user_settings_new ({cols_sql}) SELECT {cols_sql} FROM user_settings"))
    conn.execute(text("DROP TABLE user_settings"))
    conn.execute(text("ALTER TABLE user_settings_new RENAME TO user_settings"))
    conn.execute(text("CREATE INDEX IF NOT EXISTS ix_user_settings_id ON user_settings (id)"))
    conn.execute(text("CREATE INDEX IF NOT EXISTS ix_user_settings_key ON user_settings (key)"))


def _rebuild_collections_without_profile(conn) -> None:
    """Retire la dependance aux profils de recherche (colonne profile_id)."""
    old_cols = _table_columns(conn, "collections")
    shared = [c for c in ("id", "status", "results_count", "started_at", "finished_at", "user_id", "created_at") if c in old_cols]
    conn.execute(text("DROP INDEX IF EXISTS ix_collections_profile_id"))
    if "profile_id" not in old_cols:
        return
    try:
        conn.execute(text("ALTER TABLE collections DROP COLUMN profile_id"))
        return
    except Exception:
        pass
    conn.execute(text("DROP TABLE IF EXISTS collections_new"))
    conn.execute(text(_COLLECTIONS_DDL))
    if shared:
        cols_sql = ", ".join(shared)
        conn.execute(text(f"INSERT INTO collections_new ({cols_sql}) SELECT {cols_sql} FROM collections"))
    conn.execute(text("DROP TABLE collections"))
    conn.execute(text("ALTER TABLE collections_new RENAME TO collections"))
    conn.execute(text("CREATE INDEX IF NOT EXISTS ix_collections_id ON collections (id)"))
    conn.execute(text("CREATE INDEX IF NOT EXISTS ix_collections_user_id ON collections (user_id)"))


def _migrate_sqlite(conn, tables: set[str]) -> None:
    # Reprise apres une interruption au milieu de la reconstruction de user_settings.
    if "user_settings_old" in tables:
        if "user_settings" in tables:
            new_cols = _table_columns(conn, "user_settings")
            old_cols = _table_columns(conn, "user_settings_old")
            shared = [c for c in ("id", "key", "value", "updated_at") if c in new_cols and c in old_cols]
            if shared:
                cols_sql = ", ".join(shared)
                conn.execute(
                    text(
                        f"INSERT INTO user_settings ({cols_sql}) "
                        f"SELECT {cols_sql} FROM user_settings_old "
                        f"WHERE id NOT IN (SELECT id FROM user_settings)"
                    )
                )
        conn.execute(text("DROP TABLE user_settings_old"))
        tables.discard("user_settings_old")

    if "user_settings" in tables:
        cols = _table_columns(conn, "user_settings")
        if "user_id" not in cols or _has_unique_key(conn, "user_settings"):
            _rebuild_user_settings(conn)

    for table in _USER_ID_TABLES:
        if table not in tables:
            continue
        existing = _table_columns(conn, table)
        if "user_id" not in existing:
            conn.execute(text(f'ALTER TABLE "{table}" ADD COLUMN user_id INTEGER REFERENCES users(id)'))
        conn.execute(text(f'CREATE INDEX IF NOT EXISTS ix_{table}_user_id ON "{table}" (user_id)'))

    if "keywords" in tables:
        keyword_cols = _table_columns(conn, "keywords")
        if "user_id" in keyword_cols:
            for idx in conn.execute(text("PRAGMA index_list('keywords')")).fetchall():
                name, unique = idx[1], idx[2]
                if not unique:
                    continue
                cols = [row[2] for row in conn.execute(text(f'PRAGMA index_info("{name}")'))]
                if cols == ["term"]:
                    conn.execute(text(f'DROP INDEX IF EXISTS "{name}"'))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_keywords_term ON keywords (term)"))
            try:
                conn.execute(
                    text("CREATE UNIQUE INDEX IF NOT EXISTS uq_keywords_user_term ON keywords (user_id, term)")
                )
            except Exception:
                pass

    if "documents" in tables:
        doc_cols = _table_columns(conn, "documents")
        if "deadline" not in doc_cols:
            conn.execute(text("ALTER TABLE documents ADD COLUMN deadline DATETIME"))
        if "region" not in doc_cols:
            conn.execute(text("ALTER TABLE documents ADD COLUMN region VARCHAR(120)"))
        if "archived_at" not in doc_cols:
            conn.execute(text("ALTER TABLE documents ADD COLUMN archived_at DATETIME"))
        conn.execute(
            text("UPDATE documents SET archived_at = CURRENT_TIMESTAMP WHERE archived = 1 AND archived_at IS NULL")
        )
        for col in ("archived", "favorite", "read_status", "region"):
            conn.execute(text(f'CREATE INDEX IF NOT EXISTS ix_documents_{col} ON documents ({col})'))
        rows = conn.execute(text("SELECT id, original_url, source FROM documents WHERE region IS NULL OR region = ''")).fetchall()
        for doc_id, original_url, source in rows:
            region = extract_region(original_url or "", source)
            if region:
                conn.execute(text("UPDATE documents SET region = :region WHERE id = :id"), {"region": region, "id": doc_id})

    if "users" in tables:
        if "is_admin" not in _table_columns(conn, "users"):
            conn.execute(text("ALTER TABLE users ADD COLUMN is_admin BOOLEAN NOT NULL DEFAULT 0"))

    if "collections" in tables and "profile_id" in _table_columns(conn, "collections"):
        _rebuild_collections_without_profile(conn)

    if "search_profiles" in tables:
        conn.execute(text("DROP TABLE IF EXISTS search_profiles"))

    if "user_settings" in tables:
        conn.execute(text("CREATE INDEX IF NOT EXISTS ix_user_settings_id ON user_settings (id)"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS ix_user_settings_key ON user_settings (key)"))

    # Les documents historiques (mono-utilisateur) sont rattaches au premier compte existant.
    if "documents" in tables and "users" in tables:
        first_user = conn.execute(text("SELECT id FROM users ORDER BY id LIMIT 1")).scalar()
        if first_user is not None:
            conn.execute(
                text("UPDATE documents SET user_id = :uid WHERE user_id IS NULL"),
                {"uid": first_user},
            )

    # j360 est bloque par un anti-bot : desactive une seule fois pour les bases existantes.
    if "sources" in tables:
        migrated = conn.execute(
            text("SELECT id FROM user_settings WHERE key = :k LIMIT 1"),
            {"k": "_migration_j360_disabled"},
        ).scalar()
        if migrated is None:
            conn.execute(text("UPDATE sources SET active = 0 WHERE name = 'j360'"))
            conn.execute(
                text("INSERT INTO user_settings (key, value, user_id) VALUES (:k, :v, NULL)"),
                {"k": "_migration_j360_disabled", "v": "1"},
            )


def _clean_stored_texts(conn) -> None:
    """Rend les textes deja stockes propres (migration SQLite historique)."""
    if getattr(conn.dialect, "name", "") != "sqlite" or not hasattr(conn, "exec_driver_sql"):
        return
    try:
        tables = {row[0] for row in conn.exec_driver_sql("SELECT name FROM sqlite_master WHERE type='table'")}
    except Exception:
        tables = {"documents", "document_notes"}
    if "documents" in tables:
        rows = conn.exec_driver_sql(
            "SELECT id, title, content, summary, keywords_detected FROM documents"
        ).fetchall()
        for doc_id, title, content, summary, keywords in rows:
            updates = {}
            for col, value in (("title", title), ("content", content), ("summary", summary), ("keywords_detected", keywords)):
                if isinstance(value, str):
                    cleaned = clean_scraped_text(value)
                    if cleaned != value:
                        updates[col] = cleaned
            if updates:
                set_clause = ", ".join(f"{col} = :{col}" for col in updates)
                conn.execute(text(f"UPDATE documents SET {set_clause} WHERE id = :id"), {**updates, "id": doc_id})
    if "document_notes" in tables:
        rows = conn.exec_driver_sql("SELECT id, content FROM document_notes").fetchall()
        for note_id, content in rows:
            if isinstance(content, str):
                cleaned = clean_scraped_text(content)
                if cleaned != content:
                    conn.execute(
                        text("UPDATE document_notes SET content = :content WHERE id = :id"),
                        {"content": cleaned, "id": note_id},
                    )


def ensure_schema() -> None:
    """Cree les tables manquantes et applique les evolutions de schema idempotentes."""
    Base.metadata.create_all(bind=engine)

    with engine.begin() as conn:
        dialect = conn.dialect.name
        if dialect == "sqlite":
            tables = {row[0] for row in conn.execute(text("SELECT name FROM sqlite_master WHERE type='table'"))}
            _migrate_sqlite(conn, tables)
        _clean_stored_texts(conn)
        # Garantit qu'un administrateur existe (premier compte promu).
        has_admin = conn.execute(text("SELECT id FROM users WHERE is_admin = true LIMIT 1")).scalar()
        if has_admin is None:
            first_user = conn.execute(text("SELECT id FROM users ORDER BY id LIMIT 1")).scalar()
            if first_user is not None:
                conn.execute(text("UPDATE users SET is_admin = true WHERE id = :uid"), {"uid": first_user})


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
