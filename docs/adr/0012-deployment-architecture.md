# ADR 0012 — Deployment architecture

- **Status:** Accepted · **Date:** 2026-05-31 · **Owner:** Puneeth

## Problem
Where do the CPU services, GPU generation, storage, and data live, at minimum cost and ops for a solo operator?

## Options considered
1. All-AWS.
2. **Hetzner CPU baseline + RunPod serverless GPU + Backblaze B2** (current direction).
3. All on one cloud GPU provider.

## Pros
- **Hetzner:** cheap, reliable EU CPU; no lock-in.
- **RunPod serverless:** pay-per-burst GPU (no idle cost) for generation.
- **Backblaze B2:** cheapest S3-compatible media storage; Bunny.net CDN later.
- Local-first dev on Docker Desktop → identical compose to prod.

## Cons
- **AWS:** cost trap for an unprofitable studio (§22).
- **Multi-provider:** more moving parts, cross-provider egress.
- **RunPod cold-starts** for bursty generation.

## Final decision
**Hetzner (EU) for the CPU baseline (orchestrator, dashboard, Postgres, Redis, n8n, observability) via Docker Compose; RunPod serverless (US) for GPU generation; Backblaze B2 for media; Bunny.net CDN in Phase 2. No AWS in MVP. Kubernetes only when service count >12.** Laptop-first dev until Day 13, then a one-hour migration to the server.

## Justification
Directly matches §22/§11; research confirmed serverless GPU beats self-host at MVP utilization and that Azure-centric stacks (MAF) are off-strategy.

## Risks
- Cross-region latency (EU compute ↔ US GPU ↔ platform APIs); B2 egress; single-box failure.

## Mitigations
- Generation is async/batch so latency is non-critical; pre-generate overnight (§11.4); B2→Bunny CDN to cut egress; nightly `pg_dump` to Storage Box; vertical-scale Hetzner before K8s (§11.1).
