"""Audit defect #2 regression: the YouTube Analytics retention query must NOT mix
``elapsedVideoTimeRatio`` with the aggregate ``video`` dimension — that
combination 400s. The fix (commit ea67912) splits them into two separate,
dimension-compatible reports. These tests record the kwargs handed to the
underlying ``reports().query(...)`` call (no network) and assert each request's
shape.
"""

from __future__ import annotations

from typing import Any

from lantern.backends import YouTubeAnalytics


class _RecordingQuery:
    def __init__(self, sink: list[dict[str, Any]]) -> None:
        self._sink = sink

    def query(self, **kwargs: Any) -> "_RecordingQuery":
        self._sink.append(kwargs)
        return self

    def execute(self) -> dict[str, Any]:
        return {"columnHeaders": [], "rows": []}


class _RecordingReports:
    def __init__(self, sink: list[dict[str, Any]]) -> None:
        self._sink = sink

    def reports(self) -> _RecordingQuery:
        return _RecordingQuery(self._sink)


def _patched_analytics(monkeypatch) -> tuple[YouTubeAnalytics, list[dict[str, Any]]]:
    sink: list[dict[str, Any]] = []
    api = YouTubeAnalytics()
    monkeypatch.setattr(api, "_analytics", lambda: _RecordingReports(sink))
    return api, sink


def test_aggregate_uses_video_dimension_only(monkeypatch) -> None:
    api, sink = _patched_analytics(monkeypatch)
    api.aggregate("VID123", is_short=True)

    assert len(sink) == 1
    req = sink[0]
    assert req["dimensions"] == "video"
    # Aggregate metrics must NOT carry the per-moment retention dimension.
    assert "elapsedVideoTimeRatio" not in req["dimensions"]
    assert "averageViewPercentage" in req["metrics"]
    assert req["filters"].startswith("video==VID123")
    assert "creatorContentType==shorts" in req["filters"]


def test_retention_uses_elapsed_ratio_dimension_only(monkeypatch) -> None:
    api, sink = _patched_analytics(monkeypatch)
    api.retention("VID123", is_short=False)

    assert len(sink) == 1
    req = sink[0]
    assert req["dimensions"] == "elapsedVideoTimeRatio"
    # The retention report must NOT mix in the aggregate "video"/"day" dimensions.
    assert "video" not in req["dimensions"]
    assert "day" not in req["dimensions"]
    assert req["metrics"] == "audienceWatchRatio,relativeRetentionPerformance"


def test_aggregate_and_retention_are_separate_requests(monkeypatch) -> None:
    api, sink = _patched_analytics(monkeypatch)
    api.aggregate("VID123", is_short=False)
    api.retention("VID123", is_short=False)

    assert len(sink) == 2
    assert sink[0]["dimensions"] != sink[1]["dimensions"]
