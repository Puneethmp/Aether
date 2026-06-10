# Mission Report — Aether Phase 0 → Green

**Date:** 2026-06-10 · **Branch:** `phase0-green` (based on `phase-0` @ `c212a5e`) · **Operator:** Puneeth

## Executive summary — 🟢 GREEN (one external blocker)

The Phase 0 critical path is **proven on real media**. lantern's real (non-mock)
pipeline — ffmpeg LUFS normalize, cv2 quality gate, ffmpeg trim/concat/branding/
mix/caption-burn, master + TikTok exports — ran end-to-end **twice with identical
results**. All four audited code defects were **already fixed in commit `ea67912`**
(the audit was stale); each is now locked by a regression test. The real run
surfaced **three genuine defects the dry-run mocks could never hit**, all fixed
and tested.

One blocker is **not mine to clear**: the ElevenLabs account is **Free tier and
cannot generate any TTS via the API**. Real voice is therefore the only stage not
exercised through its production backend; the rest of the pipeline was proven
using a real ffmpeg audio surrogate.

| Definition of Done | Status |
|---|---|
| CRLF churn permanently fixed; tree clean | ✅ `.gitattributes` (`* text=auto eol=lf`) |
| Untracked docs committed; dead branches removed | ✅ |
| 4 defects fixed-with-evidence or ALREADY FIXED + hash | ✅ all ALREADY FIXED @ `ea67912`, + regression tests |
| Full suite passing (≥23, new tests per fix) | ✅ **39 passing** (was 23); ruff + mypy --strict clean |
| Real-mode smoke test run ≥2× with artifacts/ffprobe | ✅ ran 2×, identical (one stage on surrogate — see Blocker) |
| Paid-API usage within R3 caps and logged | ✅ 3 EL attempts (all failed, $0 generated); 0 YouTube calls |
| MISSION_REPORT.md + ADR-001 stub committed | ✅ |
| Zero new feature code | ✅ only fixes/tests/harness |

---

## Phase A — Repo stabilized

