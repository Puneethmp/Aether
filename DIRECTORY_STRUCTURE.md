# Aether — Directory Structure

> Production-grade monorepo layout. Turborepo + pnpm workspaces. Every file path is intentional; no junk drawer.

---

## 1. Top-Level Tree

```
aether/
├── apps/                          # User-facing apps
│   ├── dashboard/                 # Next.js operator control panel
│   └── internal-docs/             # Astro docs site (optional, Phase 2)
│
├── services/                      # Deployable backend services (one container each)
│   ├── orchestrator/              # FastAPI: state machine + event bus
│   ├── intelligence/              # Trend + hook + retention + analytics
│   ├── generation/                # Script, scene, image, video, voice workers
│   ├── editing/                   # Remotion + FFmpeg edit assembler
│   ├── publishing/                # Multi-platform publisher
│   ├── analytics/                 # Metrics ingestion + transformation
│   └── api-gateway/               # Public HTTPS entry; Caddy config + auth shim
│
├── packages/                      # Shared libraries (no runtime services)
│   ├── shared/                    # Pydantic + TS shared types, events, errors
│   ├── prompts/                   # Versioned prompt library (Markdown + YAML)
│   ├── brand/                     # Design tokens, color, typography, edit templates
│   ├── characters/                # Character registry, voice library, LoRA refs
│   ├── eval/                      # Eval harness + regression test datasets
│   └── ui-kit/                    # Shared React components for dashboard
│
├── workflows/                     # Orchestration assets
│   ├── n8n/                       # Exported n8n flows (git-tracked JSON)
│   └── temporal/                  # Temporal workflow definitions (Phase 2+)
│
├── agents/                        # AI agents (stateful workers with prompts + tools)
│   ├── trend-scout/
│   ├── ideation/
│   ├── script-qa/
│   ├── scene-critic/
│   └── retention-analyst/
│
├── infra/                         # Infrastructure as code + deployment
│   ├── docker/                    # Dockerfiles per service + compose for MVP
│   │   ├── compose.dev.yml
│   │   ├── compose.staging.yml
│   │   └── compose.prod.yml
│   ├── k8s/                       # Phase 3+ Kubernetes manifests
│   ├── terraform/                 # Phase 3+ cloud provisioning
│   ├── caddy/                     # Reverse proxy config
│   └── grafana/                   # Dashboards as code
│
├── data/                          # Local + seed data
│   ├── raw/                       # .gitignore — local-only scratch
│   ├── processed/                 # .gitignore — local-only scratch
│   ├── seeds/                     # Tracked — seed data for DB
│   └── eval/                      # Tracked — eval datasets
│
├── models/                        # Model artifacts
│   ├── loras/                     # Character LoRAs (git-lfs)
│   ├── classifiers/               # Vision QA models (git-lfs)
│   └── cache/                     # .gitignore — local cache only
│
├── docs/                          # All written documentation
│   ├── adr/                       # Architecture decision records
│   ├── runbooks/                  # Incident + ops runbooks
│   ├── specs/                     # Workflow + module specs
│   ├── prompts-changelog/         # Prompt version history
│   └── playbooks/                 # Operator playbooks (gate-review, etc.)
│
├── scripts/                       # Developer + ops scripts
│   ├── deploy/
│   ├── migrations/
│   ├── one-offs/
│   └── dev/
│
├── tests/                         # Cross-cutting integration + e2e tests
│   ├── e2e/
│   └── integration/
│
├── .github/                       # GitHub Actions + issue templates
│   ├── workflows/
│   ├── ISSUE_TEMPLATE/
│   └── PULL_REQUEST_TEMPLATE.md
│
├── .vscode/                       # Editor config
├── .env.example                   # Documented env vars; never .env tracked
├── pnpm-workspace.yaml
├── turbo.json
├── pyproject.toml                 # Workspace-level Python config (uv)
├── Makefile                       # Common dev tasks
├── README.md
├── CLAUDE.md
├── FINAL_DECISION.md
├── SYSTEM_BLUEPRINT.md
├── TECH_STACK.md
├── CONTENT_STRATEGY_ENGINE.md
├── AUTOMATION_BLUEPRINT.md
├── IMPLEMENTATION_ROADMAP.md
└── AI_TOOLS.md
```

