# The Lantern Tales — Scripts & Production Guide (Week 1)

Production-ready. Voice = one consistent ElevenLabs hero voice (warm, weathered, unhurried); Kokoro `af_heart` as the cost fallback for drafts. Captions in Revideo. All video 1080×1920.

**Global negative prompt (every shot):** `text, words, letters, watermark, signature, close-up human face, talking face, lip sync, hands, fingers, deformed, extra limbs, fast motion, jump cut, low quality, blurry, modern objects`

**Model routing:** **Wan 2.2** = hero/establishing/emotional shots (quality). **LTX-2.3 (T2V only)** = fast simple B-roll (skies, fire, water, particles). Never LTX I2V. Every clip → automated black-frame/static gate before it's used.

**Caption style (Revideo):** bottom third, large clean sans, 1–3 words per beat, **current word highlighted in gold `#E8B04B`**, soft shadow, subtle pop-in. Never cover the focal image.

**Voice direction (all):** slow-to-medium pace, low pitch, generous pauses at line breaks. ElevenLabs: Stability ~45, Similarity ~80, Style ~15. Loudness target -14 LUFS.

---

# SHORT 01 — "The First Vampire Was Mesopotamian" (~70s)

### Voice script (≈150 words)
> *(open COLD on a dark ancient image — no logo)*
> The first vampire wasn't from Europe. She was four thousand years older.
>
> Long before Dracula, before Transylvania, the people of ancient Mesopotamia whispered of **Lilitu** — a spirit of the night wind.
>
> She came in the dark, to the rooms of the newborn and the beds of sleeping men. And what she took… was life itself.
>
> They carved her name on clay tablets. They hung charms above their doors. Not against a beast — against *her*.
>
> Centuries later she slips into Hebrew myth as **Lilith**. Then into medieval legend. Then into every pale, blood-drinking figure you've ever feared.
>
> Every vampire story you know is her great-great-grandchild. The original was a woman, a wind, and a warning — four thousand years old.
>
> *(loop line)* And she was never from Europe at all.
>
> *(end card: lantern sigil — "The myths you were never told." — Follow)*

### Scene breakdown + prompts
| t | VO line | Visual | Model |
|---|---|---|---|
| 0–4s | "The first vampire wasn't from Europe…" | Slow push over cracked Mesopotamian clay tablets in torchlight, dust motes, deep indigo shadow | **Wan** |
| 4–14s | "the people of ancient Mesopotamia whispered of Lilitu…" | A pale silhouette of a woman dissolving into a night wind over a moonlit ancient city of mud-brick ziggurats | **Wan** |
| 14–28s | "She came in the dark… life itself." | Wind stirring a dark room, a single oil lamp guttering, shadow passing the wall (no face) | **Wan** |
| 28–40s | "clay tablets… charms above their doors." | Close abstract of carved cuneiform glowing faintly; a protective amulet swinging slowly | LTX |
| 40–55s | "slips into Hebrew myth as Lilith… every pale figure…" | Morphing montage: ancient desert → medieval candlelit manuscript → fog rolling over gothic spires | **Wan** |
| 55–70s | "great-great-grandchild… never from Europe." | Pull back to the night wind over the ziggurat again (mirrors the open = loop) | **Wan** |

- **Audio:** low sustained drone + a distant wind bed; a single soft hand-drum pulse from 14s; silence-beat before "her." SFX: wind gust on "night wind," lamp flicker.
- **Captions:** highlight **Lilitu**, **Lilith**, **four thousand years**.
- **CTA:** end card only (Shorts keep the first 3s pure hook).

---

# SHORT 02 — "A Boy Argued With the God of Death" (~75s · funnels to LF-1)

### Voice script (≈155 words)
> A boy once walked to the house of Death — and refused to be afraid.
>
> His name was **Nachiketa**. His father, mid-prayer, lost his temper and snapped: *"I give you to Death."*
>
> Most would beg. The boy simply… went.
>
> He reached the gates of **Yama**, lord of the dead. But Yama was away. So the boy sat at the threshold and waited — three days, three nights, no food, no water, unmoving.
>
> When Death finally returned and found a guest left waiting at his own door, even *he* was ashamed. "Ask me for three things," he said.
>
> The boy's first two wishes were simple. The third was not. He looked the god of death in the eye and asked: *"Tell me — what happens when we die?"*
>
> And Death… did not want to answer.
>
> *(loop / CTA)* What he offered instead to keep that secret — that's the whole story. It's on the channel.
>
> *(end card)*

