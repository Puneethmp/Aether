# Aether — Phase 0 Playbook (Day 1 → Day 14)

> The 14-day shippable plan. Replaces vague "Week 1: Infra scaffolding" with one concrete deliverable per day. Designed to **survive** a missed day — if you miss Day 3, you do Day 3 on Day 4 and let one Day-13/14 deliverable slip; the schedule is shippable-by-fortnight, not perfect-by-day.

**Hard rule:** Day 14 ends with a real end-to-end dry run (concept → published to private YouTube). If Day 14 misses, do not start Phase 1. Spend Day 15-21 closing the gap. Phase 1 cannot start on a broken pipeline.

---

## Day 1 — Hetzner Box Provisioned (3 hours)

**Deliverable:** Reachable Hetzner CPX31 with SSH, Tailscale, and basic monitoring.

**Steps:**
1. Provision CPX31 (Helsinki or Falkenstein) — ~₹1,400/mo
2. Set hostname `aether-prod-1`
3. Create `aether` non-root user with sudo
4. Install Tailscale; join your tailnet
5. Disable password SSH; key-only
6. Install Docker + Docker Compose plugin
7. Install `node-exporter` for Prometheus baseline metrics
8. Set up UFW: allow 22 (Tailscale only), 80, 443

**Done test:** `ssh aether@<tailscale-hostname>` works; `docker --version` returns; UFW status shows correct rules.

---

## Day 2 — Postgres + Redis + Schema (3 hours)

**Deliverable:** Running Postgres 16 + Redis 7 with the Aether schema applied.

**Steps:**
1. Create `infra/docker/compose.prod.yml` with `postgres` and `redis` services (named volumes)
2. Create `infra/docker/.env` (gitignored); set `POSTGRES_PASSWORD`, `REDIS_PASSWORD`
3. `docker compose up -d postgres redis`
4. Apply `specs/DATABASE_SCHEMA.sql` via `psql`
5. Install `pgvector` extension (`CREATE EXTENSION vector;`)
6. Create initial seed: one test asset row to confirm writes work

**Done test:** `SELECT count(*) FROM assets;` returns 1.

---

## Day 3 — Object Storage + Backup Job (2 hours)

**Deliverable:** Backblaze B2 bucket created, app credentials tested, daily backup cron running.

**Steps:**
1. Create B2 account (use INR-friendly card); ~$0.005/GB/month
2. Create bucket `aether-prod-media`; private
3. Create application key with scoped permissions
4. Vault credentials in `infra/docker/.env`
5. Install `restic` for backups; configure repo on B2
6. Add cron: nightly Postgres `pg_dump` → restic snapshot to B2

**Done test:** `restic snapshots` shows yesterday's backup.

---

## Day 4 — n8n + Caddy + Domain (3 hours)

**Deliverable:** n8n self-hosted at `n8n.aether.<your-domain>` with HTTPS.

**Steps:**
1. Buy/configure domain (e.g., `aether.studio` — verify availability; backup name ready)
2. Point A records at Hetzner IP for `n8n.`, `app.`, `api.`
3. Add Caddy service to `compose.prod.yml`
4. Configure `Caddyfile` with auto-renewing Let's Encrypt for each subdomain
5. Add `n8n` service; expose only via Caddy
6. Set basic auth on n8n
7. First login; create a "hello world" workflow

**Done test:** Browser hits `https://n8n.<domain>` and sees the n8n UI.

---

## Day 5 — Orchestrator Skeleton + /health (4 hours)

**Deliverable:** `services/orchestrator/` deployed; `/health` returns 200; reads from Postgres.

**Steps:**
1. Initialize `services/orchestrator/` with FastAPI + Pydantic v2 + asyncpg
2. Implement `/health` (DB ping + Redis ping)
3. Implement `/v1/assets` POST + GET (basic CRUD against `assets` table)
4. Implement the state-machine module (Pydantic enum + transitions table)
5. Dockerfile (multi-stage)
6. Add to `compose.prod.yml`; deploy
7. Caddy reverse-proxy to `api.<domain>`

**Done test:** `curl https://api.<domain>/health` → 200; create an asset via POST; retrieve it via GET.

---

## Day 6 — Dashboard Skeleton + Auth (4 hours)

