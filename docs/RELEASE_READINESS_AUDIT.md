# Aether — Release-Candidate Audit

**Date:** 2026-05-31 · **Scope:** the repo as merged on `phase-0` (audited from a clean GitHub clone, bypassing mount lag). · **Mode:** architecture frozen; minimal fixes only; no new features/services/redesign.

## Verdict — CONDITIONAL GO for the first validation run

The repo **can** execute the first real-world run, with one must-do first. There are **no hard architectural blockers** and **no TODO/stub/NotImplementedError code** anywhere. The critical-path toolchain (lantern + bench + the runbooks) is green and coherent.

The single thing standing between "looks ready" and "is ready": **lantern has only ever run in `--dry-run` (mocked). Its real-mode paths — actual ffmpeg, WhisperX, ElevenLabs — have never executed end-to-end.** Dry-run green ≠ real-run green. One real-mode smoke test on the box clears this.

**Framing that drives the whole audit:** the first run's critical path is *manual* — idea → script (done) → **ComfyUI clips (manual)** → `lantern gate/voice/captions/assemble` → **human QA** → **manual YouTube upload**. The `services/orchestrator` + Postgres + Redis + n8n stack is built, tested, and **intentionally dormant** (per the pivot). It is *not* on the first-run path, so its "incompleteness" (no generation/editing/publishing/analytics services — §10.1) is a deliberate deferral, **not** a release blocker. Correct to leave frozen.

---

