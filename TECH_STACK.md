# Aether — Tech Stack Decisions

> Final tooling decisions with reasoning. MVP and hyperscale recommendations side by side. Every choice optimized against the four constraints: solo operator, ₹10K/mo MVP budget, 10-20 hrs/week, and a 6-month traction window.

---

## 1. Decision Principles

1. **Boring tech beats trendy tech** at this scale
2. **SaaS beats self-host** until cost > $200/mo *and* utilization is steady
3. **Python + TypeScript only** — no Rust/Go/Elixir until Phase 3+ proves the need
4. **Postgres + Redis is the answer to 80% of storage questions**
5. **Hetzner + RunPod beats AWS** for an unprofitable studio
6. **One queue, one database, one cache** until pain forces splitting

---

## 2. Frontend Stack — Operator Dashboard

### MVP
- **Framework:** Next.js 15 (App Router)
- **UI library:** shadcn/ui + Tailwind CSS
- **State:** TanStack Query for server state; Zustand for transient UI state
- **Forms:** React Hook Form + Zod
- **Auth:** Clerk (free tier covers single-operator)
- **Video player:** Vidstack or `video.js` for the cut review gate
- **Charts:** Recharts (analytics dashboards)
- **Hosting:** Vercel (free tier) or self-hosted on Hetzner alongside services

### Hyperscale
- Same Next.js shell; add multi-operator support, RBAC, audit log
- Move auth to Supabase Auth for cost predictability at scale

### Why
Next.js + shadcn is the fastest path from zero to a polished dashboard. TanStack Query handles the gate-review flow's optimistic updates well. Recharts is enough for analytics; no need for D3.

### Rejected
- **React + custom CSS** — slower
- **SvelteKit** — operator is sole user, no team benefit from smaller bundle
- **Refine / Retool** — admin-panel frameworks aren't flexible enough for the review-gate UX

---

## 3. Backend Stack — Services

### MVP
- **Language:** Python 3.11+
- **Framework:** FastAPI (orchestrator + most services)
- **ASGI server:** Uvicorn behind a Caddy reverse-proxy
- **Validation:** Pydantic v2
- **Settings:** pydantic-settings + `.env`
- **HTTP client:** httpx (async)
- **CLI:** Typer for ops scripts

### Hyperscale
- Same FastAPI core
- Add gRPC for inter-service hot paths
- Add OpenTelemetry instrumentation

### Why
FastAPI is the production standard for AI-adjacent Python services. Pydantic v2 is now the de facto schema layer across the Python AI ecosystem (Claude SDK, OpenAI SDK, Anthropic SDK). One stack for everything Python.

### Rejected
- **Django** — overkill; the admin we'll never use is bloat
- **Flask** — async story weaker than FastAPI
- **Node-everywhere** — Python wins for AI orchestration libraries

---

## 4. Orchestration Stack

### MVP
- **n8n** — self-hosted via Docker
  - Cron triggers, integrations, simple workflows
  - Operator can edit flows visually
- **Custom asset-lifecycle state machine** — code-owned in `services/orchestrator/`
  - Postgres-backed state
  - Resilient to restarts

### Hyperscale
- **Temporal** — durable workflows for asset lifecycle
  - Replay-deterministic; survives restarts; built-in retries
  - Python SDK is mature

### Why this split
n8n is for *human-readable* glue work (cron, webhooks, third-party integrations). Temporal is for *long-running stateful* workflows where durability matters (an asset that spends 12 hours in the pipeline must survive any service restart).

### Rejected
- **Airflow** — heavyweight for our scale; DAG-per-task model awkward for asset lifecycles
- **Prefect** — viable alternative to Temporal; Temporal's durable-execution model fits better here
- **Pure cron + scripts** — survives MVP but breaks at scale

---

## 5. AI Tooling Stack

### LLM
- **Primary:** Anthropic Claude (Sonnet 4.6 for most tasks; Opus 4.6 for high-stakes scripts; Haiku 4.5 for cheap operations)
- **Secondary:** OpenAI GPT-4o / GPT-5 for vision tasks where Claude vision underperforms
- **Open-source escape hatch:** Llama 4 via Groq / Together for cost emergencies

