# Aether — Cold-Start Spec for Intelligent Engines

> The architecture suite assumes Hook Engine, Retention Predictor, and Thumbnail CTR ranker have training data. In Month 0-2 they don't. This document specifies the *heuristic, data-free* version of each engine that ships in Phase 0-1 and the explicit transition criteria to data-driven v1.

---

## 1. Cold-Start Principles

1. **Heuristic > nothing.** A simple rule-based scorer beats randomness; randomness beats a broken ML model trained on 8 data points.
2. **Bootstrap with public data where possible.** VidIQ, ChartSocial, Tubular public benchmarks per vertical inform initial thresholds.
3. **Manual curation is bootstrap data.** Operator's keystroke approvals across the first 50 assets ARE the dataset.
4. **Transition trigger is sample size, not time.** Move from heuristic to learned only when N ≥ threshold with statistical reliability.
5. **Heuristic versions stay as fallback even after learned versions ship.** Two-track scoring (heuristic + learned), reconcile via weighted average that shifts toward learned over time.

---

## 2. Hook Engine v0 — Heuristic Scorer

### 2.1 What it scores

Given a generated hook candidate `(visual_description, audio_cue, text_overlay, scene_duration)`, return a score in [0, 100].

### 2.2 Scoring formula

```
score = 100
  * (0.35 * visual_score)
  + (0.20 * audio_score)
  + (0.20 * text_score)
  + (0.15 * novelty_score)
  + (0.10 * vertical_fit_score)
```

### 2.3 Component scorers (Python-ish pseudocode)

```python
def visual_score(hook):
    s = 0.0
    if hook.visual.has_subject_in_first_frame:      s += 0.25
    if hook.visual.high_color_contrast:             s += 0.15
    if hook.visual.center_framed:                   s += 0.10
    if hook.visual.symmetry_break_present:          s += 0.15
    if hook.visual.has_face_or_anthropomorphic:     s += 0.20  # cute-animal / story
    if hook.visual.tactile_suggestion:              s += 0.15  # satisfying loops
    return min(1.0, s)

def audio_score(hook):
    s = 0.0
    if hook.audio.has_attention_cue:                s += 0.35  # click, gasp, music sting
    if hook.audio.bpm_in_vertical_range:            s += 0.25
    if not hook.audio.empty:                        s += 0.20
    if hook.audio.matches_visual_rhythm:            s += 0.20
    return min(1.0, s)

def text_score(hook):
    s = 0.0
    if hook.text.has_curiosity_gap:                 s += 0.40
    if 3 <= hook.text.word_count <= 8:              s += 0.30
    if hook.text.not_clickbait_lying:               s += 0.20
    if hook.text.thumb_safe_position:               s += 0.10
    return min(1.0, s)

def novelty_score(hook):
    # cosine similarity vs last 100 published hooks
    max_sim = max_cosine_similarity(
        embed(hook.text + hook.visual.description),
        recent_hook_embeddings()
    )
    # invert: high similarity = low novelty
    return max(0.0, 1.0 - max_sim)

def vertical_fit_score(hook, vertical):
    # rule table per vertical (see §2.4)
    return vertical_rule_table[vertical].score(hook)
```

### 2.4 Per-vertical fit rules (excerpt)

| Vertical | Required | Reject if |
|----------|----------|-----------|
| Satisfying loop | Tactile suggestion + tool-poised first frame | No motion in hook |
| Cute animal | Face or anthropomorphic subject + emotion cue | Asymmetric character framing |
| Miniature world | Pull-back reveal OR extreme close-up + scale ambiguity | Standard wide shot |
| What-if | Visual contradiction + dramatic sting | No premise tension |
| Comedy reaction | Setup-implies-punchline framing | Punchline shown immediately |
| Relaxing ambient | Already-in-motion calming visual | Sudden movement |
| Emotional story | Mid-expression character | Static establishing shot |

Rules live in `packages/prompts/library/hooks/rules/<vertical>.yaml`. Operator can tune without code changes.

### 2.5 Cold-start data sources (read-only, free)

