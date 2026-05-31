from __future__ import annotations

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class LanternSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    elevenlabs_api_key: str | None = None
    elevenlabs_voice_id: str | None = None
    lantern_audio_path: Path = Field(default=Path("content/production"))
    sting_long_form_path: Path | None = None
    name_card_short_path: Path | None = None

    youtube_client_id: str | None = None
    youtube_client_secret: str | None = None
    youtube_refresh_token: str | None = None
    youtube_token_uri: str = Field(default="https://oauth2.googleapis.com/token")

    @property
    def production_root(self) -> Path:
        return self.lantern_audio_path


_settings: LanternSettings | None = None


def get_settings() -> LanternSettings:
    global _settings
    if _settings is None:
        _settings = LanternSettings()
    return _settings
