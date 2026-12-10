# 01 — Scriptwriting for Video (voice-over driven)

Scope: YouTube long-form, Shorts/Reels/TikTok, explainers, video essays/documentaries, ads, motion-graphics pieces. Written for an AI director (Claude Code) that dispatches subagents and generation tools.

Evidence tags follow `00-methodology/RESEARCH-METHOD.md` §2: **E1** peer-reviewed, **E2** official/provider primary page, **E3** large-sample published data, **E4** expert consensus (≥3 independent), **E5** single practitioner/blog/vendor/marketing, **K** background knowledge not verified this session, **T** tested locally. Volatility: V1 stable, V2 slow (12 mo), V3 fast (90 d). Format `[E2·V3·2026-12]`. Old tags were converted: H→E4, M→E5, L/K→K. Numeric rules tagged E5/K are *defaults*, not mandatory rules.

Research basis and limits: sources fetched/searched in Dec 2026 (listed in Section 9). Several searches returned only secondhand commentary (e.g., the MrBeast memo is known only via press summaries; its authenticity is unconfirmed). Arabic-creator style analysis is partly from my own knowledge of the shows plus thin web evidence; those sections are tagged [E5·V2]/[K] and flagged as needing a human Arabic-native review. No Arabic words-per-minute study was found that gives clean WPM for MSA vs Gulf dialect, so Arabic timing figures are derived estimates [K] with a mandatory calibration step.

---

## 1. TL;DR operating rules (25)

1. **Write for the ear, then for the eye.** The VO is the spine; every VO line must have a paired visual (or a deliberate "VO over black / over previous shot"). Script is a table of beats, not an essay. [E4·V2]
2. **Use a machine-readable beat schema** (YAML/JSON, Section 2.4), one object per beat: VO text, visual, on-screen text, SFX, music, duration. Never let the pipeline consume free prose. [E5·V2] (design recommendation)
3. **Timing math first.** Fix the target duration, compute word budget = minutes × WPM(style, language, voice), then write to the budget. English: calm doc 130–145, YouTube explainer 150–165, energetic/ads 165–185 WPM. Arabic: budget in *syllables*/characters, calibrate per voice (≈ 110–140 words/min MSA doc; 130–160 Gulf dialect energetic) [K]. Always replace estimates with measured TTS duration after first render.
4. **Hook = promise + proof + stakes in ≤ 15 s** (≤ 3 s for shorts). The first line must make the thumbnail/title promise concrete; do not "welcome", introduce yourself, or explain the channel. [E4·V2]
5. **No setup before the first payoff-teaser.** Show/state the most interesting thing (outcome, contradiction, number) in the first sentence or shot, then rewind ("Here's how we got here"). [E4·V2]
6. **Every ~20–45 s (long-form) introduce a new question, twist, number, visual change or stake.** Pattern interrupts roughly every 4–10 s visually (MrBeast-style editing claims ~4 s [K]; documentary style tolerates 8–15 s). Rewrite any 60-s stretch that has no new information.
7. **Connect beats with "but/therefore", never "and then".** Parker & Stone's rule: if two beats connect with "and then", the structure is weak; replace with "but" (conflict) or "therefore" (consequence). Run this as an automated lint. [E4·V2]
8. **Open loops must be closed.** Every promise in the hook gets paid off, in the order or with a visible signpost. Keep ≤ 3 loops open simultaneously; place the biggest payoff at 85–95% of runtime, not at the very end (no retention cliff). [E5·V2]
9. **Specific beats generic.** Replace abstractions with named people, numbers with units, dates, places, objects. "A 14-meter steel tank" not "a large container". Target ≥ 1 concrete number or proper noun per 2 sentences in explainers. [E5·V2]
10. **Sentence length: mean 10–14 words (English), hard max 25;** vary rhythm (short–long–short). One idea per sentence. Read aloud test is mandatory. [E5·V2]
11. **Ban AI tells** (Section 7): "delve", "tapestry", "in today's fast-paced world", "let's dive in", "it's important to note", "not just X but Y" more than once per video, reflexive tricolons, em-dash spam, rhetorical question every other line, summary-sentence endings. [E5·V2]
12. **Write the visual column deliberately:** each beat's visual must be producible by the tool chain (stock/AI video clip, AI image + motion, Remotion motion graphic, Blender render, screen capture). Mark the tool per beat. Beats > 6 s on a single static image need movement or on-screen text change. [E5·V2]
13. **Show, don't tell:** if the VO says "huge", the visual shows scale reference; if VO says a number, on-screen text shows it. Avoid VO that describes exactly what is on screen ("As you can see..."). Visuals should add or contrast. [E4·V2]
14. **Short-form (15–60 s):** 1 idea, 1 payoff, ≤ 3 beats of setup. Hook inside 1–3 s, loop-friendly ending (last line connects to first). Word budgets: 15 s ≈ 40 words, 30 s ≈ 80, 60 s ≈ 160 (English energetic ~165 WPM). [E5·V2]
15. **Ads:** use a named framework (PAS, AIDA, or Hook→Problem→Demo→CTA for UGC). Single CTA. Product appears by ~30–40% of runtime in short ads. [E5·V2]
16. **End without cliffs:** no "that's all, thanks for watching" recap; end on the final payoff + one forward hook/CTA ≤ 10 s. Do not signal the end early ("in conclusion"). [E5·V2]
17. **Arabic: pick register by audience.** MSA (فصحى) for documentary gravitas/news/education; white/Gulf-flavoured simplified Arabic (لغة بيضاء) for YouTube-style explainer/entertainment and ads; full dialect only for comedy/character voices or explicit Gulf-local brands. Never mix registers randomly inside a sentence. [E5·V2]
18. **Arabic TTS: add tashkeel selectively** on ambiguous words, names, numbers, foreign terms and verbs where mispronunciation changes meaning; do not fully diacritize everything (can sound robotic or break model prosody, test per engine). Transliterate/spell-out English loanwords phonetically if the engine mispronounces them. [K]
19. **LLM pipeline = multi-pass, separate roles:** research → angle → outline → draft → punch-up → read-aloud/timing pass → fact-check → QA score. Never one-shot a script. Use a different pass/model as critic from the writer. [E5·V2]
20. **Fact-check every number and claim** against a source URL stored in the script object (`sources[]`). Unverified claims are flagged `confidence: low` and either cut or softened ("reportedly"). [E4·V2]
21. **QA gate:** score on 8 criteria (Section 8); pass ≥ 7.5 average with no criterion < 6 and hook ≥ 8. Loop to rewrite on failure (max 3 iterations). [K] (my rubric)
22. **Respect the first-30-second metric:** YouTube's retention reports show the share still watching at 30 s; creators treat ~70%+ as strong, ~60% as fine (vidIQ) — secondhand, niche-dependent. [E5·V2]
23. **Payoff honesty:** the title/thumbnail promise must be delivered; misleading promises depress retention and trust (MrBeast memo, secondhand). [E5·V2]
24. **Script is versioned data:** keep `script.yaml` in the repo; downstream tools (TTS, storyboard, Remotion props) read only from it. Changes to VO invalidate TTS audio and durations. [E5·V2]
25. **Calibrate on real audio.** After TTS render, measure each beat's actual duration, then adjust visuals (not VO) first; edit VO only if overrun > 10%. [E5·V2]

