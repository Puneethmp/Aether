# ADR 0002 — Transition idempotency & failure-recovery model

- **Status:** Accepted
- **Date:** 2026-05-30
- **Context owner:** Puneeth

## Context

CLAUDE.md §3.3 makes idempotency mandatory and §3.1 commits the system to
Redis Streams, which deliver at-least-once. The first cut of the transition
endpoint (`POST /v1/assets/{id}/transitions`) was not idempotent: a redelivered
message that re-requested a transition the asset had already made would hit the
state-machine guard and return `409`, causing a worker to treat a *successful*
operation as a failure. Separately, §5.4 requires "retry + dead-letter," which
raised the question of whether the FSM itself needs recovery edges out of
`failed` / re-entry edges into in-progress states.

## Decision

1. **Idempotent transitions.** If an asset is already in the requested
   `target_state`, the endpoint returns the most recent matching audit row with
   HTTP `200` (not `201`, not `409`). A brand-new transition returns `201`.
   This makes redelivery safe without an external idempotency key.
2. **Recovery happens at the queue layer, not via FSM self-loops.** Workers are
   idempotent on the same input (§3.3) and retry via the queue's
   retry + dead-letter mechanism *before* an asset is marked `failed`. We do
   **not** add `generation_in_progress → generation_in_progress` self-loops or
   `failed → <active>` resurrection edges. A crashed worker that retries simply
   re-runs and transitions forward to `*_complete` when done; if it was already
   advanced by a prior delivery, the idempotent `200` path covers it.
3. **`failed` is near-terminal.** `failed → archived` only. Recovering a failed
   asset is an explicit operator action that creates a *new* asset (or replans
   from an earlier approved checkpoint via the existing reject→redraft edges),
   not an implicit FSM jump. This keeps the audit trail honest: a failure is a
   recorded dead-end, not silently rewound.

## Rationale

- Keeps the state machine a clean DAG (easy to reason about, fully unit-tested)
  rather than a graph with cycles whose invariants are hard to hold.
- Pushes retry semantics to the layer that owns delivery (the queue), where
  backoff and dead-letter already live (§5.4), instead of duplicating them in
  the FSM.
- Satisfies §3.3 at the HTTP boundary, which is where redelivery actually lands.

## Consequences

- The transition endpoint may return `200` or `201`; clients must treat both as
  success. Documented in the OpenAPI description.
- Metric `aether_asset_transitions_noop_total` counts idempotent replays, so a
  spike in redelivery is observable (§5.3).
- Operator-facing "retry a failed asset" tooling (a future dashboard action)
  must create/replan explicitly; there is intentionally no API to un-fail.

## Follow-ups

- When the generation worker lands (Day 9+), assert its idempotency key is the
  `content hash + model + seed` dedupe described in §3.3.