### Scene breakdown + prompts
| t | VO | Visual | Model |
|---|---|---|---|
| 0–5s | "A boy once walked to the house of Death…" | Tiny lone child-silhouette from behind, walking toward an immense dark gate wreathed in mist | **Wan** |
| 5–18s | "His father… 'I give you to Death.'" | Embers of a sacrificial fire, a priest's shadow, sparks rising into black | **Wan** |
| 18–34s | "reached the gates of Yama… was away." | Colossal shadowed gates, empty, cold blue moonlight, no figure | **Wan** |
| 34–48s | "sat at the threshold… three days, three nights." | Time-lapse of the small silhouette unmoving as light cycles day→night→day, dust settling | LTX |
| 48–62s | "even he was ashamed… 'ask me for three things.'" | A towering robed shadow-form (Yama) emerging, a single ember-eye glow, no face | **Wan** |
| 62–75s | "what happens when we die?… did not want to answer." | The boy's small silhouette facing the vast shadow; flame dims between them | **Wan** |

- **Audio:** deep cavernous drone, single low cello note on "Death," held silence before "what happens when we die?"
- **Captions:** highlight **Nachiketa**, **Yama**, **three days, three nights**.
- **CTA:** verbal at 62s ("it's on the channel") + end card.

---

# SHORT 03 — "Why Does Every Culture Have a Flood Myth?" (~80s)

### Voice script (≈160 words)
> Every culture on Earth has a flood myth. Every. Single. One.
>
> In Mesopotamia, the gods send a flood, and a man named **Utnapishtim** builds a boat. Sound familiar? This is a *thousand* years before Noah.
>
> In India, a small fish warns **Manu** to build a ship before the waters swallow the world.
>
> The Maya tell of a great flood that wipes out a failed first humanity. The Greeks have **Deucalion**. China, the Aztecs, the Aboriginal Australians — the same drowned world, again and again.
>
> People who had never met, separated by oceans they couldn't cross, told the *same* story.
>
> Maybe it's a memory of real floods at the end of the Ice Age. Maybe it's something deeper — a fear every human carries.
>
> But the next time someone tells you the flood is just one story… remember the whole world has been dreaming it for ten thousand years.
>
> *(loop)* Every culture. Every single one.
>
> *(end card)*

### Scene breakdown + prompts
| t | VO | Visual | Model |
|---|---|---|---|
| 0–5s | "Every culture… Every. Single. One." | Aerial over an endless storm-dark ocean, rain, a single ark-speck | **Wan** |
| 5–20s | "Mesopotamia… Utnapishtim builds a boat." | Ancient wooden vessel on churning water beneath ziggurat ruins, lightning | **Wan** |
| 20–32s | "In India… Manu… a small fish." | A great fish glowing under floodwater pulling a wooden ship, dawn light | **Wan** |
| 32–48s | "The Maya… Deucalion… China, Aztecs, Aboriginal…" | Fast montage: jungle temple in rain → Greek coast → misty river → red desert flood (one beat each) | LTX |
| 48–62s | "People who had never met… the same story." | Slow spinning dark globe with faint glowing points across continents | LTX |
| 62–80s | "memory of real floods… ten thousand years." | Ice-age glacier calving into a rising sea, then back to the lone ark (loop) | **Wan** |

- **Audio:** rising storm bed; a low choir swell on "the same story"; rain SFX throughout, thunder accents.
- **Captions:** highlight **Utnapishtim**, **Manu**, **Deucalion**, **ten thousand years**.

---

# LONG-FORM 01 — "The Boy Who Argued With Death" (Nachiketa & Yama) · 8–9 min

Source: the Katha Upanishad. One dominant emotion: **awe.** Production-friendly (shadow, fire, gates, silhouettes — no battles/faces).

