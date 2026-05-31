# Lantern CLI

A single-operator production assistant for *The Lantern Tales* workflow. Each
command maps to a PRODUCTION_RUNBOOK phase and the external systems it touches
(ElevenLabs, ffmpeg, WhisperX, YouTube) sit behind injectable backends, so the
whole pipeline runs under `--dry-run` with zero keys/GPU/ffmpeg.

## Commands

- `lantern new <type> <slug>` — scaffold `content/production/<VIDEO_ID>/` with the runbook folder structure.
- `lantern voice <video_dir>` — synthesize narration from `script.md`/`vo.txt`, normalize to −14 LUFS, and run the acceptance gate (silence / clipping / loudness).
- `lantern captions <video_dir>` — transcribe `voice/*_vo_norm.wav` with WhisperX and write `.ass`/`.srt`; the current spoken word is highlighted gold, timed to the WhisperX word timings.
- `lantern gate <video_dir>` — auto-gate every clip in `clips/raw/` using the bench quality proxy (`auto_pass`), moving passes to `clips/approved/` and rejects to `clips/rejected/`.
- `lantern assemble <video_dir>` — trim approved clips to the shotlist timings, splice the branding asset, mix ducked music under the VO, burn captions, and export the canonical `mythology_<date>_<slug>_v1.mp4` (−14 LUFS) plus a TikTok variant (−16 LUFS).
- `lantern metrics <video_id>` — pull the YouTube aggregate + retention reports, write `metrics.json`, and update `review/<id>_review.md`.

## Runbook mapping

| Command | Runbook phase |
|---|---|
| `new` | Phase 0 / setup |
| `voice` | Phase 2 |
| `captions` | Phase 4 captions generation |
| `gate` | Phase 3 automated video gate |
| `assemble` | Phase 4 assembly |
| `metrics` | Phase 7 review |

## Example end-to-end dry run

Runs the whole pipeline on tiny generated fixtures — no keys, no GPU, no ffmpeg.
The genuine reject paths still execute (the gate rejects a frozen clip; the
acceptance gate and the ffprobe resolution check run against the fixtures).

```bash
cd /path/to/Aether
export PYTHONPATH=tools/lantern/src      # or: pip install -e tools/lantern
python -m lantern new S04 ganesha
python -m lantern voice    content/production/S04_ganesha --dry-run
python -m lantern captions content/production/S04_ganesha --dry-run
python -m lantern gate     content/production/S04_ganesha --dry-run
python -m lantern assemble content/production/S04_ganesha --dry-run
python -m lantern metrics  S04_ganesha --dry-run
```

## Requirements for real use

Binaries on `PATH`:

- `ffmpeg` + `ffprobe` — voice normalization, assembly, resolution verification.
- `whisperx` — caption word timings (GPU recommended).
- GNU `make` — only to run the `make lantern-verify` wrapper (the four commands
  it runs work without it).
- `opencv-python-headless` is installed as a dependency (the clip gate decodes
  frames via cv2); no system package needed.

`.env` (see repo `.env.example`):

- `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID` — hero narration voice. `ELEVENLABS_MODEL` optional (default `eleven_multilingual_v2`).
- `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN` — OAuth with scopes `yt-analytics.readonly` (aggregate + retention) **and** `youtube.readonly` (publish date for the 72h-settle window).
- `STING_LONG_FORM_PATH`, `NAME_CARD_SHORT_PATH` — branding assets spliced by `assemble`.
- `PRODUCTION_ROOT` — optional; defaults to `content/production` (legacy alias `LANTERN_AUDIO_PATH`).

Kokoro `af_heart` is used only as a draft fallback if ElevenLabs is unavailable.

## Verification

```bash
make lantern-verify     # ruff check + ruff format --check + mypy --strict + pytest
```
