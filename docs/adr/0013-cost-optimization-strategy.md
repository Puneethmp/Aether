# ADR 0013 — Cost optimization strategy

- **Status:** Accepted · **Date:** 2026-05-31 · **Owner:** Puneeth

## Problem
A ₹10,000/month operational ceiling (§7) against generation costs (GPU, LLM, TTS) that scale with volume. How is cost kept inside the ceiling without capping output?

## Options considered
1. Optimize after scaling ("worry later").
2. **Cost-as-a-feature from day one**: caching, cheap-model routing, serverless bursts, batch generation.
3. Buy unlimited paid APIs.

## Pros
- **Cost-first:** every asset has a tracked `cost_inr/cost_usd` (schema already has the columns); threshold breaches alert via Slack (§5.2).
- Caching, cheap-model routing, and overnight batching cut the dominant costs (GPU + LLM + TTS).

## Cons
- **Optimize-later:** unbounded burn; a single runaway loop can blow the budget.
- **Unlimited paid APIs:** fastest, but kills unit economics.

## Final decision
**Enforce cost-as-a-feature now via:** (1) cache all LLM/image/video/voice calls by content hash + model + seed (§20, §11.3); (2) route cheap ops to Claude Haiku and bulk voice to Kokoro, premium only where it matters (ADR 0008); (3) bulk video on LTX via RunPod **serverless** + **pre-generate overnight in batches** (§11.4, ADR 0007); (4) per-asset cost tracking with Slack alerts on threshold breach; (5) a hard per-asset and per-day spend cap enforced in code that pauses generation when crossed.

## Justification
The columns and philosophy already exist (§5.2, §20); research confirmed the big levers are open-model bulk generation (LTX) and commercial-safe TTS (Kokoro). Caps prevent the runaway-loop failure mode.

## Risks
- A bug bypasses the cap; cache-key collisions; quality regressions from cheap-model routing.

## Mitigations
- Cap enforced at the orchestrator boundary (not per-worker); canonical prompt-hash cache keys; quality gate (§13.2) catches cheap-model slop; dashboard cost-per-asset per vertical per day (§20).
