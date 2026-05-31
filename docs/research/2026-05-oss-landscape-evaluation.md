# Aether — Open-Source Landscape Evaluation & Architecture Challenge

**Date:** 2026-05-31 · **Author:** OSS-intelligence pass (5 parallel research agents) · **Status:** advisory, feeds roadmap

> Method: five domain agents fanned out across ~60 candidate repos. **Every star count and last-activity date below was verified by fetching the live `github.com` page on 2026-05-31**, not recalled from memory. Where a number couldn't be pinned it is marked *approx*. Scores are 1–10 (Architecture / Production / Sustainability). The lens throughout is Aether's reality: solo operator, ~₹10k/month ceiling, Python/FastAPI/Postgres/Redis, RunPod-serverless GPU, four manual gates, faceless vertical video for Shorts/Reels/TikTok.

---

## 0. The five findings that should change your plan

1. **Short-form ad monetization is structurally thin on all three platforms in 2026 — this is the biggest strategic risk, and it's not an engineering problem.** YouTube Shorts pays a *pooled* 45%-of-remainder at roughly **$0.03–$0.10 RPM**; Instagram's view-based Reels Play Bonus is **effectively dead**; TikTok Creator Rewards **only pays on videos ≥60 seconds**. A Shorts-only studio cannot survive on view payouts. Aether's business case needs brand/affiliate revenue and/or a higher-RPM long-form or owned-audience layer baked into the roadmap, not bolted on later.

2. **Thumbnail A/B testing — a whole category you listed — is irrelevant to your core product.** YouTube's native "Test & Compare" **explicitly excludes Shorts** (primary-source confirmed) and is desktop/long-form only. For a Shorts studio, don't build or buy thumbnail A/B tooling. Redirect that intent into hook + per-second retention, where the evidence and the control actually are.

3. **The best AI-voice models you'd want are a licensing trap.** F5-TTS, XTTS/Coqui, ChatTTS, Fish-Speech all have permissive *code* but **non-commercial or restricted model weights** — illegal for a monetized channel. The commercial-safe open set is narrow: **Kokoro (Apache)**, **MeloTTS (MIT, has Indian-English)**, OpenVoice/Parler. Keep ElevenLabs for premium; use Kokoro/MeloTTS as the cost-cutting fallback.

4. **You have no generative-video decision yet, and that's the highest-leverage gap.** The cost-aware, on-stack answer is **ComfyUI headless on RunPod** driving **LTX-Video (distilled)** for cheap/fast B-roll and **Wan2.2** for quality, with HunyuanVideo reserved for hero shots. This replaces the paid Veo/Kling/Runway assumption in CLAUDE.md §32 for the bulk of generation and is the single biggest cost lever you have.

5. **Your orchestration instinct is right; your agent-framework choice is the trap to avoid.** Keep n8n for integration glue + the Postgres state machine as the source of truth. Build agents with **Pydantic AI** (matches your Pydantic-v2 mandate) and/or **LangGraph** (Postgres-backed checkpointer). **Do not** adopt CrewAI as the substrate (its autonomous-collaboration model fights your determinism + no-agent-to-agent rules) and **avoid AutoGen entirely** (58k stars but officially in maintenance mode — the textbook "stars ≠ health" trap). Temporal is the Phase-2 durable backbone, with Prefect as a lighter hedge.

---

## 1. Top 20 repositories, ranked for Aether

Ranked by **value-to-Aether**, not raw stars (raw stars in parentheses, verified).

