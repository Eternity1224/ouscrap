from celery import Celery
from app.config import settings

celery_app = Celery("ouscrap", broker=settings.REDIS_URL, backend=settings.REDIS_URL)
celery_app.conf.task_routes = {"app.tasks.collection_tasks.*": "collections"}
celery_app.conf.imports = (
    "app.tasks.collection_tasks",
    "app.tasks.processing_tasks",
    "app.tasks.scheduler",
)
celery_app.conf.beat_schedule = {
    "check-due-schedules": {
        "task": "app.tasks.scheduler.schedule_due_collections",
        "schedule": 60.0,
    },
}
