# Day 1 Actions (Laptop-First) — Do These in the Next 2-3 Hours

> Today is Day 1. You will end the day with the Aether infrastructure running on **your laptop** via Docker Desktop. No server, no public IP, no DNS, no credit card. Just `localhost` and `docker compose up`.
>
> The server question gets deferred to Day 13-14. By then you'll have seen the whole pipeline work locally and you'll know exactly what to provision.

---

## What you'll have when Day 1 is done

- Docker Desktop running on your Windows machine
- Aether code in a clean, non-OneDrive folder
- A live local Postgres + Redis + Qdrant + n8n + Grafana + Prometheus stack
- The Aether database schema applied
- n8n reachable at `http://localhost:5678` in your browser
- Grafana reachable at `http://localhost:3000`

You've installed nothing on a server. You've paid nothing. You can stop the whole stack with one command, restart it with one command.

---

## Step 0 — Move the Aether folder OUT of OneDrive (5 min)

OneDrive + Docker volumes is a known pain (file locks, sync conflicts, weird "file not found" errors when containers try to write to mounted folders). Move the code somewhere stable.

Open PowerShell:

```powershell
# Create a code directory outside OneDrive
mkdir C:\dev -ErrorAction SilentlyContinue
cd C:\dev

# Move Aether (this is the destination going forward)
robocopy "C:\Users\udaym\OneDrive\Desktop\Aether" "C:\dev\aether" /E /MOVE

# Confirm
ls C:\dev\aether
```

From now on, **the canonical Aether folder is `C:\dev\aether`**. Don't put anything in OneDrive\Desktop\Aether anymore. If you want OneDrive backup of your code, use Git instead (a private GitHub repo).

---

## Step 1 — Install Docker Desktop (15 min, one-time)

If you already have Docker Desktop installed and working, skip to Step 2.

