# Aether — P0 Validation (evidence before build)

**Date:** 2026-05-31 · **Method:** 5 parallel evidence agents (primary sources cited) + a worked cost model (`aether_cost_model.xlsx`). · **Purpose:** find the expensive mistakes before code is written.

> Verdict in one line: **the technology is conditionally viable for a narrow content set, but two load-bearing assumptions — the ₹10k budget at volume, and "faceless AI at scale is monetizable" — are FALSE. The validation collapses the whole strategy toward one shape: low-volume, high-differentiation, character-fronted, audience-owned. Build that, not the content farm.**

---

## The two findings that override everything

**1. The ₹10,000/month budget caps you at ~4–5 videos/day at expected cost — not 50 or 100.** (Cost model, verified RunPod pricing.) ₹10k ≈ $120/mo. At expected per-asset cost, sustainable output is **4.4 videos/day**; 10/day expected costs ₹17,354 (1.7× over); 50/day and 100/day are out of reach in every scenario except a best-case fantasy. Volume is budget-capped on one end.

**2. YouTube's July 15 2025 "inauthentic content" policy bans exactly this product, channel-wide.** (Primary source: support.google.com/youtube/answer/1311392.) It explicitly de-monetizes "mass-produced or repetitive content… made with a template with little to no variation… easily replicable at scale," and enforcement removes monetization from **the entire channel**, retroactively. That is the literal output spec of a faceless AI content farm. Volume is policy-capped on the other end.

Both constraints point the same way. **The viable business is few, differentiated, character-fronted videos with an owned audience — not automated volume.** Every phase below is read through that lens.

---

## Phase 1 — Generative video validation (CONDITIONAL GO)