---

## 2. Script formats

### 2.1 Common formats and when to use

| Format | Structure | Use when | Notes |
|---|---|---|---|
| Two-column A/V script | Left: VIDEO (visual, graphics, shot), right: AUDIO (VO, SFX, music) | Explainers, corporate, ads, docs with heavy visuals | Industry standard for VO-led; rows = beats. Best human-readable analogue of our JSON. |
| VO script with timing marks | Plain VO text with timecodes `[00:12]` or section durations | Voice talent booking, quick timing check | Add word counts per paragraph. |
| Shooting script | Scene headings, shot numbers, camera, action, dialogue | Live action/dialogue scenes, narrative shorts | Rarely needed; AI-generated clips map better to beats. |
| Beat sheet | 1–2 line per beat with purpose (hook, setup, turn, payoff) | Planning stage / outline before drafting | Add % of runtime and target seconds. |
| Storyboard | Frame per beat + notes | Visual approval | Generated from beat file (Section 8.6). |

Recommendation: **Beat sheet (planning) → A/V beat YAML (production source of truth) → rendered 2-column view (for human review).**

### 2.2 Beat sheet template (planning)

```
Title / promise:
Audience & register:
Target runtime: __ s   Target WPM: __   Word budget: __
Core question (one sentence):
Answer (one sentence):
Beat | Function | Runtime % | Seconds | One-line content
1 Hook        | tease + stakes | 3–5%  | 
2 Setup       | context, protagonist/problem | 10–15% |
3 ... (turns: but/therefore)
n Payoff      | answer + emotional beat | ~10% |
n+1 Outro/CTA | forward hook | 2–4% |
```

### 2.3 Rendered two-column example (human review)

| # | Time | VIDEO | AUDIO (VO) |
|---|---|---|---|
| 1 | 0:00–0:06 | Macro shot: cracked dam wall, water seeping; on-screen "1 mm / day" | "This concrete wall moves one millimeter every day. And nobody can stop it." |
| 2 | 0:06–0:14 | Remotion map zoom to site, label | "It's the Mosul Dam, and engineers have been pouring cement into it nonstop since 1986." |

### 2.4 Recommended machine-readable format (YAML; JSON equivalent)

Design principles: one beat = one narration unit (1–3 sentences, ≤ ~45 words) with ≤ 1 primary visual intent; durations are *estimated* until `audio.measured_s` is filled by the TTS step; everything the downstream tools need is explicit (tool, prompt, props).

```yaml
meta:
  id: mosul-dam-v3
  title: "The Dam That Must Be Rebuilt Every Day"
  language: en            # en | ar
  register: doc-calm      # doc-calm | explainer | energetic | ad | msa | gulf-white | gulf-dialect
  format: youtube-long    # youtube-long | short | explainer | ad | motion-piece
  aspect: "16:9"          # 9:16 for short
  target_runtime_s: 480
  wpm_target: 150
  word_budget: 1200
  tts: {engine: elevenlabs, voice_id: TBD, speed: 1.0}
  version: 3
  qa: {hook: 8, clarity: 8, specificity: 7, pacing: 8, visual: 8, arc: 7, cta: 7, pass: true}
sources:
  - {id: s1, url: "https://...", claim: "construction began 1981; grouting since 1986", confidence: high}
loops:                     # open-loop ledger
  - {id: L1, opened_beat: 1, question: "Why can't they stop it?", closed_beat: 18}
beats:
  - id: b01
    section: hook          # hook|setup|turn|escalation|payoff|outro
    function: tease        # tease|context|conflict|consequence|reveal|callback|cta
    vo: "This concrete wall moves one millimeter every day, and nobody can stop it."
    vo_ssml_hint: "pause 300ms after 'day'"   # optional
    est_words: 14
    est_duration_s: 5.2
    audio: {file: null, measured_s: null}
    visual:
      desc: "Macro shot of hairline crack, water beading, slow push-in"
      tool: ai_video         # ai_video|ai_image_motion|remotion|blender|stock|screen_capture|ffmpeg_text
      prompt: "extreme close-up cracked concrete dam wall, water seeping, cinematic, shallow DOF"
      shot: {type: macro, camera: push-in, duration_s: 5.2}
    on_screen_text: [{text: "1 mm / day", at_s: 2.0, style: "number-pop"}]
    sfx: [{name: "low rumble", at_s: 0.0}]
    music: {cue: "tension-bed-in", level_db: -22}
    transition_out: cut
    loop_open: L1
    sources: [s1]
    confidence: high
```

JSON Schema essentials: required `id, vo, visual.desc, visual.tool, est_duration_s`; enum for `section`, `tool`; `est_duration_s` = words ÷ (WPM/60) + pauses; validator fails if sum of beat durations deviates > 5% from `target_runtime_s` or if any beat > 45 words (long-form) / 20 words (short).

For Arabic add: `vo_plain`, `vo_tashkeel` (diacritized for TTS), `vo_translit_overrides: {"OpenAI": "أوبن إيه آي"}`.

---

## 3. Timing math

### 3.1 English words per minute (WPM) by style [E5·V2]

| Style | WPM | Words / 15 s | 30 s | 60 s | 90 s |
|---|---|---|---|---|---|
| Calm documentary / narration | 125–145 | 31–36 | 63–73 | 125–145 | 188–218 |
| Audiobook (benchmark) | 150–160 | 38–40 | 75–80 | 150–160 | 225–240 |
| YouTube explainer (conversational) | 150–165 | 38–41 | 75–83 | 150–165 | 225–248 |
| Energetic YouTube / shorts | 165–185 | 41–46 | 83–93 | 165–185 | 248–278 |
| Ads / promo high energy | 165–180 | 41–45 | 83–90 | 165–180 | 248–270 |

