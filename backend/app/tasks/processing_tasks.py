from app.database import SessionLocal
from app.models.document import Document
from app.services.classification_service import classify_document
from app.services.collection_runner import get_user_categories, get_user_keywords
from app.services.relevance_service import apply_relevance, matched_keywords
from app.tasks.celery_app import celery_app
from app.utils.logging import logger


@celery_app.task
def process_document(document_id: int):
    """Tache Celery : (re)calcule categorie, mots-cles detectes et score de pertinence."""
    db = SessionLocal()
    try:
        doc = db.query(Document).filter(Document.id == document_id).first()
        if not doc:
            logger.warning("Document %s introuvable", document_id)
            return {"document_id": document_id, "status": "not_found"}

        keywords = get_user_keywords(db, doc.user_id)
        categories = get_user_categories(db, doc.user_id)
        text = f"{doc.title or ''} {doc.content or ''}"

        apply_relevance(doc, keywords)
        if not doc.category and categories:
            doc.category = classify_document(text, categories)
        db.commit()
        return {
            "document_id": document_id,
            "status": "processed",
            "relevance_score": doc.relevance_score,
            "category": doc.category,
        }
    finally:
        db.close()