### Embeddings
- **Primary:** Voyage AI `voyage-3-large` (best quality at price for text)
- **Alternative:** OpenAI `text-embedding-3-large`
- **Cheap:** BGE-M3 self-hosted on RunPod when volume requires

### Vector DB
- **Primary:** Qdrant (self-hosted)
- **Alternative:** pgvector inside Postgres (MVP simplification path)

### Why Claude as primary
Already familiar; quality on creative writing tasks (scripts, hooks) is at or above GPT-5; price is competitive; the operator's mental model is Claude-shaped (this conversation is happening with Claude); tool-use API is mature for agent workflows.

---

## 6. Video Generation Stack

| Layer | Primary | Secondary | Notes |
|-------|---------|-----------|-------|
| Hero motion | Veo 3 | Sora 2 | Best photoreal + camera control |
| Character animation | Kling 2.0 | Runway Gen-4 | Best character coherence |
| Camera move on still | Runway Gen-4 (img2vid) | Pika 2.0 | Good control with reference image |
| Cheap variation / B-roll | Pika 2.0 | Luma | Lower cost per second |
| Still gen | Flux Pro 1.1 | Imagen 3 | Best aesthetic; SDXL fallback |
| Character LoRA training | Replicate (Flux LoRA) | RunPod custom | Per-character LoRAs |

All accessed via Replicate, fal.ai, or direct provider API depending on price/quality for the specific call.

### Why this matrix
No single video model wins on all axes. Veo 3 has the best motion quality but poor character control; Kling has best character coherence but uneven motion. A multi-provider router that picks per-shot is the only path to professional-feeling output. The adapter pattern in `services/generation/` makes provider swaps trivial.

---

## 7. Editing Stack

- **Programmatic compose:** Remotion (React-based, scriptable, templated)
- **Frame-level compositing:** FFmpeg
- **Subtitle generation:** Whisper-large-v3 on RunPod
- **Subtitle styling:** Remotion Captions component
- **Loudness normalization:** FFmpeg `loudnorm` filter (-14 LUFS YT, -16 LUFS TikTok)
- **Manual touch-up (rare):** DaVinci Resolve Free (operator-side; only if Cut Gate rejects)

### Why Remotion
Programmatic editing in React lets us template every vertical's edit style as code. New episode = re-render with new content. No After Effects, no Premiere, no human editor.

### Rejected
- **MoviePy** — slow, fewer features, weak typography
- **Adobe Premiere automation** — closed-source, OS-bound, fragile
- **ffmpeg-only** — too low-level for templated vertical-formatted edits

---

## 8. Voice / Audio Stack

- **Voice gen:** ElevenLabs v3 multilingual
- **Voice cloning (advanced):** ElevenLabs Professional Voice Clone (Phase 2 if a recurring character voice is needed)
- **Music gen:** Suno v4 (or Udio) for original tracks
- **Music library:** Epidemic Sound (Phase 2; licensed catalogue is more flexible than gen-music for many scenarios)
- **SFX:** ElevenLabs SFX model + Freesound CC0
- **Mastering:** FFmpeg loudnorm + a quick LUFS QA check

### Rejected
- **PlayHT** — quality lags ElevenLabs
- **Tortoise / Coqui self-host** — voice quality not competitive in 2026

---

## 9. Automation Stack

- **n8n** — main workflow canvas
- **GitHub Actions** — CI/CD
- **Sentry Cron Monitor** — Cron health
- **Slack** — operator notifications + approval prompts
- **Email** — fallback channel for SLA-breached gates

---

## 10. Database Stack

### Postgres (primary)
- **MVP:** Hetzner-managed Postgres 16
- **Hyperscale:** RDS Postgres multi-AZ
- **Extensions used:** `pgvector` (optional), `uuid-ossp`, `pg_stat_statements`
- **ORM:** SQLAlchemy 2.x async + Alembic for migrations

### Redis
- **MVP:** Single instance, 1GB on Hetzner
- **Hyperscale:** ElastiCache or DragonflyDB cluster
- **Use:** queues (BullMQ/Celery), cache, sessions, rate-limit semaphores

