"""Prometheus metrics for the orchestrator.

Exposed at ``/metrics`` (see ``app.py``). Counters are intentionally
low-cardinality: ``vertical`` and state labels are bounded enums, never raw
asset ids or free text.
"""

from __future__ import annotations

from prometheus_client import Counter, Histogram

HTTP_REQUESTS = Counter(
    "aether_http_requests_total",
    "Total HTTP requests handled by the orchestrator.",
    labelnames=("method", "path", "status"),
)

HTTP_REQUEST_LATENCY = Histogram(
    "aether_http_request_latency_seconds",
    "HTTP request latency in seconds.",
    labelnames=("method", "path"),
)

ASSETS_CREATED = Counter(
    "aether_assets_created_total",
    "Assets created, by vertical.",
    labelnames=("vertical",),
)

TRANSITIONS = Counter(
    "aether_asset_transitions_total",
    "Asset state transitions applied, by edge.",
    labelnames=("from_state", "to_state"),
)

TRANSITIONS_NOOP = Counter(
    "aether_asset_transitions_noop_total",
    "Idempotent transition replays (asset already in target state).",
    labelnames=("state",),
)

TRANSITIONS_INVALID = Counter(
    "aether_asset_transitions_invalid_total",
    "Rejected transitions that violate the state machine.",
    labelnames=("from_state", "to_state"),
)
