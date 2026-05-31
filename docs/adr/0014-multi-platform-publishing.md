# ADR 0014 — Multi-platform publishing & editing-license strategy

- **Status:** Accepted · **Date:** 2026-05-31 · **Owner:** Puneeth

## Problem
Publish to YouTube + Instagram Reels + TikTok reliably without account bans, and resolve the editing-tool license exposure (Remotion is not OSS for companies).

## Options considered
**Publishing:** (1) hand-build connectors with unofficial libs (instagrapi, tiktok-uploader); (2) **Postiz as a service over official OAuth**; (3) Mixpost.
**Editing:** (a) Remotion (paid company license); (b) **Revideo (MIT)**; (c) MoviePy only.

## Pros
- **Postiz:** official platform OAuth (low ban risk), YT/IG/TikTok+more, public API + n8n node, Temporal-backed scheduling, 30k stars.
- **Revideo:** genuinely MIT, headless/parallel rendering, built for programmatic video.
- **Remotion:** best-in-class quality/DX.

## Cons
- **Unofficial libs (instagrapi/tiktok-uploader):** drive private APIs → **high account-ban risk**, brittle.
- **Postiz:** AGPL-3.0 (must run as a separate service, not link code); open-core feature gating; TS stack.
- **Remotion:** **not OSS** — companies need a paid license.
- **Mixpost:** Lite/Pro split hides features behind paywall; PHP off-stack.

## Final decision
**Publishing: run Postiz as a standalone service called over its HTTP/API (official OAuth for all platforms); never link its AGPL code into Aether. Reject instagrapi and tiktok-uploader for any publishing path.** **Editing: default to Revideo (MIT) to avoid license exposure; use Remotion only if its company license is explicitly budgeted and approved.** MoviePy (MIT) for simple Python-side assembly; auto-editor for pacing.

## Justification
Research: official-OAuth publishing avoids the bans that unofficial libs invite; Postiz is the strongest maintained option. Remotion is not OSS for a studio entity — Revideo removes that legal/budget risk with equivalent capability.

## Risks
- Postiz AGPL boundary; open-core gaps; Revideo's smaller team vs Remotion; TS rendering service alongside a Python stack.

## Mitigations
- Strict process boundary (HTTP only) keeps AGPL contained; evaluate Postiz's gated features before depending on them; isolate the TS render service behind a queue contract so Remotion↔Revideo is swappable; keep official `google-api-python-client` as a direct YouTube-upload path independent of Postiz.
