import asyncio
import logging

from app.workers.celery_app import celery_app
from app.database import SessionLocal
from app.services.reminder_service import get_pending_reminders, mark_reminder_sent
from app.whatsapp.sender import send_whatsapp_message

logger = logging.getLogger(__name__)


@celery_app.task(name="app.workers.reminder_worker.check_and_send_reminders")
def check_and_send_reminders():
    with SessionLocal() as db:
        reminders = get_pending_reminders(db)
        for reminder in reminders:
            from app.models import User

            user = db.query(User).filter(User.id == reminder.user_id).first()
            if not user:
                continue

            try:
                message = f"Reminder: {reminder.reminder_text}"
                asyncio.run(send_whatsapp_message(user.phone_number, message))
                mark_reminder_sent(db, reminder.id)
            except Exception:
                logger.exception("Failed to send reminder %s to user %s.", reminder.id, reminder.user_id)

        db.commit()
