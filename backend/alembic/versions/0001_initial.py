"""Schema initial OuScrap.

Revision ID: 0001_initial
Revises:
Create Date: 2026-12-22
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true()),
        sa.Column("is_admin", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_users_id", "users", ["id"])
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "sources",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(200), nullable=False, unique=True),
        sa.Column("url", sa.String(2000), nullable=False),
        sa.Column("type", sa.String(50), nullable=False),
        sa.Column("active", sa.Boolean(), server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_sources_id", "sources", ["id"])
    op.create_index("ix_sources_name", "sources", ["name"], unique=True)

    op.create_table(
        "documents",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("original_url", sa.String(2000), nullable=False, unique=True),
        sa.Column("source", sa.String(200), nullable=False),
        sa.Column("publication_date", sa.DateTime(timezone=True)),
        sa.Column("deadline", sa.DateTime(timezone=True)),
        sa.Column("collection_date", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("content", sa.Text()),
        sa.Column("summary", sa.Text()),
        sa.Column("language", sa.String(10), server_default="fr"),
        sa.Column("category", sa.String(100)),
        sa.Column("region", sa.String(120)),
        sa.Column("keywords_detected", sa.Text()),
        sa.Column("relevance_score", sa.Float(), server_default="0"),
        sa.Column("read_status", sa.Boolean(), server_default=sa.false()),
        sa.Column("archived", sa.Boolean(), server_default=sa.false()),
        sa.Column("archived_at", sa.DateTime(timezone=True)),
        sa.Column("favorite", sa.Boolean(), server_default=sa.false()),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id")),
    )
    for col in ("id", "title", "original_url", "source", "category", "region", "user_id", "archived", "favorite"):
        op.create_index(f"ix_documents_{col}", "documents", [col], unique=(col in ("id", "original_url")))

    op.create_table(
        "document_notes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("document_id", sa.Integer(), sa.ForeignKey("documents.id"), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_document_notes_id", "document_notes", ["id"])

    op.create_table(
        "categories",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(100), nullable=False, unique=True),
        sa.Column("description", sa.String(500)),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_categories_id", "categories", ["id"])
    op.create_index("ix_categories_name", "categories", ["name"], unique=True)

    op.create_table(
        "keywords",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("term", sa.String(200), nullable=False, unique=True),
        sa.Column("category", sa.String(100)),
        sa.Column("region", sa.String(120)),
        sa.Column("mandatory", sa.Boolean(), server_default=sa.false()),
        sa.Column("excluded", sa.Boolean(), server_default=sa.false()),
        sa.Column("active", sa.Boolean(), server_default=sa.true()),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_keywords_id", "keywords", ["id"])
    op.create_index("ix_keywords_term", "keywords", ["term"], unique=True)

    op.create_table(
        "collections",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("status", sa.String(50), server_default="pending"),
        sa.Column("results_count", sa.Integer(), server_default="0"),
        sa.Column("started_at", sa.DateTime(timezone=True)),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_collections_id", "collections", ["id"])

    op.create_table(
        "collection_results",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("collection_id", sa.Integer(), sa.ForeignKey("collections.id"), nullable=False),
        sa.Column("document_id", sa.Integer()),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("url", sa.String(2000), nullable=False),
        sa.Column("source", sa.String(200), nullable=False),
        sa.Column("status", sa.String(50), server_default="new"),
    )
    op.create_index("ix_collection_results_id", "collection_results", ["id"])

    op.create_table(
        "user_settings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("key", sa.String(100), nullable=False),
        sa.Column("value", sa.String(1000)),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id")),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_user_settings_id", "user_settings", ["id"])


def downgrade() -> None:
    for table in (
        "user_settings", "collection_results", "collections", "keywords",
        "categories", "document_notes", "documents", "sources", "users",
    ):
        op.drop_table(table)
