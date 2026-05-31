# Aether — Legal, Tax, and IP Reference (India Solo Operator)

> Operational reference, NOT legal advice. Tax and corporate decisions affecting > ₹5L of annual flow must be reviewed by a CA. License decisions affecting commercial revenue must be reviewed by an IP attorney. This document maps the territory; it does not substitute for professional counsel.

---

## 1. Entity Decision Matrix (India)

| Annual revenue | Recommended entity | Reason |
|----------------|--------------------|--------|
| < ₹5L | Sole proprietorship | Lowest overhead; ITR-3 filing; minimal compliance |
| ₹5-20L | Sole prop OR LLP | LLP if any IP/brand value being built; separates personal liability |
| ₹20-60L | LLP or OPC (One Person Company) | GST mandatory (services export); OPC offers limited liability without partner |
| > ₹60L | Pvt Ltd | Higher compliance overhead worth it for fundraising / brand-deal credibility |

**Decision trigger:** Aether expected to cross ₹5L annual within Phase 3 (Month 9-12). LLP registration before that point is the recommendation.

**LLP setup overhead:** ~₹8,000 one-time (filing) + ~₹15,000/year compliance (CA + ROC filings).

---

## 2. GST Registration

### 2.1 Threshold
For service exports (YouTube ad revenue qualifies as export of service): **mandatory registration at ₹20L turnover** in a fiscal year (Apr-Mar).

### 2.2 Export status
YouTube ad revenue earned from foreign Google entity → qualifies as **export of service** → eligible for **LUT (Letter of Undertaking)** → **zero-rated supply** (no GST charged, full input credit available).

### 2.3 Action items per phase
- **Phase 0-2:** No GST registration required (revenue < ₹20L). Track INR-equivalent of all USD earnings monthly.
- **Phase 3 onward:** Anticipate crossing threshold; register voluntarily 60 days before projected breach; file LUT before invoicing.
- **All phases:** Keep INR conversion records (RBI reference rate on date of credit) for ITR.

### 2.4 Indian brand deals (domestic revenue)
Any brand deal paid by an Indian entity → not export → standard 18% GST on services. Must charge GST in invoice. Adds complexity; consider only after GST registration.

---

## 3. RBI / FEMA on Foreign Earnings

### 3.1 Inward remittance
YouTube payments via Adsense → typically via Citi Bank India → no special clearance required for amounts < ₹X under FEMA. AD Code registration with bank is one-time setup.

### 3.2 LRS — Liberalized Remittance Scheme
**Outward** remittance (paying SaaS in USD): each Aether-owner USD payment counts under the $250K/year LRS limit. For Aether's MVP spend (~$150/month), well under limit. Track for compliance.

### 3.3 Form 15CA / 15CB
For SaaS payments above ₹5L cumulative per year per vendor → Form 15CA may be required. Most AI SaaS purchases are below this individually; track aggregates.

### 3.4 Action items
- **Phase 0:** Open dedicated savings/current account for Aether earnings (separate from personal). Register for AD Code at the same time.
- **Phase 1:** Track every USD outflow in a simple Excel/Google Sheet with date + USD amount + INR equivalent + vendor + purpose.
- **Phase 3:** Move to a CA for managing FEMA + ITR + GST quarterly.

---

## 4. Income Tax (ITR)

### 4.1 Business income
Sole prop YouTube revenue → ITR-3 (Income from Business or Profession) → presumptive taxation under Section 44ADA is **NOT applicable** to non-professional service income; standard accounting + expense deduction applies.

### 4.2 Deductible expenses (typical Aether categories)
- Hetzner VPS (subscription)
- AI SaaS (Anthropic, OpenAI, ElevenLabs, Replicate, RunPod)
- Domain + SSL
- Software licenses (DaVinci Resolve Studio if upgraded)
- Internet (proportional)
- Workspace / phone (proportional)
- Bank fees on USD conversion
- CA fees (Phase 3+)

Keep invoice + receipt + USD-to-INR conversion record for each.

### 4.3 Advance tax
If projected annual tax liability > ₹10,000 → advance tax in 4 installments (Jun 15, Sep 15, Dec 15, Mar 15). Late payment = interest under Sec 234B/234C.

---

## 5. AI Tool License Review

### 5.1 Per-tool commercial use status

