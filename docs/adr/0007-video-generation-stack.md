# ADR 0007 — Video generation stack

- **Status:** Accepted · **Date:** 2026-05-31 · **Owner:** Puneeth

## Problem
CLAUDE.md §32 assumes tier-1 paid models (Veo/Kling/Runway) for all generation. At Shorts volume on a ₹10k/mo ceiling that is economically fatal. What generates the video?

## Options considered
1. **Paid APIs only** (Veo 3 / Kling 2.x / Runway Gen-4).
2. **Self-host open models** (Open-Sora / HunyuanVideo) on dedicated GPU.
3. **ComfyUI headless on RunPod serverless** driving open models (LTX-Video, Wan2.2), paid APIs for hero shots only.

## Pros
- **ComfyUI+RunPod:** JSON-graph workflows are git-trackable/reproducible (§3.4, §8.4); serverless = pay-per-burst (§11.2); LTX distilled is fast/cheap, Wan2.2 is quality; commercial-friendly licenses.
- **Paid APIs:** best quality, zero ops.
- **Self-host dedicated:** cheapest per-frame at constant high utilization.

## Cons
- **Paid-only:** per-clip cost destroys unit economics at volume.
- **Self-host dedicated:** idle GPU burns money; ops heavy; not justified until 4+ hrs/day utilization (§11.2).
- **ComfyUI+RunPod:** cold-starts, VRAM tuning, output-QA burden.

## Final decision
**Primary: ComfyUI headless on RunPod serverless running LTX-Video (distilled) for bulk B-roll and Wan2.2 for quality scenes. Fallback: CogVideoX (low-VRAM). Premium hero shots only: a paid API (Kling/Veo) behind a cost cap.** Migrate to a dedicated RunPod pod only when utilization >4 hrs/day (§11.2). See ADR 0013 for cost controls and the EXECUTION_STRATEGY video-stack section for the exact workflows.

## Justification
Research: LTX is the best speed-to-cost open model and Wan2.2 the best current quality/adoption; ComfyUI is the de-facto execution layer (115k stars, weekly releases). This keeps bulk generation off paid APIs while preserving a premium path.

## Risks
- Output below the §17 quality bar; RunPod cold-start latency; model churn (LTX moved to LTX-2 repo).

## Mitigations
- Hard QA gate in the editing pipeline (§13.2 anti-slop); pre-generate overnight in batches (§11.4) to amortize cold-starts; pin model+workflow versions and record seed/prompt-hash per generation (§32); reserve paid API as the quality escape hatch.