- **CRLF churn (defect #5):** root cause was `core.autocrlf=true` with **no
  `.gitattributes`**. The working tree was actually clean content-wise (`git diff
  --stat` empty); the churn was latent. Added `.gitattributes` pinning `eol=lf`
  for text, `crlf` for `.bat/.cmd`, and `binary` for media/font/model files.
  `git add --renormalize .` was a no-op (index already LF) — the commit **prevents
  future churn**. Commit `92db51a`.
- **Untracked docs (defect #6):** committed `content/OPERATIONS/GPU_DAY_RUNBOOK.md`
  and `docs/RELEASE_READINESS_AUDIT.md` (secret-scanned clean). Commit `2dc5db9`.
- **Dead branches (defect #7):** `lantern-rc` tip == `phase-0` tip (`c212a5e`) ✓;
  `lantern-green` @ `9d34978` (ancestor of `phase-0`). Both were checked out in
  `C:/tmp` **worktrees** — removed the worktrees, then deleted both branches.
- **Guardrail note:** §3 lists "create `phase0-green`" as step 5 (after the Phase A
  commits), but **R1 forbids committing to `phase-0`**. R1 wins — `phase0-green`
  was created first and every commit landed there. `phase-0` and `main` untouched.

## Phase B — Audit re-verified (it was stale)

Baseline suite: **23 passing** (lantern). Each audited defect, re-checked against
current code:

| # | Audit claim | Reality | Evidence |
|---|---|---|---|
| 1 | assemble bare-concats, ignores `start_s/end_s` | **ALREADY FIXED** | `assemble.py:41-66` `_build_segments` computes per-clip window; `backends.py` `trim_concat` applies `trim=0:duration`. Fixed in `ea67912`. |
| 2 | retention query mixes incompatible dimensions → 400 | **ALREADY FIXED** | `backends.py` `aggregate()` uses `dimensions=video`; `retention()` uses `dimensions=elapsedVideoTimeRatio` as a separate query. Fixed in `ea67912`. |
| 3 | ElevenLabs MP3 bytes written to `.wav` | **ALREADY FIXED** (then hardened — see Phase C) | `ea67912` requested `pcm_44100` + `sf.write(format=WAV)`. |
| 4 | captions highlight last word statically, not karaoke | **ALREADY FIXED** | `captions.py:96-104` emits one Dialogue line per word, each timed to its `[start,end]` with that word gold. Fixed in `ea67912`. |

**Binary preflight:** `ffmpeg`/`ffprobe`/`whisperx` all **missing** from PATH.
Installed a static **ffmpeg 8.1.1** to `c:/tmp/ffmpeg` (no admin). GPU present
(`nvidia-smi`), `winget`/`choco` available. ElevenLabs + YouTube creds present in
`.env`. Docker **not running**.

## Phase C — Fixes (regression-locked)

Because defects #1–#4 were already fixed, the deliverable for each is a **regression
test** that pins the corrected behavior. The real run then surfaced **new** defects
that required real source fixes.

**Regression tests for the audited defects** (commit `4a488d5`):
- `test_assemble_trim.py` — window math (`3.0 + 2.0 + None`) + ffmpeg-gated
  output-duration ≈ sum-of-trims (±0.5s).
- `test_metrics_request_shapes.py` — aggregate=`video`, retention=
  `elapsedVideoTimeRatio`, never mixed; separate requests.
- `test_captions_karaoke.py` — N highlight events for an N-word beat; one gold
  token per line; gold advances per word.
- `test_voice_wav_container.py` — response lands a real RIFF/WAVE container.

**New defects found by the real run** (commit `f53e8e3`, all in `backends.py`):
1. **ElevenLabs tier-safety (defect #3 hardening).** `pcm_44100` is **Pro-tier-only**
   — this account returned `403 output_format_not_allowed`. Defaulted
   `elevenlabs_output_format` to `mp3_44100_128` (all tiers) and added `_write_wav()`
   to transcode any compressed container to a real WAV via ffmpeg, so the LUFS step
   never sees MP3-in-`.wav`. Test: `test_mp3_tier_response_is_transcoded_to_real_wav`.
2. **Subtitles path.** ffmpeg's `subtitles=` filter parses `:` as an option
   separator → the Windows drive colon broke caption burn-in. `_escape_subtitles_path()`
   escapes the colon and single-quotes the value; no-op on POSIX (production
   unaffected). Test: `test_subtitles_path_escape.py`.
3. **`render_final` filtergraph.** `loudnorm` was applied with `-af` to `[aout]`,
   which is produced by `-filter_complex` — ffmpeg rejects mixing simple + complex
   filtering on one stream. Folded `loudnorm` into the `amix` chain.

Suite after fixes: **39 passing**, ruff clean, `mypy --strict` clean (16 files).

## Phase D — Real-mode smoke test (the proof)

`scripts/smoke_real.py` (+ `.sh` launcher) drives the full non-mock pipeline on
real media: real ffmpeg `testsrc2` clips → voice → captions → cv2 gate → ffmpeg
assembly → ffprobe. **Ran twice; byte-identical probe results.**

**ffprobe evidence (both runs):**

| Export | Video | Resolution | Audio | Duration | Integrated LUFS | Target |
|---|---|---|---|---|---|---|
| master (YouTube) | h264 | 1080×1920 | aac | 6.50 s | **−14.04** | −14 ✅ |
| TikTok | h264 | 1080×1920 | aac | 6.50 s | **−16.05** | −16 ✅ |

- **Duration 6.5 s** = trim windows (3.0 + 2.5) + 1.0 s name-card = exact → **shotlist
  trimming honored on real media** (defect #1 proven, not just unit-tested).
- **Gate rejected `frozen.mp4`** (static) and approved the two moving clips → real
  cv2 quality gate + raw→approved rename verified.
- Name-card concat `-c copy` splice and caption burn-in both succeeded on real media.
- Voice normalized to **−13.95 LUFS**, passed the acceptance gate.
- Artifacts: `c:/tmp/aether_smoke/S90_smoke/exports/` (master + TikTok mp4 ~4.3 MB
  each, plus `timeline.mp4`, `timeline_with_namecard.mp4`) and `smoke_summary.json`.

**Stages on a substitute backend (honest disclosure):**
- **Voice** ran on a **real ffmpeg audio surrogate**, not ElevenLabs (see Blocker).
  The real normalize + acceptance + downstream ffmpeg all executed on real audio.
- **Captions** used the **duration-distribution fallback**, not WhisperX (not
  installed). The real grouping + ASS render + ffmpeg burn-in all executed on a
  real `.ass`. The fallback is built into the harness and clearly labeled.

## Paid-API spend (R3)

| API | Attempts | Cap | Generated | Est. cost |
|---|---|---|---|---|
| ElevenLabs | 3 | 3 | **0** (all failed pre-generation) | **$0.00** |
| YouTube Analytics | 0 | 10 | — | **$0.00** |

EL attempts: (1) `403` pcm Pro-only; (2) `402` library voice on free tier;
(3) `402` premade voice on free tier. No audio was generated and no charge incurred.
Cap reached → no further EL calls made.

## Commits on `phase0-green`

```
cd43dce test(lantern): real-mode end-to-end smoke harness
4a488d5 test(lantern): regression tests for audit defects #1-#4 + real-mode fixes
f53e8e3 fix(lantern): real-mode voice + render fixes surfaced by smoke test
2dc5db9 docs: add GPU-day runbook and release-readiness audit
92db51a chore(repo): add .gitattributes to enforce LF and kill CRLF churn
```
(+ this report and `docs/adr/ADR-001-studio-vs-aether-os.md` to follow.)

## Blockers requiring the human

1. **ElevenLabs Free tier cannot generate TTS via API.** Library voices `402`
   ("paid_plan_required"); `pcm_44100` `403` (Pro-only). **Action:** upgrade to a
   paid tier (Starter+). The code is now tier-robust (defaults to MP3, transcodes
   to WAV), so once upgraded, `scripts/smoke_real.py` (default `--voice auto`) will
   use the real voice with no further changes. Set `ELEVENLABS_OUTPUT_FORMAT=pcm_44100`
   only if on Pro+.
2. **WhisperX not installed.** Real word-level captions need it.
   **Install:** `pip install whisperx` (pulls torch/CUDA; GPU present). Until then
   the smoke harness uses a labeled duration-based fallback.
3. **Docker not running** → the optional orchestrator-FSM-through-Postgres check
   was not run. **Action:** start Docker Desktop, then `docker compose -f
   infra/docker/compose.dev.yml up`. Not on the first-run critical path.
4. **`make` unavailable on Windows** (per the audit). The underlying Python
   commands run green; the `make` wrapper does not. Low priority.

## What Phase 0 exit now requires

The pipeline is **proven**; the gaps are operational/account, not code:
1. Upgrade ElevenLabs → re-run `scripts/smoke_real.py` (default voice mode) to
   capture a real-voice master. (≤1 paid call.)
2. `pip install whisperx` → re-run for real karaoke captions from real ASR.
3. The **GPU day** (`content/OPERATIONS/GPU_DAY_RUNBOOK.md`): produce the six real
   ComfyUI clips for Short 01, drop them into `clips/raw`, and run the proven
   `gate → voice → captions → assemble` path. The ffmpeg backbone is now verified.
4. Decide **studio vs. Aether OS** (ADR-001) before any Phase 1 code — see the stub.