For sanity-checking thresholds before any Aether data exists:
- **VidIQ Vision** (free tier) — public hook benchmarks
- **TubeBuddy** retention exports from reference channels
- **YouTube Studio public data** — for any channel you can manually inspect
- **Manual reference library** — operator hand-curates 30-50 reference shorts per vertical at Phase 0 close; their hook structures inform the rule weights

### 2.6 Transition to v1 (learned)

Cold-start → learned transition when:
- ≥ 50 published assets in the vertical
- ≥ 10 assets with retention data > 7 days post-publish
- Statistical test: weights derived from data agree with heuristic on top 25% / bottom 25% with > 70% concordance

If concordance fails, the heuristic might be wrong; investigate before swapping.

---

## 3. Retention Predictor v0 — Scene-Math Model

### 3.1 What it predicts

Given a planned/assembled asset, return predicted median retention curve as 6 anchor points: `[0s, 1.5s, 7s, 25s, 50s, 60s]` → fractions of viewers remaining.

### 3.2 Heuristic formula

Base curve per vertical (from public benchmarks):

```yaml
# per-vertical base retention curves (fractions remaining)
satisfying_loop:   {0: 1.00, 1.5: 0.85, 7: 0.75, 25: 0.65, 50: 0.55, 60: 0.50}
cute_animal:       {0: 1.00, 1.5: 0.80, 7: 0.70, 25: 0.55, 50: 0.45, 60: 0.42}
miniature_world:   {0: 1.00, 1.5: 0.75, 7: 0.65, 25: 0.50, 50: 0.40, 60: 0.38}
what_if:           {0: 1.00, 1.5: 0.78, 7: 0.62, 25: 0.45, 50: 0.32, 60: 0.30}
comedy_reaction:   {0: 1.00, 1.5: 0.85, 7: 0.78, 25: 0.65, 50: 0.55, 60: 0.50}
relaxing_ambient:  {0: 1.00, 1.5: 0.78, 7: 0.70, 25: 0.62, 50: 0.55, 60: 0.52}
emotional_story:   {0: 1.00, 1.5: 0.80, 7: 0.68, 25: 0.55, 50: 0.45, 60: 0.42}
```

### 3.3 Adjustments

```
adjusted_curve[t] = base_curve[t]
                    * hook_score_multiplier         # 0.85 - 1.15 from Hook Engine v0
                    * scene_density_multiplier      # cuts/min in vertical band
                    * anti_pattern_penalty          # multiplier from anti-pattern dict
                    * character_consistency_bonus   # +0.05 if recurring character
```

### 3.4 Anti-pattern dictionary (Phase 0 seed)

Bootstrap with 20 hand-curated entries the operator commits at Day 14:

```yaml
- pattern: hook_lying
  description: text promises content not delivered by 25s
  penalty: 0.80

- pattern: pacing_static_start
  description: no visual change in first 2 seconds
  penalty: 0.85

- pattern: density_too_high_start
  description: > 3 cuts in first 3 seconds (overwhelms)
  penalty: 0.92

- pattern: voiceover_pre_visual
  description: voice begins before visual hook lands
  penalty: 0.88

# ... 16 more, hand-curated from operator's reference library reviews
```

### 3.5 Validation
Compare predicted curve vs actual after each asset's first 48 hours of retention data. Predictor MAE (mean absolute error) target ≤ 0.15 by Asset #30.

### 3.6 Transition to v1
When ≥ 100 assets have full retention curves, train a small model (gradient boosting on features: hook score, scene density, vertical, character presence, asset length) predicting per-checkpoint retention. Validate against the heuristic.

---

## 4. Thumbnail CTR Ranker v0 — Heuristic + Crowd Reference

### 4.1 What it ranks
Given N thumbnail candidates for an asset, rank them by predicted CTR.

### 4.2 Per-thumbnail scoring

