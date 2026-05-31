"""Unit tests for the asset state machine.

This is the safety-critical core (CLAUDE.md §3.4 "the state machine is the
system"). It is pure and import-clean, so these tests need no environment.
"""

from __future__ import annotations

from itertools import pairwise

import pytest

from orchestrator.state_machine import (
    AssetState,
    InvalidTransitionError,
    assert_transition,
    can_transition,
    is_terminal,
    valid_next_states,
)

# The set of states the schema (specs/DATABASE_SCHEMA.sql :: asset_state_t)
# declares. Kept here so a Python/SQL enum drift fails a test, not production.
EXPECTED_STATES = {
    "idea",
    "concept_proposed",
    "concept_approved",
    "concept_rejected",
    "hook_generated",
    "script_drafted",
    "script_approved",
    "script_rejected",
    "scenes_planned",
    "generation_in_progress",
    "generation_complete",
    "edit_assembled",
    "edit_approved",
    "edit_rejected",
    "thumbnail_generated",
    "thumbnail_approved",
    "metadata_generated",
    "published",
    "failed",
    "archived",
}

TERMINAL_STATES = {AssetState.ARCHIVED}

# The canonical happy-path walk from idea to published.
HAPPY_PATH = [
    AssetState.IDEA,
    AssetState.CONCEPT_PROPOSED,
    AssetState.CONCEPT_APPROVED,
    AssetState.HOOK_GENERATED,
    AssetState.SCRIPT_DRAFTED,
    AssetState.SCRIPT_APPROVED,
    AssetState.SCENES_PLANNED,
    AssetState.GENERATION_IN_PROGRESS,
    AssetState.GENERATION_COMPLETE,
    AssetState.EDIT_ASSEMBLED,
    AssetState.EDIT_APPROVED,
    AssetState.THUMBNAIL_GENERATED,
    AssetState.THUMBNAIL_APPROVED,
    AssetState.METADATA_GENERATED,
    AssetState.PUBLISHED,
]


def test_enum_matches_schema() -> None:
    assert {s.value for s in AssetState} == EXPECTED_STATES


def test_every_state_has_a_transition_entry() -> None:
    # valid_next_states must not raise / must be defined for every enum member.
    for state in AssetState:
        assert isinstance(valid_next_states(state), frozenset)


def test_happy_path_is_fully_traversable() -> None:
    for current, nxt in pairwise(HAPPY_PATH):
        assert can_transition(current, nxt), f"{current} -> {nxt} should be valid"
        assert_transition(current, nxt)  # must not raise


def test_published_can_only_archive() -> None:
    assert valid_next_states(AssetState.PUBLISHED) == frozenset({AssetState.ARCHIVED})


def test_terminal_states_have_no_outgoing_edges() -> None:
    for state in AssetState:
        if state in TERMINAL_STATES:
            assert is_terminal(state)
            assert valid_next_states(state) == frozenset()
        else:
            assert not is_terminal(state)


def test_archived_is_terminal() -> None:
    assert is_terminal(AssetState.ARCHIVED)


@pytest.mark.parametrize(
    ("current", "target"),
    [
        (AssetState.IDEA, AssetState.PUBLISHED),  # skip the whole pipeline
        (AssetState.CONCEPT_APPROVED, AssetState.IDEA),  # backwards
        (AssetState.PUBLISHED, AssetState.SCRIPT_DRAFTED),  # resurrection
        (AssetState.ARCHIVED, AssetState.IDEA),  # out of terminal
        (AssetState.SCRIPT_APPROVED, AssetState.SCRIPT_APPROVED),  # self-loop
    ],
)
def test_illegal_transitions_rejected(current: AssetState, target: AssetState) -> None:
    assert not can_transition(current, target)
    with pytest.raises(InvalidTransitionError):
        assert_transition(current, target)


def test_rejection_branches_exist() -> None:
    assert can_transition(AssetState.CONCEPT_PROPOSED, AssetState.CONCEPT_REJECTED)
    assert can_transition(AssetState.SCRIPT_DRAFTED, AssetState.SCRIPT_REJECTED)
    assert can_transition(AssetState.EDIT_ASSEMBLED, AssetState.EDIT_REJECTED)


def test_rejected_states_can_recover_or_archive() -> None:
    # A rejected script can be redrafted; a rejected edit can replan scenes.
    assert can_transition(AssetState.SCRIPT_REJECTED, AssetState.SCRIPT_DRAFTED)
    assert can_transition(AssetState.EDIT_REJECTED, AssetState.SCENES_PLANNED)


def test_failure_reachable_from_every_active_stage() -> None:
    # Every non-approval/non-terminal active stage can fail.
    failable = [
        AssetState.CONCEPT_APPROVED,
        AssetState.HOOK_GENERATED,
        AssetState.SCRIPT_DRAFTED,
        AssetState.SCENES_PLANNED,
        AssetState.GENERATION_IN_PROGRESS,
        AssetState.GENERATION_COMPLETE,
        AssetState.EDIT_ASSEMBLED,
        AssetState.THUMBNAIL_GENERATED,
        AssetState.METADATA_GENERATED,
    ]
    for state in failable:
        assert can_transition(state, AssetState.FAILED), f"{state} should be able to fail"


def test_no_transition_targets_an_unknown_state() -> None:
    valid = set(AssetState)
    for state in AssetState:
        for target in valid_next_states(state):
            assert target in valid
