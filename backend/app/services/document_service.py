from datetime import datetime, timezone

from sqlalchemy import and_, case, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.models.document import Document
from app.schemas.document import DocumentCreate, DocumentUpdate
from app.utils.region import extract_region
from app.utils.text_cleaner import clean_scraped_text
from app.services.relevance_service import apply_relevance, get_scoring_keywords
from app.services.offer_lifecycle_service import process_offer_lifecycle

_TEXT_FIELDS = ("title", "content", "summary")


def _sanitize(data: dict) -> dict:
    for field in _TEXT_FIELDS:
        if isinstance(data.get(field), str):
            data[field] = clean_scraped_text(data[field])
    return data


def get_document(db: Session, document_id: int, user_id: int | None = None):
    query = db.query(Document).filter(Document.id == document_id)
    if user_id is not None:
        query = query.filter(Document.user_id == user_id)
    return query.first()


def get_documents(db: Session, skip: int = 0, limit: int = 100, user_id: int | None = None):
    process_offer_lifecycle(db)
    query = db.query(Document).filter(Document.archived.is_(False))
    if user_id is not None:
        query = query.filter(Document.user_id == user_id)
    return query.order_by(Document.id.desc()).offset(skip).limit(limit).all()


def create_document(db: Session, doc: DocumentCreate, user_id: int | None = None):
    data = _sanitize(doc.model_dump())
    data.pop("user_id", None)
    if user_id is not None:
        data["user_id"] = user_id
    if not data.get("region"):
        data["region"] = extract_region(data.get("original_url") or "", data.get("source"))
    if data.get("archived") and not data.get("archived_at"):
        data["archived_at"] = datetime.now(timezone.utc).replace(tzinfo=None)
    db_doc = Document(**data)
    apply_relevance(db_doc, get_scoring_keywords(db, user_id))
    db.add(db_doc)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return None
    db.refresh(db_doc)
    return db_doc


def update_document(db: Session, document_id: int, doc: DocumentUpdate, user_id: int | None = None):
    db_doc = get_document(db, document_id, user_id=user_id)
    if not db_doc:
        return None
    updates = _sanitize(doc.model_dump(exclude_unset=True))
    if "archived" in updates:
        if updates["archived"] and not db_doc.archived:
            db_doc.archived_at = datetime.now(timezone.utc).replace(tzinfo=None)
        elif not updates["archived"]:
            db_doc.archived_at = None
    for key, value in updates.items():
        setattr(db_doc, key, value)
    if not db_doc.region:
        db_doc.region = extract_region(db_doc.original_url or "", db_doc.source)
    apply_relevance(db_doc, get_scoring_keywords(db, user_id))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return None
    db.refresh(db_doc)
    return db_doc


def delete_document(db: Session, document_id: int, user_id: int | None = None):
    db_doc = get_document(db, document_id, user_id=user_id)
    if db_doc:
        db.delete(db_doc)
        db.commit()
    return db_doc


def search_documents(
    db: Session,
    q: str = "",
    user_id: int | None = None,
    source: str | None = None,
    category: str | None = None,
    favorite: bool | None = None,
    archived: bool | None = None,
    read_status: bool | None = None,
    sort: str = "pertinence",
    skip: int = 0,
    limit: int = 100,
):
    process_offer_lifecycle(db)
    query = db.query(Document)
    if user_id is not None:
        query = query.filter(Document.user_id == user_id)
    if archived is None:
        # Les offres archivees (dont les offres expirees) vont dans la page Archives.
        query = query.filter(Document.archived.is_(False))
    if q:
        escaped = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        pattern = f"%{escaped}%"
        query = query.filter(
            or_(Document.title.ilike(pattern, escape="\\"), Document.content.ilike(pattern, escape="\\"))
        )
    if source:
        query = query.filter(Document.source == source)
    if category:
        query = query.filter(Document.category == category)
    if favorite is not None:
        query = query.filter(Document.favorite.is_(favorite))
    if archived is not None:
        query = query.filter(Document.archived.is_(archived))
    if read_status is not None:
        query = query.filter(Document.read_status.is_(read_status))
    total = query.count()
    items = query.order_by(*_order_by(sort)).offset(skip).limit(limit).all()
    return total, items


def _order_by(sort: str):
    """Trie les offres : validite (actives d'abord, echeance proche), pertinence, region."""
    if sort == "recent":
        return [Document.id.desc()]

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    is_active = and_(Document.deadline.isnot(None), Document.deadline >= now)
    is_expired = Document.deadline.isnot(None) & (Document.deadline < now)

    validity_rank = case((is_active, 0), (Document.deadline.is_(None), 1), else_=2)
    # Echeance la plus proche d'abord pour les offres actives.
    active_deadline = case((is_active, Document.deadline), else_=None)
    active_deadline_null = case((is_active, 0), else_=1)
    # Offres expirees : la plus recemment expiree d'abord.
    expired_deadline = case((is_expired, Document.deadline), else_=None)
    expired_deadline_null = case((is_expired, 0), else_=1)
    relevance = case((Document.relevance_score.is_(None), 0.0), else_=Document.relevance_score)
    region_null = case((or_(Document.region.is_(None), Document.region == ""), 1), else_=0)

    validity_order = [
        validity_rank.asc(),
        active_deadline_null.asc(),
        active_deadline.asc(),
        expired_deadline_null.asc(),
        expired_deadline.desc(),
    ]

    if sort == "pertinence":
        return [relevance.desc(), *validity_order, region_null.asc(), Document.region.asc(), Document.id.desc()]
    if sort == "region":
        return [region_null.asc(), Document.region.asc(), *validity_order, relevance.desc(), Document.id.desc()]
    # "validite" (defaut) : validite, puis pertinence, puis region.
    return [*validity_order, relevance.desc(), region_null.asc(), Document.region.asc(), Document.id.desc()]
