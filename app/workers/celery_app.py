from celery import Celery
from app.config import settings

celery_app = Celery(
    "chatmate",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone=settings.DEFAULT_TIMEZONE,
    enable_utc=True,
    beat_schedule={
        "check-reminders-every-minute": {
            "task": "app.workers.reminder_worker.check_and_send_reminders",
            "schedule": 60.0,
        },
    },
)