1. Download from **docs.docker.com/desktop/install/windows-install/**
2. Run the installer. Accept defaults. When prompted: enable **WSL 2 backend** (faster than Hyper-V).
3. Restart Windows when asked.
4. Launch Docker Desktop. Wait for the whale icon in the system tray to stop animating.
5. Verify in PowerShell:

```powershell
docker --version
docker compose version
```

Both should print versions. If they error: Docker Desktop isn't fully started yet; give it 60 more seconds.

**Allocate resources to Docker Desktop:** open Docker Desktop → Settings → Resources. Give it:
- Memory: at least **4 GB** (8 GB if you have 16+ GB total)
- CPUs: at least **2** (4 if you have 8+ cores)
- Disk: at least **40 GB**

Apply & Restart.

---

## Step 2 — Generate secrets and create .env (5 min)

```powershell
cd C:\dev\aether
```

Generate random passwords. If Git for Windows is installed, OpenSSL is available:

```powershell
openssl rand -hex 24
# Run 4-5 times to get values for POSTGRES_PASSWORD, REDIS_PASSWORD, etc.
```

If OpenSSL isn't available, use PowerShell:

```powershell
function New-Secret { -join ((1..48) | ForEach-Object { '0123456789abcdef'[(Get-Random -Max 16)] }) }
New-Secret  # run 4-5 times
```

Now copy `.env.example` to `.env` and fill it in:

```powershell
copy .env.example .env
notepad .env
```

In `.env`, fill in these required values:

```
POSTGRES_PASSWORD=<random hex 48 chars>
REDIS_PASSWORD=<random hex 48 chars>
QDRANT_API_KEY=<random hex 64 chars>
N8N_USER=puneeth
N8N_PASSWORD=<pick a memorable one, ~16 chars>
N8N_ENCRYPTION_KEY=<random hex 64 chars>
GRAFANA_USER=aether
GRAFANA_PASSWORD=<pick a memorable one>
AETHER_DATA_DIR=C:/dev/aether/data
```

Leave the AI provider keys (`ANTHROPIC_API_KEY` etc.) blank for now — those come in Days 8-13. Leave domain-related variables blank too — local dev doesn't need them.

Save and close Notepad.

---

## Step 3 — Bring up the local stack (5 min)

The folder includes both `compose.prod.yml` (for server deploy later) and `compose.dev.yml` (for laptop dev — exposes ports to localhost, drops Caddy, drops domain dependencies).

```powershell
cd C:\dev\aether
docker compose -f infra/docker/compose.dev.yml up -d
```

This will:
- Download container images (~2-3 GB first time, slower on first run)
- Start Postgres, Redis, Qdrant, n8n, Grafana, Prometheus
- Mount data volumes under `C:\dev\aether\data\`

Wait for all containers to report "running":

```powershell
docker compose -f infra/docker/compose.dev.yml ps
```

You should see 6 services with "Up" status.

---

## Step 4 — Apply the database schema (2 min)

```powershell
# From C:\dev\aether
Get-Content specs\DATABASE_SCHEMA.sql | docker compose -f infra/docker/compose.dev.yml exec -T postgres psql -U aether -d aether
```

You should see a series of `CREATE TABLE`, `CREATE INDEX`, `INSERT 0 1` messages. If you see errors that aren't "type already exists" (which is fine on re-runs), paste them to me.

Verify the schema is applied:

```powershell
docker compose -f infra/docker/compose.dev.yml exec postgres psql -U aether -d aether -c "select count(*) from assets;"
# Should return: 0
```

---

## Step 5 — Open n8n in your browser (3 min)

Visit: **http://localhost:5678**

You'll see the n8n login. Username: `puneeth`. Password: whatever you set as `N8N_PASSWORD` in `.env`.

Once logged in, n8n is empty. That's expected. We add workflows in Days 8+.

---

## Step 6 — Open Grafana in your browser (3 min)

Visit: **http://localhost:3000**

Username: `aether`. Password: whatever you set as `GRAFANA_PASSWORD`.

Grafana is also empty. Dashboards get added in Day 7.

---

## Step 7 — Day 1 verification (2 min)

Run the final health check:

```powershell
cd C:\dev\aether

# All services up?
docker compose -f infra/docker/compose.dev.yml ps

# Postgres responds?
docker compose -f infra/docker/compose.dev.yml exec postgres pg_isready -U aether -d aether

# Redis responds? (replace YOUR_REDIS_PASSWORD with the value from .env)
docker compose -f infra/docker/compose.dev.yml exec redis sh -c "redis-cli -a YOUR_REDIS_PASSWORD ping"

# Qdrant responds?
curl http://localhost:6333/healthz

# n8n responds?
curl http://localhost:5678
```

If all five return success, **Day 1 is done**.

---

## Stop / start the stack

```powershell
# Stop (data preserved)
docker compose -f infra/docker/compose.dev.yml down

# Start again later
docker compose -f infra/docker/compose.dev.yml up -d
```

Closing your laptop lid is also fine — when you reopen, the containers resume from where they were (assuming Docker Desktop is set to start on login).

---

## When Day 1 is done

Reply back with: **"Day 1 done. Stack is up on localhost."** (or the specific error if you hit one).

I'll then:
1. Mark Day 1 complete + Day 2 in-progress
2. Move on to Day 3 prep (Day 2's schema work is already done as part of Day 1 here)
3. Day 5 onward: I write more code; you keep developing locally

You stay on your laptop through **Day 12**. At Day 13 (YouTube channel + first private upload), we'll decide on the server. By then you'll know exactly what RAM/disk you need and you'll have seen the full pipeline work locally.

---

## What changes when you eventually move to a server

Almost nothing in the application code. The migration is:

1. Provision the server (Contabo CX22, share your existing Contabo, or whatever you pick)
2. `git push` your local repo to GitHub
3. SSH into the server, `git clone`
4. Run `bootstrap.sh` (the original Day 1 script, still in `scripts/deploy/`)
5. `make up` (which uses `compose.prod.yml` — the server version with Caddy + HTTPS + public domains)
6. Restore your local database with `pg_dump` → `pg_restore`

Total migration time: ~1 hour, end-to-end.

---

## Troubleshooting quick reference

| Symptom | Fix |
|---------|-----|
| `docker compose up` errors with "no such file or directory" on `.env` | You ran the command from outside `C:\dev\aether`. `cd` in first. |
| Containers start but immediately exit | `docker compose -f infra/docker/compose.dev.yml logs <service>` to see why. Most common: `.env` has unfilled `__SET_ME__` values. |
| Ports already in use (5432, 6379, 3000, etc.) | You have something else running on that port. Either stop it, or edit `compose.dev.yml` to map to different host ports (e.g., `5433:5432`). |
| `localhost:5678` doesn't load | Wait 30s — n8n takes longer to start than the others. Then check `docker compose -f infra/docker/compose.dev.yml logs n8n`. |
| Docker Desktop won't start on Windows | WSL 2 not installed: open PowerShell as admin, run `wsl --install`, restart. |
| Schema apply errors | Check Postgres is healthy first. If yes, paste the SQL error to me. |

---

*One folder. One command. One stack. No server until you've seen it work.*
