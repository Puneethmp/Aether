# Aether — Implementation Roadmap

> Phase-by-phase execution plan, with realistic timelines, GPU/cost projections, and pre-committed kill criteria. Designed for a solo operator with 10-20 hours/week and a ₹10K/mo MVP budget. No vanity milestones; every milestone is shippable or measurable.

---

## 0. Operating Assumptions

- **Operator availability:** 10-20 hrs/week
- **Budget cap:** ₹10K/month for Months 0-6; scales with revenue thereafter
- **Currency:** ₹ for ops cost; USD for AI APIs (assume 84 INR / USD)
- **Quality bar:** never relaxed, even at the cost of cadence
- **Stop condition:** if any phase's exit criteria miss after the deadline + 30 days, halt and revise this roadmap

---

## 1. Phase 0 — Pre-MVP Foundation (Week 0-2)

**Goal:** Establish the minimum viable scaffolding so that Phase 1 can begin generation work.

### 1.1 Decisions to lock
- Pick the *first* vertical to ship (recommendation: satisfying loops; lowest narrative complexity)
- Pick the first three characters (or in the case of satisfying-loop, the first three "mediums")
- Brand identity (logo, color tokens, motion sting) — use Flux for ideation, finalize in Figma

### 1.2 Build
- Monorepo skeleton (`apps/dashboard`, `services/orchestrator`, `services/generation` only)
- Postgres + Redis + Qdrant on Hetzner CPX31
- Docker Compose dev + prod
- Caddy + HTTPS
- Basic operator dashboard with the four gate UIs (mocked content)
- n8n self-hosted instance
- Cost tracking table + Grafana panel

### 1.3 Tooling
- Anthropic + OpenAI + ElevenLabs + Replicate + RunPod accounts active
- API keys vaulted in `.env`
- Slack workspace + bot
- Google account for YouTube channel (registered next phase)

### 1.4 Exit criteria
- [ ] Hetzner box running all baseline containers
- [ ] Dashboard loads, four gate UIs render with mock data
- [ ] One end-to-end test run: dummy concept → dummy script → dummy cut → dummy publish (no real APIs)
- [ ] First Slack notification fires

### 1.5 Cost estimate
~₹3,500 (mostly Hetzner + Backblaze + initial API credits)

### 1.6 Kill criteria
- 30 days elapsed without exit criteria met → revisit timeline or team assumption

---

## 2. Phase 1 — First Vertical, First Ten Videos (Week 3-8)

**Goal:** Ship 10 satisfying-loop videos. Validate the pipeline. Learn the operator's actual review-time per gate. Prove emotional quality threshold.

### 2.1 Build
- Plug real APIs into the Generation, Image, Voice, Edit, Subtitle, Thumbnail engines
- Implement the Hook Engine (single vertical scoring model with industry-data bootstrap)
- Implement Scene Planner with one template (satisfying-loop)
- Implement Remotion template for satisfying-loop edit
- YouTube channel created; YouTube Data API integrated for publish
- IG + TikTok integration deferred to Phase 2 (single platform first)

### 2.2 Cadence
- Weeks 3-4: 1 video / 5 days (slow, learning the pipeline)
- Weeks 5-6: 1 video / 3 days
- Weeks 7-8: 2 videos / week steady-state

### 2.3 Operator focus
- Tune Hook Engine outputs against personal taste
- Annotate rejection reasons; build the anti-pattern dictionary by hand initially
- Watch retention curves; develop intuition for what's working

### 2.4 Exit criteria
- [ ] 10 satisfying-loop videos published on YouTube Shorts
- [ ] Pipeline produces a publish-ready cut from approved concept in ≤ 6 hours
- [ ] Operator's actual review time / asset measured (target ≤ 10 min initially; ≤ 5 min by Week 8)
- [ ] At least one video > 10,000 views (positive signal but not required for advance)
- [ ] No single-asset cost > ₹100

### 2.5 Cost estimate
~₹10K/month, hitting the cap. Optimization triggered if exceeded.

### 2.6 Kill criteria
- 60 days elapsed, < 6 videos published → automation gaps too large; reduce vertical complexity
- Cost-per-asset > ₹200 with no quality improvement → model selection wrong; re-evaluate

---

## 3. Phase 2 — Second Vertical + Cross-Platform (Week 9-16)

**Goal:** Validate the pipeline isn't single-vertical-fragile. Establish cross-platform publishing. Begin closed-loop optimization.

### 3.1 Add
- Second vertical (recommendation: cute animal micro-stories — different production characteristics; tests pipeline flexibility)
- Three recurring characters for cute-animal vertical (LoRAs trained; identity prompts written)
- IG Reels integration via Instagram Graph API
- TikTok integration via Content Posting API
- Cross-poster with platform stagger
- Auto-Optimization Engine v1 (weekly retrain of hook scoring)
- Retention Analysis Engine v1 (per-scene drop-off attribution)

