# Aether — Platform Operations (Demonetization, Retention Targets, Account Recovery)

> Three things consolidated here because they all live at the platform boundary: what makes content publishable safely, what retention/engagement targets to expect, and how to survive a platform takedown.

---

## Part A — Demonetization-Safe Content Checklist

YouTube, Meta, and TikTok all have advertiser-friendly content rules. Falling below the bar means: monetization disabled (Shorts ad rev → $0), distribution throttling (algorithm suppression), or strike accumulation (termination risk). This is content-side risk, distinct from policy/legal risk.

### A.1 Per-vertical risk profile

| Vertical | Primary monetization risk | Notes |
|----------|---------------------------|-------|
| Satisfying loop | "Crushing / destruction" tropes flagged as violence-adjacent | Avoid crushing of recognizable objects (toys, food in distress framing) |
| Cute animal | Animals in distress = restricted | Stylized/cartoony characters safer than realistic AI animals |
| Miniature world | Generally safe | Avoid miniature weapons / militaria themes |
| What-if | Apocalyptic / disaster scenarios = restricted | Frame as "curiosity" not "doomsday" |
| Comedy reaction | Offensive humor = restricted | Avoid identity-based comedy entirely |
| Relaxing ambient | Generally safe | Avoid suggestive ASMR (whisper close-mic vocal) — adult-content adjacent |
| Emotional story | Death / serious illness = restricted | Avoid grief-heavy framing; use hopeful resolution |

### A.2 Pre-flight Concept Gate check
At the Concept Gate, every concept is scored against:

```yaml
demonetization_flags:
  violence_adjacent: false       # crushing, destroying, breaking recognizable objects
  animal_distress: false         # animals in pain, danger, fear
  weapon_imagery: false          # any depiction of weapons
  death_or_grief: false          # explicit death or grief-as-subject
  political_topic: false         # any current political reference
  identity_humor: false          # humor targeting protected categories
  controversial_real_person: false # any real-person reference beyond public-figure context
  sensitive_health: false        # mental health, eating disorders, addiction as content
  suggestive_audio: false        # whisper-mic close-vocal ASMR
  shocking_imagery: false        # gore, jump-scares, body horror
```

If ANY flag is TRUE → concept blocked at gate; operator can override with explicit rationale (logged for audit).

### A.3 Pre-flight Cut Gate check
At the Cut Gate, automated scan:

- Thumbnail check: no faces of real people (without consent); no shocking imagery
- Audio check: loudness target met; no copyrighted music detected (cross-check Shazam/Content ID before publish)
- Text overlay check: no profanity in burned-in subtitles
- Visual check: no AI artifacts that read as bodily injury, extra limbs in distressing positions, or anatomical distortions
- Disclosure check: "AI-assisted" footer present (where required by platform)

### A.4 Reserve / "limited monetization" recovery flow
If an asset gets "Limited or no ads" badge on YouTube:
1. Capture screenshot of the badge
2. Operator review: was the content actually borderline?
3. If borderline → archive and learn; add to anti-pattern dictionary
4. If clean → request human review via YouTube Studio
5. If overturned → publish a comment + update Publishing Engine rules

---

## Part B — Per-Platform Retention Targets

Same content performs differently across platforms. Aether tracks per-platform retention separately.

### B.1 Retention benchmark table (2026 estimates)

| Vertical | Platform | Median view duration | Top quartile | Notes |
|----------|----------|----------------------|--------------|-------|
| Satisfying loop | YT Shorts | 78% | 92% | YT favors short loops |
| Satisfying loop | IG Reels | 65% | 85% | Reels biases against pure ASMR |
| Satisfying loop | TikTok | 72% | 88% | Strong on this format |
| Cute animal | YT Shorts | 70% | 88% | High retention universally |
| Cute animal | IG Reels | 72% | 90% | Reels' best vertical |
| Cute animal | TikTok | 68% | 86% | TikTok adult-skew slightly hurts |
| Miniature world | YT Shorts | 65% | 82% | |
| Miniature world | IG Reels | 62% | 80% | Pinterest cross-share helps |
| Miniature world | TikTok | 58% | 75% | TikTok prefers faster pacing |
| What-if | YT Shorts | 60% | 78% | Tied to hook strength |
| What-if | IG Reels | 55% | 72% | |
| What-if | TikTok | 65% | 82% | TikTok loves what-ifs |
| Comedy reaction | YT Shorts | 72% | 88% | |
| Comedy reaction | IG Reels | 68% | 85% | |
| Comedy reaction | TikTok | 78% | 92% | TikTok-native format |
| Relaxing ambient | YT Shorts | 68% | 85% | |
| Relaxing ambient | IG Reels | 55% | 75% | Reels biases against long views |
| Relaxing ambient | TikTok | 62% | 80% | |
| Emotional story | YT Shorts | 62% | 80% | Requires strong hook |
| Emotional story | IG Reels | 58% | 75% | |
| Emotional story | TikTok | 60% | 78% | |

### B.2 Action triggers
Per-asset post-publish:
- If retention < median target after 48h → flag for retrospective
- If retention > top-quartile target after 48h → flag as winner; queue for variation set generation
- Cross-platform asymmetry > 15pp → investigate (might be cut-down issue, thumbnail issue, or platform-fit issue)

### B.3 Per-platform optimization quick wins

