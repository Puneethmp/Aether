"""Pytest fixtures.

Pure unit tests (state machine, models) need no environment. The DB-backed
integration tests are opt-in: they only run when ``RUN_DB_TESTS=1`` and the
``POSTGRES_*`` env vars point at a reachable database with the Aether schema
applied. This keeps ``make verify`` green on a laptop without Postgres while
still exercising the real SQL in CI / the sandbox.
"""

from __future__ import annotations

import os

RUN_DB_TESTS = os.getenv("RUN_DB_TESTS") == "1"

# Skip integration collection entirely when DB tests are disabled.
collect_ignore: list[str] = []
if not RUN_DB_TESTS:
    collect_ignore.append("test_api_integration.py")
