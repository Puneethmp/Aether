"""Asset state machine — single source of truth for valid transitions.

Mirrors the asset_state_t enum in specs/DATABASE_SCHEMA.sql.
"""

from __future__ import annotations

from enum import StrEnum


class AssetState(StrEnum):
    IDEA = "idea"
    CONCEPT_PROPOSED = "concept_proposed"
    CONCEPT_APPROVED = "concept_approved"
    CONCEPT_REJECTED = "concept_rejected"
    HOOK_GENERATED = "hook_generated"
    SCRIPT_DRAFTED = "script_drafted"
    SCRIPT_APPROVED = "script_approved"
    SCRIPT_REJECTED = "script_rejected"
    SCENES_PLANNED = "scenes_planned"
    GENERATION_IN_PROGRESS = "generation_in_progress"
    GENERATION_COMPLETE = "generation_complete"
    EDIT_ASSEMBLED = "edit_assembled"
    EDIT_APPROVED = "edit_approved"
    EDIT_REJECTED = "edit_rejected"
    THUMBNAIL_GENERATED = "thumbnail_generated"
    THUMBNAIL_APPROVED = "thumbnail_approved"
    METADATA_GENERATED = "metadata_generated"
    PUBLISHED = "published"
    FAILED = "failed"
    ARCHIVED = "archived"


# Forward edges only; the FSM is a DAG with rejection branches.
_TRANSITIONS: dict[AssetState, frozenset[AssetState]] = {
    AssetState.IDEA: frozenset({AssetState.CONCEPT_PROPOSED, AssetState.ARCHIVED}),
    AssetState.CONCEPT_PROPOSED: frozenset(
        {AssetState.CONCEPT_APPROVED, AssetState.CONCEPT_REJECTED, AssetState.ARCHIVED}
    ),
    AssetState.CONCEPT_APPROVED: frozenset({AssetState.HOOK_GENERATED, AssetState.FAILED}),
    AssetState.CONCEPT_REJECTED: frozenset({AssetState.ARCHIVED}),
    AssetState.HOOK_GENERATED: frozenset({AssetState.SCRIPT_DRAFTED, AssetState.FAILED}),
    AssetState.SCRIPT_DRAFTED: frozenset(
        {AssetState.SCRIPT_APPROVED, AssetState.SCRIPT_REJECTED, AssetState.FAILED}
    ),
    AssetState.SCRIPT_APPROVED: frozenset({AssetState.SCENES_PLANNED, AssetState.FAILED}),
    AssetState.SCRIPT_REJECTED: frozenset({AssetState.SCRIPT_DRAFTED, AssetState.ARCHIVED}),
    AssetState.SCENES_PLANNED: frozenset({AssetState.GENERATION_IN_PROGRESS, AssetState.FAILED}),
    AssetState.GENERATION_IN_PROGRESS: frozenset(
        {AssetState.GENERATION_COMPLETE, AssetState.FAILED}
    ),
    AssetState.GENERATION_COMPLETE: frozenset({AssetState.EDIT_ASSEMBLED, AssetState.FAILED}),
    AssetState.EDIT_ASSEMBLED: frozenset(
        {AssetState.EDIT_APPROVED, AssetState.EDIT_REJECTED, AssetState.FAILED}
    ),
    AssetState.EDIT_APPROVED: frozenset({AssetState.THUMBNAIL_GENERATED, AssetState.FAILED}),
    AssetState.EDIT_REJECTED: frozenset({AssetState.SCENES_PLANNED, AssetState.ARCHIVED}),
    AssetState.THUMBNAIL_GENERATED: frozenset(
        {AssetState.THUMBNAIL_APPROVED, AssetState.FAILED}
    ),
    AssetState.THUMBNAIL_APPROVED: frozenset({AssetState.METADATA_GENERATED, AssetState.FAILED}),
    AssetState.METADATA_GENERATED: frozenset({AssetState.PUBLISHED, AssetState.FAILED}),
    AssetState.PUBLISHED: frozenset({AssetState.ARCHIVED}),
    AssetState.FAILED: frozenset({AssetState.ARCHIVED}),
    AssetState.ARCHIVED: frozenset(),
}


class InvalidTransitionError(ValueError):
    """Raised when a transition violates the state machine."""


def can_transition(current: AssetState, target: AssetState) -> bool:
    """Pure check: is the proposed transition valid?"""
    return target in _TRANSITIONS.get(current, frozenset())


def assert_transition(current: AssetState, target: AssetState) -> None:
    """Raises InvalidTransitionError on illegal transition."""
    if not can_transition(current, target):
        valid = ", ".join(sorted(s.value for s in _TRANSITIONS.get(current, frozenset())))
        raise InvalidTransitionError(
            f"Cannot transition from {current.value} → {target.value}. "
            f"Valid targets: [{valid}]"
        )


def valid_next_states(current: AssetState) -> frozenset[AssetState]:
    """Return the set of states reachable from `current` in one step."""
    return _TRANSITIONS.get(current, frozenset())


def is_terminal(state: AssetState) -> bool:
    """A terminal state has no outgoing transitions."""
    return len(_TRANSITIONS.get(state, frozenset())) == 0