---

## 2. Service Internals (Template)

Every service follows the same shape so context-switching is cheap.

```
services/<name>/
├── pyproject.toml                 # Independent deps via uv
├── Dockerfile
├── README.md                      # What this service does
├── src/
│   └── <name>/
│       ├── __init__.py
│       ├── app.py                 # FastAPI entrypoint (if HTTP)
│       ├── worker.py              # Celery worker entrypoint (if queue worker)
│       ├── config.py              # pydantic-settings
│       ├── routes/                # HTTP routes (if any)
│       ├── tasks/                 # Celery tasks
│       ├── core/                  # Business logic (no framework dependencies)
│       ├── adapters/              # External integrations (LLM, video gen, storage)
│       ├── models/                # Pydantic models + SQLAlchemy entities
│       ├── events.py              # Event publishers
│       └── logger.py
├── tests/
│   ├── unit/
│   └── integration/
└── runbook.md                     # Symlink or copy of docs/runbooks/<name>.md
```

---

## 3. `services/orchestrator/` (anchor service)

The asset state machine lives here. All other services subscribe to its events.

```
services/orchestrator/
├── src/orchestrator/
│   ├── app.py                     # FastAPI HTTP
│   ├── state_machine.py           # Asset FSM definition
│   ├── routes/
│   │   ├── assets.py              # CRUD + state transitions
│   │   ├── gates.py               # Operator gate endpoints
│   │   └── webhooks.py            # Inbound webhooks (platform analytics)
│   ├── events/
│   │   ├── publisher.py
│   │   └── schemas.py             # Pydantic event contracts
│   ├── core/
│   │   ├── transitions.py
│   │   ├── policies.py            # SLA, retry, escalation
│   │   └── invariants.py          # State-machine invariants
│   └── models/
│       └── asset.py
```

---

## 4. `services/generation/` (the heaviest service)

```
services/generation/
├── src/generation/
│   ├── worker.py                  # Celery worker
│   ├── tasks/
│   │   ├── script.py
│   │   ├── scene_plan.py
│   │   ├── image.py
│   │   ├── video.py
│   │   ├── voice.py
│   │   └── batch.py               # Batch variation jobs
│   ├── adapters/
│   │   ├── claude.py
│   │   ├── openai.py
│   │   ├── veo.py
│   │   ├── kling.py
│   │   ├── runway.py
│   │   ├── pika.py
│   │   ├── flux.py
│   │   ├── elevenlabs.py
│   │   └── replicate.py           # Generic Replicate dispatcher
│   ├── core/
│   │   ├── router.py              # Picks model per shot
│   │   ├── cache.py               # Content-hash cache
│   │   ├── cost.py                # Cost tracking on every call
│   │   └── identity.py            # Character prompt injection
│   └── prompts.py                 # Loads from packages/prompts
```

---

## 5. `services/intelligence/`

```
services/intelligence/
├── src/intelligence/
│   ├── worker.py
│   ├── engines/
│   │   ├── trend.py
│   │   ├── viral_signal.py
│   │   ├── hook.py
│   │   ├── retention.py
│   │   ├── analytics.py
│   │   ├── recommendation.py
│   │   └── auto_optimization.py
│   ├── scoring/
│   │   ├── hook_model.py
│   │   ├── ctr_model.py
│   │   └── retention_predictor.py
│   ├── data_sources/
│   │   ├── youtube.py
│   │   ├── tiktok.py
│   │   ├── instagram.py
│   │   ├── reddit.py
│   │   └── trends.py
│   └── core/
│       └── embedding.py
```

---

## 6. `services/editing/`

