# ADR 0003 — Orchestration layer

- **Status:** Accepted · **Date:** 2026-05-31 · **Owner:** Puneeth

## Problem
Aether needs to coordinate a per-asset, event-driven, human-gated pipeline (idea→published) reliably on a solo-operator, ₹10k/mo budget. The question: what executes and recovers the workflow?

## Options considered
1. n8n only (visual, fair-code) for everything.
2. Custom Postgres state machine + Redis Streams + n8n for integrations (current).
3. Temporal (durable execution) as the backbone now.
4. Prefect (Apache-2.0, Pythonic) as the durability layer.
5. Airflow (batch DAGs).

## Pros
- **n8n:** 400+ connectors, fastest path to publish/Slack/webhook glue; already in design.
- **Postgres SM:** single source of truth, deterministic, debuggable, zero new infra.
- **Temporal:** gold-standard durable execution, event-sourced replay, retries.
- **Prefect:** lighter than Temporal, real OSS license, Python-native.

## Cons
- **n8n:** not durable execution (no replay), Sustainable-Use license (not OSI), bad as a state store.
- **Temporal:** Go server + persistence store = real ops weight; overkill for MVP.
- **Airflow:** wrong paradigm (scheduled batch), heavy.

## Final decision
**Keep the Postgres state machine as the source of truth + Redis Streams as the event bus + n8n for external-system integration glue (MVP). Add Prefect at Phase 1.5 for generation retries/durability. Adopt Temporal as the durable backbone for the core pipeline in Phase 2.** Reject Airflow.

## Justification
Research confirmed n8n is unbeatable glue but not a durable engine, and Temporal is best-in-class but too heavy for video #1 (violates ship-grade-over-paper-grade, §1.1). Postgres-as-truth is validated by independent faceless pipelines (MoneyPrinter's Postgres queue). Prefect is the lowest-risk way to add durability before Temporal is justified.

## Risks
- n8n license becomes load-bearing; Temporal migration cost in Phase 2; Prefect adds a second orchestration concept.

## Mitigations
- Keep workflow logic in code (not n8n), so n8n stays a thin connector layer that's cheap to replace. Gate the Temporal migration on real failure-recovery pain (measurable DLQ rate). Treat Prefect as optional if generation reliability is already acceptable.
