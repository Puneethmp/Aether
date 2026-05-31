# Aether — Content Strategy Engine

> The frameworks that decide *what* gets made, *how* it's structured, and *why* it should retain. Treated as engineering, not as creative inspiration. Every concept here maps to a measurable signal in the pipeline.

---

## 1. First Principles

### 1.1 Retention is destiny
The algorithm rewards watch-time above all else. Every framework in this document serves a measurable retention curve. If a concept here cannot be tied to a watch-time signal, it doesn't ship.

### 1.2 Emotion > information
Educational content competes with the next-best educator. Emotional content competes with the viewer's mood. Aether is bet on the second category because it has fewer well-capitalized competitors and stronger compounding.

### 1.3 Visual language > spoken language
Every framework here assumes the viewer's audio may be off, the language may be alien, and the attention budget is < 1 second on first impression. Visuals carry the message; voice is enhancement.

### 1.4 Repetition is leverage; sameness is death
Recurring characters, recurring framing, recurring sound cues compound into IP. Identical hooks across episodes kill the channel. The framework draws this line explicitly.

---

## 2. Retention Mechanics

### 2.1 The 4-checkpoint retention model

For a 60-second Short, Aether's retention model has four checkpoints:

| Checkpoint | Time | Required action | Drop-off cost |
|-----------|------|------------------|---------------|
| Hook entry | 0-1.5s | Triple stimulus (visual + audio + text overlay) | Up to 70% drop typical |
| Curiosity deepening | 1.5-7s | Visual change OR question seed | Up to 30% drop |
| Emotional pay-off | 7-25s | Reveal, satisfying motion, or character moment | Up to 15% drop |
| Loop closure | 50-60s | Resolve hook OR provoke replay | < 10% drop |

The Scene Planner aligns scene boundaries to these checkpoints. The Retention Analyzer attributes drop-offs back to specific scenes and feeds the data into the Hook Engine.

### 2.2 Replayability mechanics

- **Loop closure** — the final frame visually echoes the opening frame; encourages auto-replay
- **Easter egg** — small detail planted that rewards a second viewing
- **Pattern reveal** — a hidden pattern visible only on second watch
- **Variation set** — multiple short variations of a concept released as a sequence

### 2.3 Watch-time per asset target

| Vertical | Length | Target avg watch | Target % completed |
|----------|--------|------------------|---------------------|
| Satisfying loop | 30s | 28s (93%) | 70% |
| Cute animal micro | 45s | 38s (84%) | 55% |
| Miniature world | 60s | 48s (80%) | 40% |
| What-if | 45s | 35s (78%) | 35% |
| Comedy reaction | 30s | 26s (87%) | 65% |
| Relaxing ambient | 60s | 52s (87%) | 50% |
| Emotional story | 60s | 50s (83%) | 45% |

Drops below target trigger a post-mortem in the Retention Engine.

---

## 3. Dopamine Loop Concepts

Three feedback loops drive habit-forming consumption:

### 3.1 Anticipation loop
Each scene seeds the question the next scene answers. The viewer doesn't know they're hooked; they just need to "see what happens." Implementation: every scene in the Scene Planner has an `anticipation_seed` field pointing to which scene resolves it.

### 3.2 Variation loop
Identical structure, varied content. The brain rewards recognition + slight novelty. Implementation: episode templates are stable; subject of the episode varies.

### 3.3 Surprise loop
Pattern → pattern → pattern → break. The break is the reward. Implementation: comedy and what-if verticals lean heaviest on this; satisfying loops use it sparingly.

---

## 4. Emotional Pacing Systems

### 4.1 Single-emotion rule
Every asset has one dominant emotion. Mixing dilutes the algorithmic signal and confuses the viewer.

Dominant emotion per vertical:
- Satisfying loop: **calm satisfaction**
- Cute animal: **warmth / awww-response**
- Miniature world: **wonder / cozy**
- What-if: **curiosity / intrigue**
- Comedy reaction: **surprise / laugh**
- Relaxing ambient: **regulation / sleep-adjacent**
- Emotional story: **catharsis (sad-then-resolved or hope)**

### 4.2 Emotion-time curve

For 60s short, the dominant emotion follows a shape:

```
intensity
   ▲
   │           ╱──╮
   │          ╱    ╲___
   │      ╱──╯         ╲___╮
   │   ╱─╯                 ╲╮
   │  ╱                     ╲╲___
   │ ╱                          ╲___
   └─────────────────────────────────►
   0    1.5      7        25      50   60s
   hook  rise   plateau  variation  loop
```

The plateau is critical — it's where the viewer settles into the emotion. The variation phase prevents fatigue. The loop closure encourages replay.

### 4.3 Pacing per vertical

| Vertical | Cuts per minute | Music BPM | Sound density |
|----------|----------------|-----------|---------------|
| Satisfying loop | 2-4 | 80-100 | High SFX, low music |
| Cute animal | 6-10 | 90-120 | Voice + light music |
| Miniature world | 4-6 | 70-90 | Ambient + diegetic SFX |
| What-if | 8-12 | 100-130 | Voice-led + light score |
| Comedy reaction | 12-20 | 100-140 | High SFX, punchline beats |
| Relaxing ambient | 0-2 | 60-80 | Ambient music only |
| Emotional story | 6-10 | 70-110 | Voice + score |

---

## 5. Curiosity-Gap Engineering

### 5.1 Gap types

- **Visual gap** — show partial; viewer wants the rest
- **Knowledge gap** — pose a question; viewer wants the answer
- **Outcome gap** — show setup; viewer wants the result
- **Identity gap** — show a character; viewer wants to know who

### 5.2 Gap deployment rules

- Open with a gap (any type) in the first 1.5s
- Don't close it until at least the 7s checkpoint
- Multiple gaps stack; resolve in reverse order for surprise
- A gap left fully unresolved feels like a cheat; always partial resolution + new gap

### 5.3 Anti-clickbait line

