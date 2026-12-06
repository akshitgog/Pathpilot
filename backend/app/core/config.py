"""Application configuration via Pydantic BaseSettings."""

from functools import lru_cache
from pathlib import Path
from typing import Annotated

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

_DEFAULT_DEV_JWT_SECRET = "dev-insecure-secret-key-change-in-production-32bytes"
_INSECURE_JWT_PLACEHOLDERS = {
    _DEFAULT_DEV_JWT_SECRET,
    "change-this-to-a-strong-random-secret-at-least-32-chars",
}
_ROOT_ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    """Typed runtime settings loaded from environment variables / .env."""

    model_config = SettingsConfigDict(
        env_file=tuple(str(p) for p in (_ROOT_ENV_FILE, Path(".env"))),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    APP_NAME: str = "PathPilot API"
    APP_ENV: str = "development"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    DATABASE_URL: str = "postgresql+psycopg://pathpilot:pathpilot@localhost:5432/pathpilot"

    JWT_SECRET_KEY: str = _DEFAULT_DEV_JWT_SECRET
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    PASSWORD_RESET_EXPIRE_MINUTES: int = 30

    CORS_ORIGINS: Annotated[list[str], NoDecode] = Field(
        default=[
            "http://localhost:3000",
            "http://localhost:5173",
            "http://127.0.0.1:3000",
            "http://127.0.0.1:5173",
        ]
    )

    LITELLM_URL: str = "http://localhost:4000"
    LITELLM_MASTER_KEY: str = ""
    LITELLM_TIMEOUT_SECONDS: float = 25.0

    SMTP_HOST: str | None = None
    DEMO_MODE: bool = True

    # Configurable 5-factor priority scoring weights (TECH_STACK.md §5.3)
    SCORE_WEIGHT_CAREER_RELEVANCE: float = 0.30
    SCORE_WEIGHT_SKILL_GAP: float = 0.25
    SCORE_WEIGHT_PREREQ_IMPORTANCE: float = 0.20
    SCORE_WEIGHT_ACADEMIC_RELEVANCE: float = 0.15
    SCORE_WEIGHT_TIME_FEASIBILITY: float = 0.10

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def _parse_cors_origins(cls, value: object) -> list[str]:
        if isinstance(value, str):
            stripped = value.strip()
            if not stripped:
                return []
            if stripped.startswith("["):
                import json

                parsed = json.loads(stripped)
                return [str(item).strip() for item in parsed if str(item).strip()]
            return [origin.strip() for origin in stripped.split(",") if origin.strip()]
        if isinstance(value, (list, tuple)):
            return [str(item).strip() for item in value if str(item).strip()]
        return ["http://localhost:3000", "http://localhost:5173"]

    @model_validator(mode="after")
    def _validate_production_secrets(self) -> "Settings":
        if self.APP_ENV.lower() == "production" and (
            not self.JWT_SECRET_KEY or self.JWT_SECRET_KEY in _INSECURE_JWT_PLACEHOLDERS
        ):
            raise ValueError(
                "JWT_SECRET_KEY must be set to a strong non-default secret when APP_ENV=production"
            )
        return self

    @property
    def is_development(self) -> bool:
        return self.APP_ENV.lower() in {"development", "dev", "local"}


@lru_cache
def get_settings() -> Settings:
    """Return cached Settings instance."""
    return Settings()
