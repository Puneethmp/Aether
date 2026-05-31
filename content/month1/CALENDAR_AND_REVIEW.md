# The Lantern Tales — Month-1 Calendar, Retention Hypotheses & Post-Mortem

Goal: **prove an audience exists** before investing further. Publish consistently, test retention, iterate. Not monetization.

---

## PHASE 4 — 30-day publishing calendar

Cadence: **~3 posts/week** (evidence-backed sweet spot for a solo operator — consistency beats volume). Shorts on weekday mornings; the flagship long-form on Sundays (best watch-time window). Anchor **Day 1 = a Monday**; shift to your timezone's peak (IST evenings test well for an India-anchored channel — verify with your own data after week 1).

| Day | Wkdy | Type | Title | Purpose / note |
|---|---|---|---|---|
| 1 | Mon | Short 01 | The First Vampire Was Mesopotamian | Launch — strong cold-open hook |
| 3 | Wed | Short 02 | A Boy Argued With the God of Death | **Teaser for LF-01** (publish 4 days before it) |
| 5 | Fri | Short 03 | Why Every Culture Has a Flood Myth | Shareable / broad reach |
| 7 | Sun | **LF-01** | The Boy Who Argued With Death (Nachiketa) | **Flagship #1** — atmospheric, easiest to produce |
| 8 | Mon | Short 04 | The God Everyone Prays To First (Ganesha) | Recognizable Indian entry |
| 10 | Wed | Short 05 | The Saddest God in Norse Myth Isn't Loki | Broaden tradition mix |
| 12 | Fri | Short 06 | Every Story Once Belonged to a Spider (Anansi) | Lighter tone — variation rule |
| 14 | Sun | **LF-02** | The Goddess Who Walked Into Hell (Inanna) | **Flagship #2** — dread/grief |
| 15 | Mon | Short 07 | She Argued With Death for Her Husband (Savitri) | Pairs thematically w/ death sagas |
| 17 | Wed | Short 08 | The Witch Who Isn't Evil (Baba Yaga) | Reframe a known figure |
| 19 | Fri | Short 09 | Gods & Demons Worked Together (Samudra Manthan) | Epic visuals |
| 21 | Sun | **REVIEW** | *(no new post)* | First batch has ≥7-day data — run the weekly review; pick the winning format |
| 22 | Mon | Short 10 | The World Has Already Ended Four Times (Aztec) | Apocalyptic curiosity |
| 24 | Wed | Short 11* | *Data-driven* — new Short in the best format | **Built from week-1–3 retention winners** |
| 26 | Fri | Short 12* | *Data-driven* — second Short in the winning style | Double down on what retains |
| 28 | Sun | **LF-03** | Karna: The Hero the World Wronged | **Flagship #3** — hardest; produce last |
| 30 | — | **MONTH REVIEW** | *(no new post)* | 30-day post-mortem + niche go/no-go |

\*Shorts 11–12 are intentionally undefined now — they're the payoff of the loop: by week 4 the data tells you which hook style, tradition, and length retain best, and you make more of *that*. Candidate backups if needed: Maui fishing up islands (Polynesian), the Five Suns' sequel, the river goddess Ganga, the Irish otherworld.

**Production order (decoupled from publish order):** batch-produce Shorts 01–06 + LF-01 *before* Day 1 so launch week isn't fragile. Produce LF-02 during week 1, LF-03 (the hard one) during weeks 2–3.

---

## PHASE 5 — Retention hypotheses (per video)

For each: **what should retain · what could drop them · the metric that decides.** (Hook = first-3s retention / first `audienceWatchRatio` bucket; AVP = average view %.)

