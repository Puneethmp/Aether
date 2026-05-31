# Aether — Automation Blueprint

> Pipelines, flows, AI agents, human-in-loop gates, scheduling, feedback loops. Designed to compress 40 hours of human creative production into 30 minutes of human review.

---

## 1. Automation Principles

1. **Every step that ran twice manually gets a script.** Every script that ran twice gets productionized.
2. **Human attention is the scarcest resource.** Automation removes friction from the operator's review, not from the AI's generation.
3. **Determinism is queued; creativity is sampled.** Predictable steps go in queues; variable steps generate N candidates for selection.
4. **Idempotency on every worker.** Retries are safe; partial state is recoverable.
5. **Approval gates are not optional and not relaxable.** Even at full scale, the four gates remain.

---

## 2. Pipeline Topology

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          THE ASSET PIPELINE                              │
└─────────────────────────────────────────────────────────────────────────┘

   ┌────────────────┐
   │ TREND SCAN     │  Daily 06:00 IST cron via n8n
   │ (auto)         │  - Pull YouTube/IG/TikTok trending
   └───────┬────────┘  - Pull subreddit signals
           │           - Update Postgres + Qdrant
           ▼
   ┌────────────────┐
   │ IDEATION       │  Triggered by trend events
   │ AGENT (auto)   │  - 50 concepts/day across active verticals
   └───────┬────────┘  - Filter: novelty, fit, predicted ROI
           │
           ▼
   ╔════════════════╗
   ║ CONCEPT GATE   ║  ◀── HUMAN (Puneeth)
   ║ (manual)       ║  - Reviews top 5 per vertical (1/day)
   ║                ║  - Keystroke pick (≤ 3s/concept)
   ╚═══════╤════════╝
           │
           ▼
   ┌────────────────┐
   │ HOOK ENGINE    │  - 20 hook variants for approved concept
   │ (auto)         │  - Scored, top 3 surfaced
   └───────┬────────┘
           │
           ▼
   ┌────────────────┐
   │ SCRIPT AGENT   │  - Generates full script from top hook
   │ (auto)         │  - JSON structure: hook, scenes, closure
   └───────┬────────┘
           │
           ▼
   ┌────────────────┐
   │ SCRIPT QA      │  - Validates structure, length, retention math
   │ AGENT (auto)   │  - Rewrites if invariants violated
   └───────┬────────┘
           │
           ▼
   ╔════════════════╗
   ║ SCRIPT GATE    ║  ◀── HUMAN
   ║ (manual)       ║  - Reads script + plays voice preview
   ║                ║  - Approve / send-back with note (≤ 30s)
   ╚═══════╤════════╝
           │
           ▼
   ┌────────────────┐
   │ SCENE PLANNER  │  - Decomposes into shot list
   │ (auto)         │  - Assigns model per shot
   └───────┬────────┘  - Injects character identity prompts
           │
           ▼
   ┌────────────────┐
   │ GENERATION     │  Parallel:
   │ ORCHESTRATOR   │   - Image gen (Flux)
   │ (auto)         │   - Video gen (Veo / Kling / Runway / Pika)
   └───────┬────────┘   - Voice gen (ElevenLabs)
           │            - Music (Suno) + SFX (ElevenLabs)
           ▼
   ┌────────────────┐
   │ CHARACTER QA   │  - Vision classifier checks character identity
   │ AGENT (auto)   │  - Rejects + regenerates on drift
   └───────┬────────┘
           │
           ▼
   ┌────────────────┐
   │ EDITING ENGINE │  - Remotion template renders
   │ (auto)         │  - FFmpeg compositing
   └───────┬────────┘  - Subtitle burn-in
           │           - Loudness normalization
           ▼
   ┌────────────────┐
   │ SCENE CRITIC   │  - Auto-QC against pacing, density, retention model
   │ AGENT (auto)   │  - Predicted retention score
   └───────┬────────┘
           │
           ▼
   ╔════════════════╗
   ║ CUT GATE       ║  ◀── HUMAN
   ║ (manual)       ║  - Watches 60s cut
   ║                ║  - Approves / sends back (≤ 90s)
   ╚═══════╤════════╝
           │
           ▼
   ┌────────────────┐
   │ THUMBNAIL ENG  │  - 5 thumbnail candidates
   │ (auto)         │  - CTR predictor scores
   └───────┬────────┘
           │
           ▼
   ╔════════════════╗
   ║ THUMB GATE     ║  ◀── HUMAN
   ║ (manual)       ║  - Picks 1 of 5 (≤ 5s)
   ╚═══════╤════════╝
           │
           ▼
   ┌────────────────┐
   │ METADATA ENG   │  - Title (5 variants), description, tags
   │ (auto)         │  - SEO scoring
   └───────┬────────┘
           │
           ▼
   ┌────────────────┐
   │ PUBLISH ENG    │  - Schedules per platform
   │ (auto)         │  - YT Shorts → IG Reels (6h stagger) → TikTok (12h stagger)
   └───────┬────────┘
           │
           ▼
   ┌────────────────┐
   │ ANALYTICS ENG  │  Hourly:
   │ (auto)         │   - Pulls per-platform metrics
   └───────┬────────┘   - Lands in analytics_raw
           │
           ▼
   ┌────────────────┐
   │ RETENTION ENG  │  Daily:
   │ (auto)         │   - Attributes drop-offs to scenes
   └───────┬────────┘   - Updates anti-pattern dictionary
           │
           ▼
   ┌────────────────┐
   │ AUTO-OPTIMIZE  │  Weekly:
   │ (auto)         │   - Retrains hook scoring model
   └────────────────┘   - Retrains thumbnail CTR predictor
                        - Adjusts trend-scan keyword weights

