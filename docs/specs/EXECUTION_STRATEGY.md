# Aether — Execution Strategy (research → build)

**Date:** 2026-05-31 · **Owner:** Puneeth · **Status:** Active plan
**Companion ADRs:** `docs/adr/0003`–`0014`. This doc covers Phases 2–8; Phase 1 (the decisions) lives in those ADRs.

> The decisions are made. This is the plan of record: what to build, remove, replace, and in what order, to reach a profitable, scalable, autonomous short-form studio. Evidence references point back to `docs/research/2026-05-oss-landscape-evaluation.md`.

---

## PHASE 2 — Final target architecture

### Current architecture (as built / planned in CLAUDE.md)
- Orchestrator (FastAPI) + Postgres state machine + Redis Streams.
- Qdrant for vectors. n8n for workflows. Next.js dashboard.
- Generation: **unspecified** (CLAUDE.md assumes paid Veo/Kling/Runway).
- Voice: ElevenLabs (no fallback). Editing: Remotion (license unverified).
- Publishing: custom engine (unbuilt). Analytics: planned, unbuilt.
- Qdrant + Postgres + Redis + n8n + Grafana/Prometheus/Loki.

### Recommended architecture (this strategy)
```
                          ┌─────────────────────────────────────────────┐
                          │  OPERATOR DASHBOARD (Next.js) — 4 gates       │
                          └───────────────▲─────────────────────────────┘
                                          │ read-path HTTP
   trend signals        ┌────────────────┴───────────────┐   Slack alerts
 trendspy / TikTok-Api ─►│  ORCHESTRATOR (FastAPI)         │──► (cost, errors,
 (wrapped interface)     │  Postgres FSM = source of truth │     queue depth)
                          │  Redis Streams = event bus      │
                          └───┬───────┬───────┬───────┬─────┘
        emits events          │       │       │       │
        ┌─────────────────────┘       │       │       └─────────────────────┐
        ▼                              ▼       ▼                             ▼
  GENERATION workers            CAPTION worker  EDIT worker            PUBLISH worker
  ComfyUI headless on RunPod    faster-whisper  Revideo (MIT) /        Postiz service
  ├ LTX-Video (bulk B-roll)     + WhisperX      Remotion(if licensed)  (official OAuth:
  ├ Wan2.2 (quality)            (word timing)   + MoviePy glue          YT/IG/TikTok)
  └ paid API (hero only, capped) ──────────────► + auto-editor pacing   + google-api-
  Voice: ElevenLabs / Kokoro(Apache)                                     python-client
        │                                                                     │
        ▼ media                                                              ▼ metrics
  Backblaze B2  ◄──── all assets cached by content-hash                ANALYTICS service
  (Bunny CDN P2)                                                        YouTube Analytics API
        │                                                              + Postiz API (IG/TikTok)
        ▼ vectors (pgvector, not Qdrant)                                      │ → analytics_raw
   Postgres ◄───────────────────────────────────────────────────────────────┘
        │
        ▼  watch-time / retention deltas
   AUTO-OPTIMIZATION ENGINE ──► updates hook scoring + prompts (weekly) ──► back to generation
```

### What changed and why
1. **Generation: paid-API assumption → ComfyUI+LTX/Wan on RunPod** (ADR 0007). The dominant cost lever; bulk generation leaves paid APIs.
2. **Qdrant → pgvector** (ADR 0006). Removes a whole datastore; embedding volume is trivial at MVP.
3. **Voice: add Kokoro fallback** (ADR 0008). Removes the NC-weight legal landmine and cuts cost.
4. **Captions: faster-whisper + WhisperX** (ADR 0009) — was unspecified.
5. **Editing: Revideo default** (ADR 0014) — removes Remotion's company-license exposure.
6. **Publishing: Postiz service** (ADR 0014) — replaces months of connector-building and avoids account bans.
7. **Analytics: in-house on official YouTube API** (ADR 0010) — there is no OSS multi-platform dashboard; this powers the optimization loop.
8. **Agents: Pydantic AI** (ADR 0004) — chosen substrate; CrewAI/AutoGen rejected.

