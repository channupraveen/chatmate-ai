from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "ChatMate AI"
    DEBUG: bool = True
    SECRET_KEY: str = "change-me"

    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/chatmate_db"

    WHATSAPP_TOKEN: str = ""
    WHATSAPP_PHONE_NUMBER_ID: str = ""
    WHATSAPP_VERIFY_TOKEN: str = "chatmate_verify_token_123"
    WHATSAPP_API_URL: str = "https://graph.facebook.com/v18.0"

    ANTHROPIC_API_KEY: str = ""

    REDIS_URL: str = "redis://localhost:6379/0"

    class Config:
        env_file = ".env"


settings = Settings()
