# Aether — Competitor Intelligence Framework

> The architecture suite waved at differentiation. This document operationalizes it: which competitors to track per vertical, how to extract signal, and how to convert their wins/losses into Aether's pipeline inputs.

---

## 1. Why This Layer Matters

Without competitor intelligence, the Hook Engine and Trend Engine learn from *public viral signals only* — which is what every AI-content shop is doing. Aether's edge isn't being faster than them; it's reading the same signals and *picking better*. That requires knowing what they're already doing.

The goal of this layer:
1. Identify the 3-5 dominant accounts per vertical
2. Track their cadence, format evolution, retention proxies
3. Reverse-engineer hooks that work; avoid hooks that look identical
4. Anticipate format saturation (when a hook works → everyone copies it → it stops working)

---

## 2. Per-Vertical Competitor Map (Research Template)

This is a template — Phase 0 Day 14 deliverable is filling this in with real data after 4-6 hours of desk research.

### 2.1 Satisfying Loop

```yaml
tier_1_competitors:           # > 5M subs, primary reference
  - channel: "<TBD>"
    platform: youtube
    subs: ?
    avg_views_per_short: ?
    cadence_per_week: ?
    primary_hook_archetype: ?
    aesthetic_signature: ?

tier_2_competitors:           # 1-5M subs
  - channel: "<TBD>"
    # ...

emerging_competitors:         # < 1M subs but high velocity
  - channel: "<TBD>"
    # ...

differentiation_axes:
  - axis: "tactile material"
    options: [sand, soap, dough, paint, slime, fabric, ice]
    aether_starts_with: sand    # least saturated, broadest appeal
  - axis: "camera language"
    options: [top-down static, slow-rotate, macro-pull, hand-held]
    aether_starts_with: top-down static
  - axis: "audio bed"
    options: [ASMR mic only, music + SFX, music only]
    aether_starts_with: ASMR mic + light music
```

### 2.2 Cute Animal Micro-Stories

```yaml
tier_1_competitors:
  - channel: "<TBD>"
    # Note: many "cute animal" accounts are real-animal compilations.
    # Aether's stylized AI animal positioning is uncrowded — verify per research.

differentiation_axes:
  - axis: "realism vs stylized"
    options: [hyperrealistic AI, semi-realistic, fully stylized cartoon]
    aether_starts_with: semi-realistic    # avoids slop-tier hyperrealism + safer than real-animal
  - axis: "narrative complexity"
    options: [single emotional beat, 3-shot mini-story, recurring saga]
    aether_starts_with: single emotional beat
  - axis: "voice presence"
    options: [no voice, narrator, character voice line]
    aether_starts_with: narrator (3-5 word lines)
```

### 2.3 Miniature World

```yaml
tier_1_competitors:
  - channel: "<TBD>"

differentiation_axes:
  - axis: "scale ambiguity reveal"
    options: [pull-back reveal, top-down comparison, no reveal]
    aether_starts_with: pull-back reveal
  - axis: "world cohesion"
    options: [one-off settings, recurring world, sprawling universe]
    aether_starts_with: recurring world (compounds IP)
```

### 2.4 What-If

```yaml
differentiation_axes:
  - axis: "premise category"
    options: [physics, biology, history, technology, everyday]
    aether_starts_with: everyday      # most accessible, lowest research load
  - axis: "answer structure"
    options: [factual answer, speculative scenario, visual demonstration]
    aether_starts_with: visual demonstration
```

### 2.5 Comedy Reaction

```yaml
differentiation_axes:
  - axis: "comedy archetype"
    options: [absurd, observational, pratfall, irony, character-driven]
    aether_starts_with: absurd     # most language-independent
```

### 2.6 Relaxing Ambient

```yaml
differentiation_axes:
  - axis: "loop length"
    options: [< 30s, 1-3 min, 5-10 min]
    aether_starts_with: < 30s for Shorts; compile longer for YT
  - axis: "visual layer"
    options: [generative abstract, scene-with-motion, weather/nature]
    aether_starts_with: scene-with-motion
```

### 2.7 Emotional Story

```yaml
differentiation_axes:
  - axis: "emotion target"
    options: [sad-then-resolved, hopeful, awe, wholesome]
    aether_starts_with: wholesome   # safest for monetization
  - axis: "narration style"
    options: [first-person, third-person, character-dialog, text-overlay only]
    aether_starts_with: text-overlay only   # globally accessible
```

---

## 3. Signal Extraction Protocol

Per tracked competitor, weekly automated capture into `competitor_signals` table:

### 3.1 Public data points
- Latest 10 uploads (title, thumbnail URL, publish time, view count, like count, comment count)
- Subscriber count
- Recent upload cadence (videos / week, rolling 4-week average)
- Title patterns (template if any)
- Thumbnail aesthetic (color palette extracted via dominant-color clustering)

### 3.2 Inferred signals
- Outlier detection: which of their videos beat their own median by > 3σ?
- Hook structure (visual + audio extracted via Whisper on first 3s)
- Topic clustering (embed titles; cluster monthly to identify their bets)

