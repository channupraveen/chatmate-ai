import anthropic
from app.config import settings
from app.ai.intent import detect_intent
from app.ai.prompts import (
    CHAT_PROMPT, STUDY_PROMPT, RESUME_PROMPT,
    TRANSLATION_PROMPT, REMINDER_PROMPT
)

client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

INTENT_PROMPT_MAP = {
    "chat": CHAT_PROMPT,
    "study": STUDY_PROMPT,
    "resume": RESUME_PROMPT,
    "translation": TRANSLATION_PROMPT,
    "reminder": REMINDER_PROMPT,
    "memory_store": CHAT_PROMPT,
}


async def get_ai_response(phone_number: str, user_message: str, user_name: str = None, memory: dict = None) -> str:
    try:
        intent = detect_intent(user_message)
        system_prompt = INTENT_PROMPT_MAP.get(intent, CHAT_PROMPT)

        # Add user context if available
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
        return "Sorry, I'm having trouble right now. Please try again! 🙏"
