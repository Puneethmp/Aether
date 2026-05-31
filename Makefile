# =============================================================================
# Aether — Makefile
# =============================================================================
# Common dev/ops commands. Run `make help` to see all targets.
# =============================================================================

.DEFAULT_GOAL := help
SHELL := /bin/bash

COMPOSE := docker compose -f infra/docker/compose.prod.yml
COMPOSE_DEV := docker compose -f infra/docker/compose.dev.yml
PG_USER ?= aether
PG_DB ?= aether

# Color helpers
B := \033[1;34m
G := \033[1;32m
R := \033[1;31m
N := \033[0m

# =============================================================================
.PHONY: help
help:  ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
	  awk 'BEGIN {FS = ":.*?## "} {printf "  $(B)%-20s$(N) %s\n", $$1, $$2}'

# =============================================================================
# First-time setup
# =============================================================================
.PHONY: env
env:  ## Create .env from .env.example (refuses to overwrite)
	@if [[ -f .env ]]; then echo "$(R).env already exists — refusing to overwrite.$(N)"; exit 1; fi
	@cp .env.example .env
	@chmod 600 .env
	@echo "$(G).env created. Edit it and fill in __SET_ME__ values.$(N)"
	@echo "  Tip: openssl rand -hex 24"

.PHONY: secrets
secrets:  ## Generate sample secret values (for filling .env)
	@echo "POSTGRES_PASSWORD=$$(openssl rand -hex 24)"
	@echo "REDIS_PASSWORD=$$(openssl rand -hex 24)"
	@echo "QDRANT_API_KEY=$$(openssl rand -hex 32)"
	@echo "N8N_ENCRYPTION_KEY=$$(openssl rand -hex 32)"
	@echo "N8N_PASSWORD=$$(openssl rand -hex 16)"
	@echo "GRAFANA_PASSWORD=$$(openssl rand -hex 16)"

# =============================================================================
# Compose lifecycle
# =============================================================================
.PHONY: up
up:  ## Bring up the production stack
	$(COMPOSE) up -d
	@echo "$(G)Stack up. Check 'make ps' and 'make logs'.$(N)"

.PHONY: down
down:  ## Stop the stack (data preserved)
	$(COMPOSE) down

.PHONY: restart
restart:  ## Restart all services
	$(COMPOSE) restart

.PHONY: ps
ps:  ## Show service status
	$(COMPOSE) ps

.PHONY: logs
logs:  ## Tail logs from all services (Ctrl-C to exit)
	$(COMPOSE) logs -f --tail=200

.PHONY: logs-postgres logs-redis logs-caddy logs-n8n
logs-postgres:  ## Tail Postgres logs
	$(COMPOSE) logs -f postgres
logs-redis:  ## Tail Redis logs
	$(COMPOSE) logs -f redis
logs-caddy:  ## Tail Caddy logs
	$(COMPOSE) logs -f caddy
logs-n8n:  ## Tail n8n logs
	$(COMPOSE) logs -f n8n

# =============================================================================
# Database
# =============================================================================
.PHONY: db-migrate
db-migrate:  ## Apply the schema (Day 2)
	@if [[ ! -f specs/DATABASE_SCHEMA.sql ]]; then echo "$(R)specs/DATABASE_SCHEMA.sql missing$(N)"; exit 1; fi
	cat specs/DATABASE_SCHEMA.sql | $(COMPOSE) exec -T postgres psql -U $(PG_USER) -d $(PG_DB)
	@echo "$(G)Schema applied.$(N)"

.PHONY: db-psql
db-psql:  ## Open a psql shell
	$(COMPOSE) exec postgres psql -U $(PG_USER) -d $(PG_DB)

.PHONY: db-dump
db-dump:  ## Dump the database to ~/aether/backups/
	@mkdir -p ~/aether/backups
	@TS=$$(date +%Y%m%d_%H%M%S); \
	$(COMPOSE) exec -T postgres pg_dump -U $(PG_USER) -d $(PG_DB) -Fc > ~/aether/backups/aether_$$TS.dump; \
	echo "$(G)Backup: ~/aether/backups/aether_$$TS.dump$(N)"

# =============================================================================
# Redis
# =============================================================================
.PHONY: redis-cli
redis-cli:  ## Open redis-cli
	$(COMPOSE) exec redis sh -c 'redis-cli -a $$REDIS_PASSWORD'

# =============================================================================
# Health checks
# =============================================================================
.PHONY: health
health:  ## Quick health snapshot
	@echo "$(B)== Service status ==$(N)"
	@$(COMPOSE) ps
	@echo ""
	@echo "$(B)== Postgres ==$(N)"
	@$(COMPOSE) exec -T postgres pg_isready -U $(PG_USER) -d $(PG_DB) || true
	@echo ""
	@echo "$(B)== Redis ==$(N)"
	@$(COMPOSE) exec -T redis sh -c 'redis-cli -a $$REDIS_PASSWORD ping' || true
	@echo ""
	@echo "$(B)== Qdrant ==$(N)"
	@curl -sS http://localhost/healthz || echo "(routed through Caddy; not directly exposed)"

# =============================================================================
# Phase 0 checkpoints — Day 7 audit
# =============================================================================
.PHONY: day7-audit
day7-audit:  ## Phase 0 Day 7 SHIP CHECK audit
	@echo "$(B)== Phase 0 Day 7 audit ==$(N)"
	@echo ""
	@printf "Hetzner box uptime:       "; uptime | sed 's/.*up //;s/,.*//'
	@printf "Postgres up:              "; $(COMPOSE) exec -T postgres pg_isready -U $(PG_USER) -d $(PG_DB) > /dev/null && echo "$(G)yes$(N)" || echo "$(R)no$(N)"
	@printf "Redis up:                 "; $(COMPOSE) exec -T redis sh -c 'redis-cli -a $$REDIS_PASSWORD ping' > /dev/null 2>&1 && echo "$(G)yes$(N)" || echo "$(R)no$(N)"
	@printf "Caddy up:                 "; $(COMPOSE) ps caddy | grep -q "Up" && echo "$(G)yes$(N)" || echo "$(R)no$(N)"
	@printf "n8n up:                   "; $(COMPOSE) ps n8n   | grep -q "Up" && echo "$(G)yes$(N)" || echo "$(R)no$(N)"
	@printf "Schema applied (assets):  "; $(COMPOSE) exec -T postgres psql -U $(PG_USER) -d $(PG_DB) -tAc "select count(*) from assets" > /dev/null 2>&1 && echo "$(G)yes$(N)" || echo "$(R)no — run 'make db-migrate'$(N)"
	@printf "UFW enabled:              "; sudo ufw status | grep -q "Status: active" && echo "$(G)yes$(N)" || echo "$(R)no$(N)"
	@printf ".env permissions 600:     "; [[ "$$(stat -c %a .env 2>/dev/null)" == "600" ]] && echo "$(G)yes$(N)" || echo "$(R)no$(N)"
	@echo ""
	@echo "If anything is $(R)red$(N), do not start Day 8 — fix first."

# =============================================================================
# LOCAL DEVELOPMENT (Docker Desktop on your laptop)
# =============================================================================
.PHONY: dev
dev:  ## [LOCAL] Bring up the dev stack on localhost
	$(COMPOSE_DEV) up -d
	@echo "$(G)Local stack up.$(N)"
	@echo "  n8n:        http://localhost:5678"
	@echo "  Grafana:    http://localhost:3000"
	@echo "  Qdrant:     http://localhost:6333/dashboard"
	@echo "  Prometheus: http://localhost:9090"
	@echo "  Orchestrator API:  http://localhost:8000/docs"
	@echo "  Postgres:   localhost:5432  (user: aether)"
	@echo "  Redis:      localhost:6379"

.PHONY: dev-down
dev-down:  ## [LOCAL] Stop the dev stack (data preserved)
	$(COMPOSE_DEV) down

.PHONY: dev-restart
dev-restart:  ## [LOCAL] Restart dev services
	$(COMPOSE_DEV) restart

.PHONY: dev-ps
dev-ps:  ## [LOCAL] Show dev service status
	$(COMPOSE_DEV) ps

.PHONY: dev-logs
dev-logs:  ## [LOCAL] Tail dev stack logs
	$(COMPOSE_DEV) logs -f --tail=200

.PHONY: dev-migrate
dev-migrate:  ## [LOCAL] Apply schema to local Postgres
	@if [[ ! -f specs/DATABASE_SCHEMA.sql ]]; then echo "$(R)specs/DATABASE_SCHEMA.sql missing$(N)"; exit 1; fi
	cat specs/DATABASE_SCHEMA.sql | $(COMPOSE_DEV) exec -T postgres psql -U $(PG_USER) -d $(PG_DB)
	@echo "$(G)Schema applied (local).$(N)"

.PHONY: dev-psql
dev-psql:  ## [LOCAL] Open psql shell to local Postgres
	$(COMPOSE_DEV) exec postgres psql -U $(PG_USER) -d $(PG_DB)

.PHONY: dev-redis
dev-redis:  ## [LOCAL] Open redis-cli to local Redis
	$(COMPOSE_DEV) exec redis sh -c 'redis-cli -a $$REDIS_PASSWORD'

.PHONY: dev-health
dev-health:  ## [LOCAL] Quick health snapshot of the dev stack
	@echo "$(B)== Service status ==$(N)"
	@$(COMPOSE_DEV) ps
	@echo ""
	@echo "$(B)== Postgres ==$(N)"
	@$(COMPOSE_DEV) exec -T postgres pg_isready -U $(PG_USER) -d $(PG_DB) || true
	@echo ""
	@echo "$(B)== Redis ==$(N)"
	@$(COMPOSE_DEV) exec -T redis sh -c 'redis-cli -a $$REDIS_PASSWORD ping' || true
	@echo ""
	@echo "$(B)== Qdrant ==$(N)"
	@curl -sS http://localhost:6333/healthz || echo "(start the stack first)"
	@echo ""
	@echo "$(B)== n8n ==$(N)"
	@curl -sS -o /dev/null -w "HTTP %{http_code}\n" http://localhost:5678/ || echo "(start the stack first)"

.PHONY: day1-audit
day1-audit:  ## [LOCAL] Phase 0 Day 1 (laptop-mode) ship check
	@echo "$(B)== Phase 0 Day 1 (laptop-mode) audit ==$(N)"
	@echo ""
	@printf "Docker running:           "; docker info > /dev/null 2>&1 && echo "$(G)yes$(N)" || echo "$(R)no$(N)"
	@printf "Postgres up:              "; $(COMPOSE_DEV) exec -T postgres pg_isready -U $(PG_USER) -d $(PG_DB) > /dev/null 2>&1 && echo "$(G)yes$(N)" || echo "$(R)no$(N)"
	@printf "Redis up:                 "; $(COMPOSE_DEV) exec -T redis sh -c 'redis-cli -a $$REDIS_PASSWORD ping' > /dev/null 2>&1 && echo "$(G)yes$(N)" || echo "$(R)no$(N)"
	@printf "Qdrant up:                "; curl -sS http://localhost:6333/healthz > /dev/null 2>&1 && echo "$(G)yes$(N)" || echo "$(R)no$(N)"
	@printf "n8n up:                   "; curl -sS http://localhost:5678 > /dev/null 2>&1 && echo "$(G)yes$(N)" || echo "$(R)no$(N)"
	@printf "Grafana up:               "; curl -sS http://localhost:3000 > /dev/null 2>&1 && echo "$(G)yes$(N)" || echo "$(R)no$(N)"
	@printf "Orchestrator healthy:     "; curl -sS http://localhost:8000/health > /dev/null 2>&1 && echo "$(G)yes$(N)" || echo "$(R)no$(N)"
	@printf "Schema applied (assets):  "; $(COMPOSE_DEV) exec -T postgres psql -U $(PG_USER) -d $(PG_DB) -tAc "select count(*) from assets" > /dev/null 2>&1 && echo "$(G)yes$(N)" || echo "$(R)no — auto-applies on first boot; else run 'make dev-migrate'$(N)"
	@echo ""
	@echo "If anything is $(R)red$(N), fix it before Day 2."

# =============================================================================
# Orchestrator service (FastAPI)
# =============================================================================
ORCH := services/orchestrator

.PHONY: verify
verify:  ## Run the orchestrator quality gate (lint + format + types + tests)
	@echo "$(B)== ruff (lint) ==$(N)"
	cd $(ORCH) && ruff check .
	@echo "$(B)== ruff (format check) ==$(N)"
	cd $(ORCH) && ruff format --check .
	@echo "$(B)== mypy (strict) ==$(N)"
	cd $(ORCH) && mypy src
	@echo "$(B)== pytest ==$(N)"
	cd $(ORCH) && pytest -q
	@echo "$(G)verify: all checks passed.$(N)"

.PHONY: lantern-verify
lantern-verify:  ## Run the lantern quality gate (lint + types + tests)
	@echo "$(B)== ruff (lint) ==$(N)"
	cd tools/lantern && ruff check .
	@echo "$(B)== ruff (format check) ==$(N)"
	cd tools/lantern && ruff format --check .
	@echo "$(B)== mypy (strict) ==$(N)"
	cd tools/lantern && mypy src
	@echo "$(B)== pytest ==$(N)"
	cd tools/lantern && pytest -q
	@echo "$(G)lantern-verify: all checks passed.$(N)"

.PHONY: verify-db
verify-db:  ## Run verify PLUS the DB-backed integration tests (needs Postgres env)
	cd $(ORCH) && ruff check . && ruff format --check . && mypy src
	cd $(ORCH) && RUN_DB_TESTS=1 pytest -q
	@echo "$(G)verify-db: all checks (incl. integration) passed.$(N)"

.PHONY: orch-logs
orch-logs:  ## [LOCAL] Tail orchestrator logs
	$(COMPOSE_DEV) logs -f --tail=200 orchestrator

.PHONY: orch-smoke
orch-smoke:  ## [LOCAL] Hit the orchestrator API to prove it works
	@echo "$(B)== /health ==$(N)"; curl -sS http://localhost:8000/health; echo ""
	@echo "$(B)== create asset ==$(N)"; \
	  curl -sS -X POST http://localhost:8000/v1/assets \
	    -H 'content-type: application/json' \
	    -d '{"vertical":"satisfying_loop","title":"smoke test"}'; echo ""
	@echo "$(B)Open the interactive API docs:$(N) http://localhost:8000/docs"

# =============================================================================
# Cleanup
# =============================================================================
.PHONY: nuke
nuke:  ## DANGER: stop PROD stack + delete all volumes (data loss!)
	@read -p "Type 'NUKE AETHER' to confirm: " ans && [[ "$$ans" == "NUKE AETHER" ]] || (echo "Aborted." && exit 1)
	$(COMPOSE) down -v
	@echo "$(R)Stack down + volumes deleted.$(N)"

.PHONY: dev-nuke
dev-nuke:  ## DANGER: stop LOCAL dev stack + delete all volumes (data loss!)
	@read -p "Type 'NUKE DEV' to confirm: " ans && [[ "$$ans" == "NUKE DEV" ]] || (echo "Aborted." && exit 1)
	$(COMPOSE_DEV) down -v
	@echo "$(R)Dev stack down + volumes deleted.$(N)"
