# Aether — System Blueprint

> Full technical architecture: modules, data flow, queues, orchestration, storage, compute. Read alongside [`TECH_STACK.md`](./TECH_STACK.md) and [`DIRECTORY_STRUCTURE.md`](./DIRECTORY_STRUCTURE.md).

---

## 0. Two Topologies

Aether has two reference architectures. They are the *same* shape; they differ in component scale and substitution.

- **MVP Topology** (Months 0-6, < ₹25K/mo) — single VPS, Docker Compose, SaaS-everything-possible
- **Hyperscale Topology** (Month 18+) — Kubernetes, dedicated GPU pool, multi-region asset CDN, autonomous agents

This document covers both, marked **[MVP]** and **[HYPER]** where they diverge.

---

## 1. High-Level Topology

```
                          ┌──────────────────────────────┐
                          │   Operator (Puneeth)         │
                          │   Next.js Dashboard          │
                          │   - Review concepts          │
                          │   - Approve scripts          │
                          │   - Approve cuts             │
                          │   - Pick thumbnails          │
                          │   - Read analytics           │
                          └──────────────┬───────────────┘
                                         │ HTTPS
                                         ▼
                          ┌──────────────────────────────┐
                          │   Orchestrator (FastAPI)     │
                          │   - State machine            │
                          │   - Event bus publisher      │
                          │   - HITL gate coordinator    │
                          └──────────────┬───────────────┘
                                         │ events / queues
   ┌─────────────────────────────────────┼─────────────────────────────────────┐
   │                                     │                                     │
   ▼                                     ▼                                     ▼
┌─────────────────────┐   ┌──────────────────────────┐   ┌──────────────────────────┐
│  Intelligence       │   │  Generation              │   │  Distribution            │
│  ┌────────────────┐ │   │  ┌────────────────────┐  │   │  ┌────────────────────┐  │
│  │ Trend Engine   │ │   │  │ Script Engine      │  │   │  │ Subtitle Engine    │  │
│  │ Hook Engine    │ │   │  │ Scene Planner      │  │   │  │ Thumbnail Engine   │  │
│  │ Retention Eng  │ │   │  │ Character Engine   │  │   │  │ Metadata Engine    │  │
│  │ Analytics Eng  │ │   │  │ Image Engine       │  │   │  │ Publishing Engine  │  │
│  │ Recom Engine   │ │   │  │ Video Engine       │  │   │  │ Cross-poster       │  │
│  │ Auto-Opt Eng   │ │   │  │ Voice Engine       │  │   │  └────────────────────┘  │
│  └────────────────┘ │   │  │ Editing Engine     │  │   └──────────────────────────┘
└─────────────────────┘   │  └────────────────────┘  │
                          └──────────────────────────┘
                                         │
                                         ▼
                          ┌──────────────────────────────┐
                          │   Data Layer                 │
                          │   Postgres │ Redis │ S3 │ Qdrant │
                          └──────────────────────────────┘
                                         │
                                         ▼
                          ┌──────────────────────────────┐
                          │   Compute Layer              │
                          │   Hetzner CPU │ RunPod GPU   │
                          │   Tier-1 AI SaaS APIs        │
                          └──────────────────────────────┘
```

---

## 2. Core Engines (Module Specifications)

### 2.1 Trend Intelligence Engine
**Job:** Surface what's working *right now* per vertical, per platform.

**Inputs:** YouTube Trending API, RapidAPI TikTok scrapers, Reddit /r/oddlysatisfying-type subs, X (Twitter) viral lists, Google Trends.

**Outputs:** Per-vertical opportunity records to the `trend.opportunities` Postgres table; embeddings to Qdrant collection `trends`.

**Schedule:** Hourly cron. **[HYPER]** 15-minute cron + real-time event stream from platform webhooks.

**Cost guard:** Capped at 200 API calls/hour in MVP.

### 2.2 Viral Signal Detector
**Job:** Real-time monitor of top performers in reference accounts.

**Inputs:** Curated list of 50-100 reference creators per vertical (e.g., Cocomelon, Tiny Universe, satisfying-craft accounts). YouTube/IG/TikTok APIs polled per account.

**Outputs:** Outlier detection events to `signals.viral` stream when a reference creator's output beats their baseline by > 3σ.

**Algorithm:** Rolling z-score on views/hour normalized by creator baseline.

### 2.3 Emotional Hook Engine — *Moat*
**Job:** Generate and score hook variants.

**Inputs:** Approved concept + vertical context + recent retention data.