**Deliverable:** Next.js dashboard live at `app.<domain>`; Clerk login working; basic asset list page.

**Steps:**
1. Initialize `apps/dashboard/` with Next.js 15 + shadcn/ui + Tailwind
2. Add Clerk; configure free-tier app
3. Implement single-operator login (email magic link)
4. Implement `/library` page: fetch from orchestrator `/v1/assets`
5. Add four placeholder gate pages: `/gates/concepts`, `/gates/scripts`, `/gates/cuts`, `/gates/thumbnails`
6. Dockerfile + compose service; deploy via Caddy
7. Operator's bookmark created

**Done test:** Sign in; see one test asset in `/library`; navigate to each gate page (placeholder content is fine).

---

## Day 7 — SHIP CHECK (2 hours review)

**Deliverable:** Phase 0 Week 1 end-of-week audit. No new builds.

**Audit checklist:**
- [ ] Hetzner box stable for 6 days
- [ ] Postgres + Redis running; schema applied
- [ ] Backups verified (restore-test one snapshot)
- [ ] n8n + dashboard + orchestrator all on HTTPS
- [ ] All secrets in `.env` (not in git)
- [ ] No `latest` Docker tags in compose files
- [ ] Tailscale ACLs sane; SSH key-only confirmed
- [ ] Grafana baseline dashboard (node-exporter) reachable
- [ ] Slack workspace exists; one webhook tested

**Decision point:** If 7+ of these items aren't done, **do not start Day 8**. Fix the gap. Then proceed.

---

## Day 8 — Claude Integration + First Prompt (3 hours)

**Deliverable:** Orchestrator can call Claude API and store a structured response in Postgres.

**Steps:**
1. Add `anthropic` Python SDK to orchestrator service
2. Vault `ANTHROPIC_API_KEY`
3. Create `packages/prompts/library/concepts/satisfying_loop_concept_v0_1.md` with YAML frontmatter
4. Implement `/v1/concepts/generate` endpoint: takes a vertical, returns 5 concept candidates
5. Log token usage + cost in `cost_events` table
6. Test: generate 5 satisfying-loop concepts; verify cost row written

**Done test:** Concept list visible in `/library/concepts` page; cost row in DB.

---

## Day 9 — Flux Pro + First Image (3 hours)

**Deliverable:** Generation service can produce an image via Replicate/Flux Pro and store the result in B2.

**Steps:**
1. Initialize `services/generation/`
2. Add Replicate SDK; vault `REPLICATE_API_TOKEN`
3. Implement `services/generation/adapters/flux.py` with content-hash cache
4. Worker reads from `queue.generation.image`; writes result to B2; logs cost
5. Test: enqueue one job; verify image lands in B2 + DB row in `generations` table

**Done test:** B2 has one .png file; cost row in DB; dashboard shows the image preview.

---

## Day 10 — ElevenLabs + First Voice (2 hours)

**Deliverable:** Voice gen working; cached by `(voice_id, text_hash, settings_hash)`.

**Steps:**
1. ElevenLabs Starter ($5/mo) subscribed
2. Pick 3 starting voices; record in `packages/characters/voices.yaml`
3. Add `services/generation/adapters/elevenlabs.py`
4. Worker reads `queue.generation.voice`; writes to B2 + Postgres
5. Test: render 30 chars in 3 voices; verify caching (re-run is free)

**Done test:** 3 .mp3 files in B2; cost row shows zero charge on the cached re-run.

---

## Day 11 — Video Generation (Veo 3 OR Kling 2.0) (4 hours)

**Deliverable:** A real 6-second AI-generated video sitting in B2.

**Steps:**
1. Pick Veo 3 (via Replicate/Google) or Kling 2.0 (via fal.ai or Replicate) — start with whichever is cheapest at your usage
2. Implement adapter with content-hash cache
3. Worker reads `queue.generation.video`; writes mp4 to B2
4. Test: one 6-second satisfying-loop video clip

**Done test:** mp4 plays from B2; cost row shows the API charge.

---

## Day 12 — Remotion Template + First Cut (5 hours — heaviest day)

**Deliverable:** Remotion renders an end-to-end 30-second satisfying-loop test cut combining: AI image background, AI video clip, ElevenLabs voice, subtitles.

