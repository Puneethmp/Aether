# Lantern CLI

A single-operator production assistant for *The Lantern Tales* workflow.

## Commands

- `lantern new <type> <slug>` — scaffold `content/production/<VIDEO_ID>/` with the runbook folder structure.
- `lantern voice <video_dir>` — generate narration from `script.md` or `vo.txt`, normalize to `-14 LUFS`, and save both raw and normalized WAV.
- `lantern captions <video_dir>` — create caption files from `voice/*_vo_norm.wav` using WhisperX timings.
- `lantern gate <video_dir>` — auto-gate every file in `clips/raw/`, moving passes to `clips/approved/` and rejects to `clips/rejected/`.
- `lantern assemble <video_dir>` — concatenate approved clips, burn captions, mix voice and ducked music, export the canonical `mythology_..._v1.mp4`, and a TikTok variant.
- `lantern metrics <video_id>` — fetch YouTube Analytics for a published video, generate `metrics.json`, and update `review/<id>_review.md`.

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

```bash
cd c:/Users/udaym/OneDrive/Desktop/Aether
python -m lantern new S04 ganesha
python -m lantern voice content/production/S04_ganesha --dry-run
python -m lantern captions content/production/S04_ganesha --dry-run
python -m lantern gate content/production/S04_ganesha --dry-run
python -m lantern assemble content/production/S04_ganesha --dry-run
python -m lantern metrics S04_ganesha --dry-run
```

## Requirements for real use

- `ffmpeg` installed and available on `PATH`
- `whisperx` installed for caption timing generation
- `.env` populated with:
  - `ELEVENLABS_API_KEY`
  - `ELEVENLABS_VOICE_ID`
  - `YOUTUBE_CLIENT_ID`
  - `YOUTUBE_CLIENT_SECRET`
  - `YOUTUBE_REFRESH_TOKEN`
  - `STING_LONG_FORM_PATH`
  - `NAME_CARD_SHORT_PATH`
- A real ElevenLabs voice ID for the hero narration voice.
- A valid YouTube OAuth refresh token with `yt-analytics.readonly` scope.

## Verification

Run:

```bash
make lantern-verify
```
