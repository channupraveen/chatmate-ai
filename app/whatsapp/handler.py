import json
import logging
import re
import uuid
from pathlib import Path

from app.ai.assistant import format_resume_preview, generate_resume_data, get_ai_response
from app.ai.intent import detect_intent
from app.config import settings
from app.database import SessionLocal
from app.services.conversation_service import save_conversation
from app.services.pdf_service import generate_resume_pdf
from app.services.reminder_service import build_reminder_confirmation, create_reminder, parse_reminder_time
from app.services.user_service import get_memory, get_or_create_user, increment_message_count, save_memory
from app.whatsapp.sender import send_whatsapp_message

logger = logging.getLogger(__name__)
RESUME_DIR = Path(settings.RESUME_STORAGE_DIR)
RESUME_DIR.mkdir(parents=True, exist_ok=True)
NAME_PATTERN = re.compile(r"my name is (.+)|mera naam (.+) hai", re.IGNORECASE)


def _extract_message_text(body: dict) -> tuple[str | None, str | None]:
    try:
        entry = body.get("entry", [])[0]
        changes = entry.get("changes", [])[0]
        value = changes.get("value", {})
        messages = value.get("messages", [])
        if not messages:
            return None, None

        message = messages[0]
        phone_number = message.get("from")
        if message.get("type") != "text":
            return phone_number, None
        return phone_number, message["text"]["body"].strip()
    except (IndexError, KeyError, TypeError):
        logger.warning("Received malformed WhatsApp webhook payload.")
        return None, None


def _extract_name(user_text: str) -> str | None:
    match = NAME_PATTERN.search(user_text)
    if not match:
        return None
    return (match.group(1) or match.group(2)).strip()


def _load_latest_resume(memory: dict) -> dict:
    latest_resume = memory.get("latest_resume")
    if not latest_resume:
        return {}
    try:
        return json.loads(latest_resume)
    except json.JSONDecodeError:
        logger.warning("Stored latest_resume memory is not valid JSON.")
        return {}


def _build_resume_download_link(resume_data: dict) -> str:
    file_name = f"{uuid.uuid4()}.pdf"
    file_path = RESUME_DIR / file_name
    generate_resume_pdf(resume_data, str(file_path))
    return f"{settings.BASE_URL}/resume/download/{file_name}"


async def _build_resume_response(user_text: str, memory: dict, user_id: int, db) -> str:
    wants_download = "download" in user_text.lower() or "pdf" in user_text.lower()
    resume_data = _load_latest_resume(memory) if wants_download else {}

    if wants_download and not resume_data:
        return "Please create your resume first, then ask me to download the PDF."

    if not resume_data:
        resume_data = await generate_resume_data(user_text)
        if not resume_data:
            return "Sorry, I couldn't generate the resume. Please send your skills, education, and experience."
        save_memory(db, user_id, "latest_resume", json.dumps(resume_data))

    if wants_download:
        download_link = _build_resume_download_link(resume_data)
        return f"Your resume PDF is ready.\nDownload: {download_link}"

    return format_resume_preview(resume_data)


async def handle_incoming_message(body: dict):
    phone_number, user_text = _extract_message_text(body)
    if not phone_number:
        return

    if user_text is None:
        try:
            await send_whatsapp_message(phone_number, "I can only process text messages right now.")
        except Exception:
            logger.exception("Failed to send unsupported-message response.")
        return

    try:
        with SessionLocal() as db:
            user = get_or_create_user(db, phone_number)
            memory = get_memory(db, user.id)
            intent = detect_intent(user_text)

            if intent == "memory_store":
                name = _extract_name(user_text)
                if name:
                    save_memory(db, user.id, "name", name)
                    user.name = name
                    response = f"Got it. I will remember that your name is {name}."
                else:
                    response = "Please tell me your name in a format like 'My name is Praveen'."
            elif intent == "memory_recall":
                saved_name = memory.get("name") or user.name
                if saved_name:
                    response = f"Yes, your name is {saved_name}."
                else:
                    response = "I don't know your name yet. Tell me 'My name is ...' first."
            elif intent == "reminder":
                reminder_time = parse_reminder_time(user_text)
                if reminder_time:
                    reminder = create_reminder(db, user.id, user_text, reminder_time)
                    response = build_reminder_confirmation(reminder)
                else:
                    response = "Please send the reminder with a clear date and time, for example: Remind me tomorrow at 7pm to call mom."
            elif intent in {"resume", "resume_download"}:
                response = await _build_resume_response(user_text, memory, user.id, db)
            else:
                response = await get_ai_response(
                    phone_number=phone_number,
                    user_message=user_text,
                    user_name=user.name,
                    memory=memory,
                )

            save_conversation(db, user.id, user_text, response)
            increment_message_count(db, user.id)
            db.commit()

        await send_whatsapp_message(phone_number, response)

    except Exception:
        logger.exception("Error handling WhatsApp message.")