**Steps:**
1. Initialize `services/editing/` with Remotion
2. Implement `packages/brand/edit-templates/satisfying-loop/` Remotion component
3. Add motion sting (use a placeholder 1.5s mp4 you make in Canva)
4. Worker assembles: pull assets from B2, render via Remotion, ffmpeg loudness, write final mp4 to B2
5. Whisper subtitle pass via RunPod serverless
6. Burn subtitles into the final cut

**Done test:** A 30s vertical 1080×1920 cut plays; you'd watch it twice.

---

## Day 13 — YouTube Integration + Private Publish (3 hours)

**Deliverable:** First publish to a real (private) YouTube channel.

**Steps:**
1. Create YouTube channel: "Aether Loops" (or chosen sub-brand name)
2. Set up Google Cloud project; enable YouTube Data API v3
3. OAuth flow for channel access; vault refresh token
4. Implement `services/publishing/platforms/youtube.py`
5. Schedule the Day-12 test cut as a *private* upload with placeholder metadata
6. Verify upload, then unlist

**Done test:** Video is on your YouTube channel as private; playable; description + tags set.

---

## Day 14 — END-TO-END DRY RUN + Phase 0 Sign-Off (4 hours)

**Deliverable:** A new asset goes from concept generation to private YouTube upload through every gate without manual intervention except at the four HITL gates.

**Steps:**
1. Trigger trend scan (manual)
2. Generate 5 concepts via Claude
3. **Concept Gate:** approve one
4. Generate hook variants
5. Generate script
6. **Script Gate:** approve
7. Scene plan → generate all assets in parallel
8. Edit assembly
9. **Cut Gate:** approve
10. Generate 5 thumbnail candidates
11. **Thumbnail Gate:** pick one
12. Generate metadata
13. Publish as private to YouTube

**Done test:** The above runs end-to-end. Total wall-clock target ≤ 12 hours. Total operator review time ≤ 30 minutes.

**Phase 0 Sign-off:**
- [ ] End-to-end dry run successful
- [ ] Cost-per-asset measured (target ≤ ₹100 in MVP)
- [ ] Operator review time measured per gate
- [ ] DLQ empty; no stuck workers
- [ ] Backup restore-test passed
- [ ] No `latest` tags; no plaintext secrets; no skipped backups

**Phase 1 starts when this sign-off is green.**

---

## Time Budget — Total

| Day | Hours |
|-----|-------|
| 1 | 3 |
| 2 | 3 |
| 3 | 2 |
| 4 | 3 |
| 5 | 4 |
| 6 | 4 |
| 7 | 2 |
| 8 | 3 |
| 9 | 3 |
| 10 | 2 |
| 11 | 4 |
| 12 | 5 |
| 13 | 3 |
| 14 | 4 |
| **Total** | **45 hrs over 14 days** |

At 10-20 hrs/week, that's 2-4 weeks of real wall-clock. Plan for 3 weeks.

---

## Anti-Procrastination Rules

These exist because *strategic expansion before shipping* is the documented #1 risk on this project.

1. **No new strategic documents until Day 14 ships.** Not from you, not from me. Not "just a quick analysis." Not "one more vertical worth exploring."
2. **If a Day is blocked, escalate same-day.** Tell me; we debug. We don't reschedule.
3. **If 5 consecutive days slip, halt the build and run a retrospective.** Reasons matter; pattern matters more.
4. **Phase 1 cannot start until end-to-end dry run is green.** No exceptions.
5. **First real publish (non-private) lands by Phase 0 + 7 days.** That's the cut-over from Phase 0 to Phase 1.

---

## What's NOT in Phase 0

Things the architecture suite describes that are **deferred** to Phase 1+ — do not build these in the first 14 days:

- Hook scoring model (Phase 1 uses cold-start heuristics — see `COLD_START_SPEC.md`)
- Retention prediction (no data yet)
- Auto-Optimization Engine (no data yet)
- Temporal (n8n + in-house FSM is sufficient)
- Character LoRA training (one shared aesthetic style first)
- A/B testing infrastructure
- IG + TikTok integration
- Long-form compilations
- Multi-language variants
- Brand-deal pipeline tooling

Saying no to these in Phase 0 is how Phase 0 ships in 3 weeks instead of 3 months.

---

*Day 14 ends with a video on YouTube. That's the only Phase 0 success criterion that actually matters.*
