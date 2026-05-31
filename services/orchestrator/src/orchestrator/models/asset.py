"""Asset DTOs (Pydantic) for HTTP request/response."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from orchestrator.state_machine import AssetState


class Vertical(StrEnum):
    SATISFYING_LOOP = "satisfying_loop"
    CUTE_ANIMAL = "cute_animal"
    MINIATURE_WORLD = "miniature_world"
    WHAT_IF = "what_if"
    COMEDY_REACTION = "comedy_reaction"
    RELAXING_AMBIENT = "relaxing_ambient"
    EMOTIONAL_STORY = "emotional_story"


class AssetCreate(BaseModel):
    """Inbound: create a new asset."""

    model_config = ConfigDict(extra="forbid")

    vertical: Vertical
    title: str | None = Field(default=None, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    slug: str | None = Field(default=None, max_length=200)


class AssetRead(BaseModel):
    """Outbound: full asset record."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str | None
    vertical: Vertical
    state: AssetState
    title: str | None
    description: str | None
    schema_version: int
    cost_inr: Decimal
    cost_usd: Decimal
    created_at: datetime
    updated_at: datetime


class AssetTransition(BaseModel):
    """Inbound: advance an asset's state."""

    model_config = ConfigDict(extra="forbid")

    target_state: AssetState
    triggered_by: str = Field(default="operator", max_length=100)
    reason: str | None = Field(default=None, max_length=2000)


class AssetTransitionRecord(BaseModel):
    """Outbound: state transition audit record."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    asset_id: UUID
    from_state: AssetState | None
    to_state: AssetState
    triggered_by: str
    reason: str | None
    created_at: datetime