### S3-compatible
- **MVP:** Backblaze B2 — cheapest of the credible options
- **Phase 2:** Cloudflare R2 — zero egress
- **Hyperscale:** Multi-region S3 or R2

### Why Backblaze in MVP
$0.005/GB-month and $0.01/GB egress beats every alternative at our volume. R2 is a Phase 2 swap when egress patterns matter (when serving thumbnails to CDN).

---

## 11. Vector DB

### Qdrant (primary)
- Self-hosted on the main VPS in MVP
- Solid Python client, hybrid search, payload filtering

### pgvector (fallback)
- For embeddings tightly tied to relational rows
- Reduces service count by 1 in MVP if Qdrant feels heavy

### Rejected
- **Pinecone / Weaviate Cloud** — fine quality, expensive for our volume
- **Chroma** — fine for dev, weaker for production
- **Milvus** — overkill at our scale

---

## 12. Queue System

### Redis Streams + BullMQ (TS workers) + Celery (Python workers)

### Why this combo
- Redis Streams for event bus (one queue per event)
- BullMQ where TypeScript workers exist (publisher, dashboard background jobs)
- Celery for Python workers (most generation workers)
- Both run on the same Redis instance in MVP

### Hyperscale alternative
- NATS JetStream for event bus
- Keep Celery for Python workers, replace BullMQ with Temporal activities

---

## 13. Workflow Engine

### MVP
- **n8n** for human-readable workflows
- **In-house state machine** for asset lifecycle (Python, Postgres-backed)

### Hyperscale
- **Temporal** replaces the in-house state machine
- **n8n** stays for integrations + cron

---

## 14. Cloud Architecture

### MVP — Hetzner + RunPod
| Component | Spec | Cost (₹/mo approx.) |
|-----------|------|---------------------|
| Hetzner CPX31 (4 vCPU, 8 GB) | All Docker Compose services | 1,400 |
| Hetzner managed Postgres | 2 GB instance | 1,300 |
| Backblaze B2 | 200 GB storage | 100 |
| RunPod serverless GPU | ~50 GPU-hours/month bursty | 4,000 |
| ElevenLabs Creator | 100K chars/mo | 1,800 |
| Anthropic + OpenAI usage | Mixed | 2,000 |
| Misc SaaS (n8n hosted optional, Sentry, etc.) | | 500 |
| **Total** | | **~11,000** (over ₹10K cap — see §22 cost optimizations) |

### Hyperscale — Hybrid (AWS + RunPod)
- EKS for services (3-node minimum)
- RDS Postgres multi-AZ
- ElastiCache Redis
- S3 + CloudFront
- RunPod dedicated pods for GPU
- Datadog or self-hosted Grafana stack

---

## 15. GPU Strategy

### MVP — Serverless first
- RunPod serverless for SDXL/Flux generation when SaaS quotas hit
- Whisper inference on RunPod serverless
- CLIP / vision QA on RunPod serverless

### Phase 2 — Dedicated pool
- 1-2 dedicated A100 pods on RunPod
- Run vLLM for self-hosted LLM fallback
- Run batch generation jobs

### Phase 3 — Mixed dedicated + serverless
- Hot pool for realtime
- Spot/preemptible pool for batch

### Self-host on owned hardware?
**No, not until Year 2+.** The Capex + power + cooling math doesn't beat RunPod until ~$3000/mo of GPU spend.

---

## 16. Model Hosting Strategy

- **LLM (Claude, GPT):** Always SaaS
- **LoRA-tuned image models:** Replicate hosts the LoRA; we pay per call
- **Custom fine-tunes:** RunPod serverless deployment; one image per model
- **Embedding models:** Voyage SaaS in MVP; BGE-M3 self-host in Phase 2 if volume justifies
- **ASR / vision QA:** RunPod serverless

---

## 17. Inference Optimization

- **Caching layer first** — every request hashed; cache hit avoids inference
- **Batching second** — group requests within 200ms windows for cheaper batch inference
- **Quantization third** — Q8 / Q4 inference on self-hosted models in Phase 2
- **Streaming** — for LLM responses where dashboard shows partial outputs

---

## 18. Monitoring Stack

