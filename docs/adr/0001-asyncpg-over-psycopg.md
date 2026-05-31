# ADR 0001 — asyncpg + SQLAlchemy Core over psycopg

- **Status:** Accepted
- **Date:** 2026-05-30
- **Context owner:** Puneeth

## Context

CLAUDE.md §2.1 states "use `psycopg[binary]` from Python." The orchestrator
service instead uses `asyncpg` as the driver, behind SQLAlchemy's async engine,
with hand-written parameterised SQL (`sqlalchemy.text`) rather than the ORM.
This ADR records why and amends §2.1 for the orchestrator.

## Decision

Use `asyncpg` (via `sqlalchemy[asyncio]`) as the Postgres driver for all async
services. Use SQLAlchemy Core (`text()` with bind params) for queries; do not
adopt the full ORM yet.

## Rationale

1. **Async-native.** The orchestrator is async-by-default (CLAUDE.md §2.2).
   `asyncpg` is the fastest async Postgres driver; `psycopg3` async is fine but
   `asyncpg` integrates cleanly with the existing SQLAlchemy async engine the
   service already depends on.
2. **No ORM tax yet.** The schema is owned by `specs/DATABASE_SCHEMA.sql` and
   (going forward) Alembic. Hand-written SQL keeps the queries legible and the
   custom enum casts (`CAST(:x AS asset_state_t)`) explicit. Per §9.5
   (avoid overengineering) we do not introduce ORM entities until a query needs
   relationship loading.
3. **Parameterised everywhere.** All user input is bound, never interpolated,
   so the raw-SQL choice does not weaken injection safety.

## Consequences

- `psycopg` is not a dependency of the orchestrator. If a future service needs
  sync DB access, it may use `psycopg[binary]` per §2.1 — this ADR scopes the
  change to async services.
- The `models/` package holds Pydantic DTOs only (not SQLAlchemy entities)
  until an ORM need appears; the docstring there reflects this.

## Alternatives considered

- **psycopg3 async** — viable, marginally slower in our workload, no compelling
  reason to switch the existing engine wiring.
- **Full SQLAlchemy ORM** — premature; adds mapping boilerplate for a schema
  that is already authoritative in SQL.
