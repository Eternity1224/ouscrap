from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.models.keyword import Keyword
from app.models.user_settings import UserSettings
from app.schemas.keyword import KeywordCreate
from app.services.relevance_service import recompute_user_documents

# Mots-cles proposes par defaut a chaque utilisateur (supprimables librement).
DEFAULT_KEYWORDS = (
    {"term": "cybersécurité", "category": "Cybersécurité"},
    {"term": "sécurité", "category": "Cybersécurité"},
    {"term": "audit", "category": "Cybersécurité"},
    {"term": "pentest", "category": "Pentesting"},
    {"term": "réseau", "category": "IT"},
    {"term": "RGPD", "category": "Conformité"},
)
DEFAULT_KEYWORDS_MARKER = "_default_keywords_seeded"


def seed_default_keywords(db: Session, user_id: int) -> int:
    """Ajoute les mots-cles par defaut une seule fois par utilisateur (jamais re-ajoutes apres suppression)."""
    marker = (
        db.query(UserSettings)
        .filter(UserSettings.user_id == user_id, UserSettings.key == DEFAULT_KEYWORDS_MARKER)
        .first()
    )
    if marker:
        return 0

    existing_terms = {
        (kw.term or "").strip().lower()
        for kw in db.query(Keyword).filter(Keyword.user_id == user_id).all()
    }
    created = 0
    for item in DEFAULT_KEYWORDS:
        if item["term"].lower() in existing_terms:
            continue
        db.add(
            Keyword(
                term=item["term"],
                category=item["category"],
                mandatory=False,
                excluded=False,
                active=True,
                user_id=user_id,
            )
        )
        created += 1

    db.add(UserSettings(key=DEFAULT_KEYWORDS_MARKER, value="1", user_id=user_id))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return 0
    if created:
        recompute_user_documents(db, user_id)
    return created


def get_keyword(db: Session, keyword_id: int, user_id: int | None = None):
    query = db.query(Keyword).filter(Keyword.id == keyword_id)
    if user_id is not None:
        query = query.filter(Keyword.user_id == user_id)
    return query.first()


def get_keywords(db: Session, skip: int = 0, limit: int = 100, user_id: int | None = None):
    query = db.query(Keyword)
    if user_id is not None:
        query = query.filter(Keyword.user_id == user_id)
    return query.offset(skip).limit(limit).all()


def create_keyword(db: Session, kw: KeywordCreate, user_id: int | None = None):
    db_kw = Keyword(**kw.model_dump(), user_id=user_id)
    db.add(db_kw)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return None
    db.refresh(db_kw)
    recompute_user_documents(db, db_kw.user_id if db_kw.user_id is not None else user_id)
    return db_kw


def update_keyword(db: Session, keyword_id: int, data: dict, user_id: int | None = None):
    db_kw = get_keyword(db, keyword_id, user_id=user_id)
    if not db_kw:
        return None
    for key, value in data.items():
        if value is not None:
            setattr(db_kw, key, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return False
    db.refresh(db_kw)
    recompute_user_documents(db, db_kw.user_id if db_kw.user_id is not None else user_id)
    return db_kw


def delete_keyword(db: Session, keyword_id: int, user_id: int | None = None):
    db_kw = get_keyword(db, keyword_id, user_id=user_id)
    if db_kw:
        owner_id = db_kw.user_id if db_kw.user_id is not None else user_id
        db.delete(db_kw)
        db.commit()
        recompute_user_documents(db, owner_id)
    return db_kw
