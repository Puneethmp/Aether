"""End-to-end API tests against a real Postgres.

Opt-in via ``RUN_DB_TESTS=1`` (see conftest). Exercises the actual SQL, the
state-machine guard, idempotent replays, and error classification through the
real FastAPI app — no mocks.
"""

from __future__ import annotations

import os
from collections.abc import AsyncIterator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from orchestrator.config import get_settings

pytestmark = pytest.mark.asyncio


@pytest_asyncio.fixture
async def client() -> AsyncIterator[AsyncClient]:
    # Ensure settings reflect the test env (lru_cache may be warm from import).
    get_settings.cache_clear()
    from orchestrator.app import app
    from orchestrator.db import get_engine, get_session_factory
    from sqlalchemy import text

    get_engine.cache_clear()
    get_session_factory.cache_clear()

    # Clean slate between tests.
    async with get_engine().begin() as conn:
        await conn.execute(text("TRUNCATE asset_state_transitions, assets RESTART IDENTITY CASCADE"))

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c

    await get_engine().dispose()
    get_engine.cache_clear()
    get_session_factory.cache_clear()


async def _create(client: AsyncClient, **kw: object) -> dict:
    body = {"vertical": "satisfying_loop", **kw}
    r = await client.post("/v1/assets", json=body)
    assert r.status_code == 201, r.text
    return r.json()


async def test_create_get_list(client: AsyncClient) -> None:
    asset = await _create(client, title="Kinetic sand", slug="loop-001")
    assert asset["state"] == "idea"
    assert asset["vertical"] == "satisfying_loop"

    got = await client.get(f"/v1/assets/{asset['id']}")
    assert got.status_code == 200
    assert got.json()["id"] == asset["id"]

    listing = await client.get("/v1/assets")
    assert listing.status_code == 200
    assert any(a["id"] == asset["id"] for a in listing.json())


async def test_full_happy_path(client: AsyncClient) -> None:
    asset = await _create(client)
    walk = [
        "concept_proposed",
        "concept_approved",
        "hook_generated",
        "script_drafted",
        "script_approved",
        "scenes_planned",
        "generation_in_progress",
        "generation_complete",
        "edit_assembled",
        "edit_approved",
        "thumbnail_generated",
        "thumbnail_approved",
        "metadata_generated",
        "published",
    ]
    for target in walk:
        r = await client.post(
            f"/v1/assets/{asset['id']}/transitions",
            json={"target_state": target, "triggered_by": "test"},
        )
        assert r.status_code == 201, (target, r.text)
        assert r.json()["to_state"] == target

    final = await client.get(f"/v1/assets/{asset['id']}")
    assert final.json()["state"] == "published"


async def test_transition_is_idempotent(client: AsyncClient) -> None:
    asset = await _create(client)
    first = await client.post(
        f"/v1/assets/{asset['id']}/transitions",
        json={"target_state": "concept_proposed"},
    )
    assert first.status_code == 201
    first_id = first.json()["id"]

    # Replay the same transition (simulating at-least-once redelivery).
    replay = await client.post(
        f"/v1/assets/{asset['id']}/transitions",
        json={"target_state": "concept_proposed"},
    )
    assert replay.status_code == 200, replay.text
    assert replay.json()["id"] == first_id  # same audit row, no duplicate


async def test_invalid_transition_rejected(client: AsyncClient) -> None:
    asset = await _create(client)
    r = await client.post(
        f"/v1/assets/{asset['id']}/transitions",
        json={"target_state": "published"},  # cannot skip the pipeline
    )
    assert r.status_code == 409, r.text


async def test_duplicate_slug_is_409_not_500(client: AsyncClient) -> None:
    await _create(client, slug="dupe")
    r = await client.post(
        "/v1/assets",
        json={"vertical": "cute_animal", "slug": "dupe"},
    )
    assert r.status_code == 409, r.text


async def test_transition_unknown_asset_404(client: AsyncClient) -> None:
    r = await client.post(
        "/v1/assets/00000000-0000-0000-0000-000000000000/transitions",
        json={"target_state": "concept_proposed"},
    )
    assert r.status_code == 404


@pytest.mark.skipif(
    not os.getenv("RUN_DB_TESTS"), reason="db tests disabled"
)
async def test_health_reports_postgres_ok(client: AsyncClient) -> None:
    r = await client.get("/health")
    assert r.status_code == 200
    assert r.json()["postgres"] is True
