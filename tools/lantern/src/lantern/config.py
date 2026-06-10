from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class LanternSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    log_level: str = Field(default="info")

    # Voice (ElevenLabs). The model id is configurable (CLAUDE.md §31 — no inline
    # magic strings); the hero voice uses Multilingual v2 by default.
    elevenlabs_api_key: str | None = None
    elevenlabs_voice_id: str | None = None
    elevenlabs_model: str = Field(default="eleven_multilingual_v2")
    # Output container requested from ElevenLabs. Default to MP3, which every tier
    # allows; `pcm_44100` is Pro-tier-only (free/Starter accounts 403 on it). The
    # synthesizer transcodes whatever it gets to a real WAV, so either is safe.
    elevenlabs_output_format: str = Field(default="mp3_44100_128")

    # Root under which `content/production/<VIDEO_ID>/` lives. Accepts the legacy
    # LANTERN_AUDIO_PATH env name so existing .env files keep working.
    production_root: Path = Field(
        default=Path("content/production"),
        validation_alias=AliasChoices("production_root", "lantern_audio_path"),
    )

    # Branding assets read by `assemble` (documented in .env.example).
    sting_long_form_path: Path | None = None
    name_card_short_path: Path | None = None

    youtube_client_id: str | None = None
    youtube_client_secret: str | None = None
    youtube_refresh_token: str | None = None
    youtube_token_uri: str = Field(default="https://oauth2.googleapis.com/token")


@lru_cache
def get_settings() -> LanternSettings:
    """Return a cached settings instance.

    Built on first call (not at import time) so importing any lantern module
    stays possible with an empty environment — keeps ruff/mypy/pytest green in
    CI without secrets. Mirrors the orchestrator's idiom.
    """
    return LanternSettings()
