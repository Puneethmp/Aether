# ADR 0008 — Voice generation stack

- **Status:** Accepted · **Date:** 2026-05-31 · **Owner:** Puneeth

## Problem
Faceless narration needs TTS. Most high-quality open voice models ship **non-commercial model weights** despite permissive code — a legal landmine for a monetized channel.

## Options considered
1. **ElevenLabs** (paid API) only.
2. **Open cloners** (F5-TTS, XTTS/Coqui, ChatTTS, Fish-Speech).
3. **ElevenLabs primary + commercial-safe open fallback** (Kokoro / MeloTTS).

## Pros
- **ElevenLabs:** best quality, character stability, zero ops.
- **Kokoro:** Apache-2.0 **weights+code** (commercial-safe), cheap/fast (82M params), multi-lang incl. Hindi.
- **MeloTTS:** MIT, CPU-real-time, **Indian-English accent**.

## Cons
- **ElevenLabs:** per-character cost at volume.
- **Open cloners (F5/XTTS/ChatTTS/Fish):** weights are CC-BY-NC / custom-restricted → **illegal for monetized output** (ChatTTS also AGPL).

## Final decision
**ElevenLabs v3 as the premium/primary voice; Kokoro (Apache) as the commercial-safe cost-cutting fallback for bulk narration; MeloTTS where Indian-English is wanted. Reject F5-TTS, XTTS/Coqui, ChatTTS, Fish-Speech for any monetized asset.** Voice-cloning needs (if any) use OpenVoice (MIT) — Aether's faceless format generally doesn't require cloning.

## Justification
Research's single hardest constraint: weight licenses, not code licenses, govern commercial use. Only Kokoro/MeloTTS/OpenVoice/Parler are cleanly commercial-safe on weights. ElevenLabs covers quality; Kokoro covers cost.

## Risks
- Quality gap between Kokoro and ElevenLabs; small Kokoro maintainer team; future license changes.

## Mitigations
- Route per-vertical: premium verticals → ElevenLabs, high-volume/low-stakes → Kokoro; cache all TTS by content hash (§20); record the weight license + version in the generation log so a license change is auditable; keep MeloTTS as a second open fallback.
