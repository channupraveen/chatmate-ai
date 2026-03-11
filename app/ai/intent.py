import re


def detect_intent(message: str) -> str:
    """Detect what the user wants to do."""
    msg = message.lower().strip()

    if re.search(r"what('?s| is) my name|mera naam kya|do you remember me", msg):
        return "memory_recall"

    if re.search(r"download .*resume|resume .*download|cv .*download|pdf resume", msg):
        return "resume_download"

    # Memory store
    if re.search(r"my name is|mera naam|i am called", msg):
        return "memory_store"

    # Reminder
    if re.search(r"remind me|reminder|set alarm|yaad dila", msg):
        return "reminder"

    # Resume
    if re.search(r"resume|cv|curriculum vitae", msg):
        return "resume"

    # Study help
    if re.search(r"explain|mcq|question|exam|study|padhai|samjhao", msg):
        return "study"

    # Translation
    if re.search(r"translate|anuvad|in hindi|in english", msg):
        return "translation"

    # Default: general chat
    return "chat"