═══════════════════════════════════════════════════════════════════════════
TOTAL HUMAN TIME PER ASSET: ≤ 5 MINUTES (target)
TOTAL WALL-CLOCK PER ASSET: ≤ 36 HOURS (MVP) / ≤ 12 HOURS (Hyperscale)
═══════════════════════════════════════════════════════════════════════════
```

---

## 3. AI Agents

Each agent is a stateful AI worker with a versioned prompt, declared tools, and Pydantic I/O contracts. Agents emit events; they do not directly mutate other systems' state.

### 3.1 Trend-Scout Agent
**Role:** Aggregate trending signals into prioritized opportunities per vertical.
**Inputs:** Raw trend data from data_sources adapters.
**Outputs:** `trend.opportunities` events with score, vertical, evidence links.
**Tools:** YouTube Data API, RapidAPI scrapers, Qdrant search.

### 3.2 Ideation Agent
**Role:** Convert trend opportunities into concrete concept candidates.
**Inputs:** Top N opportunities + vertical templates.
**Outputs:** 50 concept candidates/day across active verticals.
**Tools:** Claude Sonnet + prompt library.

### 3.3 Script Agent
**Role:** Generate scripts from approved concepts.
**Inputs:** Concept + selected hook + vertical template.
**Outputs:** Structured script JSON.
**Tools:** Claude Sonnet (default), Opus (high-stakes).

### 3.4 Script-QA Agent
**Role:** Validate script invariants (length, structure, hook integrity).
**Inputs:** Drafted script.
**Outputs:** Pass / fail / rewrite request.
**Tools:** JSON-schema validator + Claude Haiku for narrative check.

### 3.5 Scene-Critic Agent
**Role:** QC the assembled cut against retention/pacing model.
**Inputs:** Assembled cut metadata + per-shot performance preds.
**Outputs:** Retention prediction + flagged scenes.
**Tools:** Retention predictor model + Claude vision.

### 3.6 Character-QA Agent
**Role:** Validate character identity consistency across shots.
**Inputs:** Generated frames + reference images.
**Outputs:** Per-shot identity score; rejects below threshold.
**Tools:** CLIP / Claude vision + character registry.

### 3.7 Retention-Analyst Agent
**Role:** Diagnose retention drop-offs after publish.
**Inputs:** Watch-curve + scene boundaries + asset metadata.
**Outputs:** Drop-off attribution + anti-pattern updates.
**Tools:** Custom analysis pipeline + Claude Sonnet for narrative diagnosis.

### 3.8 Concept-Recommendation Agent (Phase 2+)
**Role:** Rank operator's daily concept queue by expected ROI / review minute.
**Inputs:** Concept candidates + portfolio gaps + cost estimates.
**Outputs:** Ranked daily review queue.
**Tools:** Embeddings + retention model + cost calculator.

---

## 4. n8n Workflow Inventory

n8n hosts the high-level orchestration flows. All flows live in `workflows/n8n/` as exported JSON, git-tracked.

| Flow name | Trigger | Purpose |
|-----------|---------|---------|
| `daily_trend_scan` | Cron 06:00 IST | Runs Trend-Scout, updates Postgres |
| `daily_ideation` | Webhook from trend scan | Runs Ideation Agent, posts top 5 to dashboard |
| `concept_gate_open` | Event: concepts ranked | Slack notification to operator |
| `hook_generation` | Event: concept approved | Triggers Hook Engine |
| `script_generation` | Event: hook approved | Triggers Script Agent + QA |
| `script_gate_open` | Event: script passes QA | Slack notification to operator |
| `generation_dispatch` | Event: script approved | Fans out to image/video/voice workers |
| `cut_gate_open` | Event: cut assembled | Slack notification to operator |
| `thumbnail_gate_open` | Event: cut approved | Slack notification to operator |
| `publish_dispatch` | Event: thumbnail picked | Schedules cross-platform publishes |
| `hourly_analytics_pull` | Cron hourly | Pulls platform metrics |
| `daily_retention_analysis` | Cron 02:00 IST | Runs Retention-Analyst agent |
| `weekly_auto_optimization` | Cron Sunday 00:00 | Retrains scoring models |
| `weekly_cost_report` | Cron Monday 09:00 | Sends Slack cost summary |
| `daily_dlq_review` | Cron 10:00 IST | Surfaces stuck assets to operator |

---

## 5. Human-in-the-Loop Gates

### 5.1 Gate philosophy
Gates are non-negotiable. They are the difference between Aether and slop. Gates are:
- **Fast** — UI designed for ≤ 3-30s decisions
- **Mandatory** — no autopilot ever
- **Auditable** — every approval logged with timestamp + operator note

### 5.2 Concept Gate
- Surface top 5 concepts per active vertical
- Each concept shows: title, hook frame mock, predicted ROI score, novelty score
- Operator action: 1-5 keys to pick, `x` to reject all
- Decision time target: < 15s for 5 concepts

### 5.3 Hook Gate (bundled with Concept Gate when possible)
- After concept pick, show top 3 hook variants
- Each with 1.5s video preview + audio
- Operator action: keystroke select; option to reroll
- Decision time target: < 10s

### 5.4 Script Gate
- Full script visible
- Voice preview playable (auto-generated cheap-voice preview)
- Operator action: approve / send back (with optional note)
- Decision time target: < 30s

### 5.5 Cut Gate
- 60s cut playback
- Predicted retention curve overlaid
- Scene-Critic flags visible
- Operator action: approve / send back (with note specifying which scene)
- Decision time target: < 90s (one playback + decision)

### 5.6 Thumbnail Gate
- 5 candidates side-by-side
- CTR prediction per candidate
- Operator action: keystroke 1-5
- Decision time target: < 5s

### 5.7 SLA on operator review
- Gate-open → Slack notification immediately
- 6 hours: gentle reminder
- 12 hours: escalation reminder
- 24 hours: auto-defer to next day (concept/script gates); halt asset (cut/thumb gates)

---

## 6. Autonomous Content Generation Loops

These run end-to-end without operator involvement until the next gate.

### 6.1 Hook → Script → Scenes → Generate
After concept approval, the system runs autonomously until the Script Gate. Time: 5-15 minutes.

### 6.2 Scenes → Generate → Edit
After script approval, the system runs autonomously until the Cut Gate. Time: 30 minutes - 4 hours (depending on video gen queue).

### 6.3 Approve → Thumbnail → Metadata → Publish
After cut approval, the system runs autonomously through thumbnail gate, then to publish. Time: 5-30 minutes including thumbnail gate.

### 6.4 Publish → Analytics → Retention → Optimization
Fully autonomous post-publish loop. The operator views weekly reports; no per-asset action.

---

## 7. Scheduling Systems

### 7.1 Publish scheduling
- Default cadence: 3 publishes / week / vertical (MVP)
- Platform stagger: YT Shorts immediate → IG Reels +6h → TikTok +12h
- Optimal post times per platform (region-aware, Phase 2)
- Manual override available via dashboard

### 7.2 Generation scheduling
- Daytime: realtime asset pipelines
- Overnight (22:00 - 06:00 IST): batch jobs (LoRA training, variation expansion, retention analysis)
- Cost optimization: shift non-urgent jobs to overnight when RunPod spot rates dip

### 7.3 Operator review scheduling
- Two review windows per day: 09:00 (morning) and 21:00 (evening)
- Gates accumulate; operator processes batches in ~30 minute sessions

---

## 8. Analytics Feedback Loops

### 8.1 Per-asset feedback
1. Hourly metric pulls into `analytics_raw`
2. Daily transformation into `analytics_marts`
3. Daily retention analysis attributes drop-offs to scenes
4. Anti-patterns added to a rolling dictionary
5. Hook Engine reads anti-patterns at next generation

### 8.2 Weekly model retraining
1. Sunday 00:00 — Auto-Optimization workflow triggers
2. Pulls all assets published in past 7 days + their metrics
3. Retrains: hook scoring model, thumbnail CTR predictor, retention predictor
4. Validates on held-out set; promotes new model if improvement ≥ threshold
5. Old model archived; rollback path preserved

### 8.3 Monthly strategy retrospective
- First Monday of each month
- Operator reviews: top performers, bottom performers, retention shifts, cost-per-view
- Adjusts: vertical mix, publish cadence, budget allocation
- Output: short ADR if any structural change

---

## 9. Self-Improving Recommendation System

### 9.1 The closed loop
```
Trend signals → Concept candidates → [Concept Gate] →
  Performance data ← Publish ← [...gates...] ← Generation ←

