"""DTO + enum tests (pure, no environment required)."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from orchestrator.models.asset import AssetCreate, AssetTransition, Vertical
from orchestrator.state_machine import AssetState

EXPECTED_VERTICALS = {
    "satisfying_loop",
    "cute_animal",
    "miniature_world",
    "what_if",
    "comedy_reaction",
    "relaxing_ambient",
    "emotional_story",
}


def test_vertical_enum_matches_schema() -> None:
    assert {v.value for v in Vertical} == EXPECTED_VERTICALS


def test_asset_create_rejects_unknown_fields() -> None:
    with pytest.raises(ValidationError):
        AssetCreate(vertical=Vertical.CUTE_ANIMAL, bogus="x")  # type: ignore[call-arg]


def test_asset_create_rejects_unknown_vertical() -> None:
    with pytest.raises(ValidationError):
        AssetCreate(vertical="not_a_vertical")  # type: ignore[arg-type]


def test_asset_transition_defaults_triggered_by_operator() -> None:
    t = AssetTransition(target_state=AssetState.CONCEPT_PROPOSED)
    assert t.triggered_by == "operator"
    assert t.reason is None


def test_asset_transition_target_must_be_valid_state() -> None:
    with pytest.raises(ValidationError):
        AssetTransition(target_state="banana")  # type: ignore[arg-type]
