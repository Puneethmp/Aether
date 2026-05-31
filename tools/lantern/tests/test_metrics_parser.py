from lantern.metrics import _parse_response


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