**Outputs:** 20-50 hook candidates ranked by predicted retention score.

**Architecture:**
- Generation: Claude Sonnet (creative variation), Haiku for cheap variation expansion
- Scoring: Hybrid model — heuristic features (curiosity gap presence, sensory cue, time-pressure cue) + retention model trained on actual watch-curve data from Aether's library
- Versioned: every prompt and scoring model has a version; A/B test infra built into the engine

**Why it's the moat:** The scoring model improves with every published asset's retention data. Six months in, this is something competitors cannot replicate without access to Aether's retention dataset.

### 2.4 Script Generation Engine
**Job:** Generate scripts conditioned on vertical template + concept + hook.

**Templates per vertical:**
- Satisfying loop: visual-cue-only, no voice
- Cute animal: 30-60 word narration + character voice line
- Miniature world: optional narration; ambient SFX-heavy
- What-if: voice-led, 80-120 words
- Comedy reaction: dialogue or punchline-overlay
- Relaxing ambient: zero-narration
- Visual storytelling: voice-led, 100-150 words, 3-act arc

**Models:** Claude Sonnet 4.6 (default), Claude Opus 4.6 for high-budget verticals.

**Output:** Structured JSON — `{hook, scenes[{description, voice_line?, duration, sfx}], closure}`.

### 2.5 Scene Planning Engine
**Job:** Decompose script into shot list with model assignments.

**Input:** Script JSON.

**Output:** Shot list with: shot ID, model recommendation (Veo 3 / Kling / Runway / Pika / Flux still), camera language, aspect, duration, character references, style tokens, SFX cues.

**Logic:**
- Motion-heavy hero shot → Veo 3
- Character-consistent shot → Kling 2.0 + LoRA
- Camera move on still → Runway Gen-4 image-to-video
- Cheap variation / B-roll → Pika 2.0
- Still → Flux Pro

### 2.6 Character Consistency Engine — *Moat*
**Job:** Lock visual identity across episodes.

**Architecture:**
- **Character registry** — Postgres table mapping character_id → name, vertical, base style ref, LoRA path, identity prompt fragment
- **LoRA library** — fine-tuned LoRAs per recurring character stored in `models/loras/` (git-lfs in repo, also synced to S3)
- **Reference image library** — canonical reference shots per character per pose/angle
- **Identity prompt injection** — every generation prompt gets the character's identity fragment appended
- **QA classifier** — vision model (Claude vision or CLIP) compares output to references; auto-reject deviation > threshold

### 2.7 AI Animation Engine
**Job:** Execute video generation calls.

**Providers:** Veo 3 (Google), Kling 2.0 (Kuaishou), Runway Gen-4, Pika 2.0, Sora 2.

**Wrapper architecture:** Each provider has a thin adapter implementing a common `VideoGen` interface. Adapter handles auth, retry, cost logging, content-hash caching.

**Concurrency control:** Per-provider rate-limit semaphores. Queue depth visible on dashboard.

### 2.8 AI Image Generation Engine
Same pattern as 2.7 but for stills. **Primary:** Flux Pro 1.1. **Fallbacks:** Imagen 3, SDXL via Replicate.

### 2.9 Voice Generation Engine
**Provider:** ElevenLabs (v3 multilingual). 3-5 curated voices per vertical, registered in `packages/characters/voices.yaml`.

**Cache:** Voice generation cached by (voice_id, text_hash, settings_hash).

**Music:** Suno v4 for generated music, Epidemic Sound / Artlist for licensed library (Phase 2+).

### 2.10 AI Editing Engine
**Architecture:**
- **Remotion** — programmatic React-based composition for templated assembly (most assets)
- **FFmpeg** — direct compositing for non-templated shots, transitions, audio mixing, loudness normalization
- **Whisper** — ASR for subtitle generation
- **Output:** 1080×1920 H.264 at 30 or 60 fps, AAC audio at -14 LUFS

**Templates** live in `packages/brand/edit-templates/`, parameterized per vertical.

### 2.11 Subtitle Engine
Whisper-large-v3 for transcription → custom React component (Remotion Captions) for burn-in. Word-level timing. Style per vertical.

### 2.12 Thumbnail Engine
**Job:** Generate 5-10 thumbnail candidates + score them.