### Cross-cutting: data flow, queues, recovery, monitoring
- **Queues:** Redis Streams, one consumer-group per worker type; messages carry `asset_id` only (ADR 0005).
- **State transitions:** the FSM (`idea→…→published→measured`), idempotent on redelivery (ADR 0002), `FOR UPDATE` locked.
- **Error recovery / retries:** per-worker retry with backoff + dead-letter queue (`dlq` table); on terminal failure → `failed` state with the error attached (no silent failures, §5.5). Recovery is operator-initiated (ADR 0002).
- **Monitoring:** Prometheus `/metrics` per service (already on orchestrator), Grafana per-vertical dashboards, Loki logs, Sentry exceptions, Slack alerts on queue depth / error rate / cost spike.
- **Optimization loop:** Analytics → retention deltas → Auto-Optimization updates hook scoring + prompts weekly (§35). The only system allowed to modify prompts in production.

---

## PHASE 3 — Prioritized implementation backlog

Fields: value · complexity · deps · effort · risk · ROI.

### P0 — Critical (do first; unblocks everything)
1. **Generation backend: ComfyUI headless on RunPod + LTX-Video bulk + Wan2.2 quality.** Value: makes the product economically possible. Complexity: High. Deps: RunPod, B2. Effort: ~2–3 wks. Risk: Med (cold-starts, QA). ROI: **Very High.**
2. **YouTube Analytics ingestion (`google-api-python-client`) → `analytics_raw` → Grafana.** Value: powers the §35 loop, the core moat. Complexity: Low-Med. Deps: YT OAuth. Effort: ~3 days. Risk: Low. ROI: **High.**
3. **Captions: faster-whisper + WhisperX worker.** Value: retention table-stakes. Complexity: Low-Med. Deps: GPU. Effort: ~2 days. Risk: Low. ROI: **High.**
4. **Commit the repo baseline + run `make verify` in CI.** Value: recovery point, regression gate. Complexity: Low. Effort: ~half day. Risk: Low. ROI: **High** (cheap insurance).

### P1 — High
5. **Voice fallback: Kokoro (Apache) routing.** Value: kills NC-license risk, cuts cost. Complexity: Low-Med. Effort: ~2 days. Risk: Low. ROI: High.
6. **Publishing: Postiz as a service (official OAuth).** Value: ships multi-platform publish without ban risk. Complexity: Med. Effort: ~1 wk. Risk: Low-Med (AGPL boundary). ROI: High.
7. **Editing worker on Revideo (MIT) + MoviePy glue + auto-editor pacing.** Value: assembles the cut, no license exposure. Complexity: Med-High. Effort: ~1–2 wks. Risk: Med. ROI: High.
8. **Agent layer scaffolding in Pydantic AI** (Director/Writer/Critic as stateless workers emitting events). Value: the autonomy path. Complexity: Med. Effort: ~1–2 wks. Risk: Med. ROI: High.
9. **Pipeline rule: TikTok cut ≥60s + CTA/link field on every asset.** Value: unlocks TikTok monetization + affiliate path. Complexity: Low. Effort: ~1 day. Risk: Low. ROI: High.

### P2 — Medium
10. **Drop Qdrant → pgvector** (ADR 0006). Effort: ~1 day. ROI: Med (ops simplification).
11. **Trend interface wrapping trendspy + TikTok-Api.** Effort: ~3–4 days. Risk: Med (brittle). ROI: Med.
12. **Prefect for generation retries/durability (Phase 1.5).** Effort: ~1 wk. ROI: Med.
13. **Per-asset + per-day cost cap enforced at orchestrator boundary** (ADR 0013). Effort: ~2–3 days. ROI: Med-High (prevents budget blowout).
14. **Hook/retention pre-publish scorer** (LLM-simulation pattern à la `viral-predictor`). Effort: ~1 wk. ROI: Med.

