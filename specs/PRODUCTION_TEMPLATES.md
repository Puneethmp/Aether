# Aether — Production Templates & Methodologies

> Consolidates: character bible template, LoRA training workflow, prompt eval harness spec, A/B testing methodology, and topic-dedup logic. Each section is short and operational.

---

## 1. Character Bible Template

Every recurring character has a character bible at `packages/characters/<character-id>/personality.md`. The bible is the single source of truth for the character's identity, voice, and behavior — referenced by Scene Planner, Voice Engine, and Script Agent.

### 1.1 Bible structure

```markdown
---
id: lumi
name: Lumi
vertical: cute_animal
status: experimental    # experimental | active | retired
created_at: 2026-05-13
episodes_appeared: 0
total_views: 0
---

# Lumi — Character Bible

## Species & Visual Identity
- Species: stylized small mammal (specific look defined in reference library)
- Color palette: cream + soft caramel + black-tipped ears
- Distinguishing feature: oversized eyes, small notched ear
- Size in frame: typically occupies center 40-60% vertical

## Personality
- Curious but cautious
- Slow to anger; easily delighted
- Tendency: investigates new objects by tilting head
- Vocalizations: soft trills, occasional sneeze

## Voice
- ElevenLabs voice ID: <voice_id>
- Settings: stability 0.55, similarity_boost 0.80
- Style: rarely speaks; narrator describes Lumi's reactions instead

## Behavioral Bible
- Will: explore, hide, share, befriend
- Won't: fight, flee dramatically, speak in full sentences

## Style Reference
- Primary reference: packages/characters/lumi/references/front.png
- LoRA path: models/loras/lumi_v0_2.safetensors
- Identity prompt fragment (injected into generation): "Lumi: stylized small cream-and-caramel mammal with oversized eyes and small notched ear, gentle expression, soft fur texture"

## Episode History
(populated automatically; do not edit by hand)
```

### 1.2 Bible lifecycle
- **Experimental:** First 5 episodes; character can be revised
- **Active:** Confirmed; locked aesthetically; expanded
- **Retired:** No new episodes; back-catalog preserved

### 1.3 First three characters (Phase 1 seed)

The IMPLEMENTATION_ROADMAP designates three Phase 1 characters. Bibles to be written at Phase 0 Day 7-8.

---

## 2. LoRA Training Workflow

LoRAs lock visual identity. One LoRA per recurring character (for cute animal, miniature world, emotional story verticals). Satisfying-loop and ambient verticals usually don't need LoRAs.

### 2.1 When to train a LoRA

- Character has > 5 episodes scripted/planned
- Identity drift detected across episodes (CLIP similarity between reference and generated frames < 0.78)
- Character bible is locked (no more aesthetic revisions expected)

### 2.2 Training data preparation

**Minimum:** 20 high-quality reference images of the character in varied poses + lighting.

**Generation strategy:**
1. Operator generates 100 candidate images via Flux Pro using the character's identity prompt + seed variation
2. Manual selection: pick best 20 — varied pose, expression, angle, lighting
3. Tag each image: `lumi`, `cute_animal`, plus pose/angle tags (e.g., `front_view`, `three_quarter`, `ear_perked`)

### 2.3 Training pipeline (Replicate Flux LoRA)

```bash
# Pseudocode for the training command
replicate train ostris/flux-dev-lora-trainer \
  --steps 1500 \
  --rank 16 \
  --learning_rate 0.0004 \
  --input_images lumi_training_set.zip \
  --trigger_word lumi
```

Cost: ~$2-4 per LoRA training run. Time: 30-60 minutes.

### 2.4 Evaluation

After training:
1. Generate 30 test images using the LoRA across varied prompts
2. CLIP similarity score against original reference set (target > 0.82)
3. Operator visual review: identity holds in 25+/30 images?
4. If pass: register in `character_loras` table; deploy
5. If fail: tune training data + retry (usually means more pose variety)

### 2.5 Deployment

```sql
UPDATE characters
SET lora_path = 'models/loras/lumi_v0_2.safetensors'
WHERE id = '<character_id>';
```

Scene Planner picks up the new LoRA on next generation. Old LoRA archived (not deleted) for rollback.

### 2.6 LoRA versioning
- Format: `<character>_v<major>_<minor>.safetensors`
- Major bump on retraining with new data
- Minor bump on parameter tweaks
- Old versions retained 90 days

---

## 3. Prompt Eval Harness Spec

Every prompt in `packages/prompts/library/` has at least one eval test. Regression-tested in CI on every prompt change.

### 3.1 Eval structure

```yaml
# packages/eval/datasets/hooks/satisfying_loop_v1.yaml
prompt_name: hook_satisfying_loop
prompt_version_under_test: 0.4.0

test_cases:
  - id: tc_001
    inputs:
      concept: "kinetic sand cut with hidden colored core"
      vertical: satisfying_loop
    expected:
      hook_count_min: 15           # at least 15 hook candidates
      hook_score_min: 60           # at least one hook scores >= 60
      contains_text_overlay: true  # at least 80% have text overlay
      avg_word_count_max: 8        # text overlay short
      novelty_score_min: 0.5       # at least one hook > 0.5 novelty
    weight: 1.0

  - id: tc_002
    inputs:
      concept: "paint marbling in slow motion"
      vertical: satisfying_loop
    expected:
      # ...

# ... 8-12 test cases per prompt minimum
```

### 3.2 Eval execution

```bash
uv run aether-eval --prompt hook_satisfying_loop --dataset hooks/satisfying_loop_v1.yaml
```