| # | Repo | Stars | Last activity | Arch/Prod/Sustain | Why it ranks here |
|---|---|---|---|---|---|
| 1 | **ComfyUI** `comfyanonymous/ComfyUI` | 115k | May 2026 (weekly) | 9/9/9 | Generation backend; JSON-graph workflows match your versioned/reproducible philosophy. Run headless on RunPod. |
| 2 | **faster-whisper** `SYSTRAN/faster-whisper` | 22.9k | Oct 2025 | 9/9/8 | MIT ASR engine, 4× faster, word timestamps. Your Whisper. |
| 3 | **LTX-Video** `Lightricks/LTX-Video` | 10.3k | Oct 2025 (→ LTX-2 repo) | 9/8/8 | Cheapest/fastest open video model; distilled variants fit the GPU budget. Primary B-roll generator. |
| 4 | **Postiz** `gitroomhq/postiz-app` | 30.4k | Apr 2026 | 8/8/8 | Official-OAuth publishing to YT/IG/TikTok via API — low ban risk. Run as a service. |
| 5 | **google-api-python-client** `googleapis/...` | 8.8k | May 2026 | 9/9/8 | Official YouTube Data + Analytics API (upload, `audienceRetention`, watch-time). Zero ban risk. |
| 6 | **Pydantic AI** `pydantic/pydantic-ai` | 15.7k | Mar 2026 | 9/8/9 | Best architectural fit for your Pydantic-v2 agents; type-safe structured outputs + evals. |
| 7 | **WhisperX** `m-bain/whisperX` | 21.9k | Apr 2026 | 9/8/8 | Word-accurate forced alignment — the timing animated captions need. |
| 8 | **Wan2.2** `Wan-Video/Wan2.2` | 15.7k | Nov 2025 | 9/8/9 | Best current open video model for quality/adoption; Alibaba-backed cadence. |
| 9 | **Remotion** `remotion-dev/remotion` | 47.7k | May 2026 | 10/10/9 | Best programmatic editor for captions/stings/templates. ⚠️ **paid company license** when you're a business. |
| 10 | **n8n** `n8n-io/n8n` (incumbent) | 186k | Apr 2026 | 7/8/9 | Keep as integration glue. Not a durable state machine — correct that you keep state in Postgres. |
| 11 | **LangGraph** `langchain-ai/langgraph` | 26.2k | Mar 2026 | 9/8/9 | Durable, resumable agent reasoning with a Postgres checkpointer. Complement, not replace, the SM. |
| 12 | **Temporal** `temporalio/temporal` | 20.3k | Apr 2026 | 10/9/9 | Phase-2 durable backbone; too heavy for MVP. CLAUDE.md already anticipates it. |
| 13 | **Kokoro** `hexgrad/kokoro` | 7.0k | active | 8/8/7 | Strongest *commercial-safe* (Apache weights) open TTS; cheap inference. ElevenLabs fallback. |
| 14 | **yt-dlp** `yt-dlp/yt-dlp` | 162k | continuous | 9/10/10 | Reference media ingest for research/ASR sourcing. ToS-aware use. |
| 15 | **Prefect** `PrefectHQ/prefect` | 21.8k | Mar 2026 | 8/8/8 | Apache-2.0 Pythonic durability — the Phase-1.5 hedge between n8n and Temporal. |
| 16 | **MoneyPrinterTurbo** `harry0703/...` | 50k | May 2025 | 8/7/7 | Reference architecture (FastAPI+worker+Docker MVC). Mine it; don't adopt wholesale. |
| 17 | **auto-editor** `WyattBlue/auto-editor` | 4.0k | Feb 2026 | 7/8/7 | Public-domain silence/jump-cut trimming → pacing → retention. Optional worker. |
| 18 | **Revideo** `redotvideo/revideo` | 3.8k | active | 8/7/6 | **MIT** alternative to Remotion — the license-safe hedge if Remotion's company license bites. |
| 19 | **MeloTTS** `myshell-ai/MeloTTS` | 7.4k | Mar 2024 | 7/7/5 | MIT, CPU-real-time, **Indian-English accent** — cheap commercial-safe narration. |
| 20 | **HunyuanVideo** `Tencent-Hunyuan/...` | 12.2k | active 2025 | 9/6/8 | Premium open model for hero shots only; VRAM-heavy, use selectively. |