### P3 — Future
15. Temporal as durable backbone (Phase 2 trigger: measurable DLQ pain).
16. Bunny.net CDN; second vertical; LangGraph for durable agent reasoning; A/B math via `abexp`/`Ambrosia` (only if an experiment surface exists); dedicated RunPod pod at >4 hrs/day GPU.

---

## PHASE 4 — Monetization reality check & monetization-first architecture

### Per-stream verdict (2026 economics — see research Part B)
| Stream | Verdict | Why |
|---|---|---|
| YouTube Shorts (ad-share) | **Pursue as bonus, not primary** | Pooled 45% @ ~$0.03–0.10 RPM; needed for funnel + discovery, not income |
| **Long-form YouTube** | **Pursue (strategic)** | Far higher RPM; the durable owned asset; Shorts feed subs to it |
| TikTok | **Pursue with the ≥60s rule** | Creator Rewards only pays on ≥60s; otherwise reach-only |
| Instagram Reels | **Reach/funnel only — avoid as revenue** | Play Bonus dead; use for distribution + brand proof |
| **Affiliate marketing** | **Pursue first** | No follower gate; immediate; additive per asset |
| **Sponsorships/brand** | **Pursue as audience grows** | Highest $/asset once traction exists |
| **Digital products** | **Phase 3+** | Needs an audience first |
| **Email list** | **Pursue early (compounding)** | Owned, high-conversion, platform-risk-free |

### Answers
1. **Worth pursuing:** affiliate (now), email list (now), long-form YouTube (strategic), sponsorships (as audience grows), TikTok ≥60s + YouTube Shorts ad-share (bonus/funnel).
2. **Avoid as revenue:** Instagram Reels payouts, thumbnail-A/B tooling for Shorts, sub-60s TikTok monetization, digital products before audience.
3. **Target revenue mix (12-mo target):** ~45% affiliate, ~25% sponsorship, ~15% long-form YouTube ad/RPM, ~10% digital/email, ~5% short-form ad-share. Diversified, platform-risk-hedged.
4. **Pipeline changes to optimize revenue not views:** add a **CTA/link as a first-class asset field**; optimizer targets **retention + conversion**, not raw views; **Shorts→long-form→email funnel** wired into metadata; TikTok ≥60s rule; affiliate-disclosure baked into metadata generation.

**Monetization-first architecture:** every asset is a node in a funnel — Short (hook + retention) → CTA → (long-form / email / affiliate). The Analytics service tracks not just views but **click-through and list opt-ins**, and the Auto-Optimization Engine weights **revenue-per-asset**, not impressions.

---

## PHASE 5 — Generative video stack decision

### Decision
- **Primary:** **ComfyUI (headless, RunPod serverless) + LTX-Video distilled** — bulk B-roll/scenes. Cheapest acceptable quality, fastest, low VRAM.
- **Secondary (quality):** **Wan2.2** via the same ComfyUI backend — for scenes that need fidelity.
- **Fallback (low-VRAM/cost):** **CogVideoX** — when LTX/Wan are constrained.
- **Premium (hero shots only, hard cost cap):** a paid API — **Kling** (cost/quality balance) over Veo/Runway, used sparingly.

### Reject / de-prioritize
- **Veo / Runway** as bulk: cost-prohibitive at volume (premium-only).
- **Open-Sora / HunyuanVideo self-host:** GPU-uneconomical at MVP utilization (HunyuanVideo reserved for occasional hero shots only).

### Three workflows
- **Cost-optimized:** LTX distilled on RunPod serverless, 9:16, overnight batch, aggressive content-hash cache, Kokoro voice. Target lowest ₹/asset.
- **Quality-optimized:** Wan2.2 (or Kling for hero) + ElevenLabs voice + Remotion-grade edit. For flagship/sponsored assets.
- **Hybrid (recommended):** **LTX for the bulk of scenes, Wan2.2 for the 1–2 hero/establishing shots per video, Kling only when a sponsor/flagship demands it — all behind the per-asset cost cap.**