- **Logs:** Loki + Promtail + Grafana
- **Metrics:** Prometheus + Grafana
- **Errors:** Sentry
- **Uptime:** Better Stack (free tier) or BetterUptime
- **Cron health:** Sentry Cron Monitor
- **Cost monitoring:** Custom dashboard on top of `cost_events` table

### Rejected
- **Datadog** — best-in-class; cost-prohibitive at MVP scale
- **New Relic** — same
- **ELK stack** — heavyweight relative to Loki

---

## 19. Analytics Stack

- **Raw collection:** Python pollers for YouTube/IG/TikTok APIs → Postgres `analytics_raw`
- **Transformation:** Raw SQL views in MVP; dbt in Phase 2
- **Dashboard:** Custom Grafana panels + Recharts in the Next.js dashboard
- **Product analytics (dashboard usage):** PostHog (free tier)

### Rejected
- **Metabase / Superset** — fine, but operator-only doesn't need BI tooling
- **GA4 on the dashboard** — operator privacy unnecessary; PostHog is enough

---

## 20. Storage Stack

(See §10.)

---

## 21. CDN Strategy

### MVP
- Skip CDN initially; thumbnails served directly from B2's CDN-front (Bunny.net integration available)

### Phase 2+
- **Bunny.net CDN** — best $/GB; pulls from B2 or R2 origin

### Hyperscale
- CloudFront + R2; multi-region cache; per-platform optimization

---

## 22. Security Stack

- **Secrets:** `.env` + pydantic-settings in MVP; Hashicorp Vault in Phase 3
- **TLS:** Caddy with auto-renewing Let's Encrypt
- **WAF:** Cloudflare in front of dashboard (free tier)
- **Auth:** Clerk in MVP; Supabase Auth at scale
- **Dependency scanning:** Dependabot + `safety` for Python
- **Container scanning:** Trivy in CI
- **API key rotation:** Quarterly; documented in `docs/runbooks/secrets.md`

---

## 23. Auth Strategy

### MVP
- Single operator user
- Clerk free tier
- Magic-link login

### Hyperscale
- Multi-operator + RBAC
- Supabase Auth or self-hosted Authentik

---

## 24. CI/CD Strategy

- **CI:** GitHub Actions
  - On PR: lint, type-check, unit tests, eval tests, container build
  - On merge to main: deploy to staging (Docker compose on a second VPS or namespace)
  - Manual promotion to prod
- **CD:** Docker images pushed to GHCR; deploy via SSH + `docker compose pull && up -d` in MVP
- **Phase 3:** Argo CD on EKS

---

## 25. MVP vs Hyperscale Summary

| Layer | MVP | Hyperscale |
|-------|-----|-----------|
| Compute | Hetzner CPX31 | AWS EKS multi-AZ |
| GPU | RunPod serverless | RunPod dedicated + spot |
| DB | Hetzner managed Postgres | RDS multi-AZ |
| Cache | Single Redis | Redis cluster |
| Storage | Backblaze B2 | R2 / S3 multi-region |
| CDN | None | Bunny.net or CloudFront |
| Orchestration | n8n + in-house FSM | n8n + Temporal |
| Vector | Qdrant single-node | Qdrant cluster |
| Monitoring | Loki/Prometheus/Grafana | Same + Tempo + Datadog (?) |
| Auth | Clerk | Supabase or Authentik |
| Cost | ~₹11K/mo | ~₹3L/mo at 250 assets |

---

## 26. Cost Optimizations to Hit ₹10K Cap in MVP

The ₹11K rough total in §14 exceeds the cap by ~₹1K. Optimizations applied in priority order:

1. **Defer Hetzner managed Postgres** — run Postgres in the same VPS Docker; save ₹1,300/mo
2. **ElevenLabs Starter (10K chars)** instead of Creator until traffic warrants — save ₹1,200/mo
3. **Anthropic / OpenAI budget cap** at ₹1,500/mo via API monitoring → strict prompt caching
4. **RunPod credit pre-purchase** — bulk credits discounted

Post-optimization: ~₹8K/mo MVP. Headroom in the ₹10K cap for opportunistic spend.

---

*The stack is boring on purpose. Boring stacks ship.*
