# Aether — AI Tool Recommendations

> Per-layer tool selections with reasoning, pros/cons, pricing context, scalability notes, and self-host vs SaaS verdict. All recommendations as of 2026-05-13; revisit quarterly because the AI tooling layer moves fast.

---

## 1. LLM (Scripts, Hooks, Metadata)

### Primary: **Anthropic Claude**
- **Sonnet 4.6** — default for scripts, scene plans, hook scoring
- **Opus 4.6** — high-stakes scripts (hero episode, character debut)
- **Haiku 4.5** — metadata, classification, cheap variation

**Pros:**
- Best-in-class creative writing quality in 2026
- Extended Thinking gives stronger long-form structure for narrative shorts
- Tool-use API is mature for agent workflows
- Prompt caching cuts cost on long system prompts

**Cons:**
- Vision still slightly behind GPT-4o for some edge cases
- API rate limits tighter than OpenAI's at low tiers

**Pricing (input/output per million tokens, approximate):**
- Haiku 4.5: ~$0.80 / $4
- Sonnet 4.6: ~$3 / $15
- Opus 4.6: ~$15 / $75

**Self-host?** No. Closed model. Use API.

**Scalability:** Anthropic enterprise tier handles millions of req/day if Aether scales.

---

### Secondary: **OpenAI GPT-5 / GPT-4o**
For vision-heavy tasks (frame analysis, thumbnail evaluation) where Claude vision underperforms.

**Pros:**
- Best general vision in 2026
- Stronger function-calling ecosystem
- Lower per-token cost at GPT-4o tier

**Cons:**
- Creative writing weaker than Claude for long-form
- Output schema adherence less reliable than Claude's strict tool-use

---

### Open-source escape hatch: **Llama 4 via Groq or Together**
For batch jobs where cost > quality (e.g., bulk metadata generation).

**Pros:** Cheap, fast inference (Groq), no rate-limit fear.
**Cons:** Quality 70-80% of Claude Sonnet.

---

## 2. Image Generation

### Primary: **Flux Pro 1.1 (Black Forest Labs)**
Best aesthetic quality, strong prompt adherence, good LoRA ecosystem.

**Access:** Replicate, fal.ai, BFL API directly.

**Pros:**
- Best photoreal *and* stylized at 2026
- Mature LoRA training pipeline → drives character consistency
- Reasonable price (~$0.04 / image at 1MP)

**Cons:**
- Output license restrictive — check Aether use case under BFL terms
- No public ComfyUI weights → harder to self-host beyond Flux Schnell

**Self-host?** Flux Schnell only (Apache 2.0). Flux Dev / Pro are SaaS or self-host with license review.

---

### Secondary: **Imagen 3 (Google)**
Backup when Flux is rate-limited; sometimes wins on photoreal.

### Cheap fallback: **SDXL Lightning / Turbo on RunPod**
Self-hosted on serverless for high-volume / low-stakes gen.

---

## 3. Video Generation

### Hero motion: **Veo 3 (Google)**
Best motion realism + camera control in 2026.

**Pros:**
- Photoreal motion at 8s clips
- Cinematic camera language
- Audio-generation co-pipeline (synced SFX) is a unique advantage

**Cons:**
- Pricing tier high (~$0.50/sec at retail in 2026)
- Character consistency weaker than Kling

**Self-host?** No.

---

### Character animation: **Kling 2.0 (Kuaishou)**
Best character coherence; preferred for cute-animal vertical.

**Pros:**
- Strong character consistency with reference image
- Smoother long-take generation
- Cheaper than Veo per second

**Cons:**
- Some prompt adherence quirks
- API maturity behind Veo

---

### Image-to-video / camera moves: **Runway Gen-4**
Best for adding motion to Flux-generated stills.

**Pros:**
- Excellent stability on still-image inputs
- Camera-control primitives (dolly, pan, zoom) exposed in API
- Good for miniature-world vertical

**Cons:**
- Premium pricing
- Watermarking on lower tiers

---

### Cheap variation / B-roll: **Pika 2.0**
Lowest cost per second for B-roll and variation jobs.

**Pros:** Cheap, fast.
**Cons:** Quality below Kling/Veo for hero shots.

---

### Wildcard: **Sora 2 (OpenAI)**
Tied with Veo for hero shots; access tier and pricing more restrictive in 2026.

---

### Self-hosted (Phase 3+): **CogVideoX-5B / LTX-Video**
Reserve for batch experimentation or proprietary fine-tunes. Quality competitive only on specific niches.

---

## 4. Animation (Stylized / 2D)

### **Animate Anyone / Champ / MimicMotion (open-source)**
For pose-driven animation of consistent characters. Run on RunPod.

**Pros:** Strong character consistency from a single reference image.
**Cons:** Setup complexity; not plug-and-play.

### **Live2D + automated rigging**
For Phase 3 character serialization — convert top-performing AI characters into reusable Live2D rigs for cheaper per-episode production.

