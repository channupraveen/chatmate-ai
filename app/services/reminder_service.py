from sqlalchemy.orm import Session
from app.models import Reminder
from datetime import datetime, timezone
from dateutil import parser as date_parser
from zoneinfo import ZoneInfo

from app.config import settings

LOCAL_TIMEZONE = ZoneInfo(settings.DEFAULT_TIMEZONE)


def parse_reminder_time(text: str) -> datetime | None:
    """Parse reminder time and normalize it to naive UTC for storage."""
    try:
        parsed_time = date_parser.parse(text, fuzzy=True)
        if parsed_time.tzinfo is None:
            parsed_time = parsed_time.replace(tzinfo=LOCAL_TIMEZONE)
        return parsed_time.astimezone(timezone.utc).replace(tzinfo=None)
    except Exception:
        return None


def create_reminder(db: Session, user_id: int, text: str, reminder_time: datetime) -> Reminder:
    reminder = Reminder(
        user_id=user_id,
        reminder_text=text,
        reminder_time=reminder_time,
        status="pending"
    )
    db.add(reminder)
    db.flush()
    db.refresh(reminder)
    return reminder


def get_pending_reminders(db: Session) -> list:
    now = datetime.utcnow()
    return db.query(Reminder).filter(
        Reminder.status == "pending",
        Reminder.reminder_time <= now
    ).all()


def mark_reminder_sent(db: Session, reminder_id: int):
    reminder = db.query(Reminder).filter(Reminder.id == reminder_id).first()
    if reminder:
        reminder.status = "sent"


def build_reminder_confirmation(reminder: Reminder) -> str:
    local_time = reminder.reminder_time.replace(tzinfo=timezone.utc).astimezone(LOCAL_TIMEZONE)
    formatted_time = local_time.strftime("%d %b %Y, %I:%M %p")
    return f"Reminder set for {formatted_time}: {reminder.reminder_text}"


def get_user_reminders(db: Session, user_id: int) -> list:
    return db.query(Reminder).filter(
        Reminder.user_id == user_id,
        Reminder.status == "pending"
    ).all()