| Tool | Commercial use allowed? | Caveats |
|------|--------------------------|---------|
| Anthropic Claude | Yes, with Anthropic Commercial Terms | Standard SaaS terms; no model output ownership ambiguity |
| OpenAI GPT-4o / GPT-5 | Yes | OpenAI grants user ownership of outputs |
| ElevenLabs | Yes (Creator+) | Voice clone requires consent paperwork from voice subject (if not pre-built) |
| Veo 3 (Google) | Yes (paid tier); check Vertex AI terms | Watermarking required by SynthID; verify regional availability for India |
| Kling 2.0 (Kuaishou) | Yes (commercial tier) | Output license: standard commercial; verify each release; China-based provider — data residency consideration |
| Runway Gen-4 | Yes (Pro tier) | Standard ToS; watermark removable on paid tier |
| Sora 2 (OpenAI) | Yes (paid tier) | C2PA metadata embedded; not removable |
| Pika 2.0 | Yes | Standard ToS |
| Flux Pro (BFL) | Yes via licensed API providers | Self-hosted weights have separate license; commercial use requires BFL commercial license |
| Imagen 3 (Google) | Yes | SynthID watermark embedded |
| Suno v4 | Yes (Pro tier) | Output rights tier-gated; verify before each release; some restrictions on republication |
| Udio | Yes (paid tier) | Similar to Suno |
| Whisper (OpenAI / self-host) | Yes | MIT license for open weights |
| Remotion | Free for individuals + small companies under license; paid for larger orgs | Aether qualifies for individual license until revenue threshold |
| n8n | Sustainable Use License (free for self-hosted internal use) | Cannot resell n8n services; Aether internal use is fine |

### 5.2 Action items
- Maintain `docs/legal/tool_licenses.md` snapshotted quarterly
- Before signing a brand deal, audit which tools touched the deliverables; verify each is commercial-cleared
- Save license text on file at the time of major tool adoption (license terms change)

---

## 6. AI Content Disclosure (Platform Policies)

### 6.1 YouTube
- "Altered or synthetic content" disclosure required at upload for content that *could mislead* viewers
- Aether's fictional/stylized AI content → check the "Altered Content" toggle at upload; YouTube auto-applies the disclosure label
- Failure to disclose where required → strikes; possible monetization loss

### 6.2 Meta (Instagram + Facebook)
- AI-content labeling: Meta auto-detects AI metadata; manual label required for AI content that doesn't have metadata signals
- Reels with AI-generated subjects must label

### 6.3 TikTok
- AI-generated content disclosure required via toggle; failure = removal + repeat strikes
- Stricter on AI representations of real people

### 6.4 Action items
- Set the AI disclosure toggle on every upload across platforms (codified in Publishing Engine)
- Watermark every asset with Aether mark + an "AI-assisted" footer for posts that aren't disclosed automatically
- Track which disclosure framework applies per platform in `asset_metadata.contains_ai_disclosure`

---

## 7. Copyright on AI-Generated Content (2026 Status)

### 7.1 US Copyright Office (2024 guidance, still operative)
- AI-generated content without "sufficient human authorship" → not copyrightable in US
- Human-edited / human-composed AI outputs → registrable on the human-authored portions

### 7.2 India Copyright Act
- Authorship requirement; AI-only content has unclear status; courts have not ruled definitively
- Human-led works using AI as a tool → copyrightable under standard rules

