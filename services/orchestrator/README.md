# orchestrator

Aether's central FastAPI service: asset state machine, gate coordination, and event bus publisher.

## What it does (Day 5 scope)

- Owns the `assets` table state machine
- `POST /v1/assets`           — create asset in IDEA state
- `GET  /v1/assets/{id}`      — fetch asset
- `GET  /v1/assets`           — list (paginated)
- `POST /v1/assets/{id}/transitions` — advance state (validated against `state_machine.py`)
- `GET  /health`              — Postgres + Redis ping
- `GET  /metrics`             — Prometheus

## What it will do (Day 8+)

- Emit events to Redis Streams on every state transition (consumed by generation/editing/publishing services)
- Coordinate the four HITL gates (concept / script / cut / thumbnail)
- Surface stuck-asset SLA escalations
- Provide read paths for the dashboard

## Local dev

```
uv venv && uv pip install -e ".[dev]"
uvicorn orchestrator.app:app --reload --port 8000
```

## Run in Docker

```
docker build -t aether-orchestrator .
docker run --rm -p 8000:8000 --env-file ../../.env aether-orchestrator
```

In production, add the service block under `infra/docker/compose.prod.yml` and Caddy routes `api.<domain>` to `orchestrator:8000`.

## Quick smoke test

```
# create an asset
curl -X POST https://api.<domain>/v1/assets \
  -H "Content-Type: application/json" \
  -d '{"vertical":"satisfying_loop","title":"kinetic sand cut #1"}'

# fetch it
curl https://api.<domain>/v1/assets/<id>

# advance to concept_proposed (only valid first transition from idea)
curl -X POST https://api.<domain>/v1/assets/<id>/transitions \
  -H "Content-Type: application/json" \
  -d '{"target_state":"concept_proposed","triggered_by":"system"}'
```

## State machine

See `src/orchestrator/state_machine.py`. The DAG mirrors `specs/DATABASE_SCHEMA.sql` enum `asset_state_t`. Update both in lockstep.

## Adding routes

Subroute modules live in `src/orchestrator/routes/`. Register in `app.py`.

## Logging

Structured JSON to stdout; Promtail (in compose) ships to Loki.

## Owner

@puneeth