**YouTube Shorts:**
- Captions burned in (YT doesn't auto-display by default in Shorts player)
- Title in description as well (algorithm reads description)
- 9:16 strict; reject 1:1 or 16:9 attempts
- No outbound links in description (kills discovery)

**Instagram Reels:**
- Music cue critical (algorithm boosts trending audio)
- Use Reels' native music when possible (rights-cleared)
- Hashtag mix: 3 broad + 2 niche + 1 brand
- Cover image (frame select) matters more than YT thumbnail

**TikTok:**
- Hook must land in 0-1s (faster than YT's 1.5s window)
- Native captions (TikTok auto-captions enabled)
- Trending sound usage signals to algorithm
- Hashtag: keep light (3-5); over-hashtagging signals spam

---

## Part C — Account Recovery / Channel Termination Defense

### C.1 Threat model

| Threat | Likelihood | Severity | Recovery time |
|--------|-----------|----------|---------------|
| Single video strike | Medium | Low | < 24h (delete + appeal) |
| Monetization disabled (channel-wide) | Low | High | 7-30 days (appeal cycle) |
| Channel termination | Low | Critical | 30-90 days (appeal); often unrecoverable |
| Brand impersonation hijack | Low | Critical | Variable |
| Compromised Google account | Very Low | Critical | Hours-days |

### C.2 Defenses

**Asset preservation:**
- All published assets (final mp4) backed up to B2 with versioning
- Source assets (Remotion project + raw generations) retained for 90 days minimum
- Quarterly archive: master files moved to B2 deep-archive tier (cheap, slow restore)

**Brand preservation:**
- "Aether" handle registered on all major platforms even before posting
- Domain owned and renewed for 5 years upfront
- Logo + brand mark trademark application Phase 3
- Character names trademarked once worth defending

**Operational preservation:**
- 2FA on every platform + Google account + email
- Recovery codes printed and stored physically
- Backup email + backup phone documented
- Recovery contact email NOT the same as the primary

**Distribution preservation:**
- Cross-platform redundancy by Phase 2
- Email list / Patreon (Phase 3) — owns the audience, not the platform
- RSS / podcast feed of long-form compilations (Phase 3)

### C.3 Termination response playbook

If YouTube terminates the channel:

**Hour 0-2:**
1. Read termination notice carefully — which policy?
2. Screenshot everything
3. Check email for additional details
4. Do NOT email YouTube TrustedFlagger or general support immediately (boilerplate response wastes the appeal slot)

**Hour 2-24:**
5. File formal appeal via Channel Termination Appeal Form
6. State case factually; reference specific policy interpretation
7. Cite remediation already taken if applicable
8. Wait for human review (often 7-14 days)

**Day 1-7:**
9. Publish to cross-platform channels normally (do not flood — algorithm reads desperation)
10. Tell audience on still-live platforms briefly (not pleadingly)
11. Continue Aether production — do not pause

**Day 7-30:**
12. If appeal denied: appeal once more with new information or remediation
13. If second appeal denied: assume unrecoverable; pivot to surviving platforms
14. Re-launch on YouTube with new branded sub-channel after 90-day cooling period if needed

### C.4 Brand-impersonation response

If someone creates fake "Aether" channel:
1. Report via YouTube's Trademark Complaint form (requires trademark registration — see Legal doc Phase 3 trademark plan)
2. Document with timestamps
3. Inform audience on official channel
4. Pursue via platform-policy escalation if first complaint fails

### C.5 Compromised Google account

1. Immediate: change password from secure device
2. Revoke all third-party app access
3. Sign out all sessions
4. Re-enable 2FA with new authenticator
5. Audit recovery email/phone
6. Check YouTube Studio for unauthorized changes (description edits, deleted videos, etc.)
7. File support ticket; usually 24-48h response

---

## Part D — Multi-Platform Publishing Hygiene

### D.1 Stagger schedule (to avoid duplicate-content penalty)
- YouTube Shorts: time 0
- Instagram Reels: +6 hours
- TikTok: +12 hours

### D.2 Per-platform metadata variation
- Titles: rephrase across platforms (algorithms penalize identical-everywhere)
- Descriptions: platform-appropriate length + hashtag style
- Cover images: same brand, slightly different crop/frame

### D.3 Watermark policy
- Aether mark always visible (small, corner; not obtrusive)
- Helps with cross-platform attribution + IP defense
- Position: lower-right for YT, lower-left for IG (avoids platform UI overlap)

---

## Part E — Quality Monitoring (Post-Publish)

### E.1 Per-asset post-publish monitoring (hourly first 48h)

Tracked in `analytics_raw`:
- Views velocity (views per hour)
- Retention curve drift
- Engagement rate (likes + comments + shares / views)
- Audience demographics (when available)
- Traffic source breakdown
- CTR if available

### E.2 Anomaly alerts
Slack alert if:
- Asset traffic drops > 50% hour-over-hour after first 6 hours
- Retention < 50% of vertical median
- Engagement rate < 0.5% (low signal of distribution suppression)
- Any "limited monetization" badge appears

### E.3 Asset-level kill switch
If a published asset shows severe distress signals (mass dislikes, comments flagged), operator can:
- Unlist (preserves analytics, removes from discovery)
- Delete (analytics lost; reserved for policy violations only)

---

## Part F — Operator's Weekly Platform Health Review

Every Monday morning, dashboard shows:

- Strikes / warnings on each platform (target: zero)
- Monetization status of each channel
- Subscriber growth rate per channel
- Anomalies from prior week
- Platform policy updates (auto-pulled from official policy pages)
- Account access health (2FA active, recovery contacts current)

5-minute review; escalate any anomaly same-day.

---

*Distribution is rented. Brand is owned. Don't confuse them.*
