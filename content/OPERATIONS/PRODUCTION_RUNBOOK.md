# The Lantern Tales — Production Runbook (SOP)

**Purpose:** let one operator produce and publish a video the same way every time, with the fewest possible mistakes. If a step isn't checked, you don't move to the next phase. No tribal knowledge — everything you need is here or linked.

**Golden rules**
1. **A phase's Exit Criteria are a gate.** Do not start the next phase until every box is checked.
2. **Shorts open COLD on the hook** (no intro) — the first 3 seconds are the whole game. Branding goes at the *end*. Long-form gets the 2.5s lantern ritual.
3. **Variation rule (policy insurance):** no two consecutive videos share pillar + structure + palette. Every video is visibly its own story.
4. **When in doubt, re-render — never ship below the bar.** Sunk generation cost is not a reason to publish slop.
5. **Disclose AI** on every upload. Always.

---

## 0. Setup (one-time) & conventions

**Folder per video** (`content/production/<VIDEO_ID>/`):
```
script.md          voice/        clips/raw/  clips/approved/  clips/rejected/
captions/          music/  sfx/  exports/    publish/metadata.md   review/<id>_review.md
```
**VIDEO_ID:** `S04_ganesha`, `LF01_nachiketa` (type + slug).
**Final asset filename** (CLAUDE.md §27): `mythology_<YYYYMMDD>_<slug>_v<N>.mp4` → e.g. `mythology_20260601_nachiketa_v1.mp4`.
**Specs (every video):** 1080×1920, H.264 High + AAC, 30 fps (60 for satisfying loops). Loudness −14 LUFS (YouTube), −16 LUFS (TikTok export).
**Voice:** one consistent ElevenLabs hero voice (record the voice ID once, never change it). Kokoro `af_heart` for drafts/fallback only.
**Global negative prompt (every clip):** `text, words, letters, watermark, signature, close-up human face, talking face, lip sync, hands, fingers, deformed, extra limbs, fast motion, jump cut, low quality, blurry, modern objects`
**Model routing:** Wan 2.2 = hero/emotional/establishing · LTX 2.3 **T2V only** = fast B-roll · **never LTX I2V** (≈90% failure).
**State mapping (for continuity with the orchestrator):** idea → script_approved → assets_generated → edit_assembled → edit_approved → published → measured. Each phase below advances one state.

---

## PHASE 1 — Pre-production

**Entry criteria:** a scripted video exists in `content/week1/` or `content/month1/`; it is the next item on `CALENDAR_AND_REVIEW.md`.