---

## 5. Editing

### Programmatic: **Remotion**
React-based; ideal for templated edits across hundreds of episodes.

**Pros:** Code-as-template; CI integration; deterministic outputs; rich type system.
**Cons:** Render farm cost at scale; learning curve for React-fluent operators.

### Manual touch-up (rare): **DaVinci Resolve Free**
For the 5% of cases where the AI cut is "almost right" and a 5-minute manual pass beats re-generating.

### Compositing: **FFmpeg**
Loudness normalization, format conversion, frame extraction, watermarking.

---

## 6. Voice / Audio

### Voice gen: **ElevenLabs v3 (multilingual)**
Best voice quality across languages; Indian English voices acceptable.

**Pros:**
- Best-in-class voice fidelity
- Voice cloning available (Professional plan)
- Studio API for dynamic content

**Cons:**
- Cost (~$0.30 / 1000 chars at Creator tier)
- Voice library has subtle bias toward American/UK English

**Alternatives considered:**
- **OpenAI Voice / Realtime** — improving fast in 2026 but still less stable on inflection
- **PlayHT** — cheaper, quality gap

---

### Music: **Suno v4**
Original AI music; license terms suit creator use (verify per release).

**Pros:** Cheap, fast, high quality for short-form.
**Cons:** Output rights vary by tier; verify before commercial use.

**Alternative:** **Udio** — competitive output, different aesthetic.

**Licensed library backup:** **Epidemic Sound** (~$15/mo creator plan). Useful when Suno output rights are ambiguous for a specific deal.

---

### SFX: **ElevenLabs SFX Model**
Generates short SFX from text prompts. Strong fit for satisfying-loop vertical.

**Fallback:** **Freesound (CC0/CC-BY filter)** for free library; **Boom Library / Pro Sound Effects** if budget grows.

---

## 7. Sound Design

For Phase 2+ when audio engineering becomes a moat:

- **iZotope RX 10** — audio repair (one-time license, ~$300)
- **Adobe Audition** — alternative for batch processing
- **FFmpeg loudnorm** — automated loudness normalization (free)

---

## 8. Orchestration

### MVP: **n8n** (self-hosted)
Visual workflow editor; integrations for YouTube, Slack, Discord, HTTP, cron.

**Pros:** Operator can read/edit; rich integration library; self-hosted means no per-execution cost.
**Cons:** Not built for long-running deterministic workflows (use Temporal for that).

### Phase 2+: **Temporal**
Durable workflow orchestration; survives restarts; replay-deterministic.

**Pros:** Production-grade reliability; great Python SDK; horizontal scale.
**Cons:** Heavyweight; learning curve.

### Rejected:
- **Airflow** — DAG-per-task awkward for asset lifecycles
- **Prefect** — viable; Temporal won on durable-execution model

---

## 9. Analytics

### **PostHog** (free tier)
Dashboard usage tracking; funnel analysis for operator workflow.

### **Custom Python pollers + Postgres + Grafana**
For YouTube/IG/TikTok API metrics.

### **dbt (Phase 2+)**
For maintainable analytics transformations.

### Rejected:
- **Metabase / Superset** — useful but redundant given the operator dashboard already aggregates analytics

---

## 10. Automation

(See §8.)

Additionally:

- **GitHub Actions** — CI/CD
- **Sentry Cron** — cron health monitoring
- **Slack** — primary operator notification surface

---

## 11. Monitoring

### Logs: **Loki + Promtail + Grafana**
- Open-source; cheap; fits the single-VPS MVP
- Self-hosted

### Metrics: **Prometheus + Grafana**
- Industry standard
- Self-hosted

### Errors: **Sentry**
- SaaS; free tier covers MVP
- Best-in-class error grouping

### Traces (Phase 2+): **OpenTelemetry + Tempo**

### Uptime: **Better Stack** or **BetterUptime** (free tier)

### Rejected:
- **Datadog / New Relic** — quality, but cost prohibits at MVP
- **ELK stack** — Loki is lighter for our log volume

---

## 12. Testing

### Python: **pytest + pytest-asyncio + httpx + factory-boy**
### TypeScript: **Vitest + Playwright (e2e)**

### Eval testing (prompts): **packages/eval** — custom harness
- Versioned eval datasets per prompt
- Pass/fail criteria coded in YAML
- Regression-tested in CI on every prompt change

### Load testing (Phase 2+): **k6** or **Locust**

---

## 13. Vector / Embeddings

### Embeddings: **Voyage AI `voyage-3-large`**
Best quality at price for text in 2026.

### Vector DB: **Qdrant** (self-hosted)
Solid Python client; hybrid search; payload filtering; reasonable resource footprint.

### Alternative: **pgvector** inside Postgres
Lower operational complexity for MVP; trade-off is slower at scale.

