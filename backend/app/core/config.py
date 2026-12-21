from functools import lru_cache
from pathlib import Path
from typing import List
import secrets

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]
_EPHEMERAL_DEV_SECRET = secrets.token_urlsafe(48)
_EPHEMERAL_DEV_REFRESH_SECRET = secrets.token_urlsafe(48)


def _normalize_postgres_url(url: str) -> str:
    """Ensure PostgreSQL URLs (including Render's postgres://) use psycopg v3 driver."""
    if not url:
        return url
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://") :]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://") :]
    return url


class Settings(BaseSettings):
    """Application settings loaded from environment variables and backend/.env."""

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    APP_NAME: str = "THE DRIP VAULT API"
    APP_ENV: str = "development"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    DATABASE_URL: str = Field(
        default="postgresql+psycopg://postgres@localhost:5432/the_drip_vault"
    )
    TEST_DATABASE_URL: str = Field(
        default="postgresql+psycopg://postgres@localhost:5432/the_drip_vault_test"
    )

    JWT_SECRET_KEY: str = Field(default=_EPHEMERAL_DEV_SECRET)
    JWT_REFRESH_SECRET_KEY: str = Field(default=_EPHEMERAL_DEV_REFRESH_SECRET)
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    PASSWORD_RESET_TOKEN_EXPIRE_MINUTES: int = 30

    CORS_ORIGINS: str = (
        "http://localhost:5173,http://127.0.0.1:5173,https://the-drip-vault-shop.netlify.app"
    )
    FRONTEND_HOST: str = ""

    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_SIZE_MB: int = 5
    STORAGE_BACKEND: str = "local"

    RAZORPAY_KEY_ID: str = ""
    RAZORPAY_KEY_SECRET: str = ""
    RAZORPAY_WEBHOOK_SECRET: str = ""
    PAYMENT_TEST_MODE: bool = True

    RATE_LIMIT_AUTH_PER_MINUTE: int = 20
    RATE_LIMIT_DEFAULT_PER_MINUTE: int = 120

    @field_validator("DATABASE_URL", "TEST_DATABASE_URL", mode="before")
    @classmethod
    def normalize_db_urls(cls, value: str) -> str:
        return _normalize_postgres_url(value)

    @property
    def cors_origins_list(self) -> List[str]:
        origins = [
            origin.strip()
            for origin in self.CORS_ORIGINS.split(",")
            if origin.strip()
        ]
        if self.FRONTEND_HOST:
            host = self.FRONTEND_HOST.strip()
            if not host.startswith("http"):
                host = f"https://{host}"
            if host not in origins:
                origins.append(host)
        return origins

    @property
    def upload_path(self) -> Path:
        path = Path(self.UPLOAD_DIR)
        if not path.is_absolute():
            path = BASE_DIR / path
        return path


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