### 3.2 Cadence
- Total: 4 videos / week across 2 verticals
- Per platform: YT Shorts + IG Reels at this stage; TikTok rollout Week 14

### 3.3 Operator focus
- Validate the second vertical doesn't blow up the pipeline
- Pick the first "anchor character" — the one to invest in for IP compounding
- Begin tracking which hooks score → which retain
- First A/B test on a hook variant

### 3.4 Exit criteria
- [ ] 30 total videos published across 2 verticals
- [ ] First-week retention on best-performing asset > 75%
- [ ] At least one asset > 100K views
- [ ] Pipeline produces 4 videos / week sustainably
- [ ] Auto-Optimization Engine completes its first retrain cycle without operator intervention
- [ ] Cost-per-asset ≤ ₹80

### 3.5 Cost estimate
~₹20-25K/month. Revenue from Phase 1 should offset partially (~$50-150/mo YouTube ad rev).

### 3.6 Kill criteria
- 90 days from Phase 2 start with no asset > 50K views → emotional engineering misaligned; deep retrospective + Hook Engine retraining
- Pipeline produces < 2 videos / week → automation deficit; freeze additions and fix

---

## 4. Phase 3 — Scale Production, Spin Out First Sub-Channel (Month 5-9)

**Goal:** Move from one channel with 2 verticals to two channels (parent + first vertical-specific sub-channel). Begin characters as IP. Cross 10K subs.

### 4.1 Add
- Third + fourth vertical (recommendation: miniature world + what-if)
- First sub-channel spin-out (for the best-performing vertical from Phase 2)
- Character merchandise pipeline planning (POD setup, design templates)
- YouTube long-form compilations (10-15 min compilations of top Shorts per vertical)
- Brand-deal outreach playbook (templated email + media kit)

### 4.2 Cadence
- Total: 8 videos / week across 4 verticals
- Two channels: parent (multi-vertical) + sub-channel (single vertical)

### 4.3 Operator focus
- Compounding character IP — character introduced in early Phase 2 should now have a recognizable audience
- Begin direct brand-deal conversations
- Set up Patreon / membership for the recurring-character vertical

### 4.4 Exit criteria
- [ ] 60 total videos published across 4 verticals
- [ ] 10K+ subscribers across all channels combined
- [ ] First brand-deal signed (any amount; the proof matters)
- [ ] One recurring character has > 5 episodes and > 100K total views
- [ ] Sub-channel has > 1K subscribers within 30 days of launch
- [ ] Cost-per-asset ≤ ₹70

### 4.5 Cost estimate
~₹40-70K/month. By Phase 3 exit, revenue should cover ops + reinvestment headroom.

### 4.6 Kill criteria
- 6 months from Phase 3 start with < 10K subs → distribution not working; rethink platform mix
- No brand interest by Phase 3 end → audience quality or vertical positioning wrong

---

## 5. Phase 4 — Multi-Channel Network (Month 10-18)

**Goal:** Operate as a 4-channel network. Establish second character-IP franchise. Approach ₹3-5L/month revenue.

### 5.1 Add
- 5th and 6th verticals
- 3rd and 4th channels (vertical-specific spin-outs)
- Multi-agent orchestration (Director, Writer, Cinematographer, Editor, Critic agents — Phase 3 of the AI agent maturity roadmap)
- Temporal-based workflow orchestration replaces the in-house FSM
- Hyperscale infra: Hetzner dedicated + RunPod dedicated pods
- Dashboard multi-channel views

### 5.2 Cadence
- 16 videos / week across 6 verticals, 4 channels

