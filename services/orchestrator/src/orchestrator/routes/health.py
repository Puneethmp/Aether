"""Health endpoint — used by Docker healthcheck and Caddy."""

from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from orchestrator.db import ping_postgres, ping_redis

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    status: str
    postgres: bool
    redis: bool


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    pg = await ping_postgres()
    rd = await ping_redis()
    overall = "ok" if (pg and rd) else "degraded"
    return HealthResponse(status=overall, postgres=pg, redis=rd)
