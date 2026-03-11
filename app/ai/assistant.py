import anthropic
from app.config import settings
from app.ai.intent import detect_intent
from app.ai.prompts import (
    CHAT_PROMPT, STUDY_PROMPT, RESUME_PROMPT,
    TRANSLATION_PROMPT, REMINDER_PROMPT
)
import json
import re

client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

INTENT_PROMPT_MAP = {
    "chat": CHAT_PROMPT,
    "study": STUDY_PROMPT,
    "resume": RESUME_PROMPT,
    "translation": TRANSLATION_PROMPT,
    "reminder": REMINDER_PROMPT,
    "memory_store": CHAT_PROMPT,
}


async def get_ai_response(phone_number: str, user_message: str,
                          user_name: str = None, memory: dict = None) -> str:
    try:
        intent = detect_intent(user_message)
        system_prompt = INTENT_PROMPT_MAP.get(intent, CHAT_PROMPT)

        context = ""
        if user_name:
            context += f"The user's name is {user_name}. "
        if memory:
            context += f"Known about user: {memory}. "
        if context:
            system_prompt += f"\n\nUser context: {context}"

        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}],
        )
        return message.content[0].text

    except Exception as e:
        print(f"AI error: {e}")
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

        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )
        text = message.content[0].text.strip()
        # Strip markdown if present
        text = re.sub(r"```json|```", "", text).strip()
        return json.loads(text)
    except Exception as e:
        print(f"Resume generation error: {e}")
        return {}
