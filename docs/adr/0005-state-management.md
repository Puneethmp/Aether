# ADR 0005 — State management

- **Status:** Accepted · **Date:** 2026-05-31 · **Owner:** Puneeth

## Problem
Where does authoritative asset state live, and how do components observe/advance it without races or divergence?

## Options considered
1. State in queue messages.
2. State in n8n workflow execution context.
3. **Postgres state machine + Redis Streams for events** (current design).
4. Temporal workflow state (Phase 2).

## Pros
- **Postgres SM:** ACID, queryable, one source of truth (§3.5); deterministic transitions; `FOR UPDATE` locking already implemented; idempotent transition endpoint (ADR 0002).
- **Redis Streams:** lightweight at-least-once event delivery, consumer groups, backpressure signals.

## Cons
- **Queue/n8n state:** state scattered, no audit, hard to recover, divergence risk.
- **Postgres SM:** requires discipline (no state duplicated into messages).

## Final decision
**Postgres is the single source of truth for asset state via the deterministic FSM; Redis Streams carries events only (not authoritative state); messages reference `asset_id`, never embed mutable state.** Keep the audit table (`asset_state_transitions`).

## Justification
Validated against independent faceless pipelines (MoneyPrinter adopted a Postgres-backed queue) and the orchestration ADR. The state machine is already unit-tested (25 tests) and idempotent on redelivery.

## Risks
- Hot-path contention on the assets row; state/event drift if a worker writes state into Redis.

## Mitigations
- Row-level `FOR UPDATE` on transitions (done); lint/review rule forbidding state in queue payloads; metrics on transition + noop counters to detect anomalies. When Temporal lands (Phase 2), its workflow state must remain a *projection* of Postgres, not a second truth.