```
services/editing/
├── src/editing/
│   ├── worker.py
│   ├── remotion/                  # Mounts packages/brand/edit-templates
│   ├── pipelines/
│   │   ├── assemble.py
│   │   ├── subtitle.py
│   │   ├── loudness.py
│   │   └── thumbnail_frame.py
│   ├── ffmpeg/
│   │   ├── filters.py
│   │   └── operations.py
│   └── core/
│       └── qc.py                  # Quality-control checks before approval
```

---

## 7. `services/publishing/`

```
services/publishing/
├── src/publishing/
│   ├── worker.py
│   ├── platforms/
│   │   ├── youtube.py
│   │   ├── instagram.py
│   │   └── tiktok.py
│   ├── scheduler.py
│   └── core/
│       └── metadata.py
```

---

## 8. `apps/dashboard/`

```
apps/dashboard/
├── app/                           # Next.js App Router
│   ├── (auth)/
│   ├── (gates)/
│   │   ├── concepts/
│   │   ├── scripts/
│   │   ├── cuts/
│   │   └── thumbnails/
│   ├── analytics/
│   ├── library/                   # Browse published assets
│   ├── settings/
│   └── api/                       # Server actions / thin BFF
├── components/
│   ├── gate-shell/
│   ├── playback/
│   └── analytics/
├── lib/
│   ├── api-client.ts
│   ├── hooks/
│   └── stores/
├── styles/
└── public/
```

---

## 9. `packages/prompts/` — Versioned Prompt Library

```
packages/prompts/
├── pyproject.toml                 # Python loader
├── package.json                   # TS loader
├── src/
│   ├── loader.py
│   ├── loader.ts
│   └── registry.py
└── library/
    ├── hooks/
    │   ├── satisfying_loop_v0_4.md
    │   ├── cute_animal_v0_3.md
    │   └── ...
    ├── scripts/
    │   ├── satisfying_loop_v0_2.md
    │   ├── what_if_v0_1.md
    │   └── ...
    ├── scenes/
    ├── thumbnails/
    └── meta/
```

Each prompt file:
```markdown
---
name: hook_satisfying_loop
version: 0.4.0
model: claude-3-5-sonnet-20250929
temperature: 0.85
max_tokens: 1500
evaluated_at: 2026-05-12
eval_dataset: satisfying_loop_hooks_v3
---
# Prompt body...
```

---

## 10. `packages/characters/`

```
packages/characters/
├── characters.yaml                # Registry: id → name, vertical, loRA path
├── voices.yaml                    # Voice library per vertical
├── references/                    # Reference images per character
│   └── <character-id>/
│       ├── front.png
│       ├── side.png
│       └── full-body.png
└── style-guides/
    ├── satisfying-loop.md
    ├── cute-animal.md
    └── ...
```

---

## 11. `packages/brand/`

```
packages/brand/
├── tokens.json                    # Design tokens (color, type, spacing)
├── motion-sting/
│   ├── intro.mov                  # 1.5s open
│   └── outro.mov                  # 0.8s close
├── edit-templates/                # Remotion components per vertical
│   ├── satisfying-loop/
│   ├── cute-animal/
│   ├── miniature-world/
│   └── ...
└── logo/
    ├── primary.svg
    └── variants/
```

---

## 12. `agents/`

Each agent:
```
agents/<name>/
├── pyproject.toml
├── README.md                      # What this agent decides
├── src/<name>/
│   ├── agent.py                   # Entrypoint (callable)
│   ├── tools.py                   # Tool registry
│   ├── prompt.md → symlink to packages/prompts/agents/<name>.md
│   └── schemas.py                 # Pydantic I/O contracts
└── tests/
    └── eval_cases.yaml
```

---

## 13. `infra/`

```
infra/
├── docker/
│   ├── compose.dev.yml
│   ├── compose.staging.yml
│   ├── compose.prod.yml
│   └── service-<name>/Dockerfile  # Per service
├── k8s/                           # Phase 3+ only
│   └── manifests/
├── terraform/                     # Phase 3+
│   └── modules/
├── caddy/
│   └── Caddyfile
├── grafana/
│   ├── dashboards/
│   │   ├── overview.json
│   │   ├── module-<name>.json
│   │   └── vertical-<name>.json
│   └── provisioning/
└── prometheus/
    └── prometheus.yml
```

