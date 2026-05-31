from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, field_validator, model_validator


class ShotListItem(BaseModel):
    clip_id: str
    start_s: float = Field(ge=0.0)
    end_s: float | None = None
    notes: str | None = None

    @field_validator("clip_id")
    @classmethod
    def normalize_clip_id(cls, value: str) -> str:
        return value.strip()


class ShotList(BaseModel):
    items: list[ShotListItem]

    @model_validator(mode="before")
    def normalize(cls, value: Any) -> dict[str, Any]:
        if isinstance(value, list):
            return {"items": value}
        if isinstance(value, dict) and "items" not in value:
            return {"items": [value]}
        return value

    @field_validator("items")
    @classmethod
    def validate_order(cls, values: list[ShotListItem]) -> list[ShotListItem]:
        for index in range(1, len(values)):
            if values[index].start_s < values[index - 1].start_s:
                raise ValueError("Shot list items must be in non-decreasing start_s order.")
        return values


class WordTiming(BaseModel):
    word: str
    start: float = Field(ge=0.0)
    end: float = Field(ge=0.0)

    @model_validator(mode="before")
    def normalize_times(cls, values: Any) -> Any:
        if isinstance(values, dict):
            if "start" in values and "end" in values:
                return values
        return values


class AnalyticsRow(BaseModel):
    views: int | None = None
    engagedViews: int | None = None
    averageViewPercentage: float | None = None
    averageViewDuration: float | None = None
    audienceWatchRatio: float | None = None
    relativeRetentionPerformance: float | None = None
    subscribersGained: int | None = None
    shares: int | None = None
    warning: str | None = None


class ReviewTemplate(BaseModel):
    video_id: str
    title: str | None = None
    published_date: str | None = None
    review_date: str | None = None
    pillar: str | None = None
    tradition: str | None = None
    theme: str | None = None
    length: str | None = None
    hook_template: str | None = None
    views: int | None = None
    engaged_views: int | None = None
    avp: float | None = None
    avd: float | None = None
    first_3s: float | None = None
    rel_retention: float | None = None
    subs_gained: int | None = None
    shares: int | None = None
    studio_viewed_vs_swiped: str | None = None
    verdict: str | None = None
    why: str | None = None
    action: str | None = None
    keep_change_drop: str | None = None


class CaptionSegment(BaseModel):
    start: float
    end: float
    text: str