| Video | Should retain | Drop risk | Decisive metric |
|---|---|---|---|
| S01 Lilitu | Subverts "vampires = European"; dread | Hook feels like a history lecture | Hook ≥70% |
| S02 Nachiketa | "boy vs Death" curiosity; funnels to LF | Payoff withheld too long | Hook ≥70% + click-through to LF-01 |
| S03 Flood | Universality ("every culture"); shareable | Montage list feels dry | Shares + Hook ≥70% |
| S04 Ganesha | Familiar god + brutal hidden origin | Turn (beheading) lands too late | Hook ≥70%; AVP ≥65% |
| S05 Baldr | Emotional Norse subversion | Norse fatigue; lore overload | AVP ≥65% |
| S06 Anansi | Delight; 3-task trickster rhythm | Unfamiliar names slow the open | Hook ≥70% |
| S07 Savitri | Defiance + clever trap twist | The "trap" logic unclear | AVP ≥65% (did they stay for the twist) |
| S08 Baba Yaga | Reframe of a known villain | Vasilisa tangent drags | AVP ≥65% |
| S09 Samudra Manthan | Epic scale + Shiva/poison beat | Too many treasures listed | Hook ≥70% |
| S10 Aztec Five Suns | Apocalypse countdown + sacrifice | Four destructions feel listy | Hook ≥70%; AVP ≥65% |
| LF-01 Nachiketa | Empty-gate mystery; refused temptations | Slow middle before Yama returns | AVP ≥40%; AVD ≥4:00 |
| LF-02 Inanna | Seven-gate escalation; the hook-corpse | Mid-section before rescue sags | AVP ≥40%; retention curve has no cliff before gate 7 |
| LF-03 Karna | Cumulative injustice; the armor + the wheel | Length (12+ min); production strain | AVP ≥40%; completion of the climax segment |
| S11–12 (data) | Whatever won in weeks 1–3 | Over-fitting to one fluke video | Hook ≥75% (must beat the month's median) |

**Channel-level hypotheses to test this month:**
1. **Indian-anchored stories outperform world myths for this audience** (your authenticity edge). → compare avg AVP of Indian vs non-Indian videos.
2. **"Argued with Death" emotional hooks beat "creature/origin" hooks.** → compare hook retention by theme.
3. **Teaser-short → flagship funnel works** (S02→LF-01). → measure LF-01 traffic source = Shorts.
4. **8–9 min sagas retain better than 12+ min** at this stage. → compare LF-01/02 AVP vs LF-03.

---

## PHASE 6 — Post-mortem framework (repeatable)

### When
- **Per video:** review once it has **≥7 days** of data (YouTube analytics finalize ~48–72h; retention curve needs ~300–500 organic views to trust — below that, log only).
- **Weekly:** batch-review on the Sunday REVIEW slots (Day 21) — look across videos for patterns.
- **Monthly:** Day 30 — the niche go/no-go.

### What data to collect (per video, via YouTube Analytics API — all confirmed available)
- `views` and (Shorts) `engagedViews`
- `averageViewPercentage`, `averageViewDuration`
- Retention curve: `audienceWatchRatio` over `elapsedVideoTimeRatio` (esp. the **first bucket** = hook), `relativeRetentionPerformance`
- `subscribersGained`, `shares`, `likes`, `comments`
- **Manual (Studio only):** the Shorts "viewed vs. swiped away" number — log it by hand at the review; it is **not** in the API.
- Tag each row: pillar, tradition (Indian/world), theme (death/creature/origin/trickster/cosmic), length, hook-template.

### Thresholds that matter
| Metric | Excellent | Good | FAIL |
|---|---|---|---|
| Short hook (first-3s) | ≥80% | ≥70% | <60% |
| Short AVP | ≥85% | ≥65% | <50% |
| Long-form AVP | ≥55% | ≥40% | <30% |
| Sub conversion | ≥1/150 views | ≥1/200 | <1/400 |

### What changes to make (the action rules — apply to the *next* similar video, not the published one)
- **Steep first-bucket drop** → the hook failed → rewrite opening line + first image; leave the body.
- **Mid-curve cliff** → dead beat at that timestamp → cut/tighten it next time.
- **Flat low AVP (no cliff)** → too long for the payoff → shorten; move the reveal earlier.
- **Good relative-retention but low views** → content's fine, **title/topic/thumbnail** is the limiter → keep the format, change the framing.
- **A theme/tradition consistently outperforms** → make more of it (this is how Shorts 11–12 and Month 2 get chosen).

### Per-video review template (copy-paste)
```
VIDEO: <id / title>           PUBLISHED: <date>   REVIEWED: <date +7d>
pillar / tradition / theme / length / hook-template:
views: ___  engagedViews: ___  AVP: ___%  AVD: ___  first-3s: ___%
relRetention: ___  subsGained: ___  shares: ___  (Studio) viewed-vs-swiped: ___%
VERDICT: excellent / good / fail
WHY (curve read): hook? mid-cliff at __:__? gradual bleed? 
ACTION for next similar video: ___
KEEP / CHANGE / DROP this format: ___
```

### Month-30 niche go/no-go (the real decision)
After ~15–18 published videos, decide — don't drift:
- **CONTINUE & start automating** if **≥2 formats** clear *good* retention **AND** subscriber/email momentum is positive **AND** no policy flag (passes the variation/authenticity test). → now the orchestrator + the validated pipeline earn their keep.
- **RE-ANGLE once** if borderline but one pillar/tradition clearly wins (e.g., go all-in on Indian regional folklore) → run another 2–3 weeks focused.
- **STOP** if after ~18 videos no format clears *good* hook retention and there's no audience momentum → the niche/voice isn't landing; cut losses before sinking automation cost.

> The whole month is one experiment with a clear pass line. Publish on the calendar, collect the data honestly, and let the Day-30 thresholds — not hope — decide whether Aether's machine gets built.
