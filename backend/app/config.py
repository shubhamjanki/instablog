from pydantic import BaseSettings, AnyUrl

class Settings(BaseSettings):
    DATABASE_URL: AnyUrl = "sqlite:///./test.db"
    GEMINI_API_KEY: str = ""
    TELEGRAM_TOKEN: str = ""  # token for Telegram bot
    CORS_ORIGINS: str = "*"  # comma separated list of origins

    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