### Full narration (≈1,250 words ≈ 8.5 min at this pace)

**[COLD-OPEN RITUAL — lantern ignites, 2.5s]**
*(VO, soft)* Come closer. The lamp is lit.

**[HOOK]**
There is a story older than almost any other — older than most of the gods you've heard of. It is about a boy who walked, willingly, to the house of Death. And what makes it strange is not that he went. It's that when he got there… *he was not afraid.*

**[SETUP — the careless curse]**
His name was Nachiketa. His father was a man performing a great sacrifice — giving away his possessions to the priests, as the rituals demanded. But the boy watched, and he saw the truth: his father was giving away only the old cattle. The barren ones. The blind, the weak, the dying. Cattle that would never give milk again. A sacrifice that cost him nothing.

And the boy was troubled. Because a gift that costs nothing is not a gift. So he went to his father and asked a simple, dangerous question: *"Father — and to whom will you give me?"*

His father ignored him. The boy asked again. And again. Until the father, his patience gone, turned and snapped the words that cannot be unsaid: *"I give you to Death."*

**[RE-HOOK — the threshold]**
Now, these were words spoken in anger. The kind of thing any parent might say and instantly regret. His father did not mean it.

But Nachiketa… took it seriously. Because words have weight. And so the boy set out — not in fear, not in protest — to keep his father's word. He walked to the realm of Yama, the lord of the dead.

And when he arrived… Death was not home.

The great gates stood open and empty. The lord of the dead was away on the business of the dying. And so the boy did something no one expected. He sat down at the threshold. And he waited.

One day passed. Then a night. Then another day, and another night. Three days and three nights, with no food, no water, no welcome — a guest at the door of Death, unmet.

**[TURN — Yama returns, ashamed]**
When Yama finally returned and found a young Brahmin had been waiting at his gate for three nights, unfed, he was ashamed. For even Death must honor the ancient law: a guest is sacred. To leave one waiting is a sin that burns away your merit.

So Death came to the boy and bowed. *"You have waited three nights in my house, and I did not receive you. For each night, I will grant you one wish. Ask me for three things — anything — and they are yours."*

**[BEAT — the first two boons]**
The boy's first wish was gentle. *"Let my father's anger be gone. When I return to him, let him know me, and be at peace."* Granted, said Death. Done.

The second was wiser than his years. *"Teach me the secret of the sacred fire — the fire that carries a soul toward heaven."* And Yama, pleased, taught him the ritual in full. He was so pleased, in fact, that he gave the fire the boy's own name. Nachiketa's fire, it is called, to this day.

Two wishes. Both granted. And then the boy asked for the third.

**[RE-HOOK + MID-ROLL CTA — the forbidden question]**
*(slight pause)* If a story about a boy and the god of death is your kind of story — this is what this channel is. The lamp's always lit here. Follow, and stay close.

The third wish was not gentle, and it was not wise. It was the one question every living thing has asked and never had answered. The boy looked the lord of death in the eye and said:

*"When a person dies, there are those who say: he still exists. And those who say: he is gone, forever. I want the truth. Tell me — what happens when we die?"*

And Death… went quiet.

**[ESCALATION — the temptation]**
*"Do not ask me this,"* Yama said. *"Even the gods once puzzled over this question. It is subtle, and it is hard. Choose something else."*

But the boy did not move.

So Death tried to buy back the secret. *"Ask for sons,"* he said, *"and grandsons, who will live a hundred years. Ask for cattle, horses, elephants, gold. Ask for vast lands, and a long, long life. Ask for the most beautiful companions, with chariots and music — pleasures no mortal has ever tasted. All of it is yours. Only — do not ask me what lies beyond death."*

It was everything a human being could want. Wealth. Power. Pleasure. Time.

And the boy said no.