**Checklist**
- [ ] **Script selection** — take the next calendar item (don't freelance order; the teaser→flagship funnel depends on sequence).
- [ ] **Script review** — read aloud once. Hook lands in ≤3s? One dominant emotion? Loop line present (Shorts)? Re-hooks present (long-form)?
- [ ] **Fact verification** — confirm names, tradition, and key claims against a reputable source (encyclopedia/academic). Log the source in `script.md`. *Accuracy is the credibility moat — one wrong myth invites credibility-killing comments.*
- [ ] **Visual planning** — confirm the scene table; flag any shot that needs faces/hands/text/fast-motion and **rewrite it to silhouette/symbol** before generating.
- [ ] **Asset requirements** — list clip count, which are Wan vs LTX, music mood, SFX list.
- [ ] **Voice preparation** — paste narration into a clean text file, one line per VO beat; expand numerals to words ("4,000" → "four thousand"); mark pause beats.
- [ ] **Variation check** — differs from the previous published video in pillar/structure/palette.

**Exit criteria:** script fact-checked + source logged; every weak-zone shot rewritten to a safe shot; asset list + VO text file ready. → state: `script_approved`.

---

## PHASE 2 — Voice generation

**Entry criteria:** Phase 1 exit met; VO text file ready.

**Checklist**
- [ ] **Voice model** — the hero ElevenLabs voice ID (Multilingual v2). Kokoro only for a throwaway draft.
- [ ] **Settings** — Stability **45**, Similarity **80**, Style **~15**, Speaker Boost on. Slow-medium pace; trust the script's line breaks for pauses.
- [ ] **Generate** to `voice/<VIDEO_ID>_vo.wav` (mono or stereo, 44.1/48k).
- [ ] **Quality review** — listen end to end. No mispronounced names (re-spell phonetically and regenerate if needed); no rushed hook; pauses intact.
- [ ] **Audio normalization** — normalize to **−14 LUFS** (YouTube master); true-peak ≤ −1 dBTP. Keep an unnormalized copy.
- [ ] **File naming** — `voice/<VIDEO_ID>_vo.wav` + `_vo_norm.wav`.

**Acceptance criteria:** all names correct; hook unrushed; no clipping; −14 LUFS ±0.5; the *right* hero voice.
**Rejection criteria (regenerate):** any mispronounced proper noun; audible artifacts/glitches; wrong/inconsistent voice; flat or rushed hook delivery. *Don't "fix in the edit" — regenerate the voice.*

---

## PHASE 3 — Video generation

**Entry criteria:** Phase 1 scene table final; ComfyUI up (local or RunPod); exported Wan/LTX API workflows in place (`bench/workflows/`).

**Checklist**
- [ ] **Prompt generation** — from the scene table, write one positive prompt per shot; append the global negative; set seed (record it); 1080×1920; correct frame count.
- [ ] **Wan workflow** — hero/emotional shots. 30 steps baseline.
- [ ] **LTX workflow** — fast B-roll (skies/fire/water/particles). T2V only.
- [ ] **Batch generation** — generate overnight in a batch (cheaper, amortizes cold-start). Use the bench harness pattern or queue directly; **run ComfyUI as a disposable, auto-restarting worker** (it leaks memory — restart between batches).
- [ ] **Quality review (automated gate first)** — every clip must pass the black-frame / static-frame / resolution gate (`bench/harness/quality.py` logic): no black frames, `static_ratio < 0.5` (catches frozen output), resolution = 1080×1920, has motion. Move passes → `clips/approved/`, fails → `clips/rejected/`.
- [ ] **Quality review (human)** — eyeball the approved clips for warble/morphing/artifacts the auto gate misses; reject anything that breaks the emotional bar.

**Pass conditions:** clip is 1080×1920, no black/static/corrupt frames, has real motion, no obvious AI artifacts, matches the shot's intent.
**Re-render conditions:** black/frozen/corrupt; warped artifacts; wrong composition; static when motion intended (especially any I2V — switch to Wan or LTX T2V). Re-roll the seed up to ~3×; if a shot keeps failing, substitute an atmospheric proxy (sky/fire/water) rather than chasing it. **Record every seed** (reproducibility).

**Exit criteria:** every scene-table shot has one approved clip in `clips/approved/`; seeds logged. → state: `assets_generated`.

---

## PHASE 4 — Video assembly (Revideo / CapCut)

**Entry criteria:** approved clips + normalized VO ready.

**Checklist**
- [ ] **Timeline assembly** — lay VO as the spine; place clips to the scene-table timings; **new visual every 10–20s** (pattern interrupt). Trim to the VO, not the other way around.
- [ ] **Captions** — generate word timings with WhisperX from the VO; style: bottom third, large clean sans, 1–3 words per beat, **current word highlighted gold `#E8B04B`**, soft shadow. Highlight proper names + key lines. Never cover the focal image.
- [ ] **Audio sync** — captions land on the word; SFX hit on the action; no drift by the end.
- [ ] **Music** — one bed matching the script's mood; **duck −12 to −18 dB under VO** at all times; swell only on re-hook/climax beats.
- [ ] **SFX** — per the script (wind, ember, low toll, etc.), sparing.
- [ ] **Branding** — **Shorts:** lantern sting + name/sigil card at the **end** only; **Long-form:** 2.5s lantern-ignite ritual + "Come closer. The lamp is lit." at the start, ember-dim + subscribe at the end. Sigil bug optional, low-opacity, never over a focal subject.
- [ ] **Loudness** — final mix mastered −14 LUFS (YT) / export a −16 LUFS version for TikTok; true-peak ≤ −1 dBTP.
- [ ] **Export** — `exports/mythology_<YYYYMMDD>_<slug>_v1.mp4`, 1080×1920, H.264 High, AAC.

**Quality gates (all must pass):** captions readable + synced + never covering the subject; music never buries VO; sting placement correct for the format; first 3s of a Short is pure hook (no logo); duration sane (Shorts 60–90s; **TikTok cut ≥60s** for monetization eligibility); loudness on target.

**Exit criteria:** export plays start-to-finish with zero glitches. → state: `edit_assembled`.

---

## PHASE 5 — Pre-publish QA (final sign-off)

**Entry criteria:** exported file exists.

**Watch the whole export once, then tick every box. If any fails → back to the relevant phase.**
- [ ] **Visual** — no black frames, no warble/morph, no AI artifacts, no faces/hands/text errors; first 3s grabs.
- [ ] **Audio** — VO clear, names correct, music ducked, no clipping, −14 LUFS.
- [ ] **Caption** — every word synced, spelled right, on-brand, not covering focal point.
- [ ] **Metadata** — title, description, hashtags drafted (Phase 6); thumbnail (long-form only) ready.
- [ ] **Copyright** — music/SFX are licensed or original (log the source in `publish/metadata.md`); no third-party footage; no copyrighted imagery generated; **AI-disclosure toggle planned**.
- [ ] **Variation** — confirmed distinct from the previous upload (authenticity/policy).
- [ ] **Accuracy** — the on-screen story matches the fact-checked script.

**SIGN-OFF:** *"I watched the full export. It meets the bar. Signed, <operator>, <date>."* → state: `edit_approved`.

---

## PHASE 6 — Publishing

**Checklist**
- [ ] **Title** — curiosity-gap formula, ≤ ~70 chars. Templates: "The First ___ Wasn't ___"; "A ___ Once ___ — and ___"; "Why Does Every ___ Have a ___?". Front-load the intrigue.
- [ ] **Description** — 2–3 line hook of the story + a soft CTA + (later) the Lantern-letter link. **Append the AI-disclosure line.** Template:
  ```
  <one-line hook of the myth.>
  The myths the world forgot — told by lamplight. Subscribe for the next tale.
  Sources: <tradition / text>.
  Some visuals in this video were created with AI tools.
  ```
- [ ] **Hashtags** — 3–5, specific: #mythology #folklore #<tradition> (#hindumythology / #norsemythology) #storytelling. No spammy stacks.
- [ ] **AI disclosure** — set YouTube's "altered or synthetic content" toggle = **Yes**; on TikTok/IG set the AI-content label. (Does not reduce YouTube reach/monetization.)
- [ ] **Scheduling** — publish per `CALENDAR_AND_REVIEW.md`; Shorts weekday mornings (IST evening test), long-form Sunday; teaser Short goes live ~4 days before its flagship.
- [ ] **Tracking links** — use a single trackable link (description/pinned comment) so click-through is measurable; pin a comment with the CTA.
- [ ] **Cross-post** — TikTok/IG Reels versions (TikTok cut ≥60s); same disclosure.

**Exit criteria:** live (or scheduled) on all target platforms with disclosure + tracking. → state: `published`. Start the review clock.

---

## PHASE 7 — Post-publish review

Log everything in `review/<VIDEO_ID>_review.md` (use the template in `CALENDAR_AND_REVIEW.md`). Remember analytics finalize ~48–72h and the retention curve needs ~300–500 organic views before it's trustworthy.

**@ 24 hours**
- Collect: views, likes, comments, early retention *if* views > ~300 (else "insufficient").
- Decide: any factual error in comments? → pin a correction or, if serious, unlist + fix. Caption typo caught? → note for the batch fix. **Do not judge performance yet** (too noisy).
- Escalate: policy strike / demonetization flag / mass "this is AI slop" sentiment → Phase 8 copyright/policy playbook.

**@ 72 hours**
- Collect: AVP, average view duration, first-3s retention (hook), subs gained, shares; **manually log the Studio "viewed vs swiped" number** (not in API).
- Decide: hook FAIL (<60%)? mid-curve cliff? → write the action for the *next* similar video. CTR low but retention good? → title/thumbnail problem, not content.
- Escalate: AVP < failure threshold on a long-form (<30%) → flag the format for the weekly review.

**@ 7 days (the real read)**
- Collect: final AVP, retention curve shape (`audienceWatchRatio` + `relativeRetentionPerformance`), subs/view, shares, save/like ratio.
- Decide: tag the video excellent / good / fail (thresholds below); record the curve read + the one concrete change; mark format KEEP / CHANGE / DROP.
- Feed: winners define the next data-driven Shorts and Month-2 mix.

**Thresholds:** Short hook ≥70% good / <60% fail · Short AVP ≥65% good / <50% fail · Long-form AVP ≥40% good / <30% fail · subs ≥1/200 views good.

---

## PHASE 8 — Failure playbooks

**Poor retention (hook <60% / steep first-bucket drop)**
1. The hook failed, not the story. 2. Next similar video: rewrite the first spoken line + first image only; keep the body. 3. Test a different hook template. 4. If 3+ videos in a theme all drop early → the *theme* doesn't hook → down-weight it. *Most common failure; almost always the opening.*

**Poor CTR (low views, but good AVP)**
1. Content is fine — title/thumbnail/topic is the limiter. 2. Long-form: A/B the thumbnail (native tool, long-form only) and rewrite the title to a sharper curiosity gap. 3. Shorts: rework the first frame (it *is* the thumbnail) and the on-screen title text. 4. Don't touch the edit.

**Poor completion (gradual bleed, no cliff)**
1. Too long for the payoff. 2. Tighten: cut filler beats, move the reveal earlier, shorten next time. 3. Long-form: add a re-hook at the bleed point. 4. Consider a shorter target length for that format.

**Rendering failures (ComfyUI OOM / crash / black frames)**
1. Treat workers as disposable: restart ComfyUI between batches (known memory leak). 2. Re-queue failed shots (the harness is resumable — completed clips persist). 3. Persistent black/NaN on one model → switch model (Wan↔LTX) or lower resolution/steps. 4. Repeated I2V failure → **stop using I2V**, use T2V. 5. Log the seed + error; if a node hangs, pin/rollback the custom-node version.

**Voice quality failures (mispronunciation / artifact / wrong tone)**
1. Never fix in the edit — regenerate. 2. Mispronounced name → re-spell phonetically in the VO text, regenerate that line, splice. 3. Artifact/glitch → regenerate the segment. 4. Wrong emotion → adjust Style/Stability and regenerate. 5. If ElevenLabs is down/over quota → Kokoro `af_heart` fallback for that video only; flag for a later re-voice if it's a flagship.

**Copyright / policy issues**
1. Music/SFX must be licensed or original — verify *before* publish (Phase 5). 2. Content ID claim → swap the music, re-export, re-upload. 3. "Inauthentic/mass-produced" flag → this is existential: confirm the variation rule is being honored; ensure each video has genuine original scripting and visible difference; if flagged, pause publishing and review the catalog for templated patterns. 4. AI-disclosure missed → add the label immediately. 5. Factual-accuracy dispute in a sacred/cultural story → verify; if wrong, correct or unlist with a pinned note. *Respect the traditions you tell.*

---

## Quick-path checklist (experienced operator)
`Pick next calendar item → fact-check + log source → rewrite weak-zone shots → generate VO (45/80/15, −14 LUFS) → batch clips (Wan hero / LTX T2V) → auto-gate + eyeball → assemble (captions/music duck/sting placement) → full-watch QA + sign-off → title/desc/hashtags + AI disclosure + tracking → schedule → review @24h/72h/7d → log action → feed winners forward.`

> Repeatability is the product. Follow the gates, never ship below the bar, and let the 7-day data — not your mood — decide what to make next.