### 7.3 Implications for Aether
- **The compositions, scene plans, scripts, and edits** Puneeth approves are copyrightable (operator's selection/arrangement is the human authorship)
- **Raw AI outputs** (individual frames) may not be copyrightable in isolation
- **Aether's characters** become protectable via trademark (character names, logos), not pure copyright, once revenue + recognition compound
- **Defensive registration** of brand marks + character names recommended after first ₹5L revenue

### 7.4 Action items
- Track human curation steps per asset (DB already records this via `gates`)
- File India trademark for "Aether" name + logo at Phase 3 (~₹10K)
- File trademark for first character name once they have > 5 episodes + > 100K views (Phase 3)

---

## 8. COPPA + Made-For-Kids (US-Origin Audience)

### 8.1 YouTube "made for kids" toggle
Required on upload. If Aether content targets under-13 audience → toggle ON → personalized ads disabled → significant RPM drop.

### 8.2 Aether's stance
- Verticals targeted at adults + teens (most) → "made for kids" = OFF
- Cute-animal vertical may attract kid co-viewing but is not *directed at* kids → COPPA threshold not met → toggle OFF
- Document the audience-targeting rationale per vertical for audit defense

### 8.3 Risk
Incorrectly toggling OFF when content is clearly for kids → FTC complaint → fines + YouTube enforcement. Conservative read for any vertical with talking cute characters aimed below age 9.

### 8.4 Action items
- Per-vertical audience-targeting statement in `data/seeds/vertical_audience.yaml`
- Default toggle setting per vertical, codified in Publishing Engine
- Conservative bias: when uncertain, toggle ON (lose RPM but avoid regulatory risk)

---

## 9. Music Licensing Audit Trail

### 9.1 Suno output tracking
Each Suno-generated track is logged in `generations` (provider='suno'). If Suno's terms change retroactively, queryable rollback target.

### 9.2 Licensed library (Epidemic / Artlist) — Phase 2+
- License linked to a YouTube channel (cannot re-license to second channel without separate subscription)
- Plan channel-license costs in Phase 2 budget

### 9.3 SFX from Freesound
- Track sound source URLs + licenses (CC0 vs CC-BY) per asset
- CC-BY requires credit in description; Publishing Engine appends auto-credit

---

## 10. Voice Cloning Consent (Phase 2+)

If Aether uses a recurring voice cloned from a real person:
- Written consent required (template in `docs/legal/templates/voice_consent.md`)
- ElevenLabs Professional Voice Clone has its own consent workflow
- Operator's own voice clone is unambiguously consented (self)
- Third-party voice cloning without consent = legal exposure + ElevenLabs ToS violation

---

## 11. Brand Deal Contract Hygiene (Phase 3+)

### 11.1 Minimum contract terms
- Scope: deliverables, asset types, platforms, exclusivity scope
- Duration: campaign window + extension terms
- IP: ownership of deliverables (Aether retains; brand gets license)
- Approval: brand's approval rights on creative (Aether retains final cut authority on character + format integrity)
- Payment: 50% advance, 50% on delivery; net-30 max
- Disclosure: brand obligation to comply with platform endorsement rules; Aether obligation to add disclosure tags

### 11.2 Indian invoicing
After GST registration, brand-deal invoices must include GSTIN, place of supply, etc. Template invoice in `docs/legal/templates/invoice_india.md`.

---

## 12. Data Privacy

### 12.1 No viewer PII collected
Aether does not collect viewer data directly; YouTube/Meta/TikTok hold viewer data.

### 12.2 Operator PII
Operator's email is the only PII in the system. Stored in `operators` table. Backed up.

### 12.3 No GDPR / DPDP exposure in MVP
No EU residents' data collected by Aether. India's DPDP Act (effective 2024) applies if Aether expands to direct viewer email collection (e.g., Patreon, mailing list) — Phase 3+ consideration.

---

## 13. Channel Termination Defense

YouTube/Meta/TikTok can terminate accounts. Mitigation:

### 13.1 Master file backup
Every published asset's master MP4 + project files in B2 with 90-day deep archive lifecycle. Never lose the source.

### 13.2 Brand mark + name registered
"Aether" trademark filed in India and (later) US. If a channel is terminated, the brand survives.

### 13.3 Cross-platform redundancy
Publishing Engine posts to all platforms by Phase 2. If one terminates, the others remain.

### 13.4 Account hygiene
- 2FA on every platform account + Google account
- Recovery codes printed and stored in physical safe
- Backup email + phone documented
- No automated/bot-like behaviors (rate-limit publishes; respect platform pacing rules)

---

## 14. Quick-Reference: When to Talk to a Professional

| Trigger | Who |
|---------|-----|
| Annual revenue projection crosses ₹5L | CA |
| GST registration window approaches | CA |
| First brand deal contract | IP/contracts lawyer |
| Trademark filing | Trademark attorney |
| FEMA / RBI question | CA with FEMA experience |
| Platform termination | Platform-policy specialist (Brand Yourself, MarketGoo, similar) |
| Character licensing deal | IP attorney + entertainment lawyer |
| US revenue > $10K/year | US tax advisor (W-8BEN, treaty rates) |
| Hiring first contractor | HR/labor advisor + CA |

---

## 15. The "Don't Forget" List

- [ ] Open dedicated Aether bank account (Phase 0)
- [ ] AD Code registration with bank (Phase 0)
- [ ] Per-asset USD→INR conversion log
- [ ] Quarterly license-terms snapshot
- [ ] Per-vertical audience-targeting doc for COPPA defense
- [ ] AI disclosure toggle ON for every upload by default
- [ ] Master files backed up to B2 (never delete)
- [ ] 2FA on every platform
- [ ] Trademark filing once Aether has > ₹5L revenue
- [ ] CA engaged before crossing ₹20L

---

*Compliance is cheap when you do it on schedule. Compliance is bankrupting when you do it after an enforcement notice.*