**[CLIMAX — the boy's answer]**
*"Keep them,"* Nachiketa said. *"Keep your horses and your dancing and your gold. They wear out the senses that enjoy them. Even the longest life is short, standing here in front of you. The pleasures you offer — tomorrow, they fade. Yesterday they were already fading. What good is wealth, when I have seen you, Death, and I know you are waiting at the end of all of it?"*

*"I do not want what passes. I want what does not. Answer my question. That is the only wish I will take."*

And Yama — the lord of death himself — smiled. Because the boy had passed a test he didn't know he was taking. There are two paths, Death told him: the path of the pleasant, and the path of the good. They look alike, at the start. Most people, grasping, choose the pleasant. The boy had chosen the good.

**[RESONANCE — the teaching]**
And so Death taught him the secret.

The Self — the true *you*, beneath the body, beneath the mind — is not born. And it does not die. It did not come from anywhere, and it does not become anything. Smaller than the smallest thing, vaster than the widest sky, it sits hidden in the heart of every living being. Weapons cannot cut it. Fire cannot burn it. Water cannot drown it. The wind cannot dry it away.

The body, Death said, is a chariot. The senses are the horses. The mind is the reins, and the intellect is the charioteer. And the Self — the Self is the rider, who goes where the chariot is driven. Master the chariot, hold the reins, and you reach the end of the journey: the place from which no one returns afraid.

The boy had walked to the house of Death to learn how to die. And he left having learned the one thing Death cannot touch.

He was never afraid again.

**[OUTRO RITUAL + CTA]**
*(soft)* The lamp dims — but the tales don't end. If you want the myths the world forgot — the full sagas, the art, the stories too strange for a short — they're waiting on the channel, and in the Lantern letter below. Light the next one. *(lantern fades to ember; sigil + subscribe)*

### Scene plan (key shots — extend the pattern across the runtime)
| Section | Visual | Model |
|---|---|---|
| Cold-open ritual | Lantern flame igniting in pure black, ember sparks | **Wan** |
| Hook | Lone child-silhouette before a vast misted gate | **Wan** |
| Setup (sacrifice) | Sacrificial fire at dusk, old thin cattle in shadow, sparks rising | **Wan** |
| The curse | Embers flaring, a priest's shadow recoiling, black sky | LTX |
| Journey | Tiny figure crossing a desolate moonlit plain toward dark mountains | **Wan** |
| The empty gate | Colossal cold gates ajar, blue moonlight, no one | **Wan** |
| The 3-night wait | Time-lapse: silhouette unmoving as sun/stars wheel overhead | LTX |
| Yama returns | Towering robed shadow-form, single ember-eye, no face | **Wan** |
| Boons 1–2 | Warm hearth-fire forming, then a sacred flame spiraling upward | **Wan** |
| Temptation | Mirage-montage: gold, horses, distant palaces, dissolving like smoke | **Wan** |
| The refusal | Small steady silhouette; the mirages blow away as dust | **Wan** |
| The teaching | Abstract cosmic imagery: a spark inside a heart, a starfield, a chariot of light crossing a dark plain | **Wan** |
| Resonance/outro | The boy walking back toward dawn; lantern dims to ember | **Wan** |

- **Audio:** ambient drone bed throughout; a recurring 3-note motif for the boy; deep low brass for Yama; a single rising string swell at "the Self is not born… and it does not die"; hold silence before "what happens when we die?" Music ducks under VO at all times. Master -14 LUFS.
- **Captions:** burn-in on; highlight names (**Nachiketa**, **Yama**) and the key lines ("a gift that costs nothing is not a gift"; "I want what does not"). Don't caption the final teaching line-for-line — let the image breathe.
- **Pacing rule:** new visual scene every 10–20s (pattern interrupt). Re-hook lines are at 0:35, 2:30, ~4:30 (CTA), ~6:00.

---

## Produce-this-week checklist
1. Lock the hero voice (one ElevenLabs voice; render a 10s test, keep the ID).
2. Generate clips per scene tables (Wan hero, LTX B-roll), run each through the black-frame/static gate, reroll fails.
3. Narrate scripts (ElevenLabs hero voice); caption with WhisperX word timings.
4. Assemble in Revideo/CapCut with the caption style + lantern sting + music bed.
5. Publish **Short 01, 02, 03 across the week** + **LF-01** as the flagship. Disclose AI. Drive every description + pinned comment to the Lantern letter.
6. After 7 days, pull retention; apply the per-video action rules in `WEEK1_PACK.md`.
