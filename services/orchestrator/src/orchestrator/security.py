"""Optional API-key auth.

When ``ORCHESTRATOR_API_KEY`` is set, mutating endpoints require a matching
``X-API-Key`` header. When unset (the local-dev default), the dependency is a
no-op so the API stays open on localhost. This lets the same code run safely on
a laptop and behind a public reverse proxy without a code change.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import Header, HTTPException, status

from orchestrator.config import get_settings


async def require_api_key(
    x_api_key: Annotated[str | None, Header(alias="X-API-Key")] = None,
) -> None:
    expected = get_settings().orchestrator_api_key
    if not expected:
        return  # auth disabled (local dev)
    if x_api_key != expected:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid X-API-Key.",
        )