**Steps:**
1. Frame extraction from approved cut (high-saliency frames via histogram analysis)
2. Frame enhancement via Flux Pro img2img
3. Title-overlay variants via templated SVG
4. CTR predictor scores candidates (vision model trained on Aether's library; bootstrap with public CTR data)
5. Top 5 surfaced for operator pick

### 2.13 Metadata Engine
Title (5 variants), description (SEO-optimized), tag list, end-screen hashtags, Shorts shelf optimization. Claude Haiku — cheap, fast.

### 2.14 Publishing Engine
**MVP:** YouTube Data API v3, Instagram Graph API, TikTok Content Posting API.

**Worker:** One publisher service. Schedules via `scheduled_at` Postgres column. Cron worker polls every 5 min.

**Failsafe:** No publish without operator's thumbnail-gate approval + final scheduled-time confirmation.

### 2.15 Analytics Engine
Hourly pulls of view, watch-time, retention curve, traffic source, CTR per platform. Lands in `analytics_raw` table → transformed to `analytics_marts` (asset-day, asset-cohort, vertical-day).

### 2.16 Retention Analysis Engine — *Moat*
**Job:** Attribute retention drop-offs to specific scenes.

**Logic:**
- For each asset, join YouTube/IG retention curve with scene boundaries from the original scene plan
- Compute drop-off per scene
- Cluster recurring drop-off patterns across the library
- Surface "anti-patterns" to the Hook Engine + Scene Planner

**Output:** Weekly retention report; rolling anti-pattern dictionary that prompts steer away from.

### 2.17 Recommendation Engine
**Job:** Recommend next-best concepts ranked by expected ROI.

**Algorithm:**
1. Take current trend opportunities
2. Score against historical performance by feature similarity (embedding cosine)
3. Subtract production cost estimate (token + GPU minutes)
4. Sort by expected ROI / minute of operator review

### 2.18 Auto-Optimization Engine
**Job:** Retrain Hook Engine scoring + Thumbnail CTR predictor weekly from new outcome data.

**Architecture:** Airflow / Prefect DAG **[HYPER]**; cron-triggered Python script **[MVP]**.

---

## 3. Data Flow (Happy-Path Asset Lifecycle)

```
[Trend Engine] → opportunity → [Recom Engine] → ranked concepts
   ↓
[Operator: Concept Gate] → 1 concept approved
   ↓
[Hook Engine] → 20 hooks → score → top 3 surfaced
   ↓
[Operator: Hook Pick] (often bundled with Concept Gate)
   ↓
[Script Engine] → script JSON
   ↓
[Operator: Script Gate] → approved
   ↓
[Scene Planner] → shot list
   ↓
[Character Engine] → identity prompts merged
   ↓
[Image/Video/Voice Engines] (parallel) → asset bundles
   ↓
[Editing Engine] → assembled cut + subtitles
   ↓
[Operator: Cut Gate] → approved or sent back
   ↓
[Thumbnail Engine] → candidates
   ↓
[Operator: Thumbnail Gate] → pick
   ↓
[Metadata Engine] → title/desc/tags
   ↓
[Publishing Engine] → scheduled / posted
   ↓
[Analytics Engine] → metrics ingestion
   ↓
[Retention Engine + Auto-Optimization] → loop back into Hook Engine
```

---

## 4. Event-Driven Architecture

### 4.1 Event bus
**[MVP]:** Redis Streams. One stream per event type. Consumer groups per service.

**[HYPER]:** NATS JetStream or Kafka. Multi-region replication.

### 4.2 Event taxonomy

```
asset.concept.proposed
asset.concept.approved
asset.script.drafted
asset.script.approved
asset.scenes.planned
asset.generation.started
asset.generation.completed
asset.edit.assembled
asset.edit.approved
asset.thumbnail.generated
asset.thumbnail.approved
asset.published
asset.metrics.updated
operator.gate.opened
operator.gate.closed
worker.error
worker.cost.threshold_crossed
```

### 4.3 Schema contract
All events are Pydantic models in `packages/shared/events.py`. Schema version on every message. Consumers tolerate one prior version.

---

## 5. Queue Systems

### 5.1 Queue technology
**[MVP]:** Redis + BullMQ (TS workers) + Celery (Python workers). One Redis instance; logical separation by queue name.

**[HYPER]:** SQS + Lambda for fan-out steps; dedicated Celery+Redis cluster for long-running workers.

### 5.2 Queue list (MVP)

```
queue.intelligence.trend_scan
queue.intelligence.hook_score
queue.generation.script
queue.generation.scenes
queue.generation.image
queue.generation.video
queue.generation.voice
queue.editing.assemble
queue.editing.subtitle
queue.distribution.thumbnail
queue.distribution.metadata
queue.distribution.publish
queue.analytics.ingest
queue.retention.analyze
queue.optimization.retrain
queue.dlq.errors          # dead-letter
```

### 5.3 Queue contracts
Every queue's payload is a Pydantic model with: `asset_id`, `attempt`, `schema_version`, `payload`, `correlation_id`.

### 5.4 Retry + DLQ
- 3 retries with exponential backoff
- After 3 failures, message goes to `queue.dlq.errors`
- DLQ surfaces in dashboard with one-click retry / discard

---

## 6. Orchestration Layer

### 6.1 Two-tier orchestration
- **n8n** — high-level workflows visible to the operator; integrations with external SaaS; cron triggers
- **Temporal** **[Phase 2+]** — durable, long-running, complex workflows (asset lifecycle); deterministic replay; saga patterns

**[MVP]:** n8n alone is sufficient. Asset state machine is enforced by the Orchestrator service in code, not by Temporal.

### 6.2 Workflow examples
- `flow.daily.trend_scan` — n8n cron at 06:00 daily; pulls trend data, embeds, scores
- `flow.asset.lifecycle` — Temporal workflow per asset; durable across restarts
- `flow.weekly.retention_report` — generates retention insights, posts to Slack

---

## 7. Storage Layer

| Storage | Use | MVP | Hyperscale |
|---------|-----|-----|-----------|
| Postgres | State, asset metadata, analytics marts | Hetzner managed | RDS multi-AZ |
| Redis | Queue, cache, session | Single instance | Cluster + replicas |
| S3-compatible | Media assets, archives | Backblaze B2 | Cloudflare R2 or S3 |
| Qdrant | Embeddings (trends, scripts, scenes) | Single node | HA cluster |
| Object cache | Generated media de-dupe | Backblaze B2 + in-app TTL | R2 + CDN |

### 7.1 Backup policy
- Postgres: daily logical dump → B2; weekly base backup; PITR via WAL archival
- Media assets: versioned bucket; lifecycle to deep-archive after 90 days for non-published assets
- LoRA files: git-lfs + B2 sync

---

## 8. Caching Layer

- **LLM cache** — Redis hash by canonical prompt hash. TTL 30 days. Hit-rate dashboarded.
- **Image gen cache** — content hash → S3 URL; permanent.
- **Voice cache** — same as image.
- **Trend data cache** — Redis with 1-hour TTL.

Cache invalidation: by prompt version (bumping a prompt's `version` invalidates that prompt's cache namespace).

---

## 9. Scheduling Layer

- **n8n cron** — high-level scheduling (daily trend scan, weekly reports, scheduled publishes)
- **APScheduler** — in-process Python scheduling for service-internal jobs
- **Celery Beat** — periodic worker tasks

All schedules declared in code (`config/schedules.py`), not in the UI.

---

## 10. GPU Workload Strategy

### 10.1 [MVP] — Serverless burst
- **Provider:** RunPod serverless
- **Models:** SDXL/Flux for image gen (when SaaS quotas hit); Whisper-large-v3 for ASR; CLIP for QA
- **Pattern:** Job submitted → cold start (10-40s) → execute → result to S3 → callback to worker
- **Cost:** Pay-per-second; no idle cost

### 10.2 [HYPER] — Dedicated pool
- 2-4 dedicated GPU pods (A100 40GB or H100)
- Custom inference servers (vLLM, TGI) for specific models
- Hot pool for image gen; cold pool for batch retraining

### 10.3 Video gen
**Always SaaS** in 2026. Veo 3, Kling 2.0, Runway Gen-4 are API-only or pricing-unfavorable for self-host. Re-evaluate annually.

---

## 11. Rendering Pipelines

### 11.1 Render flow
```
Shot list → parallel generation → ordered fetch → Remotion compose → FFmpeg final → S3
```

### 11.2 Parallelism
- Up to 8 concurrent generation calls per asset (rate-limited per provider)
- Sequential edit assembly (Remotion is single-process per render)

### 11.3 Failure handling
- One failed shot → retry with alternative provider before failing the asset
- Three failed shots → escalate to operator

---

## 12. Batch Generation Systems

For loops (satisfying / ambient) where 100 variations are useful:
- Operator queues "generate 50 sand-cut variants" → batch worker fans out → results land in batch gallery
- Operator picks favorites → marked for editing pipeline

Batch jobs run on dedicated `queue.generation.batch` with lower priority than realtime workflows.

---

## 13. Multi-Platform Publishing Pipeline

```
approved cut → per-platform re-encode (if needed) → per-platform metadata → per-platform upload
```

- YouTube Shorts: 1080×1920, 60s max, vertical
- Reels: 1080×1920, 90s max
- TikTok: 1080×1920, up to 10min

Cross-poster orchestrates simultaneous-but-staggered publish (avoiding cross-platform duplicate-content penalties via 6-hour stagger).

---

## 14. Observability Systems

### 14.1 Logs
- **Stack:** Loki + Promtail + Grafana
- All services log structured JSON to stdout; Promtail ships to Loki

### 14.2 Metrics
- **Stack:** Prometheus + Grafana
- Every service exposes `/metrics`
- Dashboards per module + per vertical + global overview

### 14.3 Traces
- **Stack [Phase 2+]:** OpenTelemetry + Tempo
- Trace asset lifecycle from concept to publish

### 14.4 Errors
- **Stack:** Sentry
- Auto-grouping; per-service projects

### 14.5 Alerts
- **Slack** primary; Discord backup
- Conditions: queue depth > threshold, error rate > 5%/min, daily cost > budget × 1.2, generation provider down

---

## 15. Approval / Review Pipelines

### 15.1 Gate UX
- Asset arrives at gate → enters `gate_open` state → operator sees in dashboard inbox
- Operator decides → one keystroke → `gate_closed_approved` or `gate_closed_rejected`
- Rejected → re-routed to upstream worker with rejection reason

### 15.2 Bundled review
- Concept + hook reviewed together (one screen)
- Script reviewed standalone (one screen with playback of generated voice preview)
- Cut + thumbnail reviewed together (one screen with full playback)

### 15.3 Time-to-decision target
**< 3 seconds per gate**. UI optimized accordingly.

---

## 16. Human-in-the-Loop Checkpoints

| Gate | What operator sees | What operator does | SLA (asset waits) |
|------|--------------------|--------------------|-------------------|
| Concept | Top 5 concepts + hooks | Keystroke pick | 6 hours |
| Script | Full script + voice preview | Approve / send back with note | 6 hours |
| Cut | Final cut (60s) + retention prediction | Approve / send back | 12 hours |
| Thumbnail | 5 candidates + CTR prediction | Pick 1 | 6 hours |

Asset SLA: < 36 hours from concept approval to scheduled publish, in MVP. < 12 hours, in Hyperscale.

---

## 17. Security Considerations

- All API keys in environment via `pydantic-settings`; never in repo
- Vault (Hashicorp) for secrets in Hyperscale; `.env` in MVP with strict gitignore
- HTTPS-only on dashboard via Caddy reverse-proxy with auto-renewing certs
- Dashboard auth: Clerk (Phase 1) or Supabase Auth; single operator account in MVP
- All worker-to-worker comms inside private network (Hetzner private network in MVP)

---

## 18. Cost Tracking

Every cost-generating operation writes a row to `cost_events`:

```sql
CREATE TABLE cost_events (
    id UUID PRIMARY KEY,
    asset_id UUID,
    module TEXT,
    provider TEXT,
    operation TEXT,
    units NUMERIC,
    cost_usd NUMERIC,
    cost_inr NUMERIC,
    created_at TIMESTAMPTZ
);
```

Daily aggregated to `cost_by_day_by_module`. Dashboard shows cost per asset, per vertical, per day. Anomalies trigger Slack alerts.

---

## 19. Failure Modes & Mitigations

| Failure | Mitigation |
|---------|-----------|
| Provider API outage | Adapter pattern + retry + fallback provider |
| Rate limit hit | Backoff + queue holding + spillover to alternate provider |
| LoRA drift across episodes | Vision QA classifier + re-gen with stronger identity prompt |
| Asset stuck at gate > SLA | Slack reminder to operator + auto-escalate after 24h |
| Cost spike | Budget circuit breaker — workers pause if daily cost > 1.5× budget |
| Postgres failure | Daily backups + read-replica + standby procedure documented |
| Single-VPS failure | Tolerable in MVP (manual recovery); HA only Phase 3+ |

---

## 20. Performance Targets

| Metric | MVP target | Hyperscale target |
|--------|-----------|-------------------|
| Concept → published | < 36h | < 12h |
| Generation cost per asset | < ₹50 | < ₹30 |
| Operator review time per asset | < 5 min | < 2 min |
| Pipeline uptime | 95% | 99.9% |
| Daily assets capacity | 5 | 100 |

---

*Architecture serves the asset. The asset serves retention. Retention serves the moat.*
