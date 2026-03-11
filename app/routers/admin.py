from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db
from app.models import User, Conversation, Reminder

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    total_users = db.query(User).count()
    total_messages = db.query(Conversation).count()
    pending_reminders = db.query(Reminder).filter(Reminder.status == "pending").count()
    return {
        "total_users": total_users,
        "total_messages": total_messages,
        "pending_reminders": pending_reminders,
    }


@router.get("/users")
def get_users(db: Session = Depends(get_db)):
    users = db.query(User).order_by(User.created_at.desc()).limit(settings.ADMIN_PAGE_SIZE).all()
    return [
        {
            "id": u.id,
            "phone": u.phone_number,
            "name": u.name,
            "messages": u.daily_message_count,
            "created_at": u.created_at,
        }
        for u in users
    ]


@router.get("/conversations/{user_id}")
def get_conversations(user_id: int, db: Session = Depends(get_db)):
    convos = db.query(Conversation).filter(
        Conversation.user_id == user_id
    ).order_by(Conversation.timestamp.desc()).limit(settings.ADMIN_PAGE_SIZE).all()
    return [
        {
            "message": c.message,
            "response": c.response,
            "timestamp": c.timestamp,
        }
        for c in convos
    ]


@router.get("/reminders")
def get_reminders(db: Session = Depends(get_db)):
    reminders = db.query(Reminder).order_by(Reminder.reminder_time).limit(settings.ADMIN_PAGE_SIZE).all()
    return [
        {
            "id": r.id,
            "user_id": r.user_id,
            "text": r.reminder_text,
            "time": r.reminder_time,
            "status": r.status,
        }
        for r in reminders
    ]
