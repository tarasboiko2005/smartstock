from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:///./test.db"
    TELEGRAM_BOT_TOKEN: str
    ADMIN_API_KEY: str = "super-secret-admin-key"
    GEMINI_API_KEY: str
    INTERNAL_TOKEN: str = "super-secret-token"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
