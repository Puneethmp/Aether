# ADR 0009 — Caption / subtitle generation stack

- **Status:** Accepted · **Date:** 2026-05-31 · **Owner:** Puneeth

## Problem
Burned-in, word-synced animated captions are table-stakes for Shorts retention. Need ASR + word-accurate timing + styled rendering.

## Options considered
1. Vanilla `openai/whisper`.
2. **faster-whisper** (CTranslate2) for ASR.
3. **WhisperX** for forced word-alignment.
4. whisper.cpp (CPU/edge).
5. captacity (demo) for rendering.

## Pros
- **faster-whisper:** MIT, ~4× faster, low VRAM, word timestamps, RunPod-friendly.
- **WhisperX:** BSD, wav2vec2 forced alignment → accurate per-word timings (what animated subs need).
- **whisper.cpp:** great for CPU/edge.

## Cons
- **Vanilla whisper:** slow, no batching — don't run in prod.
- **WhisperX diarization:** needs gated pyannote models (not needed for single-narrator faceless).
- **captacity:** 135-star demo — not a dependency.

## Final decision
**faster-whisper as the ASR engine + WhisperX for word-level forced alignment (skip diarization for single-narrator). Render styled/animated captions in Remotion/Revideo (ADR 0014), using captacity's word-highlight logic only as a code reference. stable-ts optional for ASS export.** Use whisper.cpp only if ASR runs on the Hetzner CPU box.

## Justification
Research: faster-whisper + WhisperX is the clean, MIT/BSD, GPU-friendly, commercially-safe stack; caption *rendering* belongs in the editing layer, not in a Python burn-in demo.

## Risks
- Alignment errors on noisy audio; pyannote token friction if diarization is ever enabled.

## Mitigations
- Single-narrator faceless avoids diarization entirely; add a confidence threshold + optional stable-ts pass; cache transcripts by audio hash.
