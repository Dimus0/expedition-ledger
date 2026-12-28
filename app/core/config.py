from urllib.parse import urlparse
from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    PROJECT_NAME: str = "Expedition ledger"
    app_env: str = "dev"
    DATABASE_URL: str
    REDIS_URL: str
    cache_ttl_seconds: int = Field(default=900, gt=0)
    idempotency_ttl_seconds: int = Field(default=86400, gt=0)
    DEBUG: bool = True
    DB_SSL_CA_FILE: str | None = None
    DB_SSL_INSECURE_SKIP_VERIFY: bool = False

    @field_validator("app_env")
    @classmethod
    def normalize_app_env(cls, value: str) -> str:
        return value.strip().lower()

    @field_validator("DATABASE_URL")
    @classmethod
    def validate_database_url(cls, value: str) -> str:
        cleaned = value.strip()
        parsed = urlparse(cleaned)
        if not parsed.scheme.startswith("postgresql"):
            raise ValueError("DATABASE_URL must use a postgresql scheme")
        if not parsed.hostname:
            raise ValueError("DATABASE_URL must include a hostname")
        return cleaned

    @field_validator("REDIS_URL")
    @classmethod
    def validate_redis_url(cls, value: str) -> str:
        cleaned = value.strip()
        parsed = urlparse(cleaned)
        if parsed.scheme not in {"redis", "rediss"}:
            raise ValueError("REDIS_URL must use redis:// or rediss:// scheme")
        if not parsed.hostname:
            raise ValueError("REDIS_URL must include a hostname")
        return cleaned

    @model_validator(mode="after")
    def validate_ssl_policy(self) -> "Settings":
        if self.DB_SSL_INSECURE_SKIP_VERIFY and self.app_env in {"prod", "production"}:
            raise ValueError(
                "DB_SSL_INSECURE_SKIP_VERIFY is forbidden when app_env is prod/production"
            )
        if self.DB_SSL_CA_FILE:
            self.DB_SSL_CA_FILE = self.DB_SSL_CA_FILE.strip()
        return self

    @property
    def database_url(self) -> str:
        return self.DATABASE_URL

    @property
    def redis_url(self) -> str:
        return self.REDIS_URL

    def safe_database_info(self) -> dict[str, str | int | None]:
        parsed = urlparse(self.DATABASE_URL)
        return {
            "scheme": parsed.scheme,
            "username": parsed.username,
            "hostname": parsed.hostname,
            "port": parsed.port,
            "path": parsed.path,
        }

    def safe_redis_info(self) -> dict[str, str | int | None]:
        parsed = urlparse(self.REDIS_URL)
        return {
            "scheme": parsed.scheme,
            "hostname": parsed.hostname,
            "port": parsed.port,
            "path": parsed.path,
        }


settings = Settings()
