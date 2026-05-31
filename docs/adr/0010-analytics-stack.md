# ADR 0010 — Analytics stack

- **Status:** Accepted · **Date:** 2026-05-31 · **Owner:** Puneeth

## Problem
The auto-optimization loop (§35) needs per-second retention, watch-time, and impression data from YouTube/IG/TikTok. Is there an OSS multi-platform analytics product to adopt, or build?

## Options considered
1. Adopt an OSS multi-platform analytics dashboard.
2. **Build ingestion in-house** on official APIs → Postgres → Grafana.
3. Pay a closed SaaS (Metricool/vidIQ/TubeBuddy).

## Pros
- **In-house:** on-stack, cheap, owns the data; `google-api-python-client` exposes `audienceRetention`, `estimatedMinutesWatched`, `averageViewPercentage`; Grafana already mandated (§24).
- **SaaS:** turnkey dashboards.

## Cons
- **OSS dashboard:** research found **none maintained** that ingests YT+IG+TikTok together — this category is empty.
- **SaaS:** closed, recurring cost, no programmatic loop into the optimizer.

## Final decision
**Build the `analytics/` service in-house: YouTube via the official `google-api-python-client` (Analytics + Reporting API); IG/TikTok metrics via Postiz's API (official OAuth) plus TikTok-Api for supplementary public data; land everything in `analytics_raw` (Postgres) and visualize/alert with the existing Grafana stack.** No OSS dashboard adoption; no analytics SaaS.

## Justification
Research confirmed the OSS multi-platform-dashboard category does not exist in maintained form, and the official YouTube client is the only ship-grade dependency for retention data. This keeps the optimization loop fully programmatic and on-stack.

## Risks
- API quotas/rate limits; IG/TikTok analytics depth via Postiz is shallower than YouTube; building dashboards is effort.

## Mitigations
- Hourly pulls within quota (§34); treat YouTube as the primary optimization signal (richest retention data) and IG/TikTok as secondary; reuse Grafana panels per vertical; cache raw pulls.