Aether does not use lying hooks. The hook must accurately describe the payoff, just framed for curiosity. Lying hooks drop session retention (the platform's longer-term watch-time metric) and trip algorithm penalties.

---

## 6. Satisfying-Motion Design

Specific to the satisfying-loop vertical, but the principles inform all visual generation.

### 6.1 Properties of satisfying motion

- **Predictable continuation** — the brain finishes the motion before it ends
- **Perfect resolution** — the motion ends at a clean state (no residue, no asymmetry)
- **Tactile suggestion** — the visual evokes a touch sensation
- **Closed gestalt** — the final frame is a complete shape

### 6.2 Categories

- Cuts (kinetic sand, soap, dough)
- Pours (slime, paint, water)
- Compressions (foam, dough, hydraulic)
- Builds (lego, miniature, woodworking)
- Cleans (transformations of disorder → order)
- Pattern formations (paint marbling, ferrofluid, kaleidoscope)

### 6.3 The 3-act satisfying loop

- **Setup (0-7s)** — show the unblemished medium
- **Action (7-50s)** — execute the satisfying transformation
- **Closure (50-60s)** — final state matches symmetry expectation; loops cleanly to setup frame

---

## 7. Audience Psychology

### 7.1 Why people watch what they watch

| Vertical | Underlying need |
|----------|----------------|
| Satisfying | Anxiety regulation; predictability craving |
| Cute animal | Parasocial empathy; oxytocin |
| Miniature world | Curiosity + cozy aesthetic + control fantasy |
| What-if | Curiosity + novelty seeking |
| Comedy reaction | Surprise + social-laugh (parasocial group) |
| Relaxing ambient | Sleep aid; background processing; co-regulation |
| Emotional story | Catharsis; emotional rehearsal |

The Hook Engine's scoring model weights hooks differently per vertical based on these underlying needs.

### 7.2 Demographic preference signals (simplified)

- **Kids:** color saturation, character expression intensity, audio energy
- **Teens:** aesthetic-coded color palettes, humor density, share-loop triggers
- **Adults:** emotional resonance, parasocial character connection, low-cognitive-load formats
- **Elderly:** slower pace, longer scene durations, less visual density

Verticals are demographically tuned but the cross-demographic appeal is engineered: cute animal works for all four, satisfying works for adults + elderly especially, what-if skews teens + adults.

---

## 8. Replayability Systems

### 8.1 Loop closure
Final frame ↔ opening frame visually rhymes. Triggers replay.

### 8.2 Easter egg
A detail (object, character cameo, hidden text) placed in a non-obvious position. Discoverable on rewatch. Cross-reference between episodes amplifies this.

### 8.3 Variation series
Same template, different subject. Viewer who finishes one wants the next; pattern-completion drive.

### 8.4 Pattern-reveal
The asset contains a structure (color sequence, motion sequence, character placement) visible only on second viewing.

---

## 9. Recurring-Character Strategy

### 9.1 Character anchor
Three recurring characters per vertical maximum (where applicable — satisfying-loop and relaxing-ambient may have zero). Each character has:
- Visual identity (locked via LoRA + reference library)
- Voice identity (locked via ElevenLabs voice + speech-pattern prompt)
- Personality bible (`packages/characters/<id>/personality.md`)
- Story arc (recurring traits / quirks across episodes)

### 9.2 IP compounding rules
- A character is "established" after 10 episodes featuring them
- After establishment, character merchandise eligible (Phase 3)
- Characters never die or get permanently removed without > 1M-view send-off

### 9.3 Cameo system
Characters from one vertical occasionally appear in another. Cross-pollination drives multi-vertical viewing.

---

## 10. Global Accessibility Strategy

### 10.1 Visual-first composition rules
- No text overlay required to understand the asset's core appeal
- Subtitles for any voice content (burned-in, styled)
- Cultural references avoided unless universal (food, animals, weather)
- Color symbolism considered (red ≠ good everywhere; check via cultural-palette guide)

### 10.2 Voice strategy
- Narration optional per asset; if used, kept under 20 words for short-form
- Voice languages prioritized: English (global), Spanish (LatAm + Spain), Indonesian (SEA), Portuguese (BR), Hindi (IN), Arabic (MENA)
- Phase 2: multilingual variants via voice clone + lip-sync (where applicable)

### 10.3 SFX universality
Sound design uses universal sonic cues (drips, clicks, gentle music) rather than culturally-coded sounds.

---

## 11. Low-Language Dependency Strategy

### 11.1 The "audio-off, language-unknown" test
Before approving any cut at the Cut Gate, the operator plays it with audio off and asks: *does this still work?*

If no → re-cut with stronger visual storytelling.

### 11.2 Title strategy
- Titles in English (global discovery)
- Phase 2: titles localized to top 5 viewer regions per asset

### 11.3 Hook strategy
- The 0-1.5s hook is 100% visual + SFX (no required voice or text)
- Optional text overlay reinforces but is not required

---

## 12. Visual Storytelling Strategy

### 12.1 The 3-shot story (for emotional / what-if verticals)
- **Shot 1 (0-7s):** establish character + situation
- **Shot 2 (7-40s):** introduce tension
- **Shot 3 (40-60s):** resolve or leave on cliffhanger

### 12.2 The cozy aesthetic (miniature / cute animal)
- Warm light, soft shadows
- Tactile materials (wood, fabric, soft moss)
- Cluttered intentional composition (vs. minimalist)
- Eye-level character framing

### 12.3 The clean aesthetic (satisfying / relaxing)
- High contrast (object vs. background)
- Negative space
- Center-framed action
- Studio lighting (no atmosphere)

---

## 13. Hook Formulas

### 13.1 The Triple-Hook Formula (universal)

Every Aether short opens with three simultaneous stimuli in the first 1.5s:

1. **Visual hook** — a frame the viewer hasn't seen before
2. **Audio hook** — a sound that cues attention (click, drop, gasp, music sting)
3. **Text/title hook** — overlay text with a curiosity gap

### 13.2 Vertical-specific hook patterns

**Satisfying loop:**
- Show the unmade state + tool poised
- Sound: tool contact cue
- Text: optional, e.g., "Perfect cut?"

**Cute animal:**
- Tight character close-up mid-emotion
- Sound: character vocalization
- Text: "When she realizes..."

**Miniature world:**
- Pull-back reveal from extreme close-up
- Sound: tiny-world SFX (small wind, tiny footsteps)
- Text: "Inside the [object]"

**What-if:**
- Visual contradiction (familiar object in unfamiliar context)
- Sound: dramatic sting
- Text: "What if [premise]"

**Comedy reaction:**
- Setup frame implying the punchline is coming
- Sound: setup-cue (snare, foley)
- Text: punchline tease

**Relaxing ambient:**
- Calming visual already in motion
- Sound: ambient bed
- Text: minimal or absent

**Emotional story:**
- Character mid-expression
- Sound: musical motif
- Text: emotional question

---

## 14. Pacing Frameworks

### 14.1 The 60-second pace map

```
0────1.5────7────25────50────60
HOOK  TURN  BUILD  PIVOT  LOOP
```

- **HOOK (0-1.5s):** triple stimulus
- **TURN (1.5-7s):** first visual change
- **BUILD (7-25s):** main content
- **PIVOT (25-50s):** variation or escalation
- **LOOP (50-60s):** closure

### 14.2 Pace audit per asset
The Scene Planner generates a pace audit alongside the shot list — duration per phase relative to the model. Deviations require justification.

---

## 15. Emotional Timing Systems

### 15.1 Emotional density cap
Maximum one emotional shift per 7 seconds. More than that overwhelms; less than that bores.

### 15.2 Catharsis placement
If the asset uses an emotional arc (e.g., sad → resolved), the resolution lands at 50-55s. Earlier, and the viewer drops; later, and the algorithm misreads.

### 15.3 Silence as punctuation
Two-second silences (no music, no SFX) immediately before the loop closure create emphasis. Used sparingly.

---

## 16. Engagement Triggers

Specific micro-techniques that boost measurable engagement:

- **First-frame face** — human or anthropomorphized face in the first frame (boosts CTR + early retention)
- **Eye contact** — character looking at camera at minimum once per asset
- **Sudden silence** — 200ms drop before key beat
- **Color pop** — single saturated color against muted palette
- **Center fixation** — eye-tracking studies show center-framed content holds attention longer in Shorts format
- **Closed-caption framing** — text overlay at top-third (typical thumb-position-safe zone)

---

## 17. Scroll-Stopping Strategies

### 17.1 Pre-attentive features
The viewer's brain processes the first frame in ~50ms before deciding to scroll. Features the brain pre-attentively notices:
- High color contrast
- Faces / eyes
- Motion vectors
- Symmetry break

Every asset's first frame is QA'd against this list.

### 17.2 The "stop, then linger" model
Many channels optimize for stop. Aether optimizes for stop + linger. The hook stops; the next 5 seconds lock in.

---

## 18. Shorts Optimization Principles

### 18.1 Format
- Vertical 9:16
- 1080×1920 minimum
- 30fps (60fps for satisfying)
- Burned-in captions
- < 60s

### 18.2 Algorithm-friendly behaviors
- Consistent posting schedule (helps algorithmic learning)
- Stable channel theme (algorithm clusters viewers)
- Quick-to-post + quick-to-respond-to-comments behavior in first 48 hours
- Internal cross-linking via end screens and pinned comments

### 18.3 The thumbnail caveat
Shorts use a frame from the video as thumbnail. The first-frame strategy carries doubly: it's both the scroll-stopper AND the thumbnail.

---

## 19. Closed-Loop Learning

The Content Strategy is itself a learning system. Every asset feeds:

1. Retention data → Hook Engine's scoring model
2. CTR data → Thumbnail Engine's CTR predictor
3. Comment sentiment → Concept ranking
4. Share rate → Variation engine's "what to make more of"
5. Drop-off attribution → Scene Planner's "what scene types to avoid"

The strategy on Day 1 is informed by industry baselines. By Month 3, it's informed by Aether's own data. By Month 12, the closed loop is the strategy's primary input.

---

## 20. Quality Gates (Operator Checklist)

Before any asset publishes, the operator confirms:

- [ ] Audio-off test passes (asset works mute)
- [ ] Single dominant emotion is clear
- [ ] Triple hook fires in first 1.5s
- [ ] Loop closure is intact
- [ ] No identifiable AI artifacts
- [ ] Character consistency held across all shots (where applicable)
- [ ] Subtitle accuracy spot-checked
- [ ] Loudness within target (-14 LUFS YT / -16 LUFS TikTok)
- [ ] Title is curiosity-coded, not lying
- [ ] First-frame thumbnail is scroll-stopping

The dashboard's Cut Gate UI presents this checklist with one-click affirmations.

---

*Strategy is a model. Models get retrained. Aether's strategy retrains every week.*
