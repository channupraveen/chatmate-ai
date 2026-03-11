from app.whatsapp.sender import send_whatsapp_message
from app.ai.assistant import get_ai_response
from app.ai.intent import detect_intent
from app.database import SessionLocal
from app.services.user_service import get_or_create_user, save_memory, get_memory, increment_message_count
from app.services.conversation_service import save_conversation
from app.services.reminder_service import create_reminder, parse_reminder_time
import re


async def handle_incoming_message(body: dict):
    try:
        entry = body.get("entry", [])[0]
        changes = entry.get("changes", [])[0]
        value = changes.get("value", {})
        messages = value.get("messages", [])

        if not messages:
            return

        message = messages[0]
        phone_number = message.get("from")
        msg_type = message.get("type")

        if msg_type != "text":
            await send_whatsapp_message(phone_number, "I can only process text messages right now. 😊")
            return

        user_text = message["text"]["body"]

        # DB session
        db = SessionLocal()
        try:
            user = get_or_create_user(db, phone_number)
            memory = get_memory(db, user.id)
            intent = detect_intent(user_text)

            # Handle memory store
            if intent == "memory_store":
                name_match = re.search(r"my name is (.+)|mera naam (.+) hai", user_text, re.IGNORECASE)
                if name_match:
                    name = name_match.group(1) or name_match.group(2)
                    name = name.strip()
                    save_memory(db, user.id, "name", name)
                    user.name = name
                    db.commit()

            # Handle reminder
            if intent == "reminder":
                reminder_time = parse_reminder_time(user_text)
                if reminder_time:
                    create_reminder(db, user.id, user_text, reminder_time)

            # Get AI response
            response = await get_ai_response(
                phone_number=phone_number,
                user_message=user_text,
                user_name=user.name,
                memory=memory
            )

            # Save conversation
            save_conversation(db, user.id, user_text, response)
            increment_message_count(db, user.id)

        finally:
            db.close()

        await send_whatsapp_message(phone_number, response)

    except Exception as e:
        print(f"Error handling message: {e}")