**Notable exclusions and why:** AutoGen (58k, **maintenance-mode/dead**), CrewAI (52.4k, fights your determinism rules), Apache Airflow (44.5k, wrong paradigm — batch DAGs), Coqui TTS (45.3k, org defunct + NC weights), ChatTTS (39.3k, AGPL + NC), Open-Sora (29k, GPU-uneconomical at inference), SadTalker/Mochi/AnimateDiff/Piper/pytrends (stale or archived).

---

## 2. Best repository in each category

| Category | Winner | Note |
|---|---|---|
| AI video generation | **LTX-Video** (cost) + **Wan2.2** (quality) | via ComfyUI on RunPod |
| Generation backend/orchestration | **ComfyUI** | JSON-graph = git-trackable, reproducible |
| TTS / voice (commercial-safe) | **Kokoro** (Apache) | MeloTTS for Indian-English |
| Premium voice | **ElevenLabs** (paid, keep) | OSS cloners have NC weights |
| ASR engine | **faster-whisper** | MIT, word timestamps |
| Caption timing | **WhisperX** | forced alignment |
| Programmatic editing | **Remotion** (hero) / **Revideo** (MIT hedge) | + MoviePy for simple glue, auto-editor for pacing |
| Multi-platform publishing | **Postiz** | official OAuth, run as a service |
| YouTube upload + analytics | **google-api-python-client** | official, zero ban risk |
| Media ingest | **yt-dlp** | research/sourcing only |
| Trend signals (Google) | **trendspy** | pytrends is archived; wrap it behind your own interface |
| Trend signals (TikTok) | **TikTok-Api** | read-only, proxy-dependent, brittle |
| Agent framework | **Pydantic AI** / **LangGraph** | not CrewAI |
| Durable workflow (Phase 2) | **Temporal** | Prefect as lighter stepping-stone |
| Integration glue (MVP) | **n8n** (keep) | — |
| Faceless-pipeline reference | **MoneyPrinterTurbo** + **MoneyPrinter** | read for architecture validation |
| Thumbnail generation | *(none ship-grade)* | use `jordicor` repo as a reference design only |
| Title/SEO, A/B, virality-prediction | *(no real OSS)* | build thin in-house; A/B is moot for Shorts |
| Multi-platform analytics dashboard | *(none exists)* | build on Postiz API + google-api-python-client + Grafana |

---

## 3. Compatibility classification

**Must Adopt** (clear, near-term win, on-stack or cleanly service-able):
faster-whisper, WhisperX, google-api-python-client, ComfyUI+LTX-Video (generation backend), Postiz (as a service), Kokoro (commercial-safe voice fallback).

**Strongly Recommended** (high value, some integration or timing cost):
Pydantic AI (agent layer), Wan2.2 (quality generation), Revideo *or* budgeted Remotion (editing), Prefect (durability hedge), trendspy + TikTok-Api (trend signals, wrapped), auto-editor (pacing).

**Nice To Have** (situational):
LangGraph (only where an agent needs durable internal reasoning), MeloTTS (Indian-English niche), HunyuanVideo (hero shots), MoviePy (simple Python-side assembly), yt-dlp (research ingest), Temporal (Phase 2).

**Not Worth Integrating** (reject — with reason):
- **AutoGen** — officially maintenance-mode; high stars are legacy.
- **CrewAI** — autonomous-collaboration model conflicts with your deterministic, no-agent-to-agent, anti-slop constitution.
- **Airflow** — batch-DAG scheduler, wrong paradigm for event-driven, per-asset, human-gated work.
- **instagrapi / tiktok-uploader** — drive private/unofficial APIs → **high account-ban risk**. Publish IG/TikTok via official APIs (Postiz) instead.
- **Coqui TTS, F5-TTS, ChatTTS, Fish-Speech** — non-commercial/restricted weights; illegal for monetized output.
- **SadTalker, Mochi, AnimateDiff (standalone), Piper (archived), pytrends (archived), Open-Sora (inference cost), captacity/editly (demo/stale)** — stale, demo-grade, or GPU-uneconomical. Some are useful *code references* (captacity for caption burn-in; jordicor for thumbnails) — read, don't depend.

---

