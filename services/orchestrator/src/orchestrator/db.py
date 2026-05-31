"""Database connection pooling — asyncpg + SQLAlchemy async session.

The engine and Redis client are created lazily on first use rather than at
import time, so importing this module never touches the network or requires a
populated environment (see ``config.get_settings``).
"""

from __future__ import annotations

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from functools import lru_cache

import redis.asyncio as redis_asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from orchestrator.config import get_settings

# -----------------------------------------------------------------------------
# Postgres
# -----------------------------------------------------------------------------


@lru_cache
def get_engine() -> AsyncEngine:
    """Lazily-constructed singleton async engine."""
    return create_async_engine(
        get_settings().database_url,
        pool_size=10,
        max_overflow=5,
        pool_pre_ping=True,
        pool_recycle=3600,
        echo=False,
    )


@lru_cache
def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """Lazily-constructed session factory bound to the singleton engine."""
    return async_sessionmaker(
        get_engine(),
        expire_on_commit=False,
        class_=AsyncSession,
    )


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency for a per-request session."""
    async with get_session_factory()() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


@asynccontextmanager
async def session_scope() -> AsyncGenerator[AsyncSession, None]:
    """Context-manager form for non-request code paths."""
    async with get_session_factory()() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def ping_postgres() -> bool:
    """Health-check: returns True if Postgres responds."""
    try:
        async with get_engine().connect() as conn:
            await conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


async def dispose_engine() -> None:
    # Only dispose if an engine was actually created.
    if get_engine.cache_info().currsize:
        await get_engine().dispose()


# -----------------------------------------------------------------------------
# Redis
# -----------------------------------------------------------------------------
_redis_client: redis_asyncio.Redis | None = None


def get_redis() -> redis_asyncio.Redis:
    """Lazily-constructed singleton Redis client."""
    global _redis_client
    if _redis_client is None:
        _redis_client = redis_asyncio.from_url(
            get_settings().redis_url,
            decode_responses=True,
            max_connections=20,
        )
    return _redis_client


async def ping_redis() -> bool:
    """Health-check: returns True if Redis responds."""
    try:
        client = get_redis()
        pong = await client.ping()
        return bool(pong)
    except Exception:
        return False


async def close_redis() -> None:
    global _redis_client
    if _redis_client is not None:
        await _redis_client.aclose()
        _redis_client = None
