from sqlalchemy.orm import Session
from app.models import Reminder
from datetime import datetime
from dateutil import parser as date_parser
import re


def parse_reminder_time(text: str) -> datetime | None:
    """Simple reminder time parser."""
    try:
        # Try dateutil parser
        return date_parser.parse(text, fuzzy=True)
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
    db.commit()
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
        db.commit()


def get_user_reminders(db: Session, user_id: int) -> list:
    return db.query(Reminder).filter(
        Reminder.user_id == user_id,
        Reminder.status == "pending"
    ).all()