### Rejected:
- **Pinecone / Weaviate Cloud** — fine, expensive
- **Chroma** — strong for dev, weaker for prod
- **Milvus** — overkill

---

## 14. Database

(Detailed in `TECH_STACK.md`.)

- **Postgres 16** — Hetzner managed (MVP) → RDS multi-AZ (Hyperscale)
- **Redis** — single instance (MVP) → cluster (Hyperscale)

---

## 15. Object Storage

- **MVP:** Backblaze B2 (cheapest)
- **Phase 2:** Cloudflare R2 (zero egress)
- **Hyperscale:** R2 or S3 multi-region

---

## 16. Comparison Table — Self-Host vs SaaS

| Layer | MVP verdict | Reason |
|-------|-------------|--------|
| LLM (Claude/GPT) | SaaS | Quality-leading models are API-only |
| Image gen | SaaS (Flux Pro) | License + ops cost vs spend |
| Video gen | SaaS | All tier-1 models are API-only |
| Voice | SaaS (ElevenLabs) | Self-host quality not competitive |
| Embeddings | SaaS (Voyage) → self-host (BGE) in Phase 2 | Cost crossover at high volume |
| ASR | RunPod serverless (Whisper) | Cheaper than OpenAI Whisper API at our volume |
| Vector DB | Self-host (Qdrant) | Predictable cost |
| Postgres / Redis | Self-host or managed | Standard ops |
| Storage | SaaS (Backblaze B2) | Cheaper than self-host |
| Orchestration (n8n) | Self-host | Cost-prohibitive on n8n Cloud at scale |
| Monitoring | Self-host (Loki/Prom/Graf) | Datadog cost-prohibitive |
| Auth | SaaS (Clerk) → Supabase later | Single operator; not worth self-hosting auth |
| CI/CD | SaaS (GitHub Actions) | Cheap, integrated |

---

## 17. Decision Heuristics Going Forward

When a new tool is proposed, evaluate against:

1. **Quality:** Does it beat the current tool at our use case by a measurable margin?
2. **Cost-per-asset delta:** Will it raise or lower asset unit economics?
3. **Operational complexity:** New runtime, new monitoring, new failure mode?
4. **Vendor lock-in risk:** Closed format, proprietary API, license restrictions?
5. **Roadmap fit:** Will it survive our scaling phase, or is it MVP-only?

Reject if it fails on cost-per-asset *and* operational complexity.
Accept if it raises quality measurably *and* one of cost or complexity wins.

---

## 18. Quarterly Re-evaluation Triggers

Set quarterly reminder (n8n cron) to revisit:
- Video gen leaderboard (Veo / Kling / Sora / Runway / Pika prices and quality)
- Open-source LLM quality (Llama / DeepSeek / Mistral / Qwen)
- Self-host viability of frontier image models
- Voice gen alternatives (OpenAI Realtime, Cartesia)

**Re-evaluate not = blindly switch.** Switching cost is real; only swap if delta is ≥ 20% on a relevant axis.

---

## 19. Anti-Recommendations

Tools deliberately rejected with reasoning, so future-Puneeth doesn't waste time re-evaluating:

- **Stable Diffusion 1.5 / 2.x** — superseded by Flux for our quality bar
- **MidJourney** — no API; manual-only workflow incompatible with automation
- **TTS via Google / AWS Polly** — quality lags ElevenLabs significantly
- **Notion as project source-of-truth** — not version-controlled; not queryable; fine as operator scratch only
- **Zapier / Make** — n8n is cheaper and self-hosted; same UX
- **Heroku / Render / Railway for compute** — Hetzner is 5-10× cheaper for the same workload
- **Custom Kubernetes in MVP** — premature optimization; Docker Compose is correct
- **Custom CDN setup in MVP** — premature; B2's built-in delivery suffices

---

## 20. Final Tool Inventory (MVP)

```
LLM:              Anthropic Claude (Sonnet 4.6, Haiku 4.5, Opus 4.6 occasional)
Vision (backup):  OpenAI GPT-4o
Embeddings:       Voyage AI
Image gen:        Flux Pro 1.1 via Replicate
Video gen:        Veo 3, Kling 2.0, Runway Gen-4, Pika 2.0 — multi-provider router
Voice gen:        ElevenLabs v3
Music:            Suno v4
SFX:              ElevenLabs SFX + Freesound
ASR:              Whisper-large-v3 on RunPod serverless
Edit:             Remotion + FFmpeg
Orchestration:    n8n (self-hosted)
DB:               Postgres 16
Cache/queue:      Redis 7
Vector:           Qdrant
Object storage:   Backblaze B2
Monitoring:       Loki + Prometheus + Grafana + Sentry
Auth:             Clerk
CI/CD:            GitHub Actions
Hosting (CPU):    Hetzner CPX31
Hosting (GPU):    RunPod serverless
Deploy:           Docker Compose
```

---

*Pick tools that pay rent. Drop tools that don't.*