### Recommendation to implement
**Implement the Hybrid workflow.** It keeps ₹/asset inside the ceiling (LTX bulk) while protecting the §17 quality bar where it matters (Wan2.2/Kling hero shots), and the ComfyUI JSON-graph makes the per-scene model choice a versioned, reproducible config — not a code change.

---

## PHASE 6 — Execution roadmap

### Phase 1 — Fastest high-impact wins (Weeks 1–3)
- **Objectives:** unblock economics + the optimization loop; lock the baseline.
- **Deliverables:** ComfyUI+LTX generation backend (P0-1); YouTube Analytics ingestion (P0-2); caption worker (P0-3); git baseline + CI `make verify` (P0-4); Kokoro voice fallback (P1-5).
- **Success metrics:** one full asset generated idea→published end-to-end; ₹/asset measured and under cap; retention data flowing into Grafana.
- **Risks:** RunPod cold-starts; output below quality bar. **Completion:** a published Short produced by the pipeline with cost + retention recorded.

### Phase 2 — Core architecture upgrades (Weeks 4–8)
- **Objectives:** complete the automated pipeline; ship multi-platform.
- **Deliverables:** Revideo editing worker (P1-7); Postiz publishing service (P1-6); TikTok ≥60s + CTA rule (P1-9); Qdrant→pgvector (P2-10); cost cap (P2-13).
- **Success metrics:** publish to YT+IG+TikTok from one approval; 10 videos shipped; zero account bans; ₹/asset trend down.
- **Risks:** AGPL boundary, editing complexity. **Completion:** 10 published assets across 3 platforms, all under budget.

### Phase 3 — Advanced optimization (Weeks 9–16)
- **Objectives:** make retention/monetization data-driven.
- **Deliverables:** Hook/retention pre-publish scorer (P2-14); per-second retention feedback into Auto-Optimization; trend interface (P2-11); Prefect durability (P2-12).
- **Success metrics:** measurable retention lift video-over-video; prompts auto-updated from watch-time deltas.
- **Risks:** noisy signal at low volume. **Completion:** the optimizer demonstrably changes scoring from real data.

### Phase 4 — Autonomous scaling (Months 5–9)
- **Objectives:** multi-agent studio + durable backbone.
- **Deliverables:** Pydantic AI agent layer in production (Director/Writer/Critic/Publisher) (P1-8); Temporal backbone (P3-15); second vertical.
- **Success metrics:** agents draft/score within the 4 gates; operator review time ↓ per asset; throughput ↑ without quality drop.
- **Risks:** agent slop, determinism. **Completion:** an asset goes idea→cut with only the 4 human gates touched.

### Phase 5 — Monetization optimization (Months 9–18)
- **Objectives:** maximize revenue-per-asset, diversify streams.
- **Deliverables:** Shorts→long-form→email funnel instrumented; affiliate/sponsorship integration; conversion in the optimizer; digital product.
- **Success metrics:** revenue mix matches Phase-4 targets; revenue-per-asset rising; >1 non-ad stream live.
- **Risks:** audience-traction dependency. **Completion:** brand+affiliate revenue exceeds platform ad-share.

---

## PHASE 7 — Technical debt & removals (be ruthless)

**Remove:**
- **Qdrant** from compose → pgvector (ADR 0006). One fewer datastore.
- **Thumbnail A/B testing** from the Shorts roadmap (YouTube excludes Shorts).
- **The assumption of paid-API bulk generation** (§32 wording) — replace with ComfyUI+LTX/Wan.

**Replace:**
- **Hand-built publishing connectors** → Postiz service (ADR 0014).
- **Remotion-as-default** → Revideo (unless license budgeted).
- **No-fallback ElevenLabs** → ElevenLabs + Kokoro routing.

