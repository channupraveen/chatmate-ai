from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.services.reminder_service import build_reminder_confirmation, create_reminder, get_user_reminders
from datetime import datetime

router = APIRouter(prefix="/reminders", tags=["Reminders"])


class ReminderCreate(BaseModel):
    user_id: int
    text: str
    reminder_time: datetime


@router.post("")
def add_reminder(data: ReminderCreate, db: Session = Depends(get_db)):
    reminder = create_reminder(db, data.user_id, data.text, data.reminder_time)
    return {"id": reminder.id, "status": "created", "message": build_reminder_confirmation(reminder)}


@router.get("/{user_id}")
def list_reminders(user_id: int, db: Session = Depends(get_db)):
    reminders = get_user_reminders(db, user_id)
    return [
        {
            "id": r.id,
            "text": r.reminder_text,
            "time": r.reminder_time,
            "status": r.status,
        }
        for r in reminders
    ]
