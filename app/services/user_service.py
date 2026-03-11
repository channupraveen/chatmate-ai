from sqlalchemy.orm import Session
from app.models import User, UserMemory


def get_or_create_user(db: Session, phone_number: str) -> User:
    user = db.query(User).filter(User.phone_number == phone_number).first()
    if not user:
        user = User(phone_number=phone_number)
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


def update_user_name(db: Session, phone_number: str, name: str):
    user = get_or_create_user(db, phone_number)
    user.name = name
    db.commit()


def save_memory(db: Session, user_id: int, key: str, value: str):
    memory = db.query(UserMemory).filter(
        UserMemory.user_id == user_id,
        UserMemory.key == key
    ).first()
    if memory:
        memory.value = value
    else:
        memory = UserMemory(user_id=user_id, key=key, value=value)
        db.add(memory)
    db.commit()


def get_memory(db: Session, user_id: int) -> dict:
    memories = db.query(UserMemory).filter(UserMemory.user_id == user_id).all()
    return {m.key: m.value for m in memories}


def increment_message_count(db: Session, user_id: int):
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        user.daily_message_count += 1
        db.commit()
