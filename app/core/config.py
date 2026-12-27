from pydantic_core.core_schema import model_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    app_env: str = "dev"
    DATABASE_URL: str
    REDIS_URL: str
    cache_ttl_seconds: int = 900
    idempotency_ttl_seconds: int = 86400,
    DEBUG: bool = True   

settings = Settings()