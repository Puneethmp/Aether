"""Pydantic settings — reads from environment + .env.

Settings are constructed lazily via ``get_settings()`` so that importing any
module in this package does not require a populated environment. This keeps
``ruff``, ``mypy``, and the unit tests importable in CI without secrets.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Runtime
    environment: str = Field(default="production")
    log_level: str = Field(default="info")
    tz: str = Field(default="Asia/Kolkata")

    # Postgres
    postgres_user: str = Field(default="aether")
    postgres_password: str
    postgres_db: str = Field(default="aether")
    postgres_host: str = Field(default="postgres")
    postgres_port: int = Field(default=5432)

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    # Redis
    redis_password: str
    redis_host: str = Field(default="redis")
    redis_port: int = Field(default=6379)

    @property
    def redis_url(self) -> str:
        return f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/0"

    # AI providers (optional in Day 5; required Day 8+)
    anthropic_api_key: str | None = None
    openai_api_key: str | None = None

    # Auth — when set, mutating endpoints require this key via X-API-Key.
    # Unset (the local-dev default) leaves the API open on localhost.
    orchestrator_api_key: str | None = None

    # Operator
    operator_email: str = Field(default="puneethmp106@gmail.com")


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance.

    Constructed on first call (not at import time) so that modules importing
    this one do not fail when the environment is incomplete.
    """
    return Settings()  # type: ignore[call-arg]
