import json
import logging
import re

from anthropic import AsyncAnthropic

from app.ai.intent import detect_intent
from app.ai.prompts import CHAT_PROMPT, REMINDER_PROMPT, RESUME_PROMPT, STUDY_PROMPT, TRANSLATION_PROMPT
from app.config import settings

logger = logging.getLogger(__name__)
client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)

INTENT_PROMPT_MAP = {
    "chat": CHAT_PROMPT,
    "study": STUDY_PROMPT,
    "resume": RESUME_PROMPT,
    "resume_download": RESUME_PROMPT,
    "translation": TRANSLATION_PROMPT,
    "reminder": REMINDER_PROMPT,
    "memory_store": CHAT_PROMPT,
    "memory_recall": CHAT_PROMPT,
}


def _build_context(user_name: str | None, memory: dict | None) -> str:
    context_parts: list[str] = []
    if user_name:
        context_parts.append(f"The user's name is {user_name}.")
    if memory:
        context_parts.append(f"Known facts about the user: {memory}.")
    return " ".join(context_parts)


def _extract_text(message_response) -> str:
    text_blocks = [block.text for block in message_response.content if getattr(block, "type", "") == "text"]
    return "\n".join(block.strip() for block in text_blocks if block.strip())


async def _run_llm(system_prompt: str | None, user_prompt: str) -> str:
    if not settings.ANTHROPIC_API_KEY:
        logger.warning("ANTHROPIC_API_KEY is not configured.")
        return ""

    request_kwargs = {
        "model": settings.ANTHROPIC_MODEL,
        "max_tokens": settings.ANTHROPIC_MAX_TOKENS,
        "messages": [{"role": "user", "content": user_prompt}],
    }
    if system_prompt:
        request_kwargs["system"] = system_prompt

    response = await client.messages.create(
        **request_kwargs,
    )
    return _extract_text(response)


def _extract_json_payload(text: str) -> dict:
    cleaned_text = re.sub(r"```json|```", "", text).strip()
    try:
        return json.loads(cleaned_text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned_text, re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))


async def get_ai_response(
    phone_number: str,
    user_message: str,
    user_name: str | None = None,
    memory: dict | None = None,
) -> str:
    del phone_number

    try:
        intent = detect_intent(user_message)
        system_prompt = INTENT_PROMPT_MAP.get(intent, CHAT_PROMPT)
        context = _build_context(user_name, memory)
        if context:
            system_prompt = f"{system_prompt}\n\nUser context: {context}"

        response_text = await _run_llm(system_prompt, user_message)
        if response_text:
            return response_text
    except Exception:
        logger.exception("AI response generation failed.")

    return "Sorry, kuch problem aa gayi. Thodi der baad try karo! 🙏"


async def generate_resume_data(user_message: str) -> dict:
    """Ask AI to generate structured resume data as JSON."""
    try:
        prompt = f"""Based on this request, generate a resume as a JSON object.
Return ONLY valid JSON, no markdown, no explanation.
Format:
{{
  "name": "Full Name",
  "contact": "email | phone | city",
  "summary": "2-3 line professional summary",
  "skills": ["skill1", "skill2", "skill3"],
  "education": ["Degree - College - Year"],
  "experience": ["Job Title - Company - Duration - Key achievement"],
  "projects": ["Project name - description"]
}}

User request: {user_message}"""

        response_text = await _run_llm(RESUME_PROMPT, prompt)
        if not response_text:
            return {}
        return _extract_json_payload(response_text)
    except Exception:
        logger.exception("Resume generation failed.")
        return {}


def format_resume_preview(resume_data: dict) -> str:
    sections: list[str] = []
    if resume_data.get("name"):
        sections.append(f"Name: {resume_data['name']}")
    if resume_data.get("summary"):
        sections.append(f"Summary: {resume_data['summary']}")
    if resume_data.get("skills"):
        sections.append("Skills: " + ", ".join(resume_data["skills"][:6]))
    if resume_data.get("education"):
        sections.append("Education: " + "; ".join(resume_data["education"][:2]))
    if resume_data.get("experience"):
        sections.append("Experience: " + "; ".join(resume_data["experience"][:2]))
    if resume_data.get("projects"):
        sections.append("Projects: " + "; ".join(resume_data["projects"][:2]))

    preview = "\n".join(sections)
    return f"{preview}\n\nReply 'Download resume PDF' to get the PDF version."
