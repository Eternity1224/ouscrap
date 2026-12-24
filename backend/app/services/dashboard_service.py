from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.document import Document
from app.models.source import Source
from app.models.keyword import Keyword
from app.models.collection import Collection
from app.utils.validity import validity_status
from app.services.offer_lifecycle_service import process_offer_lifecycle


def get_stats(db: Session, user_id: int | None = None) -> dict:
    process_offer_lifecycle(db)
    docs_q = db.query(Document).filter(Document.archived.is_(False))
    if user_id is not None:
        docs_q = docs_q.filter(Document.user_id == user_id)
    total = docs_q.count()
    new = docs_q.filter(Document.read_status.is_(False)).count()

    sources_q = db.query(Source)
    collections_q = db.query(Collection)
    keywords_q = db.query(Keyword)
    if user_id is not None:
        collections_q = collections_q.filter(Collection.user_id == user_id)
        keywords_q = keywords_q.filter(Keyword.user_id == user_id)
    sources = sources_q.count()
    collections = collections_q.count()
    active_kw = keywords_q.filter(Keyword.active.is_(True)).count()

    rows = (
        docs_q.with_entities(Document.category, func.count(Document.id))
        .group_by(Document.category)
        .all()
    )
    by_cat = {r[0] or "Sans catégorie": r[1] for r in rows}

    region_rows = (
        docs_q.with_entities(Document.region, func.count(Document.id))
        .group_by(Document.region)
        .all()
    )
    by_region = {r[0] or "Non précisée": r[1] for r in region_rows}

    validity_rows = docs_q.with_entities(Document.deadline, Document.relevance_score).all()
    by_validity = {"valid": 0, "expiring": 0, "expired": 0, "unknown": 0}
    relevance_total = 0.0
    for deadline, score in validity_rows:
        status = validity_status(deadline)
        by_validity[status] = by_validity.get(status, 0) + 1
        relevance_total += score or 0.0
    average_relevance = round((relevance_total / total) * 100, 1) if total else 0.0

    recent_q = (
        db.query(Document)
        .filter(Document.archived.is_(False))
        .order_by(Document.collection_date.desc(), Document.id.desc())
    )
    if user_id is not None:
        recent_q = recent_q.filter(Document.user_id == user_id)
    recent = [
        {
            "id": d.id,
            "title": d.title,
            "source": d.source,
            "category": d.category,
            "region": d.region,
            "deadline": d.deadline.isoformat() if d.deadline else None,
            "relevance_score": d.relevance_score or 0.0,
            "validity_status": validity_status(d.deadline),
            "collection_date": d.collection_date.isoformat() if d.collection_date else None,
        }
        for d in recent_q.limit(6).all()
    ]

    return {
        "total_documents": total,
        "new_documents": new,
        "total_sources": sources,
        "total_collections": collections,
        "active_keywords": active_kw,
        "documents_by_category": by_cat,
        "documents_by_region": by_region,
        "documents_by_validity": by_validity,
        "average_relevance": average_relevance,
        "recent_documents": recent,
    }