Performance data → Concept ranking model → Trend signal weighting
```

### 9.2 What gets updated automatically (with caps)
- Hook scoring model weights (auto-update on weekly retrain)
- Thumbnail CTR predictor weights (auto-update)
- Concept ranking feature weights (auto-update)
- Anti-pattern dictionary (auto-update; capped at 200 entries)
- Trend-source weights (auto-update based on signal-to-concept conversion)

### 9.3 What requires operator override (ADR)
- New vertical addition
- Prompt template structural changes
- Quality-bar threshold changes
- Budget cap changes
- Platform addition

---

## 10. Docker Compose — MVP Stack

```yaml
# infra/docker/compose.prod.yml (MVP)
services:
  caddy:
    image: caddy:2
    ports: ["80:80", "443:443"]
    volumes:
      - ./caddy/Caddyfile:/etc/caddy/Caddyfile

  dashboard:
    build: ../apps/dashboard
    environment:
      - DATABASE_URL=$DATABASE_URL

  orchestrator:
    build: ../services/orchestrator
    depends_on: [postgres, redis]

  intelligence:
    build: ../services/intelligence
    depends_on: [postgres, redis, qdrant]

  generation:
    build: ../services/generation
    depends_on: [redis, postgres]
    deploy:
      replicas: 2

  editing:
    build: ../services/editing
    depends_on: [redis, postgres]

  publishing:
    build: ../services/publishing
    depends_on: [redis, postgres]

  analytics:
    build: ../services/analytics
    depends_on: [postgres, redis]

  n8n:
    image: n8nio/n8n:latest
    environment:
      - N8N_BASIC_AUTH_ACTIVE=true

  postgres:
    image: postgres:16
    volumes: ["pg_data:/var/lib/postgresql/data"]

  redis:
    image: redis:7

  qdrant:
    image: qdrant/qdrant:latest
    volumes: ["qdrant_data:/qdrant/storage"]

  loki:
    image: grafana/loki:latest

  prometheus:
    image: prom/prometheus

  grafana:
    image: grafana/grafana

