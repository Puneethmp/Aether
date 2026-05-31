import pytest

from lantern.metrics import _parse_response, _parse_retention, classify


def test_parse_response_handles_missing_metrics() -> None:
    payload = {
        "columnHeaders": [
            {"name": "views"},
            {"name": "averageViewPercentage"},
        ],
        "rows": [[100, None]],
    }
    row = _parse_response(payload)
    assert row.views == 100
    assert row.averageViewPercentage is None


def test_parse_response_empty_rows_returns_empty() -> None:
    payload = {
        "columnHeaders": [
            {"name": "views"},
            {"name": "engagedViews"},
        ],
        "rows": [],
    }
    row = _parse_response(payload)
    assert row.views is None
    assert row.engagedViews is None


def test_parse_retention_hook_is_first_bucket() -> None:
    payload = {
        "columnHeaders": [
            {"name": "elapsedVideoTimeRatio"},
            {"name": "audienceWatchRatio"},
            {"name": "relativeRetentionPerformance"},
        ],
        "rows": [
            [0.0, 0.95, 1.20],
            [0.5, 0.70, 1.00],
        ],
    }
    hook, rel = _parse_retention(payload)
    assert hook == 0.95  # first-bucket watch ratio = hook proxy
    assert rel == pytest.approx(1.10)  # mean relative retention


def test_classify_short_thresholds() -> None:
    # Shorts: good ≥65, fail <50 (runbook Phase 7) — not the old hardcoded 40.
    assert classify(67.0, is_short=True) == ("good", "KEEP")
    assert classify(64.9, is_short=True) == ("watch", "CHANGE")
    assert classify(49.0, is_short=True) == ("fail", "DROP")


def test_classify_longform_thresholds() -> None:
    assert classify(42.0, is_short=False) == ("good", "KEEP")
    assert classify(35.0, is_short=False) == ("watch", "CHANGE")
    assert classify(29.0, is_short=False) == ("fail", "DROP")


def test_classify_missing_avp() -> None:
    assert classify(None, is_short=True) == ("insufficient", "CHANGE")