### 5.3 Operator focus
- Operator transitions to *strategic* role; daily tactical review delegated to recommendation system
- IP licensing exploration begins
- First evaluation of hiring (operator's first contractor: per-asset reviewer or per-channel community manager)

### 5.4 Exit criteria
- [ ] 4 channels, 6 active verticals
- [ ] 100K total subs across the network
- [ ] At least one channel > 50K subs
- [ ] Monthly revenue > ₹2L
- [ ] Cost-per-asset ≤ ₹50
- [ ] Operator's actual time on routine ops ≤ 4 hrs/week

### 5.5 Cost estimate
~₹1-1.5L/month. Revenue exceeds cost by 1.5-2× target.

### 5.6 Kill criteria
- Phase 4 end with revenue < cost → product-market fit questioned at network level

---

## 6. Phase 5 — Hyperscale Studio (Month 19-24)

**Goal:** 250+ videos / month. 7 verticals. 6+ channels. IP licensing live. Optional contractor team.

### 6.1 Add
- 7th vertical
- 5th + 6th channels
- IP licensing pipeline (plush, apparel, animated series rights conversations)
- B2B production-engine licensing (early conversations only)
- White-label content production for non-competing creators (experimentation)

### 6.2 Exit criteria
- [ ] 250 videos / month sustained for 3 months
- [ ] Monthly revenue > ₹10L
- [ ] At least one signed IP licensing deal (any size)
- [ ] System uptime > 99.5%
- [ ] Operator's strategic focus > 80% of project time

### 6.3 Cost estimate
~₹3-5L/month. Revenue should be 2-3× by this phase.

---

## 7. Milestone Quick Reference

| Milestone | Target month | Why it matters |
|-----------|--------------|----------------|
| Pipeline runs end-to-end | M1 | Foundation exists |
| First 10 videos published | M2 | Validation point |
| First > 100K view asset | M4 | Algorithmic signal of fit |
| First brand-deal signed | M6-9 | Revenue diversification proof |
| 10K total subs | M6-9 | YPP eligibility + scale signal |
| First sub-channel spun out | M5-9 | Pipeline genuinely scales |
| Multi-agent orchestration live | M12 | Engineering maturity |
| First IP licensing deal | M18-24 | Moat realized |
| ₹10L monthly revenue | M18-24 | Business viability |

---

## 8. Infrastructure Milestones

| Phase | Infra state |
|-------|------------|
| Phase 0 | Hetzner CPX31 + Docker Compose |
| Phase 1 | Hetzner CPX31 + Docker Compose + RunPod serverless (occasional) |
| Phase 2 | Hetzner CPX41 + Docker Compose + RunPod serverless (frequent) + dedicated Postgres |
| Phase 3 | Hetzner dedicated + RunPod serverless + Bunny.net CDN + Temporal eval |
| Phase 4 | Hetzner dedicated + RunPod dedicated pods + Temporal in production + Loki cluster |
| Phase 5 | Multi-region (AWS or GCP) + Kubernetes + dedicated GPU pool |

---

## 9. Monetization Milestones

| Phase | Revenue stream | Target monthly |
|-------|----------------|----------------|
| Phase 1 | YouTube ad rev only | $20-50 |
| Phase 2 | YouTube + IG bonus | $100-300 |
| Phase 3 | + Brand deals + compilations | $1K-3K |
| Phase 4 | + Patreon + IP merch | $5K-10K |
| Phase 5 | + IP licensing | $15K+ |

---

## 10. Experimentation Milestones

Each phase carries one strategic experiment to test the next phase's bet:

| Phase | Experiment |
|-------|-----------|
| Phase 1 | Hook A/B test on 5 paired assets — does hook variation matter? |
| Phase 2 | Recurring-character A/B — same-character vs. one-off — retention delta |
| Phase 3 | Long-form compilation viability — do compilations earn > standalone Shorts? |
| Phase 4 | Multi-language variant test on one top character |
| Phase 5 | IP licensing exploratory deal (any size) |

---

## 11. Retention Optimization Roadmap

| Phase | Retention focus |
|-------|----------------|
| Phase 1 | Observe and document baseline retention curves |
| Phase 2 | Auto-Optimization Engine v1; rebuild Hook Engine scoring on real data |
| Phase 3 | Scene-level drop-off attribution operational; anti-pattern dictionary > 100 entries |
| Phase 4 | Predictive retention model; gating bad assets before publish |
| Phase 5 | Per-character retention models; personalization signals from platform |

---

## 12. Shorts Domination Roadmap

| Phase | Shorts metric |
|-------|---------------|
| Phase 1 | 10 published; median 5K views |
| Phase 2 | 50 published; median 15K views; one > 100K |
| Phase 3 | 200 published; median 30K views; one > 1M |
| Phase 4 | 700 published; median 50K views; multiple > 1M |
| Phase 5 | 1500+ published; consistent > 100K median |

---

## 13. Multi-Platform Roadmap

| Phase | Platforms |
|-------|----------|
| Phase 1 | YouTube Shorts only |
| Phase 2 | + IG Reels + TikTok |
| Phase 3 | + YouTube long-form (compilations) |
| Phase 4 | + Pinterest (idea pins for miniature/cozy verticals) |
| Phase 5 | + Localized cross-posts (Spanish, Portuguese, Indonesian per asset) |

---

## 14. Cost Projections (Monthly INR)

| Phase | Hetzner | GPU (RunPod) | AI SaaS | Storage/CDN | Misc | Total |
|-------|---------|--------------|---------|-------------|------|-------|
| Phase 0 | 1.4K | 0.5K | 1K | 0.1K | 0.5K | **3.5K** |
| Phase 1 | 1.4K | 4K | 2.5K | 0.3K | 0.8K | **9K** |
| Phase 2 | 2.5K | 8K | 6K | 0.7K | 1.2K | **18K** |
| Phase 3 | 5K | 18K | 18K | 2K | 3K | **46K** |
| Phase 4 | 12K | 40K | 50K | 5K | 8K | **115K** |
| Phase 5 | 30K | 120K | 130K | 15K | 25K | **320K** |

Costs estimated at 84 INR / USD. Revenue should overtake cost by Phase 3.

---

## 15. GPU Requirements

| Phase | GPU pattern | Monthly GPU hours |
|-------|------------|-------------------|
| Phase 0 | Negligible | 5 |
| Phase 1 | Bursty (RunPod serverless) | 30 |
| Phase 2 | Bursty + nightly batch | 80 |
| Phase 3 | Continuous bursty + batch | 200 |
| Phase 4 | 1-2 dedicated A100 pods | 720 (one pod 24/7) |
| Phase 5 | 4+ dedicated pods | 2880+ |

---

## 16. Cloud Cost Projections (USD)

For reference, USD-equivalent monthly cloud cost:

| Phase | USD/month |
|-------|-----------|
| Phase 0 | $40 |
| Phase 1 | $110 |
| Phase 2 | $220 |
| Phase 3 | $550 |
| Phase 4 | $1,370 |
| Phase 5 | $3,800 |

---

## 17. Headcount Roadmap (Optional)

| Phase | Team |
|-------|------|
| Phase 0-2 | Solo (Puneeth) |
| Phase 3 | Solo + 1 part-time community manager (contractor, optional) |
| Phase 4 | Solo + 1 reviewer (per-asset gate-review delegate, contractor) + community manager |
| Phase 5 | Operator + 2-3 contractors covering review, community, brand-deals |

Aether is engineered to remain operator-led. Headcount is optional infrastructure, not a default.

---

## 18. Operator Time Allocation Roadmap

| Phase | Time/week | Split |
|-------|-----------|-------|
| Phase 0 | 20 hr | 90% build, 10% planning |
| Phase 1 | 18 hr | 50% build, 40% review, 10% plan |
| Phase 2 | 15 hr | 30% build, 50% review, 20% plan |
| Phase 3 | 12 hr | 20% build, 50% review, 30% strategy/biz |
| Phase 4 | 8 hr | 10% build, 40% review, 50% strategy/biz |
| Phase 5 | 6 hr | 5% build, 30% review, 65% strategy/biz |

---

## 19. Decision Gates (Hard Stops Between Phases)

Before advancing phases, the operator must affirmatively answer:

- [ ] Does the prior phase meet its exit criteria?
- [ ] Is the cash flow sustainable through the next phase's cost ramp?
- [ ] Is operator time-availability still within the projected ramp?
- [ ] Has the kill-criterion review been performed?
- [ ] Is at least one performance asset proof live as evidence?

If any answer is "no" → revise the roadmap before advancing.

---

## 20. The First 90 Days, Day by Day (Compressed View)

**Week 1:** Infra scaffolding. Postgres + Redis up. Hetzner running.
**Week 2:** Dashboard skeleton. Mock-data gates working. n8n up.
**Week 3:** Real API integrations. Image gen → cut → publish dry run.
**Week 4:** First real published video (satisfying loop). Reflection + adjustments.
**Week 5-6:** Videos 2-5. Hook Engine v1 stood up. Retention data trickling in.
**Week 7-8:** Videos 6-10. Cadence stabilizing at 2/week. Channel finding rhythm.
**Week 9-10:** Second vertical (cute animal) infrastructure. First character LoRA trained.
**Week 11-12:** First cute-animal video. Cross-platform publish enabled.
**Week 13-14:** 4 videos/week sustained. Auto-Optimization Engine v1 first retrain.

By the end of Day 90: 18-22 videos published, 2 verticals running, multi-platform live, first retention insights actionable.

---

## 21. Risks and Mitigations

| Risk | Likelihood | Mitigation |
|------|-----------|-----------|
| Operator over-builds before shipping | High | Phase 0 has 2-week timebox; Phase 1 starts even if Phase 0 incomplete |
| AI model deprecations break workflows | Medium | Adapter pattern + multi-provider router |
| Platform policy change tanks vertical | Medium | Multi-vertical portfolio; quality bar above policy line |
| Cost runaway | Medium | Per-asset cost tracking + circuit breaker |
| Burnout | Medium | Time budget enforced; cadence flexes around availability |
| Quality drift toward slop | Medium | HITL gates + anti-pattern dictionary + Hook Engine retraining |
| Single-VPS failure | Low (acceptable in MVP) | Daily backups; redeploy from backup; HA in Phase 3 |

---

## 22. The Roadmap is a Hypothesis

Every phase's plan is a hypothesis. The retrospectives are how it gets falsified. Aether is built to adapt — verticals reshuffle, characters get retired, platforms get added or dropped — without rewriting the architecture.

The architecture is the constant. The strategy is the variable. The metric that matters is *retention compounded*.

---

*Ship the first asset. Then the second. The roadmap fills in behind you.*