## 1. Production-readiness audit
- **Stubs/TODOs/placeholders:** none in code (only legitimate `%placeholder%` workflow-templating docstrings). ✅
- **Incomplete implementations:** the §10.1 services `generation/editing/publishing/analytics/intelligence` are **absent** — but intentionally (manual flow doesn't use them). Not a blocker; do not build them now (frozen). The orchestrator is complete + tested but dormant.
- **Can every documented workflow execute?**
  - `make lantern-verify` / `make dev`: the **`make` wrapper can't run** — GNU make isn't on the operator's Windows box. The underlying commands run green; the wrapper doesn't. **Doc/Low.**
  - **lantern real mode: never executed.** Dry-run proven; real ffmpeg/WhisperX/ElevenLabs unproven. **Critical — smoke-test before the GPU day.**
  - GPU-day + production runbooks: executable, but depend on the one manual step (exporting ComfyUI API workflows) and the real-mode toolchain above.

## 2. Reliability audit (minimal fixes only)
- **Timeout risk — `utils.run_command` has no timeout** (`subprocess.run` with no `timeout=`). A hung ffmpeg/ffprobe/WhisperX hangs the operator's command indefinitely. **High.** *Min fix:* add a `timeout` param (e.g. 600s), catch `subprocess.TimeoutExpired` → raise `MediaError`.
- **Dependency-failure UX — missing binaries crash raw.** ffmpeg/ffprobe/whisperx absent → `FileNotFoundError` traceback, not a clean "install ffmpeg" message. **Medium.** *Min fix:* a one-line `shutil.which()` preflight in the commands that need them.
- **Retry gaps — none anywhere.** No retry on ElevenLabs / YouTube / ComfyUI. For a *manual* operator the mitigation is "re-run the command," so **Medium**, not Critical. *Min fix (optional):* 3-attempt backoff on the two network backends, or just document "transient failure → re-run."
- **Crash points / unhandled exceptions:** the `except Exception:` blocks in `db.py`, `gpu.py`, `comfyui.py`, `bench_kokoro.py` are **intentional graceful-degradation** (health checks return False; optional libs skipped) — correct, not silent business-logic swallows. ElevenLabs HTTP call **has `timeout=120`** ✅. Orchestrator session scope re-raises after rollback ✅. No §5.5 violations found.

## 3. Cost audit
- **Highest-cost components:** (1) ComfyUI GPU generation on the GPU day, (2) ElevenLabs. lantern itself uses no GPU except WhisperX captioning.
- **No content-hash caching in lantern** (§20 mandated it for the platform; lantern doesn't implement it). Re-running `lantern voice` re-pays ElevenLabs; re-running `captions` re-runs WhisperX. At manual/low volume this is small. **Medium-Low.** *Min fix:* skip-if-output-exists guard in `voice`/`captions` so re-runs don't re-pay.
- **Redundant/duplicate processing:** none in the pipeline. The bench reliability test runs ~30 generations — that's intended validation cost, not waste.
- **Storage:** clean. No accidental media/model files committed; `.gitignore` covers `results/`, `*.mp4`, `*.wav`, etc. Only two small `.xlsx` tracked (acceptable). ✅

## 4. Operational audit
- **Deploy docs:** present and good (`DAY_1_ACTIONS`, `GPU_DAY_RUNBOOK`, `PRODUCTION_RUNBOOK`, compose files). ✅
- **Env setup:** `.env.example` present, documented, aligned to lantern + compose vars. ✅
- **Secrets:** `.env` gitignored + hardened; history scanned clean; verified earlier. ✅
- **Startup/shutdown:** orchestrator lifespan + compose up/down; GPU runbook's "stop the pod." ✅
- **Recovery:** orchestrator has `failed` state + `dlq` table; bench is resumable; lantern commands are re-runnable. For the manual flow, recovery = re-run. ✅ — gap only that real-mode failure modes are unproven (see Critical).

## 5. Validation audit — idea → published, silent-degradation points
Trace: **idea → script (done) → ComfyUI clips (manual) → `lantern gate` (auto, enforceable) → `voice` → `captions` → `assemble` → human QA (runbook P5) → YouTube upload (manual).**
- **Enforceable gates:** the automated quality gate **is** enforced in code — `gate.py` reuses `quality.auto_pass` and physically moves clips to `approved/`/`rejected/`. ✅ The four operator gates + final QA + AI-disclosure are **human-enforced checklists**, not code.
- **Points where quality silently degrades:**
  1. **Clip passes the auto-gate but fails the emotional bar** — the gate (resolution/black/static/motion) is necessary, not sufficient. Only human review catches slop. Inherent; covered by the operator gate. **Note.**
  2. **WhisperX caption mis-timing** — no automated check that captions match the VO. Human QA only. **Medium.**
  3. **ElevenLabs mispronunciation** of proper nouns (Lilitu, Nachiketa…) — no auto-check; human QA + phonetic re-spelling. **Medium.**
  4. **Wrong `shotlist` start time** — `assemble` validates clips exist + resolution, not semantic placement. Silent if mis-authored. Human QA. **Low-Medium.**
  5. **AI-disclosure toggle / variation-rule at publish** — *the highest-impact silent failure.* A human forgetting the AI label or shipping templated content is **existential** (YouTube inauthentic-content policy). Code can't enforce it. **Critical — operational discipline.**

## 6. Code-quality audit
- **Dead code:** none found.
- **Unused dependencies:** orchestrator `pyproject` declares **`tenacity`** (intended for retry) with **no retry code using it** → unused. `anthropic`/`alembic` are declared for not-yet-built features → unused now. **Low.** *Min fix:* drop `tenacity` (or wire the Medium retry); leave the rest with a comment or trim.
- **Duplicate modules / complexity:** none egregious; the codebase is lean (services 1.1k, lantern 2.1k, bench 1.6k LOC).
- **Maintenance risk:** the **bench↔lantern coupling** — `lantern/gate` imports `harness.quality` via a `sys.path` bridge. Works, but if `bench/` moves the gate breaks. Documented in code. **Low.**

## 7. Testing audit (high-ROI only)
- **Present:** lantern 20 test fns (parse/threshold/schema/caption-timing/metrics/gate verdict); orchestrator 23 (state machine + models + integration). Both solid. ✅
- **Highest-ROI gap — `analyze_video` is the production gate and lacks a focused unit test on its real detection logic.** Every shipped clip is judged by `analyze_video` (black-frame, static-ratio, resolution), but the lantern gate test exercises the *verdict* logic (`auto_pass`) on synthetic `VideoQuality`, not the cv2 frame analysis itself. **High-ROI:** one test feeding a known black clip and a known frozen clip (the fixtures already generate these) and asserting rejection. Protects the one gate that decides what ships.
- bench has 0 tests — it's a one-time validation tool, lower stakes; the only production-relevant piece (`analyze_video`) is covered by the item above. **Low** otherwise.

---

## 8. Release checklist (actionable, ranked)

### CRITICAL — before the first validation run
- [ ] **Real-mode smoke test of lantern.** With `ffmpeg`+`ffprobe`+`whisperx` installed and `ELEVENLABS_*` set, run `voice` → `captions` → `assemble` on one tiny real input and confirm a playable, captioned, −14 LUFS mp4. (Only dry-run has ever executed.)
- [ ] **AI-disclosure + variation discipline.** Bake into the publish step: toggle YouTube "altered/synthetic content" = Yes, and confirm the video is genuinely distinct (variation rule). This is the existential, code-unenforceable gate — make it a hard checklist stop.

### HIGH — fix before relying on lantern unattended / for the batch
- [ ] **Add a timeout to `utils.run_command`** (+ catch `TimeoutExpired` → `MediaError`). Prevents a hung ffmpeg/whisperx from freezing a run.
- [ ] **Binary preflight** (`shutil.which`) for ffmpeg/ffprobe/whisperx with a clean "install X" message instead of a raw `FileNotFoundError`.
- [ ] **Unit-test `analyze_video`** on a known black clip + a known frozen clip → asserts rejection. Protects the production gate.

### MEDIUM
- [ ] Skip-if-output-exists guard in `lantern voice`/`captions` (don't re-pay ElevenLabs / re-run WhisperX on re-runs).
- [ ] Optional 3-attempt backoff on the ElevenLabs/YouTube calls — **or** document "transient failure → re-run."
- [ ] Drop the unused `tenacity` dep from the orchestrator (or wire it into the retry above).
- [ ] Add a note to the runbook QA: explicitly check caption timing + proper-noun pronunciation (the silent-degradation points).

### LOW
- [ ] Install GNU `make` on the box (or keep running the four verify commands directly — both fine).
- [ ] Comment/trim orchestrator deps declared for not-yet-built features (`anthropic`, `alembic`).
- [ ] Leave the `.xlsx` tracked (acceptable) and the bench↔lantern `sys.path` bridge as-is (documented); revisit only if `bench/` relocates.

---

## What NOT to do (frozen)
Do not build the generation/editing/publishing/analytics services, do not wire the orchestrator into the manual flow, do not add an agent/queue/dashboard layer, do not migrate stores. None are needed for the first validation run, and the strategy already defers them. The release goal is one published Short with clean data — the architecture as-frozen supports that.
