# Lantern — Plan of Record: drive to a green `make lantern-verify`

**Date:** 2026-05-31 · **Status:** authoritative checklist for the single owner of `tools/lantern/`.
**Coordination:** only ONE agent/session may write `tools/lantern/` at a time. Multi-writer activity has already reverted edits mid-flight — confirm all other sessions are stopped before starting.

This merges two reviews (a shallow first audit + a deeper second review) into one de-duplicated, prioritized list. The deeper review is the source of truth where they differ.

## Reconciliation — what already landed (do NOT redo)
Authoritative signal-check on the mount, 2026-05-31:
- ✅ `gate.py` bench bridge — `sys.path.insert(<repo>/bench)` + `from harness.quality import analyze_video` is **present** and imports cleanly (proven: `from lantern.gate import …` works with only `src` on path).
- ✅ `captions.py` base `PrimaryColour` → white `&H00FFFFFF` is **present** (gold per-word highlight retained).
- ✅ `voice.py` payload `model_id: eleven_multilingual_v2` is **present**.
- ❌ `test_lufs_check.py` `pytest.raises` wrap was **reverted/lost** (a concurrent writer) → redo (see P0).
- ⚠️ `assemble.py` `Iterable`/`subprocess` and `voice.py` `first_error` removals: edited once but state is in flux → re-verify with ruff, don't trust any snapshot.

---

## P0 — make `verify` pass (all four gates are currently red)

1. **mypy --strict on `clip_passes(quality: object)`** (gate.py): strict rejects `.resolution_ok` etc. on `object`. Fix: import the real `VideoQuality` from `harness` and type it, **or** reuse `q.auto_pass` directly (also resolves the duplicated-logic bug #8 and restores bench's `duration_s > 0.3` condition). Prefer reusing `auto_pass` so the gate stays "exactly per the runbook."
2. **N805** (models.py:24, :46): the two `@model_validator` defs are missing `@classmethod` (or are `mode="before"` and need it). Add `@classmethod` as ruff/strict require.
3. **ruff format** is unchecked and many lines exceed `line-length=88` (metrics.py:46–51, cli.py:19). Run `ruff format .` and commit.
4. **ruff F401/F841**: confirm `Iterable`/`subprocess` (assemble) and `first_error` (voice) are gone; `ruff check --fix` clears any residue.
5. **`test_lufs_check` can't pass** (currently calls `check_audio_acceptance` on silence and asserts success; the function shells to ffmpeg [not installed → `FileNotFoundError`] and silence ≈ −70 LUFS → it *raises*). Two fixes:
   - Redo: wrap the silent-file call in `pytest.raises(VoiceGenerationError)`.
   - **Decouple the deterministic logic the brief actually asked to test**: extract loudnorm-JSON parsing + threshold compare into a pure function and unit-test it against a *fake* loudnorm JSON — no ffmpeg, no I/O.
6. **bench reuse** (#1): the `gate.py` bridge is in place; keep it (or promote to a tiny `lantern/_bench.py` shim). Root cause for the record: no `bench/__init__.py` and `bench/harness/quality.py` imports top-level `harness.*`, so `from bench.harness.quality import …` can never resolve — only `bench/` on `sys.path` + `from harness.quality import …` works.
7. **mockable-interface redesign (the brief's centerpiece, currently absent).** Put ElevenLabs / YouTube / ffmpeg / WhisperX behind thin injectable interfaces. `--dry-run` must inject **mocks + tiny fixtures** (reuse `bench/harness/mock.py`, which already writes real tiny mp4/wav), so the whole CLI runs green with zero keys/GPU **and the real reject paths execute** (today each command does an inline `if dry_run:` early-return that bypasses normalization/acceptance/ffprobe — the logic under test never runs).

## P1 — brief spec gaps
8. **`assemble` ignores shotlist timings.** It bare-concats approved clips; `start_s/end_s` are decorative. Implement trim + VO-spine-aligned placement per the schema. (Music: fixed `volume=0.17` ≈ −15 dB is within the −12..−18 band — acceptable; sidechain ducking is a nice-to-have.)
9. **`metrics` retention query will 400.** It requests `audienceWatchRatio` + `relativeRetentionPerformance` in the same call as aggregate metrics with `dimensions=video`. Those are per-moment metrics requiring `dimensions=elapsedVideoTimeRatio` and cannot be mixed with aggregates. Split into a **separate retention query** (first-bucket = hook proxy) and keep the aggregate query distinct. (`_parse_response` unit test is solid — keep it.)
10. **Caption timing** highlights the *last word of each beat statically*, not the *currently-spoken word*. Implement per-word timing (ASS `\k` karaoke or timed dialogue lines) from WhisperX word timings, and add the brief's real test: feed a **fake WhisperX output** and assert timing + the gold override appear.
11. **Verdict thresholds wrong for Shorts** (metrics.py:68–71 hardcodes AVP ≥ 40). Shorts "good" is ≥65 per the runbook; branch on content type. Derive the 72h-settle window from the **actual publish date (API)**, not export-file mtime.

## P2 — correctness
12. **ElevenLabs writes mp3 bytes into a `.wav`** (default API output is mp3). Either request a PCM/wav `output_format` or save `.mp3` then transcode. Also send `use_speaker_boost: true` (runbook) and add an `elevenlabs_model` config field.
13. (Done) caption base color → white; `model_id` added.

## P3 — polish
14. **No logging** anywhere — add structured logging (CLAUDE.md §23); the CLI is currently silent.
15. `config.py` uses a hand-rolled `_settings` global → mirror the orchestrator's `@lru_cache get_settings()` idiom (brief asked).
16. Export filename uses the full VIDEO_ID → use the bare slug per §27 (`mythology_<date>_ganesha_v1.mp4`).
17. `pyproject` pins `pydantic>=2.8,<2.9` → align to orchestrator's `≥2.9`.
18. Fix the invalid ASS `[/Script Info]` tag; rename misleading `lantern_audio_path` (it's the production root); add `STING_LONG_FORM_PATH` / `NAME_CARD_SHORT_PATH` to `.env.example` (read but undocumented).

## Definition of done
`make lantern-verify` green (ruff + ruff-format + mypy --strict + pytest), `--dry-run` runs the full pipeline on fixtures with zero keys/GPU exercising the reject paths, and the five deterministic tests genuinely assert their logic (not just file existence). Verify in a clean git worktree to avoid the OneDrive↔mount corruption that has been mangling working copies this session.
