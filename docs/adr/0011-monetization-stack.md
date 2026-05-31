# ADR 0011 — Monetization stack & content-pipeline implications

- **Status:** Accepted · **Date:** 2026-05-31 · **Owner:** Puneeth

## Problem
2026 short-form ad economics are thin (YouTube Shorts pooled 45% @ ~$0.03–0.10 RPM; IG Reels Play Bonus dead; TikTok pays only on ≥60s). Optimizing the pipeline for *views* will not produce *revenue*. What revenue model, and what must the pipeline do differently?

## Options considered
1. **Ad-share-first** (rely on platform RPM).
2. **Brand/affiliate-first + owned audience**, ad-share as a bonus.
3. **Digital-products-first**.

## Pros
- **Brand/affiliate + owned audience:** decouples revenue from thin platform RPM; affiliate has no follower gate; an email list/long-form channel is a durable, high-RPM asset.
- **Ad-share:** passive once eligible.

## Cons
- **Ad-share-first:** structurally insufficient for a Shorts studio; eligibility gates are high.
- **Digital-products-first:** needs an audience first (chicken-and-egg).

## Final decision
**Optimize for a brand/affiliate-first mix with an owned-audience (email + long-form YouTube) flywheel; treat platform ad-share as incremental, not primary.** Pipeline rules that follow: (1) **TikTok cuts must be ≥60s** to be monetization-eligible; (2) **drop thumbnail A/B testing** from the Shorts roadmap (YouTube excludes Shorts from it); (3) every asset carries a **call-to-action / link path** (affiliate or list opt-in) as a first-class field; (4) the optimizer targets **retention/watch-time + conversion**, not raw views. See EXECUTION_STRATEGY Phase 4 for the revenue mix.

## Justification
Primary-source 2026 platform economics (YouTube/Meta/TikTok docs) show ad-share alone can't fund a ₹10k/mo studio. Affiliate/brand and an owned audience are the evidence-backed paths to revenue per asset.

## Risks
- Brand deals need audience traction first; affiliate disclosure/compliance; CTA may dent retention.

## Mitigations
- Bootstrap with affiliate (no follower gate) while building subs; A/B CTA placement for retention impact within the editing layer; bake FTC/ASCI affiliate-disclosure into metadata (see LEGAL_TAX_IP spec).