Evidence: voice-over guides cite 135–150 (documentary, one source) vs 125–140 (calm informative); audiobook 150–160; casual YouTube 150–165; high-energy ads 165–180 (Typecast, Syllaby, Teleprompter.com, Speaker Lab). Sources disagree by ±10 WPM; treat as ranges. **Add pauses:** subtract 5–10% of words for scripts with many beats/pauses (each beat boundary ≈ 0.3–0.6 s). Practical rule: write to **words = seconds × 2.5 (calm) / 2.7 (explainer) / 3.0 (energetic)**.

### 3.2 Arabic timing [K] (derived)

Facts found: Aldholmi et al. (Interspeech 2021) use ≈ 4.5 syllables/sec as normal-rate baseline for Standard Arabic synthetic speech and argue WPM is imprecise for Arabic (agglutinative words: a single Arabic word can equal 2–3 English words). No clean peer-reviewed MSA-vs-Gulf WPM figure was found. Derivation: 4.5 syl/s × 60 = 270 syl/min; Arabic words average ~3–3.5 syllables in MSA written text → ~80–90 "words" /min at slow read? That is lower than practitioner reality, since natural continuous speech runs ~5.5–6.5 syl/s. Use:

| Style | Syllables/sec | Approx Arabic words/min (avg 3.2 syl/word) |
|---|---|---|
| MSA calm documentary/news | 4.5–5.5 | 85–105 (practitioner tools often quote 100–130 incl. short function words) |
| MSA energetic | 5.5–6.5 | 105–125 |
| Gulf white/dialect conversational | 5.5–7 | 105–130 (dialect has shorter words and elisions, faster feel) |
| Ads (dialect) | 6.5–7.5 | 125–140 |

Working rule for planning: **Arabic words per second ≈ 2.0–2.4 (MSA doc), 2.2–2.7 (white/Gulf explainer), 2.6–3.0 (ads)**, i.e., Arabic words per 60 s ≈ 120–145 / 130–160 / 155–180. Because uncertainty is high, the pipeline must: (1) render TTS for the first 3 beats, (2) compute measured words/sec for that voice, (3) update the word budget for the rest. **Arabic text is ~15–25% fewer words than the English equivalent for the same meaning** [K], so don't translate word-for-word counts.

### 3.3 Words per duration, quick table (use measured voice WPM when available)

| Duration | English explainer (155 WPM) | English energetic (175) | Arabic MSA (≈125) | Arabic Gulf white (≈145) |
|---|---|---|---|---|
| 15 s | 39 | 44 | 31 | 36 |
| 30 s | 78 | 88 | 62 | 72 |
| 60 s | 155 | 175 | 125 | 145 |
| 90 s | 233 | 263 | 188 | 218 |
| 5 min | 775 | 875 | 625 | 725 |
| 10 min | 1550 | 1750 | 1250 | 1450 |

### 3.4 How TTS changes pace

- TTS engines (ElevenLabs, Azure, Google) have a baseline speaking rate near 150–165 WPM English but vary by voice; "speed" parameters typically ±20–30% (e.g., ElevenLabs 0.7–1.2). Rather than speed-stretching (artifacts), edit text length. [E5·V2]
- TTS pauses: commas ≈ 150–250 ms, full stops ≈ 300–500 ms, paragraph/newline longer; explicit `<break time="0.5s"/>` (SSML, supported by Azure/Google and partly by ElevenLabs) for dramatic beats. Test per engine. [E5·V2]
- TTS reads numbers and acronyms unpredictably: write "twenty twenty-six", "S-E-C", or use pronunciation dictionaries/phoneme tags.
- TTS does **not** infer emphasis from italics or bold; use sentence structure (put the key word at the end) and punctuation. Short sentences produce clearer prosody; very long sentences degrade naturalness.
- Procedure: render each beat separately (consistent loudness, easy re-take), measure with ffprobe, write `audio.measured_s`, and then set visual durations = measured + 0.2–0.4 s tail.
- Arabic TTS (see Section 6): quality varies drastically by engine; test Gulf voices; consider unified-dialectal open models (Habibi, arXiv 2601.13802, reports competitiveness with ElevenLabs v3 alpha on 7 dialects). [E5·V2]

---

## 4. Story and video structures

For each: when to use, proportions. Percentages are of total runtime.

### 4.1 Hook → Setup → Payoff (HSP) — default for YouTube long-form [E5·V2]

| Beat | % | 8-min video |
|---|---|---|
| Hook (promise + stakes + proof) | 3–6% | 15–30 s |
| Setup (context, characters, why it matters) | 10–15% | 50–70 s |
| Rising turns (3–6 "but/therefore" cycles, each ending in a mini-hook) | 55–65% | 4.5–5 min |
| Climax/payoff | 10–15% | 50–70 s |
| Resolution + forward hook/CTA | 3–5% | 15–25 s |

### 4.2 Open loops and curiosity gaps [E5·V2]

