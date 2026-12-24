"""Cycle de vie des offres : archivage des offres expirees et purge 3 h apres."""
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session
from app.models.document import Document

ARCHIVE_RETENTION = timedelta(hours=3)


def _naive_utc(value=None) -> datetime:
    value = value or datetime.now(timezone.utc)
    if value.tzinfo is not None:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


def archive_expired_documents(db: Session, now=None) -> int:
    """Passe en archive toutes les offres dont la date limite est depassee."""
    current = _naive_utc(now)
    docs = (
        db.query(Document)
        .filter(
            Document.deadline.isnot(None),
            Document.deadline < current,
            Document.archived.is_(False),
        )
        .all()
    )
    for doc in docs:
        doc.archived = True
        doc.archived_at = current
    if docs:
        db.commit()
    return len(docs)


def purge_expired_archives(db: Session, now=None) -> int:
    """Supprime definitivement les offres expirees archivees depuis au moins 3 heures."""
    current = _naive_utc(now)
    cutoff = current - ARCHIVE_RETENTION
    docs = (
        db.query(Document)
        .filter(
            Document.archived.is_(True),
            Document.deadline.isnot(None),
            Document.deadline <= cutoff,
            Document.archived_at.isnot(None),
            Document.archived_at <= cutoff,
        )
        .all()
    )
    for doc in docs:
        db.delete(doc)
    if docs:
        db.commit()
    return len(docs)


def process_offer_lifecycle(db: Session, now=None) -> dict:
    """Purge les archives echues puis archive les offres fraichement expirees."""
    deleted = purge_expired_archives(db, now=now)
    archived = archive_expired_documents(db, now=now)
    return {"archived": archived, "deleted": deleted}