### 3.3 Storage
```sql
-- supplementary table (extends the schema)
CREATE TABLE competitor_signals (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    competitor      TEXT NOT NULL,
    vertical        vertical_t NOT NULL,
    platform        platform_t NOT NULL,
    captured_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    video_id        TEXT NOT NULL,
    title           TEXT,
    thumbnail_url   TEXT,
    views           BIGINT,
    likes           INTEGER,
    comments        INTEGER,
    published_at    TIMESTAMPTZ,
    hook_transcript TEXT,                   -- first 3s Whisper transcript
    is_outlier      BOOLEAN NOT NULL DEFAULT FALSE,
    outlier_zscore  NUMERIC(5,2),
    embedding       VECTOR(1024),
    UNIQUE(competitor, video_id)
);
```

### 3.4 Polling rules
- Tier 1 competitors: daily poll
- Tier 2 competitors: 3x/week poll
- Emerging competitors: weekly poll
- All polls respect API rate limits and ToS (no scraping where not permitted)

### 3.5 Rate-limit-safe sourcing
- YouTube Data API v3 (10K units/day default quota): use `search.list` + `videos.list` efficiently — costs ~3 units per video metadata pull
- For larger competitor sets: RapidAPI YouTube scrapers (~$15/mo) provide bulk access without YT API quotas
- Instagram + TikTok: official Graph + Content Discovery APIs cover their own posting accounts; for competitor data, RapidAPI providers are necessary

---

## 4. Differentiation Decisions (When to Match vs Differ)

When a tier-1 competitor's hook starts viral:

**Match (within 7 days):** If their format is *category-broad* and Aether can produce a higher-quality version. Algorithm rewards riding waves.

**Differ:** If the format is *trademark-tight* to that creator (recognizable character, signature voice, owned aesthetic). Copying creates legal + perception risk.

**Anti-match:** If the format saturates rapidly (every channel doing it within 14 days), Aether *de-prioritizes* — the algorithmic wave is closing.

Decision logic encoded in the Recommendation Engine:

```
match_score = saturation_inverse * quality_headroom * vertical_fit
saturation_inverse = 1 / (1 + count_of_channels_doing_format_in_last_14_days)
quality_headroom = 1 if Aether's pipeline > competitor's median quality, else 0.5
vertical_fit = 1 if format is in our active verticals, else 0
```

If `match_score` > 0.6 → recommend matching the format with Aether twist; else, ignore.

---

## 5. Reverse-Engineering Their Hooks

For each outlier video detected:

1. **Frame extraction:** sample 5 frames in first 3s
2. **Audio transcription:** Whisper on first 3s
3. **Pattern identification:** Claude analyzes — "what's the hook archetype?"
4. **Library update:** if novel archetype, add to `hook_archetypes.yaml`
5. **Aether response:** Hook Engine considers the new archetype for relevant verticals

This is *legitimate competitive analysis*, not copying. Aether produces original variations on identified archetypes; never copies frames or scripts.

---

## 6. Saturation Curves

Hooks have predictable lifecycle:

```
   Volume of clones
       ▲
       │            ╭───────╮
       │          ╱           ╲
       │        ╱                ╲___
       │      ╱                       ╲___
       │    ╱                              ╲_____
       └─────────────────────────────────────────► time
           T+0    T+7    T+14    T+30    T+60

           Early   Peak   Decay
           wave
```

- **T+0 to T+7:** Aether enters the wave if quality + speed fit
- **T+7 to T+14:** Wave peak; many clones; differentiation harder; Aether produces variations
- **T+14+:** Decay; Aether produces only with strong differentiation
- **T+30+:** Algorithm fatigues; Aether ignores

The Trend Engine tracks per-hook clone count to estimate position on this curve.

---

## 7. Strategic Anti-Imitation

What Aether *will not* do regardless of performance signal:

- Copy a recognizable character (even loosely)
- Use a competitor's signature voice / narrator style
- Replicate a competitor's exact title template
- Use their watermark colors
- Position as "the budget version of X" (race to bottom)

Codified in `policies/competitive_ethics.md` and reviewed at Concept Gate.

---

## 8. Monthly Competitor Review (Operator)

First Monday of each month, 30 minutes:

1. Read auto-generated competitor digest
2. Note 2-3 format trends
3. Decide: which to ride, which to ignore
4. Update differentiation axes if needed
5. Add new emerging-competitor candidates to track

Output: short note in `docs/competitive/YYYY-MM.md`.

---

## 9. Aether's Counter-Signals (Phase 2+)

Aether's own outliers become signal to:
- Update Hook Engine weights
- Generate variation sets of the winning hook
- Inform character expansion (if a character drove the win, more of them)
- Inform vertical reallocation (if one vertical's outliers dominate, scale that vertical first)

Done weekly via the Auto-Optimization report.

---

## 10. The "Don't Become a Library" Rule

Tracking competitors is *input* to decisions, not the decision. The Hook Engine sees competitor signal as one input among:
- Trend signals
- Aether's own performance history
- Operator's curatorial preferences
- Production-cost economics

The Recommendation Engine never recommends pure imitation. If a recommendation has > 0.7 cosine similarity to a known competitor asset, it's flagged and either rejected or modified before reaching the Concept Gate.

---

*Read them. Don't follow them. The signal is where they win; the moat is where they don't.*