- Open a loop by raising a specific unanswered question or promise ("…and the reason turned out to be a single sock").
- Types: mystery (what), countdown (list reveal/#1 last), contradiction (both can't be true), stakes (what happens if…), personal (will X succeed?).
- Rules: a loop must be specific enough to be pictured; never close within < 20 s unless intentionally; loops spanning the whole video max 1; mini-loops (30–120 s) 2–4. Log them in `loops[]` and validate closure.
- Curiosity gap theory (Loewenstein, 1994): curiosity arises when you know *something* but not enough; so give a partial fact then withhold the key variable. [E1·V1]

### 4.3 "But / Therefore" (Trey Parker & Matt Stone) [E4·V2]

In the 2011 South Park documentary (6 Days to Air), the creators described replacing "and then" with "but" or "therefore" between beats. Randy Olson built ABT on this. Lint: split VO beats by transition; flag any chain of ≥ 2 consecutive "and then"/additive connectors. Target: ≥ 60% of beat transitions are but/therefore.

### 4.4 ABT — And, But, Therefore (Randy Olson, *Houston, We Have a Narrative*) [E4·V2]

Template: "[Situation] and [more context], **but** [problem], **therefore** [action/consequence]." Use for: the hook paragraph, each section opener, shorts (whole video = one ABT), scientific/education content. Olson notes ABTs are approximations. Template for 30-s short: And (5 s) / But (10 s) / Therefore (15 s).

### 4.5 Dan Harmon Story Circle (8 steps) [E5·V2]

1 You (comfort zone) → 2 Need → 3 Go (unfamiliar situation) → 4 Search (adapt) → 5 Find (get it) → 6 Take (pay the price) → 7 Return → 8 Change. Use for: personal stories, case studies, brand/founder pieces, narrative documentaries. Runtime split: steps 1–2 ≈ 15%, 3–4 ≈ 30%, 5–6 ≈ 30% (midpoint at ~50%), 7–8 ≈ 25%.

### 4.6 Pixar Story Spine (Kenn Adams) [E5·V2]

"Once upon a time… Every day… Until one day… Because of that… Because of that… Until finally… Ever since then…" Use for: 30–90 s brand stories, kids, simple narratives. Proportion: 15/15/10/20/20/15/5.

### 4.7 Three-act [E5·V2]

Act I 25% (setup + inciting incident at ~10–12%), Act II 50% (midpoint reversal at 50%, low point at 75%), Act III 25%. Use for 10+ min narrative docs/video essays. Minimum: have an inciting incident and a reversal.

### 4.8 Explainer: Problem → Stakes → Mechanism → Payoff (Kurzgesagt / Vox style) [E5·V2]

| Beat | % |
|---|---|
| Question/problem with surprising framing (hook) | 5–8% |
| Stakes (why it matters to you; scale number) | 8–12% |
| Mechanism in 3–5 chunked steps, one metaphor/visual each, each step ends with a "so what" | 55–65% |
| Counter-intuitive twist / caveat / "but it's not that simple" | 10–15% |
| Payoff + reframe + forward hook | 5–8% |

Practitioner notes (from studio breakdowns, [K]): Kurzgesagt — heavy research docs with sources, hook asks a counterintuitive question, minimal jargon, visuals carry the metaphors; Veritasium — begins with a common misconception, often shows a person getting it wrong (Derek's street interviews), then reveals; Vox — "cold open → thesis → evidence chunks → complication"; Johnny Harris — personal presence + map-driven visuals, "I went to X to find out" frame; Lemmino — slow dread, precise chronological, restrained music, long loops (mystery) with dated specifics. These are descriptive, from public analysis; verify against transcripts when cloning a style.

### 4.9 Video essay / documentary structure [E5·V2]

Cold open (the most compelling scene, 30–60 s) → title/thesis → chapters (3–5; each = mini ABT with its own hook and payoff) → synthesis (what it means) → callback to cold open → closing image. Chapter length 90–180 s. Each chapter transition must advance the central question, not merely change topic.

### 4.10 Short-form (15–60 s) structures [E5·V2]

| Length | Beats |
|---|---|
| 15 s | Hook (0–2 s) → payoff/turn (2–12 s) → loop-line (12–15 s) |
| 30 s | Hook 0–3 s → context 3–10 s → turn 10–22 s → payoff 22–28 s → loop/CTA 28–30 s |
| 60 s | Hook 0–3 s → problem 3–12 s → 2–3 escalating steps 12–48 s (new visual every 2–4 s) → payoff 48–57 s → CTA/loop 57–60 s |
Rules: one idea only; end so that the last line grammatically flows into the first (loop viewing boosts average view duration); captions mandatory (most watch muted [E5·V2]); first frame must be visually arresting.

### 4.11 Ad frameworks [E5·V2]

- **AIDA** (Attention-Interest-Desire-Action): 15% / 30% / 40% / 15%. For brand/product video.
- **PAS** (Problem-Agitate-Solve): 20% / 30% / 50% (solution includes demo + CTA). For direct response/direct benefit.
- **UGC ad: Hook → Problem → Demo → Proof → CTA** (30 s): Hook 0–3 s, Problem 3–8 s, Demo 8–20 s (product visible by ~8–10 s), Proof (review/number) 20–26 s, CTA 26–30 s.
- **BAB** (Before-After-Bridge) for transformations; **4U** headline test (Useful, Urgent, Unique, Ultra-specific).
- Ad rules: one promise, one CTA, benefit before feature, number/proof in claim, brand in first 3–5 s for awareness ads, legal claims must be verifiable.

---

## 5. Hooks and retention mechanics

### 5.1 Hook taxonomy with examples

| Type | Pattern | Example |
|---|---|---|
| Outcome-first (result tease) | State the end state, promise the how | "I spent 50 hours in a box. Here's what it did to my brain." |
| Contradiction/misconception | "Everything you know about X is wrong" (only if provable) | "Hot water freezes faster than cold. Physicists argued about it for 2,000 years." |
| Number shock / scale | Concrete, surprising stat | "This wall moves one millimeter every day." |
| Question with stakes | Specific, answerable, personal | "What happens to your body if you stop sleeping for 11 days?" |
| Story-in-medias-res | Drop into scene | "At 3:12 a.m., the alarm in Reactor 4 went silent." |
| Challenge / constraint | Rules + clock | "Can I build a working radio from trash in 24 hours?" |
| Authority-proof | Credibility + payoff | "I've reviewed 1,000 landing pages. 9 mistakes show up every time." |
| Enemy / villain | Identify a foe | "The #1 thing keeping you broke isn't your salary." |
| Pattern interrupt (visual) | Weird/unexpected image + simple line | Visual: man in suit under water; VO: "This is a board meeting." |
| Direct problem (ads) | Pain in viewer's words | "Still paying 400 riyals a month for something you can fix in 5 minutes?" |
| Curiosity list | "#N will surprise you" (weak unless specific) | Use sparingly. |

### 5.2 First-sentence rules [E5·V2]

1. Under 15 words (English) / 12 Arabic words. 2. Contains a concrete noun and a number or action. 3. No greeting, no channel name, no "in this video I will". 4. Must be answerable by watching the video; matches thumbnail/title. 5. Second sentence escalates (stakes or proof), third sentence opens the loop or states the "how long to wait". 6. Never start with a definition or a historical timeline unless it's a documentary with a cold-open scene.

### 5.3 Visual + verbal hook alignment [E5·V2]

Verbal states the promise while the visual shows proof of it, but not the same thing. Best pairs: (a) VO number + on-screen big number; (b) VO claim + visual contradiction or surprising object; (c) VO question + visual that begins to answer it in 3 s. Avoid verbal hook over slow establishing shot (the commonest amateur error).

### 5.4 Data on first 3–30 s [E5·V2]

- YouTube Studio's retention report has an "intro" metric: percent still watching at 30 s. vidIQ: ~60% at 30 s is typical-OK; 70%+ is strong; ~30% average percentage viewed is typical for long-form. Third-party; niche-dependent.
- Hook length guidance: 10–15 s is typical; deliver the main hook in the first 3 s (vidIQ and other blogs).
- Retention strategist interviews (Mario Joos, ex-MrBeast) argue the "70% retention" target is a myth if over-optimized: judge by relative retention vs your own baseline and look at specific dips (VidPros, secondhand).
- MrBeast memo (leaked, authenticity unverified; secondhand): treat retention as primary; accelerate the opening (compress days into the first 3 minutes); introduce new elements when a storyline slows; build in ~3-minute chunks each with unique ingredients; the payoff must match the setup. Source: Zack Chewning's summary of the memo.
- Pattern interrupt every ~4 s claim (LiveCounts blog) is [K].

### 5.5 Retention mechanics in the writing [E5·V2]

| Mechanic | Rule |
|---|---|
| Re-hook | Every 30–60 s in long-form, end a section with a question or tease ("But there was a problem…"). Place a bigger re-hook at 25–35% and 60–70% (typical drop-off zones). |
| Curiosity gaps | Withhold exactly one variable at a time. |
| Stakes escalation | Each section raises scale, cost, risk, or specificity (the "ladder"): 1 → 10 → 1000. |
| Payoff timing | Mini-payoffs every 60–90 s; major payoff 85–95%. Do not hold *all* payoff to the last second, and never explain the payoff before the viewer wants it. |
| Callbacks | Plant a phrase/image in the hook and return in the final 10%; 1–2 callbacks per video. |
| Mid-roll re-engagement | At ~50%: change of pace/format (new location, story twist, direct address "Here's where it gets strange"). |
| Ending | Final payoff → one-sentence reframe → forward hook ("the next video…"). ≤ 10–15 s outro; no recap, no "thanks for watching" fade (which cliffs retention and the end-screen). |
| Pacing | Cut every sentence that doesn't add new information, emotion, or a visual cue. |

---

## 6. Writing for the ear and the visuals

### 6.1 Ear rules [E5·V2]

- Mean sentence length 10–14 words (English), 8–12 (shorts); max 25. Vary: one ≤ 6-word sentence per paragraph.
- One idea per sentence; subject-verb early; put new information at the end of the sentence (end-weight) so TTS stresses it.
- Avoid stacked subordinate clauses, parentheticals, and nested numbers ("of the 3,421, 17% of the 12 regions…").
- Avoid tongue-twisters/sibilant clusters and plosive pile-ups ("pretty popular products"); repeated identical word endings hurt TTS clarity.
- Contractions in energetic/explainer English (it's, don't) sound human; spell out in formal doc.
- Numbers: round for speech ("about two thirds"), precise on-screen. Max 2 numbers per sentence.
- Read-aloud pass: any sentence where you run out of breath or stumble is rewritten.
- Use second person ("you") sparingly but concretely.

### 6.2 Visual rules [E5·V2]

- Concrete nouns: things that can be filmed/generated. Abstract concepts (e.g., "inflation") need a visual metaphor or a data viz decided in the script.
- Write the visual column first for hook & climax beats; VO then complements.
- One visual idea per beat; cut length 2–6 s typical; if VO > 6 s, specify 2+ shots.
- Specify tool per shot: AI video for impossible/cinematic shots (≤ 5–8 s each), AI image + Ken Burns for historical/illustrative, Remotion for data/text/diagrams, Blender for 3D mechanisms, stock/screen capture for real-world proof.
- Avoid "show faces/hands/text" in AI video where model is unreliable; reserve text for overlay in post (Remotion/ffmpeg).
- Specificity beats generic: replace "a scientist" with "a lab technician in a yellow suit holding a 3-liter flask".

---

## 7. Arabic specifics

### 7.1 Register choice [E5·V2]

| Content | Register | Why |
|---|---|---|
| News, history/doc, religious/educational gravitas, formal brand | MSA (فصحى), simplified syntax | Pan-Arab reach; credibility; TTS best supported |
| YouTube explainers/edutainment to Gulf+Arab audience | **Lugha bayda** (white language): MSA grammar/lexicon with colloquial rhythm, light dialect flavor, short sentences | Balance reach + warmth. Al Daheeh (الدحيح) uses a conversational, humorous, Egyptian-accented but largely simplified-Arabic register with pop-culture analogies [M, from my knowledge; verify] |
| Gulf ads, comedy, local brands, shorts | Gulf/Khaleeji dialect (Saudi/Najdi/Hijazi or Emirati) | Relatability, local trust |
| Mixed audience | MSA body + dialect asides sparingly | Avoid code-switch mid-sentence |

### 7.2 How top Arabic creators write [K] (needs human review)

(Web search found no analyses; the following is practitioner knowledge to be validated by watching transcripts.)

- **Al Daheeh (Ahmed Al-Ghandour; "El Daheeh" on Netflix/New Media Academy):** The show stresses a research-heavy script, rapid-fire jokes, pop-culture and everyday analogies, direct, mock-dramatic address, speed-talk delivery; each episode starts with a funny or startling framing and then progresses through chronological explanation. An episode in the catalogue is titled "How do you write a Dahih episode?" (aired 2022; TheTVDB listing) — a primary resource worth watching. [K]
- **Thmanyah (ثمانية):** Premium storytelling/podcast house (Fnjan, Abu Fares, etc.). Style: unhurried narrative, immersive scene-setting, good interviews, careful MSA/white language with Saudi flavour, music-led, long-form. Use for documentary tone. [K]
- General Arabic YouTube pattern: strong spoken hook (often a question: "هل تعلم…؟" overused—avoid), numbers, "لكن"/"لذلك" mapping to but/therefore, personification.

### 7.3 Tashkeel for TTS [K]

- Why: undiacritized Arabic has pronunciation ambiguity (e.g., علم: عِلْم/عَلَم/عَلِمَ). Research confirms diacritic recovery is key for TTS quality; commercial MSA TTS still struggles with it (CACM regional section); a 2026 QCRI paper trains models without needing diacritics; Telnyx claims NaturalHD infers vowels but accepts tashkeel for control. Vendor claims unverified.
- Rules: (1) Keep default text undiacritized; (2) auto-diacritize with an LLM or tool (e.g., Farasa/Mishkal/CAMeL) then **manually review**; (3) diacritize only ambiguous words, proper names, verbs with voice ambiguity, and numbers; (4) add shadda and tanween where needed; (5) test 10-sentence sample per engine; (6) for Gulf dialect speech, write dialect orthographically (e.g., "وش", "ايش", "كذا") and test—MSA diacritics can force MSA pronunciation, which sounds stiff; (7) keep both `vo_plain` and `vo_tashkeel` in the beat object.
- Numbers: write number words (ثلاثة وعشرون) or digits? Test; many engines read digits in English order incorrectly—spell out.
- Pause with punctuation: Arabic comma "،" and full stop; avoid long run-ons typical of MSA.

### 7.4 English loanwords [E5·V2]

Keep brand and tech terms (AI, Tesla) in Latin script only if the engine handles code-switching; otherwise provide phonetic Arabic spelling in `vo_translit_overrides`. Avoid unnecessary English; use accepted Arabic terms (الذكاء الاصطناعي) at first mention, then abbreviation.

### 7.5 Arabic writing rules for visuals

RTL on-screen text; Arabic fonts (e.g., Noto Naskh/IBM Plex Sans Arabic/Tajawal); Arabic numerals choice (Western digits 0–9 are common in Gulf media); captions need correct shaping (use libraries supporting HarfBuzz; Remotion + Chrome handles it; ffmpeg drawtext needs libraqm). Keep sentences ≤ 12–15 words for caption fit.

---

## 8. LLM-assisted scriptwriting

### 8.1 Multi-pass pipeline

| Pass | Role | Input → output | Gate |
|---|---|---|---|
| 0 Brief | Director | Topic, audience, language/register, format, runtime, tone, CTA | Complete brief JSON |
| 1 Research | Researcher agent (web) | Brief → `research.md` with ≥ 8 sources, facts table (claim, number, URL, confidence), surprising facts, counterarguments | ≥ 8 sources, ≥ 5 surprising facts |
| 2 Angle | Strategist | Facts → 5 angles with title + hook + "why click"; pick 1 using criteria (novelty, stakes, visualizability) | Single angle, one-sentence promise |
| 3 Outline | Structuralist | Angle → beat sheet using structure from Section 4 with % and seconds, loops ledger | Percentages sum 100%, loops closed |
| 4 Draft | Writer | Beat sheet → `script.yaml` with VO + visuals | Word budget ±5% |
| 5 Punch-up | Editor | Draft → tighten, add specificity, rhythm, fix but/therefore, hooks, re-hooks | Lint passes |
| 6 Read-aloud/timing | Voice editor | Script → split sentences, TTS test, measured durations, tashkeel (Arabic) | Duration ±5% target |
| 7 Fact-check | Verifier (separate model/pass, web) | Each claim → verdict + URL | 0 unverified claims left unflagged |
| 8 QA score | Critic | Rubric (Section 9 / below) | Pass thresholds |
| 9 Storyboard | Shot-list generator | Script → shot list (Section 8.6) | Every beat has tool + prompt |

### 8.2 Prompt templates (condensed)

**Research:** "Act as a research editor. Topic: {topic}. Audience: {audience}. Produce: (1) 10 verifiable facts with numbers, dates, named people, each with source URL; (2) 5 counter-intuitive facts; (3) common misconceptions; (4) a 'villain'/obstacle; (5) visualizable objects/places. Mark each fact confidence H/M/L. Do not invent sources."

**Angle:** "Given research, propose 5 angles. For each: title (≤ 60 chars), thumbnail concept, one-sentence promise, the curiosity gap, the final payoff, why now. Score each 1–10 on novelty, stakes, visualizability, and feasibility. Pick one and explain."

**Outline:** "Create a beat sheet for a {runtime}-second {format}. Use {structure}. For each beat give function, seconds, % of runtime, one-line content, loop opened/closed. Transitions must be 'but' or 'therefore' (no 'and then'). Hook ≤ 15 s."

**Draft:** "Write the VO for beat {n} (≤ {w} words) in the voice of {persona}. Rules: spoken language, mean 12 words/sentence, concrete nouns, ≥ 1 specific number or proper noun, no filler, no meta-commentary, banned phrases list: {ban_list}. Then write the visual (tool: {tools}), on-screen text, SFX, music. Output YAML."

**Punch-up:** "You are a ruthless script editor. For each beat: cut 20% of words without losing information; replace abstractions with concrete images; ensure each section ends with a pull-forward; check for AI tells; keep the voice consistent. Return a diff-style list of changes."

**Read-aloud:** "Read each sentence as a narrator. Flag sentences > 20 words, tongue-twisters, ambiguous homographs, numbers that are hard to say. Rewrite flagged sentences."

**Fact-check:** "For each claim in sources[], verify against the cited URL (fetch it) and one independent source. Output verdict (supported/partial/unsupported), exact quote, and corrected wording."

### 8.3 AI tells and fixes

Research notes: studies list "delve", "tapestry", "showcase", "pivotal", "underscore", "meticulous", "leverage" as overused; "not X but Y" and rule-of-three structures; em-dash frequency (one independent analysis: GPT-4.1 3.28x human). Single words are weak evidence; clusters matter; and newer models have shifted (reports say "delve" has faded; em-dash overuse remains notable for Claude) [E5·V2] (secondhand, partly unverified). Treat the list as a living lint.

| Tell | Examples | Fix |
|---|---|---|
| Throat-clearing openers | "In today's fast-paced world", "In the ever-evolving landscape of", "Imagine a world where", "Have you ever wondered" | Start with the concrete fact |
| Filler transitions | "Let's dive in", "Let's unpack", "Here's the thing", "It's important to note", "Moreover/Furthermore" | Delete or use but/therefore |
| Buzzwords | delve, tapestry, testament, landscape, realm, pivotal, crucial, game-changer, unlock, harness, navigate, journey, seamless, robust, leverage, elevate | Use plain verbs/nouns |
| "Not just X, but Y" / "It's not about X, it's about Y" | | Allowed ≤ 1 per video; else state Y directly |
| Reflexive tricolons | "fast, efficient, and reliable" | Use 1 or 2 items, or an unequal list |
| Em-dash spam / colon reveal | "—" in every other sentence | ≤ 1 per 150 words; use periods (for VO, punctuation = pause anyway) |
| Rhetorical question chain | Q? A. Q? A. | ≤ 1 per section |
| Summary endings | "In conclusion", "Ultimately", "At the end of the day" | End on the payoff image |
| Vague intensifiers/abstractions | "incredibly", "truly", "a wide range of" | Replace with numbers |
| Uniform rhythm | all sentences 18–22 words | Vary: 4 / 18 / 9 |
| Over-balanced hedging | "While X, it's also Y" | Commit to a claim |
| Fake enthusiasm | "Amazing!", "Mind-blowing!" | Let the fact carry it |
| Arabic equivalents | "في عالم اليوم سريع التطور"، "لا شك أن"، "من الجدير بالذكر"، "في الختام" , "رحلة"، "عالم من…"، stiff literal calques from English | Concrete opener; spoken connectors (لكن، عشان كذا، يعني) |

Detection: regex/blocklist lint + statistical checks (sentence-length stdev < 4 → flag; tricolon density > 1 per 200 words; em-dash > 1/150 words; type-token ratio low); then LLM critic prompt "Where does this sound written by an AI? Quote lines." Don't rely on AI-detectors (false positives per sources).

### 8.4 Script QA rubric (1–10)

| Criterion | 10 looks like | 6 looks like | Weight |
|---|---|---|---|
| Hook strength | Concrete promise + proof + stakes in ≤ 15 s, matches title/thumbnail | Interesting but generic | 20% |
| Clarity | Every sentence understood on first hearing | Some re-listen | 12% |
| Specificity | Named people/numbers/places per beat | Mix of generic | 12% |
| Pacing | New info/turn every 20–45 s, no dead 60 s | A few slack stretches | 15% |
| Visual-ability | All beats have a producible, varied visual; show don't tell | Many talking-over-stock beats | 13% |
| Emotional/narrative arc | Stakes escalate, payoff earned, callback lands | Flat middle | 13% |
| Ending/CTA | Strong final payoff, 1 CTA, no cliff | Recap ending | 7% |
| Voice/naturalness (AI-tell free) | Read-aloud natural, distinct voice | Some AI tells | 8% |

Pass: weighted ≥ 7.5, hook ≥ 8, none < 6. Otherwise return failing criteria with line-level fixes. Max 3 loops; then escalate to human. Scores are from an LLM critic (calibrate with 3 known-good/bad scripts) [K].

### 8.5 Fact-check procedure

For each beat: extract claims (numbers, dates, causal statements); verify via primary source; store URL; if a claim only has secondary sources → "reportedly". Check for numeric consistency (units), and avoid superlatives ("the first", "the biggest") without proof.

### 8.6 Script → shot list/storyboard procedure

1. Split VO into beats (1–3 sentences). 2. For each beat define visual intent (what the viewer should learn/feel). 3. Choose tool: (a) factual/real-world → stock/screen cap; (b) cinematic/impossible → AI video, 3–8 s per generation; (c) historical/illustrative → AI image + motion; (d) data/diagram/text → Remotion; (e) mechanism/3D → Blender. 4. Split beats > 6 s into 2–3 shots (variety of scale: wide → medium → close). 5. Write prompt (subject, setting, camera, lighting, style, aspect ratio) with consistent style tokens across the video for continuity. 6. Add on-screen text, SFX, music cue, transition. 7. Set durations from measured TTS. 8. Generate thumbnails/first frames as storyboard for approval (AI image per beat). 9. Validate: no two consecutive shots identical in framing/subject; total duration matches audio; each loop opener has a strong visual.

---

## 9. Checklists

**Pre-write:** audience, register, runtime, WPM, word budget, promise, one-sentence thesis, structure chosen, loops ledger.
**Hook check:** ≤ 15 s; first sentence ≤ 15 words with concrete noun/number; no greeting; visual proves/contrasts; promise matches title; stakes stated; open loop present.
**Mid-script check:** every 20–45 s new info; but/therefore ≥ 60%; re-hook at ~30% and ~65%; ≤ 3 open loops; no 60-s plateau.
**Ear check:** read aloud; mean sentence ≤ 14 words; no sentence > 25; numbers speakable; no tongue-twisters; acronyms spelled for TTS.
**Visual check:** every beat has tool + prompt; variety; text overlays for numbers; Arabic RTL & fonts.
**Ending check:** payoff before outro; callback; ≤ 10–15 s outro; single CTA; no recap/"thanks for watching".
**AI-tell check:** blocklist lint passes; sentence-length variance; ≤ 1 not-X-but-Y; ≤ 1 em-dash/150 words.
**Fact check:** all claims sourced; numbers consistent; no unverifiable superlatives.
**Arabic check:** register consistent; tashkeel review; loanword overrides; TTS sample listened by native.

---

## 10. Quick-reference tables

**Structure picker**

| If the video is… | Use |
|---|---|
| 8–20 min YouTube explainer | Problem→Stakes→Mechanism→Payoff + but/therefore |
| Investigative/mystery doc | Cold open + 3-act + long loop |
| Personal/brand story | Story Circle or Story Spine |
| Science/education short | ABT |
| 15–60 s short | 1 idea: Hook → turn → payoff → loop |
| Product ad 15–30 s | PAS or UGC Hook-Problem-Demo-Proof-CTA |
| Brand film 60–90 s | AIDA/Story Spine |

**Decision rules**
- If first 15 s contain no number/named thing/action → rewrite hook.
- If a section has > 90 s with no turn → insert a complication or cut.
- If measured runtime > target +10% → cut VO (prefer cutting setup) before speeding TTS.
- If TTS mispronounces a term twice → add override (phonetic spelling/diacritics) rather than rewriting.
- If two beats use "and then" → rewrite as but/therefore.
- If a claim lacks a source → soften or cut.
- If Arabic audience is Gulf general/young → white language; if gravitas → MSA; if ad → Gulf dialect (test voice).
- If QA hook < 8 → generate 10 alternative hooks across taxonomy and pick best.

**Retention timeline (8-min video)**: 0:00–0:15 hook; 0:15–1:05 setup; 1:30 mini-payoff + re-hook; 2:30 re-hook (35% zone); 4:00 mid-roll pattern shift; 5:15 re-hook; 6:30 climax; 7:30 callback + outro.

---

## 11. Agent instructions: procedure for the AI director

1. **Intake:** Fill brief (topic, platform, language, register, runtime, tone, CTA, assets). If missing, assume: English, YouTube explainer, 8 min, 155 WPM.
2. **Compute budgets:** `word_budget = runtime_s/60 × WPM`; for Arabic run a 3-beat TTS calibration first and update WPM.
3. **Dispatch research subagent** (Pass 1). Require sources and confidence. Reject if < 8 sources.
4. **Angle & promise:** run Pass 2; produce title, thumbnail concept, hook line. Pick by novelty × visualizability.
5. **Outline:** Pass 3 with structure picker. Validate % sums, loops ledger, but/therefore ratio.
6. **Draft YAML** (Pass 4). Run validators: schema, word budget ±5%, beat ≤ 45 words, sources present.
7. **Punch-up** (Pass 5) by a separate subagent; apply AI-tell lint (Section 8.3) automatically; re-run until lint is clean.
8. **Read-aloud/TTS test** (Pass 6): render each beat, measure, update durations; for Arabic, create tashkeel and loanword overrides, have audio checked by native speaker/user on first video.
9. **Fact-check** (Pass 7) with separate agent/model; fix or flag.
10. **QA scoring** (Pass 8): produce rubric JSON; loop ≤ 3 times; show the user the hook options and final script summary for approval *before* spending on video generation (cost gate).
11. **Storyboard** (Pass 9): generate shot list and first-frame images; cheap tool first (image) → expensive (video) only after approval.
12. **Handoff:** write `script.yaml`, `shotlist.yaml`, `audio/` mapping; log versions. After production, review actual retention graph; feed learnings (drop-off timestamps → beat IDs) back into the next script.

---

## 12. Sources (searched/fetched Dec 2026)

Primary-ish and academic
- Olson, R. *Houston, We Have a Narrative* (U. Chicago Press, 2015) — https://books.google.com/books/about/Houston_We_Have_a_Narrative.html?id=qjhHCgAAQBAJ
- Scientific American, "How the Word 'But' Could Save the World" — https://www.scientificamerican.com/blog/observations/how-the-word-but-could-save-the-world/
- AAAS, "Aristotle & South Park: ABT framework" — https://www.aaas.org/events/aristotle-south-park-abt-framework-new-tool-science-communication
- UMCES IAN, "Gather round folks, it's story time" — https://ian.umces.edu/blog/gather-round-folks-its-story-time/
- Aldholmi et al., Interspeech 2021 (Arabic speech rate in syllables/sec) — https://faculty.ksu.edu.sa/sites/default/files/aldholmi_etal21_interspeech.pdf
- Habibi: unified-dialectal Arabic speech synthesis, arXiv 2601.13802 — https://arxiv.org/html/2601.13802v2
- "More Data, Fewer Diacritics" (Arabic TTS), arXiv 2603.01622 — https://arxiv.org/html/2603.01622
- CACM Arab World Regional Special Section (Arabic TTS & diacritization) — https://cacm.acm.org/?p=771312
- Microsoft, Azure AI voices in Arabic: improved pronunciation — https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/azure-ai-voices-in-arabic-improved-pronunciation/4360306
- Telnyx, Arabic TTS with tashkeel support (vendor) — https://telnyx.com/resources/arabic-tts-with-tashkeel-support
- arXiv 2412.11385 (LLM focal words in scientific English) — https://web3.arxiv.org/pdf/2412.11385
- Reuters Institute, how AI prose diverges from human writing — https://reutersinstitute.politics.ox.ac.uk/news/how-ai-generated-prose-diverges-human-writing-and-why-it-matters
- McGill OSS, "Why did LLMs steal our em dashes" — https://www.mcgill.ca/oss/article/critical-thinking-student-contributors-technology/why-did-llms-steal-our-em-dashes
- Towards Data Science, detecting slop without a model — https://towardsdatascience.com/is-this-slop-detecting-ai-generated-content-without-a-model-2
- BizNews/Economist summary of AI-text tells — https://biznews.com/tech/spot-ai-written-text
- Inc., new clues for AI-written text — https://www.inc.com/chris-morris/wondering-if-ai-wrote-that-document-these-are-the-surprising-new-clues/91413963
- Loewenstein, G. (1994), "The psychology of curiosity", Psychological Bulletin (from memory, not re-fetched)

Practitioner / secondary
- Zack Chewning, "Content Lessons from the #1 YouTuber's Leaked Memo" (fetched) — https://zackchewning.substack.com/p/content-lessons-from-the-1-youtubers
- Creator Handbook, leaked MrBeast document key takeaways — https://www.creatorhandbook.net/leaked-document-allegedly-reveals-mrbeasts-secrets-to-youtube-success-the-key-takeaways/
- OMR, leaked MrBeast PDF — https://omr.com/de/daily/mrbeast-doc-pdf-leak
- Marketing Brew, How MrBeast builds social hooks — https://www.marketingbrew.com/stories/2022/11/02/how-mrbeast-builds-amazing-social-media-hooks
- LiveCounts, MrBeast pattern interrupts every 4 s — https://livecounts.io/blog/youtube/how-mrbeast-uses-pattern-interrupts-every-4-seconds
- VidPros, Mario Joos (ex-MrBeast retention) — https://vidpros.com/insiders/mario-joos-youtube-retention-secrets/ and https://vidpros.com/retention-editing-what-you-can-learn-from-mario-joos/
- 1of10, hooking viewers in 30 seconds — https://1of10.com/blog/how-to-hook-viewers-in-the-first-30-seconds-of-a-youtube-video
- vidIQ, audience retention and video intros — https://vidiq.com/blog/post/increase-audience-retention-youtube/ and https://vidiq.com/blog/post/youtube-video-intros/
- Uppbeat, audience retention tips — https://uppbeat.io/blog/youtube-growth/youtube-analytics/youtube-audience-retention
- Typecast, words per minute for voice over — https://typecast.ai/learn/words-per-minute-voice-over-script-length/
- Syllaby, voiceover pacing — https://syllaby.io/blog/voiceover-pacing-silence-trimming-retention-editing/
- Teleprompter.com, words per minute speaking — https://www.teleprompter.com/blog/words-per-minute-speaking
- The Speaker Lab, average WPM — https://thespeakerlab.com/blog/average-words-per-minute-speaking/
- TheTVDB, New Media Academy (Al Daheeh) episodes incl. "كيف تكتب حلقه للدحيح؟" — https://www.thetvdb.com/series/new-media-academy/seasons/official/1
- Medium, Delving into the load-bearing tapestry of AI's overused words — https://medium.com/@jakeorlowitz/delving-into-the-load-bearing-tapestry-of-ais-overused-words-a2a0024cee9a

Not fetched / from memory (verify): Dan Harmon Story Circle (Channel 101 posts), Kenn Adams Story Spine, AIDA/PAS copywriting canon, Kurzgesagt/Veritasium/Vox/Lemmino/Johnny Harris structure notes, Thmanyah and Al Daheeh style notes, Reddit and Colin & Samir/Paddy Galloway/Kallaway material (searches returned no usable hits in this session).

---

## 13. Surprises, contradictions, and gaps

- WPM sources disagree by ±10 WPM (documentary 125–150); the safest practice is to measure the chosen TTS voice.
- Arabic WPM: no authoritative MSA-vs-Gulf numbers; Aldholmi argues syllables/sec (≈4.5 baseline for synthetic MSA) is the right unit. My Arabic WPM table is derived and low-confidence.
- AI-tell lists are unstable: "delve" has reportedly faded; em-dash overuse persists; single-word detection is unreliable, so use clusters and rhythm statistics.
- The MrBeast memo is known only secondhand; the "retention 70%" and "pattern interrupt every 4 s" figures are blog heuristics; a retention strategist (Joos) argues against chasing absolute numbers.
- Social/research coverage of Arabic creators' writing is thin; human review is required.