Output:
```
Eval: hook_satisfying_loop v0.4.0
Dataset: hooks/satisfying_loop_v1.yaml
Total: 10 cases | Passed: 9 | Failed: 1 | Pass rate: 90%

FAIL tc_007:
  - novelty_score_min FAIL (got 0.42, expected >= 0.5)

Cost: $0.32 | Wall-clock: 47s
```

### 3.3 CI integration

- Pull requests touching `packages/prompts/library/` automatically run the eval harness on the changed prompts
- Pass threshold: regression must not drop > 5 percentage points
- Bumping a prompt's `version` allows pass-rate to reset (intentional behavior change)

### 3.4 Weekly regression run

Sunday 02:00 IST cron runs the full eval suite. Results posted to Slack. Drift detected → operator review on Monday.

### 3.5 Eval costs
- ~$0.30 per prompt eval
- ~30 prompts in the library by Phase 2
- Weekly cost: ~$9 (~₹750)

Acceptable; budgeted.

---

## 4. A/B Testing Methodology

### 4.1 What we A/B test

| Layer | Variable | Phase |
|-------|----------|-------|
| Hooks | Hook variant within same script | Phase 1+ |
| Thumbnails | 2 candidates per asset | Phase 2+ (YouTube native) |
| Titles | Per-platform title variants | Phase 2 |
| Pacing | Scene density variation | Phase 3 |
| Voice | Same script, different voice | Phase 3 |

### 4.2 Sample size requirements

For 80% power, alpha 0.05, detecting 10% lift:
- Conversion-rate-like metrics (CTR): ~~ 5,000 impressions per variant
- Retention metrics (continuous): ~~ 50 viewers per variant for crude estimates; 500 for confident

**Implication:** A/B tests are meaningful only on assets that get > 10K impressions. Smaller assets: signal too noisy; skip A/B; pick on heuristic.

### 4.3 Statistical methodology

Use Bayesian A/B (Beta-Binomial for CTR, Normal for retention). Decision rule: "Variant A wins" when probability A > B exceeds 95%.

Why Bayesian: peeking-safe, intuitive output, smaller sample sizes for clear winners.

Library: `python -m aether.eval.ab` wrapping `scipy.stats.beta` for CTR; `pymc` or hand-rolled for retention if needed.

### 4.4 Reported output

```
Hook A/B for asset <id>
Variant A: 1,234 impressions, 4.2% CTR
Variant B: 1,201 impressions, 5.1% CTR
P(B > A) = 0.94                       # below threshold
Effect size: +0.9pp                   # small
Decision: continue (need more data)
```

### 4.5 Multi-arm bandit (Phase 3+)

Once volume justifies, replace fixed A/B with Thompson Sampling:
- Allocates traffic dynamically to better variants
- Reduces opportunity cost of testing
- Implementation: `vowpalwabbit` or hand-rolled with `numpy`

### 4.6 Multi-comparison correction

When testing > 2 variants or running > 1 test simultaneously per asset:
- Use Bonferroni correction on alpha (alpha / N comparisons)
- Or report all results without binary decisions; operator interprets

---

## 5. Topic Deduplication Across Verticals

With 7 verticals running, duplicate-topic risk grows. The Topic Dedup Engine prevents Aether from cannibalizing itself.

### 5.1 Dedup logic

At Concept Gate, every proposed concept is embedded and checked against:
1. **Last 90 days of all Aether concepts** (cross-vertical)
2. **Last 12 months of same-vertical concepts**

```python
def is_duplicate(concept_embedding):
    nearest_90d = qdrant.search(
        "concepts",
        concept_embedding,
        filter={"created_at": "last_90d"},
        limit=1
    )
    if nearest_90d[0].score > 0.85:
        return True, "duplicate_recent_cross_vertical"

    nearest_same_vertical = qdrant.search(
        "concepts",
        concept_embedding,
        filter={"vertical": vertical, "created_at": "last_365d"},
        limit=1
    )
    if nearest_same_vertical[0].score > 0.92:
        return True, "duplicate_same_vertical"

    return False, None
```

### 5.2 Thresholds explained
- 0.85 cross-vertical: same topic in different vertical is *allowed* but flagged for operator decision (might be intentional)
- 0.92 same-vertical: very similar in same vertical = block (re-uses get diminishing returns)

### 5.3 Operator override
If a near-duplicate is intentional (e.g., a series variation), operator can override at the Concept Gate with a stated reason. Logged.

### 5.4 Cross-character dedup
For verticals with recurring characters, "duplicate" includes character-action pairs:
- Lumi + sneezing in episode 8 ≠ blocking another Lumi episode
- Lumi + the-exact-same-sneeze-context in episode 9 → block

Embedding includes character_id + action descriptor.

### 5.5 Series intentional re-use
Series are an exception: a "Lumi explores X" series intentionally reuses the framing. Tagged at concept generation; dedup engine skips series-tagged concepts.

---

## 6. Operational Cadence Summary

| Task | Frequency | Owner | Duration |
|------|-----------|-------|----------|
| Eval regression run | Weekly (Sunday 02:00) | Cron | 30 min |
| LoRA evaluation | Per training | Operator | 15 min |
| A/B result review | Per test conclusion | Operator | 5 min |
| Topic dedup audit | Continuous | System | (auto) |
| Character bible update | Per major character milestone | Operator | 10 min |
| Competitor digest review | Monthly (1st Monday) | Operator | 30 min |

---

## 7. The Quality Compound

These templates and methodologies are individually small. Combined, they're how Aether stays above the slop line at scale: every character has an enforceable bible, every prompt has a regression test, every variant decision is statistically grounded, and every concept clears a dedup pass before generation cost is sunk.

Without these, the architecture is a paper studio. With these, it's a production engine.

---

*Templates aren't bureaucracy. They're the difference between a one-channel hobby and a studio.*
