from sqlalchemy.orm import Session
from app.models import Conversation


def save_conversation(db: Session, user_id: int, message: str, response: str):
    convo = Conversation(user_id=user_id, message=message, response=response)
    db.add(convo)
    db.flush()
    return convo


def get_recent_conversations(db: Session, user_id: int, limit: int = 5):
    return db.query(Conversation).filter(
        Conversation.user_id == user_id
    ).order_by(Conversation.timestamp.desc()).limit(limit).all()
