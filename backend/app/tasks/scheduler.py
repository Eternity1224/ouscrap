from datetime import datetime, timedelta, timezone

from app.database import SessionLocal
from app.models.collection import Collection
from app.models.user import User
from app.models.user_settings import UserSettings
from app.services.collection_runner import run_collection_job
from app.services.offer_lifecycle_service import process_offer_lifecycle
from app.tasks.celery_app import celery_app
from app.utils.logging import logger

DEFAULT_SCHEDULE_ENABLED = True
DEFAULT_SCHEDULE_FREQUENCY_MINUTES = 120


def _setting(db, user_id: int, key: str):
    row = (
        db.query(UserSettings)
        .filter(UserSettings.user_id == user_id, UserSettings.key == key)
        .first()
    )
    return row.value if row else None


def get_schedule_config(db, user_id: int) -> tuple[bool, int]:
    """Reglages de planification d'un utilisateur.

    Par defaut la collecte automatique est active toutes les 2 heures (120 min).
    """
    enabled_raw = _setting(db, user_id, "schedule_enabled")
    enabled = DEFAULT_SCHEDULE_ENABLED if enabled_raw is None else enabled_raw.strip().lower() == "true"
    try:
        frequency = int(_setting(db, user_id, "schedule_frequency_minutes") or DEFAULT_SCHEDULE_FREQUENCY_MINUTES)
    except (TypeError, ValueError):
        frequency = DEFAULT_SCHEDULE_FREQUENCY_MINUTES
    return enabled, max(frequency, 1)


@celery_app.task
def schedule_due_collections():
    """Tache Beat : collecte planifiee par utilisateur (2 h par defaut) et cycle de vie des offres."""
    db = SessionLocal()
    launched = 0
    try:
        try:
            process_offer_lifecycle(db)
        except Exception:
            logger.exception("Echec du traitement des offres expirees")
            db.rollback()
        now = datetime.now(timezone.utc)
        users = db.query(User).filter(User.is_active.is_(True)).all()
        for user in users:
            enabled, frequency = get_schedule_config(db, user.id)
            if not enabled:
                continue
            last = (
                db.query(Collection)
                .filter(Collection.user_id == user.id)
                .order_by(Collection.created_at.desc())
                .first()
            )
            last_at = last.created_at if last and last.created_at else None
            if last_at is not None and last_at.tzinfo is None:
                last_at = last_at.replace(tzinfo=timezone.utc)
            if last_at is not None and now - last_at < timedelta(minutes=frequency):
                continue
            collection = Collection(user_id=user.id, status="pending")
            db.add(collection)
            db.commit()
            db.refresh(collection)
            try:
                run_collection_job(db, collection)
                launched += 1
            except Exception:
                logger.exception("Echec de la collecte planifiee pour l'utilisateur %s", user.id)
        return {"users_checked": len(users), "collections_launched": launched}
    finally:
        db.close()