**Redesign:**
- **Analytics from "planned dashboard"** → in-house ingestion on official APIs (ADR 0010).
- **Optimizer target** from views → retention + conversion (ADR 0011).

**Keep unchanged (validated):**
- Postgres state machine as source of truth; Redis Streams bus; the four-gate model; n8n as integration glue; Grafana/Prometheus/Loki/Sentry; the cap-velocity / quality-over-cadence instinct; Hetzner+RunPod+B2 deployment; the orchestrator service (already fixed + tested).

**Reject outright:** CrewAI (substrate), AutoGen, Airflow, instagrapi, tiktok-uploader, NC-weight TTS models, Open-Sora-for-inference.

---

## PHASE 8 — Executive verdict

### Top 10 decisions that most improve the platform
1. ComfyUI+LTX/Wan on RunPod as the generation backend (economics).
2. Build YouTube retention ingestion early (the optimization moat).
3. Monetization-first: affiliate + email + long-form, not Shorts ad-share.
4. Kokoro commercial-safe voice fallback (removes a legal landmine + cost).
5. faster-whisper + WhisperX captions (retention table-stakes).
6. Postiz official-OAuth publishing (avoids account bans + months of work).
7. Revideo over Remotion unless licensed (removes legal exposure).
8. Pydantic AI agents as stateless event-emitting workers (autonomy without chaos).
9. Drop Qdrant → pgvector (ops simplification).
10. TikTok ≥60s + CTA-on-every-asset (unlocks revenue eligibility).

### Top 10 mistakes to avoid
1. Relying on Shorts ad-share for income.
2. Using NC-weight TTS (F5/XTTS/ChatTTS/Fish) on monetized video.
3. Publishing IG/TikTok via instagrapi/tiktok-uploader (bans).
4. Adopting CrewAI as the agent substrate.
5. Trusting AutoGen's 58k stars (it's dead).
6. Building thumbnail A/B testing for Shorts.
7. Shipping Remotion commercially without checking the license.
8. Standing up Temporal for video #1 (premature ops weight).
9. Bulk-generating on Veo/Runway (cost).
10. Optimizing for views instead of retention + conversion.

### Highest-risk assumptions
- LTX/Wan output clears the §17 quality bar at acceptable RunPod cost (validate in Phase 1).
- Affiliate/brand revenue is reachable for a faceless studio (audience-traction dependent).
- Unofficial trend libs (trendspy/TikTok-Api) stay usable (brittle; wrapped to swap).
- 2026 platform monetization rules hold (actively changing — re-verify before commitments).

### Highest-ROI features
ComfyUI+LTX generation; YouTube retention loop; captions; affiliate CTA funnel; Kokoro voice.

### Biggest cost-saving opportunities
LTX bulk generation vs paid APIs; Kokoro vs ElevenLabs at volume; content-hash caching everywhere; RunPod serverless (no idle GPU); drop Qdrant; overnight batch generation.

### Biggest monetization opportunities
Affiliate (no gate, immediate); Shorts→long-form→email funnel; sponsorships as audience grows; owned email list (platform-risk-free, compounding).

### Final scores (target end-state of this strategy, 1–10)
- **Architecture: 8.5** — clean event-driven core, durable path defined, a few services still to build.
- **Scalability: 8** — stateless workers + serverless GPU + Temporal path; pgvector is the one scale-ceiling to watch.
- **Automation: 7** — strong pipeline + optimization loop; full multi-agent autonomy is Phase 4.
- **Profitability: 6.5** — credible diversified model, but gated on audience traction and thin short-form economics; the honest score until brand/affiliate revenue proves out.

> These are *target* scores for the executed strategy. Today's as-built (orchestrator only) is roughly Architecture 7 / Scalability 6 / Automation 3 / Profitability 2 — the roadmap closes that gap.
