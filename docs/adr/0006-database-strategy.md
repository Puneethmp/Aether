# ADR 0006 — Database & vector strategy

- **Status:** Accepted · **Date:** 2026-05-31 · **Owner:** Puneeth

## Problem
Which data stores, and specifically: separate Qdrant for embeddings, or pgvector inside the existing Postgres? Every extra moving part costs a solo operator ops time.

## Options considered
1. Postgres + Redis + **Qdrant** (current compose).
2. Postgres (**pgvector**) + Redis — drop Qdrant for MVP.
3. Add a separate analytics warehouse now.

## Pros
- **pgvector:** the dev image is already `pgvector/pgvector:pg16` (extension present); one less service, one backup, transactional joins between assets and embeddings; satisfies §3.5 ("pgvector if Qdrant feels heavy").
- **Qdrant:** better ANN performance at large scale, richer filtering.

## Cons
- **Qdrant:** a second datastore to run, secure, back up, and monitor — for an MVP whose embedding volume is tiny.
- **pgvector:** slower at very large scale (millions of vectors).

## Final decision
**Use pgvector inside the existing Postgres for embeddings in MVP and drop Qdrant from the dev/prod compose. Postgres = state + embeddings + analytics; Redis = cache + queue; Backblaze B2 = media.** Re-introduce Qdrant only if vector volume or latency demands it (Phase 3+).

## Justification
Embedding workload at MVP is trivial; the schema already declares `VECTOR(1024)` columns. Removing Qdrant cuts a service with no functional loss and aligns with boring-tech-wins (§5.1) and cost-as-a-feature (§5.2).

## Risks
- pgvector index performance at scale; a later migration to Qdrant.

## Mitigations
- Wrap vector search behind a repository interface so the backend is swappable; track query latency in Grafana; the migration trigger is a documented latency/volume threshold, not a guess.