## 4. Monetization & growth — what the evidence actually supports

Confidence tags: **High** = primary source / convergent data · **Medium** = credible industry analysis · **Low** = vendor-interested or anecdotal.

- **A/B testing (thumbnails/titles):** *High confidence it's a non-feature for Shorts.* YouTube's tool excludes Shorts and judges by **watch-time share, not CTR**. The "127% more views / 300% CTR" figures are **vendor marketing — Low confidence, ignore**. [YouTube Help](https://support.google.com/youtube/answer/16391400)
- **Shorts algorithm drivers:** *Medium-High.* Average-view-**percentage** dominates; **swipe-away in the first 1–3 seconds is the kill switch**; **loops count as watch-time**; a seed-audience test gates further reach (mirrors your §35 loop). Exact thresholds (60% AVD, "2-second hook") are rules of thumb, not spec. [vidIQ](https://vidiq.com/blog/post/youtube-shorts-algorithm/) · [Metricool](https://metricool.com/youtube-shorts-algorithm/)
- **Retention techniques with real evidence:** *Medium.* Front-loaded hook + curiosity gap; pattern interrupts every few seconds; loops/re-hooks; and the **MrBeast per-second retention-graph method** (find the exact drop-off timestamp, fix that beat next time). This is the most actionable lever and maps directly onto your §14 retention checkpoints + the Analytics library. [OpusClip](https://www.opus.pro/blog/youtube-retention-graphs-explained)
- **Multi-platform repurposing:** *Low-Medium.* Big lift numbers are vendor hype. Defensible logic: marginal distribution cost ≈ 0, so incremental monetized views are additive — repurpose because it's cheap, not because of "78% engagement" claims.
- **Posting cadence:** *Medium.* **Consistency > raw frequency.** ~3–5 Shorts/week steady; cadence *supports* growth, rarely *drives* it. Validates your §16 "cap velocity" instinct — don't chase daily volume as a solo operator.
- **2026 monetization structure (High on structure, Medium on RPM):**
  - **YouTube Shorts (YPP):** entry at 500 subs + 3M Shorts views or 3k watch-hours/90d; full Shorts ad-share at 1k subs + 10M Shorts views/90d. Pooled, music-licensing subtracted, **45% to creators by view share. ~$0.03–$0.10 RPM.** [Policy](https://support.google.com/youtube/answer/12504220)
  - **Instagram Reels:** view-based Play Bonus **dead**; only invite-only/seasonal bonuses remain. **Don't plan revenue around it.** [Manychat](https://manychat.com/blog/instagram-play-bonus-update/)
  - **TikTok Creator Rewards:** 10k followers + 100k views/30d, **only videos ≥60s qualify**, ~$0.20–$2.50 RPM. **Your TikTok cuts must clear 60s to earn anything.** [Official terms](https://www.tiktok.com/legal/page/global/creator-rewards-program-us/en)

**Strategic implication:** retention engineering is where proven, controllable leverage lives; platform ad-share is thin everywhere. Build the revenue model on brand/affiliate + retention-driven reach, and make TikTok cuts ≥60s a pipeline rule.

---

## 5. Gap analysis vs Aether

| Capability | Aether today | Best open-source alternative | Gap | Recommendation |
|---|---|---|---|---|
| Generative video model | Undecided; CLAUDE.md assumes paid Veo/Kling/Runway | **ComfyUI + LTX-Video/Wan2.2** on RunPod | No chosen cost-aware engine | **Critical:** standardize on ComfyUI+LTX (bulk) + Wan2.2 (quality); reserve paid APIs for hero shots |
| Voice (commercial license) | Plan: ElevenLabs | **Kokoro (Apache)** / MeloTTS (MIT) | No commercial-safe fallback; cloners are NC | **High:** add Kokoro as ElevenLabs fallback; never ship NC-weight TTS |
| ASR / captions timing | Plan: Whisper | **faster-whisper + WhisperX** | Engine + alignment not chosen | **High:** adopt both (MIT/BSD) |
| Editing license exposure | Plan: Remotion | **Revideo (MIT)** | Remotion needs a paid company license for a studio | **High:** budget the license *or* adopt Revideo |
| Multi-platform publishing | Custom Publishing Engine (planned) | **Postiz** (official OAuth) | Building connectors yourself = months + ban risk | **High:** run Postiz as a service; don't hand-roll IG/TikTok auth |
| Agent layer | Planned Director/Writer/Critic agents | **Pydantic AI / LangGraph** | No framework chosen | **High:** Pydantic AI now; LangGraph where durable reasoning needed; **avoid CrewAI** |
| Durable orchestration | n8n (MVP) + Postgres SM | **Temporal** (P2) / **Prefect** (hedge) | n8n isn't durable execution | **Medium:** Prefect at 1.5, Temporal at Phase 2 |
| Trend detection | Planned Trend Engine | **trendspy** + **TikTok-Api** | No live source wired; pytrends is dead | **Medium:** wrap trendspy + TikTok-Api behind your own interface |
| Retention/watch-time data | Planned Analytics Engine | **google-api-python-client** (Analytics API) | Ingestion not built | **Critical:** build the retention-graph ingestion early — it powers §14/§35 |
| Multi-platform analytics dashboard | Grafana stack planned | *(none exists in OSS)* | No turnkey repo | **Medium:** build on Postiz API + YouTube Analytics → Grafana (already your stack) |
| Thumbnail A/B testing | (listed as a goal) | *(moot for Shorts)* | N/A | **Drop it** for Shorts; use free native tool only if you cut long-form |
| Virality pre-scoring | Hook Engine (planned) | *(no ship-grade OSS)* | Build in-house | **Medium:** steal the `viral-predictor` LLM-simulation pattern as a cheap pre-publish gate |

---

## 6. Implementation recommendations (ranked)

Each: what · why · benefit · complexity · risk · impact.

**CRITICAL**
1. **Adopt ComfyUI + LTX-Video (bulk) / Wan2.2 (quality) on RunPod as the generation backend.** Why: no engine chosen and this is the dominant cost lever. Benefit: order-of-magnitude cheaper than paid video APIs at volume; reproducible JSON workflows. Complexity: Medium-High (headless ComfyUI on serverless, model VRAM tuning). Risk: Medium (GPU cold-starts, output QA). Impact: **Very High.**
2. **Build YouTube Analytics retention ingestion (google-api-python-client) early.** Why: the per-second retention loop (§14/§35) is your most defensible growth mechanism and needs this data. Benefit: powers auto-optimization with real watch-time deltas. Complexity: Low-Medium. Risk: Low (official API). Impact: **High.**

**HIGH**
3. **faster-whisper + WhisperX for ASR + caption timing.** Low complexity, MIT/BSD, RunPod-friendly. Impact: High (captions are table-stakes for Shorts retention).
4. **Kokoro (Apache) as the commercial-safe voice fallback to ElevenLabs.** Prevents an NC-weight licensing landmine; cuts voice cost. Complexity: Low. Risk: Low. Impact: Medium-High.
5. **Postiz as a separate publishing service (official OAuth).** Avoids months of connector work and account-ban risk. Complexity: Medium (run AGPL service over HTTP, don't link code). Risk: Low-Medium (AGPL boundary, open-core gating). Impact: High.
6. **Decide Remotion-license vs Revideo before monetizing.** Why: Remotion is **not OSS** for companies. Benefit: avoids a compliance surprise. Complexity: Low (a decision + maybe a port). Risk: Medium if ignored. Impact: High (legal/budget).
7. **Pydantic AI for the agent layer.** Matches your Pydantic-v2 mandate; type-safe scene plans / hook scores; built-in evals align with `packages/eval`. Complexity: Medium. Risk: Low-Medium (young but well-backed). Impact: High.

**MEDIUM**
8. **Make "TikTok cut ≥60s" a pipeline rule** so TikTok output can monetize at all. Complexity: Low. Impact: Medium (direct revenue eligibility).
9. **Wrap trendspy + TikTok-Api behind your own Trend interface** (so you can swap when they break). Complexity: Medium. Risk: Medium (brittle, proxy-dependent). Impact: Medium.
10. **Prefect at Phase 1.5** to add retries/durability to generation without Temporal's ops weight. Complexity: Medium. Impact: Medium.
11. **auto-editor for silence/pace trimming** as an optional pacing worker. Complexity: Low. Impact: Medium (retention).

**LOW**
12. Read MoneyPrinterTurbo / MoneyPrinter for architecture validation; mine ShortGPT's editing-markup idea and SamurAIGPT's virality-ranking prompts for the Hook Engine. Complexity: Low. Impact: Low-Medium (design quality).

---

## 7. Components worth integrating vs replacing

**Integrate (new capabilities):** ComfyUI+LTX/Wan (generation), faster-whisper+WhisperX (ASR/captions), google-api-python-client (YouTube upload+analytics), Postiz (publishing), Kokoro (voice fallback), Pydantic AI (agents), trendspy+TikTok-Api (trends, wrapped).

**Replace / re-scope your own plans:**
- Replace the *assumption of paid generative-video APIs for bulk* → ComfyUI+LTX/Wan (keep paid APIs for hero shots only).
- Replace *hand-building IG/TikTok publishing connectors* → Postiz service.
- Re-scope *Remotion as default* → confirm license or swap to Revideo.
- Drop *thumbnail A/B testing* from the Shorts roadmap entirely.

**Keep as-is (validated by the research):** Postgres state machine as source of truth, n8n as integration glue, Redis Streams event bus, the four-gate model, Grafana/Prometheus/Loki, the cap-velocity / quality-over-cadence instinct.

---

## 8. Quick wins (high impact / low effort)

1. **Kokoro fallback voice** — Apache weights, drop-in, removes a licensing landmine and cuts cost. (~1 day)
2. **faster-whisper + WhisperX** for word-timed captions — MIT/BSD, well-trodden. (~1–2 days)
3. **YouTube Analytics ingestion** via the official client → your Postgres `analytics_raw` → Grafana. (~2–3 days, unlocks the retention loop)
4. **"TikTok ≥60s" pipeline rule** — a one-line scene-planner constraint that flips TikTok monetization eligibility on.
5. **Drop thumbnail-A/B from the Shorts backlog** — frees roadmap; use the free native tool only if you add long-form.

## 9. Long-term strategic improvements

1. **ComfyUI generation farm on RunPod** with versioned JSON workflows in `packages/prompts`-style storage — your durable, cost-controlled generation core.
2. **Agent layer in Pydantic AI**, agents as stateless workers emitting events to the orchestrator (honors §30), with LangGraph only where durable multi-step reasoning is needed.
3. **Temporal as the durable backbone in Phase 2**, replacing n8n for the *core* asset pipeline while n8n keeps the integration edge — exactly as CLAUDE.md anticipates. Prefect is the lower-risk stepping-stone.
4. **Revenue diversification engineered in:** brand/affiliate hooks and an owned-audience (newsletter/long-form) path, because short-form ad RPM cannot carry the studio.
5. **Per-second retention auto-optimization loop** as the flagship moat — the one mechanism with both strong evidence and full operator control.

---

## 10. Honesty & uncertainty notes

- Star counts/dates verified live 2026-05-31; fast-moving repos drift. CogVideoX star count was *approx* (page footer truncated). HunyuanVideo's exact last-commit month wasn't pinned (no releases) but the repo is active and Tencent-backed.
- This is a **pattern + repo-health** evaluation, not a code audit of each repo. Before depending on any, run its tests and read its license (especially **model-weight** licenses for TTS/video, and Remotion's company license).
- Algorithm-driver and retention "percentages" are industry analyses, not YouTube spec — directionally reliable, numerically illustrative.
- Monetization rules (Reels bonuses, TikTok eligibility, YPP thresholds) are actively changing — re-verify before making revenue commitments.
