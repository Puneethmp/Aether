"""Structured JSON logging for the lantern CLI (CLAUDE.md §23).

One event per line on stderr. Required fields: ``timestamp``, ``level``,
``service``, ``asset_id``, ``module``, ``event``, ``data``. The CLI was
previously silent; every command now emits start/finish/reject events so a run
is auditable from the logs alone.
"""

from __future__ import annotations

import json
import logging
import sys
from typing import Any

_SERVICE = "lantern"
_configured = False


class _JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname,
            "service": _SERVICE,
            "module": record.name.removeprefix(f"{_SERVICE}."),
            "event": record.getMessage(),
            "asset_id": getattr(record, "asset_id", None),
            "data": getattr(record, "data", {}),
        }
        return json.dumps(payload, ensure_ascii=False)


def configure(level: str = "INFO") -> None:
    global _configured
    if _configured:
        return
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(_JsonFormatter())
    root = logging.getLogger(_SERVICE)
    root.handlers = [handler]
    root.setLevel(getattr(logging, level.upper(), logging.INFO))
    root.propagate = False
    _configured = True


def get_logger(module: str) -> logging.Logger:
    configure()
    return logging.getLogger(f"{_SERVICE}.{module}")


def log_event(
    logger: logging.Logger,
    event: str,
    *,
    asset_id: str | None = None,
    level: int = logging.INFO,
    **data: Any,
) -> None:
    """Emit one structured event with an asset id and arbitrary JSON payload."""
    logger.log(level, event, extra={"asset_id": asset_id, "data": data})
