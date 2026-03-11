import asyncio
from app.workers.celery_app import celery_app
from app.database import SessionLocal
from app.services.reminder_service import get_pending_reminders, mark_reminder_sent
from app.whatsapp.sender import send_whatsapp_message


@celery_app.task(name="app.workers.reminder_worker.check_and_send_reminders")
def check_and_send_reminders():
    db = SessionLocal()
    try:
        reminders = get_pending_reminders(db)
        for reminder in reminders:
            # Get user phone number
            from app.models import User
            user = db.query(User).filter(User.id == reminder.user_id).first()
            if user:
                message = f"⏰ Reminder: {reminder.reminder_text}"
                asyncio.run(send_whatsapp_message(user.phone_number, message))
                mark_reminder_sent(db, reminder.id)
    finally:
        db.close()
