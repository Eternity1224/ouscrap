from app.database import SessionLocal
from app.models.collection import Collection
from app.services.collection_runner import run_collection_job
from app.tasks.celery_app import celery_app
from app.utils.logging import logger


@celery_app.task
def run_collection(collection_id: int, sources: list[str] | None = None):
    """Tache Celery : execute une collecte existante."""
    db = SessionLocal()
    try:
        collection = db.query(Collection).filter(Collection.id == collection_id).first()
        if not collection:
            logger.warning("Collection %s introuvable", collection_id)
            return {"collection_id": collection_id, "status": "not_found"}
        collection = run_collection_job(db, collection, sources=sources)
        return {
            "collection_id": collection_id,
            "status": collection.status,
            "results_count": collection.results_count,
        }
    finally:
        db.close()