**Evidence (primary repos/issue trackers + community benchmarks):**
- **LTX is now LTX-2.3 (22B)** — the "real-time / 4s-for-5s" reputation comes from the *old* 13B-distilled line, not the current 22B. FP8 fits 24GB; full needs 48GB+. It's the **speed** pick (~10–14× faster than Wan) but lower quality, and its **image-to-video fails frequently** (open HF thread literally: "I2V seems to fail 90% of the time"; GitHub #11). Prefer LTX **T2V**, not I2V.
- **Wan 2.2** is the **best open model** (VBench ~84.7%, best temporal consistency) and TI2V-5B runs on a single 24GB 4090 — but **<9 minutes per 5s clip on a 4090** (vendor's own figure), ~60–130× slower than LTX. Quality costs throughput.
- **ComfyUI** headless API is production-viable, but **leaks RAM/VRAM and OOMs on long unattended runs** (issues #11301, #11597) — workers must be **disposable and auto-restarting** with checkpoint/resume.

**Answers:**
1. *Can it meet quality?* **Yes — but only for the categories you chose** (satisfying loops, cute animals in simple motion, miniature worlds, relaxing ambient, abstract B-roll). These avoid the open-model failure zones.
2. *Works best:* slow, physically-simple motion; fluid/nature/abstract; non-dexterous animals.
3. *Fails:* human faces/lip-sync, hands/fingers, on-screen text, fast/complex motion, tight character continuity across clips, long single shots (drift). **LTX I2V specifically.**
4. *Manual intervention remaining:* prompt iteration, **reject-and-regenerate (budget 1.5–3× gen count)**, first-frame curation, artifact/black-frame QA, loop-point trim — plus the 4 operator gates.
5. *Biggest risks:* throughput/cost cliff on Wan; non-deterministic reject rate (cost-per-*accepted*-asset is variable); ComfyUI memory leaks; LTX I2V unreliability.

**Verdict: CONDITIONAL GO** — lead with **Wan 2.2** for quality on the curated slow content, **LTX-2.3 distilled** for cheap T2V drafts, behind auto-restarting workers with an automated artifact-rejection gate. **Validate the LTX-2.3 native-vertical claim and Wan-on-4090 timings on rented hardware before committing** — those two numbers are community-grade, not primary.

---

## Phase 2 — Cost model validation (see `aether_cost_model.xlsx`)

Verified RunPod Flex pricing; GPU-only cost per finished ~45s video = **$0.04 (LTX/L40S) / $0.35 (H100 expected) / $0.90 (worst)**. Hosted video APIs (WAN 2.2 at $0.30/clip) cost ~8× more — the whole argument for self-hosting. Full per-asset marginal incl. voice/LLM/music ≈ **$0.10 / $0.45 / $1.80**.

| Volume | Best ₹/mo | Expected ₹/mo | Worst ₹/mo | Under ₹10k? |
|---|---|---|---|---|
| 10/day | 3,469 | **17,354** | 57,305 | Best only |
| 50/day | 9,618 | 69,972 | 261,324 | Best only |
| 100/day | 17,304 | 135,744 | 516,348 | **Never** |

**Break-even:** max sustainable output under ₹10k = **52/day best, 4.4/day expected, 0.7/day worst.** To earn $100 on Shorts you need **~1.67M views** (RPM ~$0.06). 

**Conclusion: the ₹10k ceiling is realistic only at ~4–5 videos/day expected.** Either raise the budget (an ADR exception per §7) or accept low volume. Given Phase 5, low volume is also what *survives policy* — so this constraint is a feature, not a bug.

---

## Phase 3 — Voice stack validation (GO)

Verified: **Kokoro** is Apache-2.0 (weights+code), **#1 on TTS Arena for its size**, real-time on the CPU box you already pay for → **~₹0 marginal**. ElevenLabs Creator ($11/mo ≈ ₹920) covers 100 one-minute narrations with headroom. MeloTTS is MIT with a dedicated **Indian-English (EN_INDIA)** voice but is stale (last release Mar 2024).

**Decision (validated):**
- **Primary: Kokoro self-hosted** — near-zero cost, commercial-safe, good enough for narration.
- **Fallback: ElevenLabs Creator** — for the 10–20% of hero/flagship assets that justify it; cap in code so it can't silently scale to Pro/Scale.
- **Emergency: MeloTTS** — break-glass + the Indian-English option. Pin the version.

**Verdict: GO.** This is the most de-risked part of the stack. One open item: run a 5-min RTF smoke test on your actual CPU/T4 target (throughput numbers are inferred).

---

## Phase 4 — Analytics loop validation (CONDITIONAL GO)

Verified against official Google docs:
- **The per-moment retention curve IS available via API** for Shorts (`audienceWatchRatio`, `relativeRetentionPerformance` over `elapsedVideoTimeRatio`, filter `creatorContentType==SHORTS`). Quota is a non-issue (1 unit/query, 10k/day).
- **The single most predictive Shorts signal — "viewed vs. swiped away" (the feed swipe-stay decision) — is NOT in the API.** It's YouTube-Studio-only. Any loop assuming it can read swipe-away programmatically is wrong.
- **No service-account auth** (needs a stored OAuth refresh token per channel). **~48–72h data latency.** Retention is **untrustworthy below ~300–500 organic views per Short**.

**Minimal viable loop (the realistic version):** after a 7-day settling window, pull retention curve + `averageViewPercentage`; apply rules — *first-bucket retention < ~0.75 → fix the hook; mid-curve cliff → cut that beat; flat low-% → too long; good relative-retention but low views → topic/distribution problem, don't touch retention.* Use the **first retention bucket as the hook proxy**, keep the swipe-check as a logged manual step at the operator gate, and **don't auto-act below ~300–500 views.**

**Verdict: CONDITIONAL GO** — the loop works, but rebuild the §35 assumption: it optimizes on the retention *curve*, not on the swipe signal the strategy implied. Expect 3–6 weeks before per-format signal is trustworthy.

---

## Phase 5 — Monetization reality test (NO-GO as designed → redesign)

**Pre-mortem (assume it failed):** the "faceless + AI + multi-platform + Shorts→affiliate→email" model has three correlated, individually-fatal failure modes:
1. **YouTube inauthentic-content policy [PRIMARY, confirmed]** — channel-level demonetization of templated AI-at-scale. Highest probability, highest severity, already happening.
2. **Affiliate is structurally weak on faceless short-form** — in-feed CTR 0.7–0.9%, no trusted persona, no demo format → affiliate revenue ~10× below the implicit plan.
3. **Saturation + trust collapse** — consumer preference for AI content fell to ~26%; ~1/3 disengage when they detect AI; commodity tier's CPM/discovery degrade first.
- "Multi-platform" with one templated pipeline = **correlated**, not diversified, exposure to three tightening AI regimes. Spinning up many channels is an *explicit* termination trigger, not a hedge.

**Weakest assumptions (ranked):** (1) faceless AI volume is monetizable; (2) multi-platform = diversified; (3) Shorts drive affiliate clicks; (4) Shorts build an email list; (5) brand deals come to anonymous AI channels; (6) more videos = more money (it's the *liability*).

**Redesigned, survivable monetization:**
- **Kill velocity-as-strategy.** Hard "variation budget" gate; per-video human substance so the channel passes the "viewer can tell videos differ" test.
- **Build a persistent character/IP** — not a human face necessarily, but *somebody* recognizable. This is the only thing that makes affiliate/brand real and defeats commoditization.
- **Own the audience off-platform from day one** (email/community); treat platforms as rented discovery.
- **Sell owned products** (templates, paid newsletter, niche tool), not just affiliate links.
- **Long-form + short-form** — Shorts as top-of-funnel discovery feeding owned long-form + email, which is where links and capture actually convert.
- **AI as a disclosed production assistant** scoped to the exempt categories (scripting, ideation, captions), with human creative direction visible.

**Verdict: NO-GO on the faceless-content-farm model; GO on a character-driven, audience-owned media brand that uses AI to produce faster.** If the plan can't survive deleting "faceless" and "at scale," it was a policy-arbitrage bet the policy already closed.

---

## Phase 6 — GO / NO-GO matrix

| Component | Decision | Evidence basis |
|---|---|---|
| Wan 2.2 (quality gen, curated slow content) | **GO** | Best open model; runs on 24GB; fits your category set |
| LTX-2.3 distilled (cheap T2V drafts) | **CONDITIONAL GO** | Fast but lower quality; **avoid I2V**; verify vertical + timings on rented HW |
| LTX I2V (image-to-video) | **NO-GO** | Documented ~90% failure rate |
| ComfyUI headless backend | **CONDITIONAL GO** | Viable but leaks memory → disposable auto-restart workers mandatory |
| RunPod serverless Flex | **GO** | Verified pricing; matches bursty/batch design |
| ₹10k/mo budget at 50–100/day | **NO-GO** | Model: sustainable ≈ 4–5/day expected |
| Kokoro primary voice | **GO** | Apache, ~₹0, #1-for-size quality |
| ElevenLabs fallback | **GO** | ₹920/mo covers hero assets |
| YouTube Analytics retention loop | **CONDITIONAL GO** | Curve available; swipe signal is Studio-only; needs 300–500+ views |
| Faceless-AI-at-scale monetization | **NO-GO** | YouTube inauthentic-content policy (primary source) |
| Character-driven + audience-owned model | **GO** | The only shape that survives policy + budget |
| Affiliate-from-Shorts as primary revenue | **NO-GO** | 0.7–0.9% in-feed CTR, no persona |
| Multi-platform same-pipeline as "diversification" | **NO-GO** | Correlated enforcement exposure |

---

## Final deliverable

### 1. Validated assumptions
- RunPod serverless economics are real and cheap (self-host beats hosted-API video ~8×).
- Kokoro is a commercial-safe, ~₹0 primary voice; ElevenLabs a viable hero fallback.
- Wan 2.2 / LTX-2.3 can clear the quality bar **for the specific slow/abstract/ambient categories chosen**.
- The retention *curve* is collectable via official API at trivial quota.

### 2. Rejected assumptions
- ₹10k/mo supports 50–100 videos/day (**false** — ~4–5/day expected).
- LTX is "real-time" at current quality (**false** — that was the old 13B line).
- LTX I2V is production-usable (**false** — ~90% failure).
- ComfyUI is set-and-forget (**false** — leaks, needs auto-restart).
- The Shorts swipe-away signal is API-readable (**false** — Studio-only).
- Faceless AI at scale is monetizable on YouTube (**false** — policy bans it).
- Affiliate-from-Shorts and Shorts→email are strong funnels (**false** — structurally weak).

### 3. Highest-risk areas
1. **YouTube inauthentic-content enforcement** (existential, primary-sourced).
2. **Cost-per-accepted-asset variance** from the non-deterministic reject rate.
3. **Single-pipeline / single-account correlated failure** across platforms.
4. **OAuth-token / 72h-latency / low-view-threshold** fragility in the analytics loop.
5. **Unverified vertical + Wan-on-4090 throughput** numbers (verify on hardware).

### 4. Cost validation
See `aether_cost_model.xlsx` — sustainable ≈ 4.4 videos/day expected under ₹10k; 10/day expected = ₹17,354. **Action: either get an ADR budget exception (~₹18–25k/mo for 10/day) or commit to ~5/day.** Low volume is corroborated by policy, so commit to ~5/day of *differentiated* assets.

### 5. Quality validation
Open models clear the bar **only** for faces-free / hands-free / text-free / slow-motion content. Reject-and-regenerate is mandatory; an automated black-frame/static-frame gate is a P0 in the editing worker. No talking heads, no text-in-frame, no fast action on open models.

### 6. Monetization validation
Faceless-at-scale = NO-GO. Pivot to character-driven, audience-owned, product-and-brand revenue with Shorts as discovery, AI disclosed and scoped to exempt categories. Affiliate is a minor line, not the engine.

### 7. Go/No-Go matrix
Above.

### 8. Recommended changes to the roadmap
- **Re-scope volume** in `EXECUTION_STRATEGY.md` from 10/50/100-per-day framing to **~5 differentiated videos/day**; raise the budget ceiling via ADR or hold volume.
- **Amend ADR 0007**: Wan 2.2 primary, LTX-2.3 T2V secondary, **LTX I2V removed**; add the auto-restart/checkpoint requirement for ComfyUI workers; add an automated artifact-rejection gate as P0.
- **Amend ADR 0010/§35**: optimize on the retention curve's first bucket; the swipe signal is a logged manual gate-step (tech debt), not an API input; 72h settling window in the `measured` state; tolerate "data absent" below threshold.
- **Rewrite ADR 0011 (monetization)** to the character-driven / audience-owned / products model; demote affiliate; add a hard variation-budget gate and AI-disclosure compliance; add long-form as the conversion surface.
- **Add a Phase-0 validation gate to the roadmap:** before any generation build, **rent a GPU for one day** and prove (a) LTX-2.3 vertical output, (b) Wan-on-4090 timing, (c) accept-rate per category, (d) Kokoro RTF. Spend ~$20 to de-risk weeks of work.

---

## Most important: what should NOT be built

1. **Do not build a high-volume (50–100/day) generation pipeline.** Budget can't fund it and policy punishes it. Build for ~5 differentiated/day.
2. **Do not build on LTX image-to-video.** ~90% failure. Use Wan, or LTX T2V.
3. **Do not build talking-head / face / on-screen-text generation** on open models. It will fail the quality bar; it's wasted engineering.
4. **Do not build a swipe-away-rate analytics feature.** The signal isn't in the API; you'd be scraping Studio (ToS violation) or fabricating it.
5. **Do not build the "spin up many channels" or "same pipeline to 3 platforms = diversified" hedge.** It's a correlated kill-switch and an explicit termination trigger.
6. **Do not build an affiliate-link-injection system as the primary monetization path** for faceless Shorts. The CTR floor makes it near-worthless; build owned-product + email instead.
7. **Do not build long-lived ComfyUI workers.** Build disposable, auto-restarting, checkpoint-resuming ones — or you'll fight OOMs forever.
8. **Do not invest in thumbnail A/B tooling** (already established: excluded for Shorts).

The discipline here saves the most money: the cheapest code is the code you were about to write and now won't.