---

## 14. `docs/`

```
docs/
├── adr/
│   ├── 0001-monorepo-turborepo.md
│   ├── 0002-claude-as-primary-llm.md
│   ├── 0003-remotion-over-premiere-automation.md
│   └── ...
├── runbooks/
│   ├── orchestrator.md
│   ├── generation.md
│   ├── publishing.md
│   ├── secrets.md
│   └── ...
├── specs/
│   ├── asset-lifecycle.md
│   ├── hook-engine.md
│   └── ...
├── playbooks/
│   ├── concept-gate-review.md
│   ├── cut-gate-review.md
│   └── ...
└── prompts-changelog/
    └── CHANGELOG.md
```

---

## 15. Configuration Management

- **Per-service config:** `services/<name>/config/` containing environment-specific overrides
- **Workspace config:** Top-level `.env.example` documents *every* env var the system reads
- **Secrets:** Never in `.env` — use `op` (1Password CLI) or `direnv` + Hashicorp Vault in Phase 3
- **Feature flags:** `packages/shared/flags.py` reads from Postgres `feature_flags` table

---

## 16. Docker Structure

```
infra/docker/
├── compose.dev.yml                # Single Compose for local dev
├── compose.prod.yml               # Production Compose (MVP deployment)
├── compose.staging.yml            # Staging
└── overrides/
    ├── compose.test.yml           # Test fixtures (Postgres test schema)
    └── compose.gpu.yml            # When testing locally with GPU
```

Each service has its own `Dockerfile` in `services/<name>/Dockerfile`, multi-stage:
1. `builder` — install deps, run `pyinstall` or `pnpm build`
2. `runtime` — copy artifacts, non-root user, healthcheck

---

## 17. Top-Level `Makefile`

```makefile
.PHONY: setup dev verify test lint typecheck build deploy migrate seed

setup:        ## First-time local setup
        uv sync
        pnpm install
        docker compose -f infra/docker/compose.dev.yml up -d postgres redis

dev:          ## Run all services locally
        docker compose -f infra/docker/compose.dev.yml up

verify:       ## Run on every commit
        $(MAKE) lint typecheck test

lint:
        uv run ruff check .
        pnpm lint

typecheck:
        uv run mypy services packages
        pnpm typecheck

test:
        uv run pytest
        pnpm test

build:
        docker compose -f infra/docker/compose.prod.yml build

deploy:
        ./scripts/deploy/prod.sh

migrate:
        uv run alembic upgrade head

seed:
        uv run python scripts/dev/seed.py
```

---

## 18. `.github/`

```
.github/
├── workflows/
│   ├── ci.yml                     # PR validation
│   ├── deploy-staging.yml         # On merge to main
│   ├── eval-prompts.yml           # Weekly prompt regression
│   └── cost-report.yml            # Weekly cost summary issue
├── ISSUE_TEMPLATE/
│   ├── bug.md
│   ├── feature.md
│   └── adr.md
└── PULL_REQUEST_TEMPLATE.md
```

---

## 19. Boundary Rules

- **Apps depend on packages.** Never on services.
- **Services depend on packages.** Never on other services' source.
- **Services communicate via events / HTTP / queues.** Never via shared code.
- **Packages depend on packages.** No circular dependencies.
- **Tests depend on anything they need.**

Enforcement: `turbo` task graph + `import-linter` (Python) checks in CI.

---

## 20. What Lives Outside the Repo

- Generated media assets (S3)
- Postgres data (managed Postgres)
- LoRA training checkpoints (S3, only finals in git-lfs)
- Operator notes (Notion / Obsidian — not source-of-truth, just scratch)
- Long-tail experimentation notebooks (separate `aether-research` repo, Phase 2)

---

*The structure is a contract. Violations are caught in CI, not in review.*