```python
def thumbnail_score(thumb):
    s = 0.0
    # Visual presence (40%)
    if has_face_or_eyes(thumb):               s += 0.20
    if has_high_contrast(thumb):              s += 0.10
    if has_color_pop(thumb):                  s += 0.10

    # Composition (25%)
    if center_or_rule_of_thirds(thumb):       s += 0.10
    if subject_isolation(thumb):              s += 0.15

    # Text (20%)
    if has_text_overlay(thumb):
        if text_word_count_in(thumb, 1, 4):   s += 0.10
        if text_high_contrast_against_bg:     s += 0.10

    # Aether brand (15%)
    if has_aether_watermark(thumb):           s += 0.05
    if vertical_aesthetic_match(thumb):       s += 0.10

    return min(1.0, s) * 100
```

### 4.3 Reference-channel cross-check

For each candidate, fetch top-10 thumbnails from 3 reference channels in the same vertical. Compute embedding similarity. Thumbnails *too similar* (> 0.85 cosine) flagged as derivative — operator chooses whether to keep.

### 4.4 A/B alternative (Phase 2+)
YouTube Studio's built-in thumbnail A/B test (now broadly available) — use it for top-performing assets where 2 thumbnails score within 5 points of each other.

### 4.5 Transition to v1
When ≥ 200 thumbnails have ≥ 7-day CTR data, train CTR predictor on visual embeddings (CLIP or DINOv2) + heuristic features. Replace heuristic ranker with predictor + heuristic ensemble.

---

## 5. Trend Intelligence v0 — Curated Sources

### 5.1 What it does
Surface daily trending opportunities per vertical from public sources without any learned ranking.

### 5.2 Sources (poll daily)

| Vertical | Source(s) | Cost |
|----------|-----------|------|
| Satisfying | r/oddlysatisfying, r/ASMR (visual), YouTube Trending #shorts | Free |
| Cute animal | r/aww, r/AnimalsBeingDerps, TikTok #animals | Free |
| Miniature world | r/MiniatureRoom, r/diorama, YouTube #miniature | Free |
| What-if | r/WhatIf, r/AskScience top monthly | Free |
| Comedy reaction | TikTok #reaction, YouTube Trending comedy | Free / RapidAPI scrape |
| Relaxing | r/ASMR, YouTube #relaxing | Free |
| Emotional | r/UpliftingNews, r/MadeMeSmile | Free |

### 5.3 Ranking (no ML)
- Recency × engagement velocity × novelty (against last 30 days of Aether outputs)
- Top 5 per vertical surface in the daily Ideation queue

### 5.4 Transition to v1
When ≥ 50 published assets, weight sources by how often each source produced a hit (asset > median performance for vertical).

---

## 6. Recommendation Engine v0 — Just Sort by Cost / Predicted ROI

### 6.1 Cold-start ROI formula
```
expected_value = predicted_retention_at_50s
               * platform_revenue_per_view_estimate
               * 1000  # per 1K views

cost = (hook_eng_cost + script_cost + image_cost + video_cost
       + voice_cost + edit_compute_cost)

roi = expected_value / cost
```

`predicted_retention_at_50s` comes from Retention Predictor v0. `platform_revenue_per_view_estimate` is a per-vertical constant from public RPM data (refreshed quarterly):

```yaml
# USD per 1000 views, conservative Shorts estimates
satisfying:  0.04
cute_animal: 0.05
miniature:   0.04
what_if:     0.06
comedy:      0.05
relaxing:    0.03
emotional:   0.04
```

### 6.2 Daily operator queue
After ideation generates 50 concepts, the Recommendation Engine ranks them by ROI and surfaces top 10 to the Concept Gate. Operator picks 1-5.

---

## 7. Auto-Optimization Engine v0 — Manual Weekly Review

### 7.1 What replaces the auto loop
In Phase 0-1, the "auto-optimization" is a **weekly Sunday review** by the operator, surfaced as a dashboard report:

```
Weekly Auto-Opt Report — Week of YYYY-MM-DD
────────────────────────────────────────────
Published this week:        N assets
Median retention @ 50s:     X%   (Δ vs last week: ±Y%)
Top performer:              [asset link]   (Z views, R% retention)
Worst performer:            [asset link]   (Z views, R% retention)

Anti-patterns triggered:    [list, sorted by frequency]
New anti-patterns proposed: [scene-critic agent suggestions]

Hook score correlation:     pearson(predicted, actual) = c
Thumbnail score correlation: pearson(predicted, actual) = c

Suggested rule weight adjustments:
  - visual_score weight:    0.35 → 0.32 (less predictive than expected)
  - text_score weight:      0.20 → 0.24 (more predictive than expected)
```

Operator reviews + commits weight changes via a single PR.

### 7.2 Transition to v1
At Asset #100, the weekly review becomes an automated job that proposes weight changes; operator still approves the PR before merging.

---

## 8. Bootstrap Reference Library

### 8.1 What it is
A folder `data/seeds/reference_library/<vertical>/` with 30-50 hand-picked top-performing shorts per vertical (downloaded YouTube URLs and metadata, NOT the videos themselves — for legal reasons).

### 8.2 Schema per entry
```yaml
- url: https://youtube.com/shorts/...
  channel: ...
  views_at_capture: ...
  date_captured: 2026-05-13
  retention_curve: [1.0, 0.85, 0.72, 0.58, 0.45, 0.40]  # if available
  hook_visual: "tight close-up on perfect dough; chef's hand poised with knife"
  hook_audio: "wood-on-marble click as knife taps"
  hook_text: ""
  notes: "Loop closure on second viewing reveals dough was a clay sculpture"
```

### 8.3 How it's used
- Hook Engine compares generated hooks to library hooks via embedding cosine for novelty scoring
- Operator references during weekly review
- New library entries added monthly

---

## 9. Cold-Start Confidence Bands

The heuristic models report scores AND confidence:

```
HookEngineResult:
  score: 78.4
  confidence: "low"   # because dataset N < 50
```

The dashboard displays low-confidence scores differently (greyed; "heuristic only"). This prevents the operator from over-trusting the system in early phases.

---

## 10. Anti-Slop Cold-Start Defenses

In Phase 0-1, without learned quality models, anti-slop relies on:

1. **Tier-1 model selection** — only Veo 3 / Kling 2.0 / Flux Pro / ElevenLabs v3 (no fallback to slop-tier models even if cheaper)
2. **Human Cut Gate** — non-negotiable per-asset operator review
3. **Pre-flight checklist** at Cut Gate (see `CONTENT_STRATEGY_ENGINE.md` §20)
4. **Vision QA on character consistency** — even without learned model, CLIP cosine between generated frame and reference image catches 80% of identity drift
5. **First-frame test** — every asset's first frame is rendered and scored against the visual_score heuristic before assembly

---

## 11. What Happens If Cold-Start Heuristic Picks Are Bad?

The heuristic is *biased toward the operator's intuition encoded in the rules*, not optimal. So the expected first-50-asset profile is:

- Cold-start picks the operator's taste-shaped content
- Retention data validates or contradicts that taste
- Weekly retros tune the rules
- By Asset #50, heuristic agrees with data ~70% of the time
- By Asset #100, ML version graduates and replaces

If by Asset #50 the heuristic-data concordance is < 50%, that's a signal that the operator's taste is misaligned with the audience. Triggers a strategy retrospective.

---

## 12. Cold-Start Summary Table

| Engine | v0 (Phase 0-1) | v1 transition criterion |
|--------|----------------|--------------------------|
| Hook scorer | Heuristic rules + novelty embedding | 50 published + 10 with retention data |
| Retention predictor | Per-vertical base curves + multipliers | 100 published assets with full curves |
| Thumbnail CTR ranker | Visual heuristic + brand check | 200 thumbs with 7-day CTR data |
| Trend Intelligence | Curated public sources, recency-ranked | 50 published assets (source weighting) |
| Recommendation | ROI = predicted retention × RPM ÷ cost | 50 published assets |
| Auto-Optimization | Manual weekly operator review | 100 published assets |

---

*Heuristic gets you to Asset 50. Asset 50 gets you to the model. The model gets you to scale. None of it happens without Day 14's first publish.*