volumes:
  pg_data:
  qdrant_data:
```

All ~14 containers fit on a Hetzner CPX31. Memory headroom: ~2 GB. Add CPX41 (16 GB) when service count grows.

---

## 11. Event-Driven Architecture

### 11.1 Event broker
Redis Streams in MVP; NATS in Hyperscale.

### 11.2 Idempotent consumers
Every consumer keys on `(asset_id, event_id)` to deduplicate retries.

### 11.3 At-least-once semantics
All events are at-least-once. Workers expect duplicates; idempotency handles them.

### 11.4 Dead-letter queue
Failed messages after 3 retries land in `queue.dlq.errors`. Surfaced in dashboard for operator review.

---

## 12. Workflow Orchestration

### 12.1 n8n flows (visual layer)
Cron, integrations, simple chained webhooks.

### 12.2 Temporal workflows (Phase 2+)
Asset lifecycle (durable execution); long-running model retraining; saga patterns for multi-platform publish.

### 12.3 In-house FSM (MVP substitute for Temporal)
Asset state machine implemented in `services/orchestrator/state_machine.py`. Postgres-backed. Survives restarts (state in DB, not memory).

---

## 13. Cost Automation

### 13.1 Per-call cost tracking
Every external API call logs to `cost_events` table.

### 13.2 Budget circuit breaker
A daily budget threshold is configured. If daily cost exceeds 1.2× threshold by 18:00 IST, generation workers pause and Slack alerts the operator. Review gate continues operating.

### 13.3 Weekly cost report
Sunday 21:00 — automated cost summary to Slack: top spenders by module, top per-asset costs, drift vs budget.

---

## 14. Failure Recovery

### 14.1 Worker crash
- Docker auto-restart
- Worker resumes from queue head; idempotency prevents duplicate work

### 14.2 Provider outage
- Adapter routes to fallback provider per `services/generation/core/router.py`
- If all providers fail: asset paused at current state; operator notified

### 14.3 Database failure
- Daily logical dumps + WAL archiving
- Standby procedure documented in `docs/runbooks/postgres.md`

### 14.4 VPS failure (MVP, single point of failure)
- Acceptable risk in MVP — re-provision from backup
- Phase 3+ → multi-node HA

---

## 15. Operator Daily Workflow (Engineered)

The pipeline is designed to make the operator's day look like:

**Morning (15 min):**
- Open dashboard
- 5 Concept Gates → 5 keystrokes (15s)
- 3 Script Gates → quick reads + approve (5 min)
- Review prior-day publish results (5 min)
- Check Slack DLQ items (4 min)

**Evening (15 min):**
- 3 Cut Gates → playback + decision (8 min)
- 3 Thumbnail Gates → keystroke pick (1 min)
- Check today's analytics (3 min)
- Resolve any escalations (3 min)

**Weekly (1-2 hr):**
- Monday: weekly cost + analytics review, ADR if anything structural needs changing
- Sunday: strategic monthly retrospective (first Sunday of month)

**Total operator time per week:** 6-10 hours (Phase 1); 4-6 hours (Phase 2+).

---

## 16. Automation Maturity Roadmap

| Phase | Automation level | Manual % |
|-------|------------------|----------|
| Phase 0 — Hand-cranked | Pipeline exists; many manual fallbacks | 40% manual |
| Phase 1 — Templated | Templates per vertical; manual only on novel cases | 20% manual |
| Phase 2 — Closed-loop | Auto-Optimization live; recommendation queue functional | 10% manual |
| Phase 3 — Multi-agent | Agents collaborate; gates remain | 5% manual |
| Phase 4 — Autonomous studio | One operator runs a media network | 2% manual |

---

*Automation buys time. Time buys taste. Taste compounds.*
