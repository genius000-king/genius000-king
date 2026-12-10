# 01 — Scriptwriting for Video (voice-over driven)

Scope: YouTube long-form, Shorts/Reels/TikTok, explainers, video essays/documentaries, ads, motion-graphics pieces. Written for an AI director (Claude Code) that dispatches subagents and generation tools.

Evidence tags follow `00-methodology/RESEARCH-METHOD.md` §2: **E1** peer-reviewed, **E2** official/provider primary page, **E3** large-sample published data, **E4** expert consensus (≥3 independent), **E5** single practitioner/blog/vendor/marketing, **K** background knowledge not verified this session, **T** tested locally. Volatility: V1 stable, V2 slow (12 mo), V3 fast (90 d). Format `[E2·V3·2026-12]`. Old tags were converted: H→E4, M→E5, L/K→K. Numeric rules tagged E5/K are *defaults*, not mandatory rules.

Research basis and limits (first pass; superseded in part by the second pass, Sections 0 and 14-20, which fetched ~22 pages and read Arabic-language sources): sources fetched/searched in Dec 2026 (listed in Section 9). Several searches returned only secondhand commentary (e.g., the MrBeast memo is known only via press summaries; its authenticity is unconfirmed). Arabic-creator style analysis is partly from my own knowledge of the shows plus thin web evidence; those sections are tagged [E5·V2]/[K] and flagged as needing a human Arabic-native review. No Arabic words-per-minute study was found that gives clean WPM for MSA vs Gulf dialect, so Arabic timing figures are derived estimates [K] with a mandatory calibration step.

---

## 0. Key claims (most decision-relevant, with evidence tags)

Tags per `RESEARCH-METHOD.md` §2. Claims tagged E5/K are *defaults* (overridable), never mandatory rules. "Checked" = page fetched in this research session (2026-12).

| ID | Claim | Value | Tag | Source |
|---|---|---|---|---|
| C-01-001 | Intro metric: share still watching at 30 s; "OK" floor | >=60% at 30 s; strong >=65% (vidIQ own-channel sample: best video 67.9%, worst 38.1%) | [E5·V3·2026-12] | https://vidiq.com/blog/post/increase-audience-retention-youtube/ |
| C-01-002 | Typical long-form average percentage viewed | ~30% for 6-9 min educational; platform average low-to-mid 20s | [E5·V3·2026-12] | https://vidiq.com/blog/post/increase-audience-retention-youtube/ |
| C-01-003 | Shorts average % viewed (vidIQ trailing 12 mo) | 73.6% (not comparable to long-form) | [E5·V3·2026-12] | https://vidiq.com/blog/post/increase-audience-retention-youtube/ |
| C-01-004 | MrBeast handbook (leaked, secondhand): first minute is critical; example 21M of 60M viewers left in minute 1 | re-engage at ~3 min and ~6 min; avg video 818 s; 1 min 38 s AVD gap = 120M vs 45M views | [E5·V3·2026-12] | https://www.danielscrivner.com/how-to-succeed-in-mrbeast-production-summary/ |
| C-01-005 | Same handbook: "every 3 minutes create a re-engage mechanism"; end abruptly | re-hook <=3 min; do not signal the ending | [E5·V3·2026-12] | https://blog.dailycmo.net/mrbeast-employee-handbook/ |
| C-01-006 | Galloway (via Colin & Samir compilation): confirm the click in first ~7 s; add a new hook by 15-30 s | 7 s / 15-30 s | [E5·V3·2026-12] | https://thetranscriptdesk.substack.com/p/the-youtube-playbook-in-37-minutes |
| C-01-007 | Galloway: first minute of 10-min video deserves 20-30% of production attention; write 30-40 title variants | 20-30% / 30-40 titles | [E5·V3·2026-12] | https://thetranscriptdesk.substack.com/p/the-new-rules-of-youtube-2025-edited |
| C-01-008 | Pace "new problems" not edits; connect beats with "but/therefore" (Colin & Samir citing South Park writers) | but/therefore chain | [E4·V1] (converges: Olson ABT, SciAm, AAAS, Colin & Samir) | https://www.scientificamerican.com/blog/observations/how-the-word-but-could-save-the-world/ |
| C-01-009 | Kallaway hook = Context Lean -> Scroll-stop interjection ("but") -> Contrarian snapback; ~4 s window shorts; 2-4 lines | 3 steps, 4 s | [E5·V3·2026-12] | https://sozai.app/transcript/create-hooks-better-than-99-percent-people/index.md |
| C-01-010 | Four hook failure modes: delay, confusion, irrelevance, disinterest; ~6th-grade wording | fix list | [E5·V3·2026-12] | https://sozai.app/transcript/create-hooks-better-than-99-percent-people/index.md |
| C-01-011 | Veritasium: show the misconception first, let viewer be wrong, then dismantle | misconception-first | [E5·V1] | https://www.scientificamerican.com/article/how-youtube-star-derek-muller-of-veritasium-is-challenging-scientific/ |
| C-01-012 | Kurzgesagt: sourcesheet per video, ~a dozen script drafts, narration sets animation timing, ~1,200 h/video | process | [E2·V2·2026-12] (process page); 1,200 h = [E5] | https://kurzgesagt.org/youtube/ |
| C-01-013 | English VO pace by style | calm doc 125-145; explainer 150-165; energetic/ads 165-185 WPM | [E5·V2·2026-12] (sources disagree +-10) | https://typecast.ai/learn/words-per-minute-voice-over-script-length/ |
| C-01-014 | Measured TTS: 57 words ran 21.2 s at 1.0x (~161 WPM incl. silence) and 31.5 s at 0.8x (~109 WPM); speed slider not exactly inverse | measure exported audio | [E5·V3·2026-12] | https://typecast.ai/learn/words-per-minute-voice-over-script-length/ |
| C-01-015 | Long-form word budget at ~150 WPM: 5 min = 750 words, 10 min = 1,500; shorts 120-200 words | budgets | [E5·V2·2026-12] | https://studiobinder.com/blog/script-writing-on-youtube |
| C-01-016 | Arabic baseline for synthetic MSA: ~4.5 syllables/s; WPM is a poor unit for Arabic | use syllables/s, calibrate per voice | [E1·V2] (Interspeech 2021; numbers from abstract/snippet, PDF unreadable via fetch) | https://faculty.ksu.edu.sa/sites/default/files/aldholmi_etal21_interspeech.pdf |
| C-01-017 | Arabic TTS (Sestek/Knovvu vendor docs): engine auto-diacritizes by default; defaults to MSA; do not mix dialects in one sentence; avoid over-diacritizing; write long numbers in words or group + 200-300 ms breaks | rules | [E2·V3·2026-12] (provider docs) | https://docs.sestek.com/docs/arabic-voices-best-practices |
| C-01-018 | Microsoft: diacritic-prediction model cut word-level pronunciation errors by 78%; applied to Ar-SA and Ar-EG neural voices | 78% | [E2·V3·2026-12] (vendor self-report) | https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/azure-ai-voices-in-arabic-improved-pronunciation/4360306 |
| C-01-019 | ElevenLabs: write numbers/dates/symbols out in words; `apply_text_normalization` on/off/auto adds latency; set `language_code` for short/ambiguous text | rules | [E2·V3·2026-12] | https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/why-are-numbers-dates-symbols-and-acronyms-not-properly-pronounced-or-spoken-in-the-correct-language |
| C-01-020 | Habibi benchmark (preprint): diacritics not required; on Saudi subset ElevenLabs v3 alpha had higher subjective dialect score (DMOS 3.70 vs 3.58) while open model had lower WER-O (16.87 vs 18.94); on UAE open model better on WER | test per dialect | [E5·V3·2026-12] (preprint, authors' own model) | https://arxiv.org/html/2601.13802v2 |
| C-01-021 | Al Daheeh: ~50-100 people on team, 10-15 write each script; presenter wrote everything in year 1, now writes every 6-12 months; dictation cut recording ~4 h -> ~2 h | team writing room | [E5·V2·2026-12] (single interview via news site) | https://www.e3lam.com/708581/ |
| C-01-022 | Al Daheeh style (book review): short scripted segments, clear linear narration, MSA narration mixed with colloquial Egyptian dialogue, wordplay titles, "the treasure is in the sources" | register = mixed | [E5·V2·2026-12] | https://www.shorouknews.com/news/view.aspx?cdate=26112021&id=ed5a2a0e-ec5e-416c-a1e9-648e37dabb40 |
| C-01-023 | Arabic documentary VO rules (Al Jazeera Institute): enrich the image, don't describe it; avoid padding; shorten sentences; do not reveal the conclusion early in investigations; vary breath/intensity | rules | [E2·V1] (institutional training article) | https://institute.aljazeera.net/ar/ajr/article/449 |
| C-01-024 | AI-prose markers: "delve/resonate/navigate/meticulous", repeated sentence structures, "isn't just X, it's Y", no contractions/slang; em dash is a weak/contested signal; some markers fading as people avoid them | use clusters, not single words | [E1·V3·2026-12] (Juzek & Ward, Yakura via Reuters Institute) | https://reutersinstitute.politics.ox.ac.uk/news/how-ai-generated-prose-diverges-human-writing-and-why-it-matters |
| C-01-025 | UGC ad: hook 2-3 s, total <20 s / ~60 words (one guide); 30-s variant: hook 3 s, problem 5 s, solution+proof 10 s, CTA 2 s, 60-75 words | timings | [E5·V3·2026-12] | https://runneth.com/blog/how-to-write-ugc-ad-scripts |
| C-01-026 | Dan Harmon Story Circle: You, Need, Go, Search, Find, Take, Return, Change; bottom half starts at Go | 8 steps | [E4·V1] | https://studiobinder.com/blog/dan-harmon-story-circle |
| C-01-027 | Lint script `ailint.py` (banned phrases, long sentences, em-dash density, uniform rhythm) runs and flags planted tells | works on sample | [T·V2·python3.x/PyYAML6.0.3] | Section 16 (this file) |

Where numeric rules in Sections 1-13 conflict with this table, this table (checked sources) wins; where both are E5/K, use the range midpoint and calibrate on a real render.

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
| YouTube explainers/edutainment to Gulf+Arab audience | **Lugha bayda** (white language): MSA grammar/lexicon with colloquial rhythm, light dialect flavor, short sentences | Balance reach + warmth. Al Daheeh (الدحيح) uses a conversational, humorous, Egyptian-accented but largely simplified-Arabic register with pop-culture analogies [K] |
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

---

# SECOND-PASS ADDITIONS (sections 14-20)

Sections 14-15 add primary/near-primary findings fetched in this pass; 16 gives the copy-paste prompt pipeline and a tested lint; 17-18 give five complete worked scripts; 19 is the gaps list; 20 lists added sources. Where Sections 1-13 conflict with these, these win (higher evidence).

## 14. Findings from fetched sources (English-language creators and practice)

### 14.1 MrBeast production handbook (secondhand; leaked PDF authenticity unconfirmed)

Fetched summaries only (Scrivner, DailyCMO, Chewning); the PDF itself (Scribd/PDF Room copies) was not read. [E5·V3·2026-12]
- Minute 1 is the make-or-break: summary cites a 60M-view upload where 21M left in the first minute. Opening must fulfil title+thumbnail at once; no dead air; good lighting at the open correlates with less drop-off.
- Re-engagement cadence: minutes 1-3 compress several days of a challenge to build investment, with a "3-minute re-engagement"; minutes 3-6 quick scene changes and simple stimulating content; a second re-engagement near minute 6; heavier explanation can sit in the back half; "create a re-engage mechanism every 3 minutes"; end abruptly, don't signal the ending.
- Same-length videos can differ by 1 min 38 s average watch time (120M vs 45M views). Format fatigue: don't repeat formats back to back. "Wow factor" is untracked but present (house lifted by crane 30 s in).
- Titles: extreme wording ("I Survived" > "I Spent"); CTR drives decisions; honest thumbnail promise.
- Implication for scripts: build a **3-minute re-engagement beat** (new twist, new stake, new location, or side story) into the beat sheet; put the biggest set-piece promise in the first 30 s; plan a "side story" thread around the midpoint (MrBeast, via Colin & Samir compilation: bear chase ~3 min, lake jump ~6 min).

### 14.2 Hook frameworks

**Kallaway** (transcript summary, creator-reported results) [E5·V3·2026-12]:
1. *Context Lean* (lines 1-2): state topic so right viewers self-select; lean in via common ground, pain point/benefit, metaphor, or surprising fact. 2. *Scroll-Stop Interjection*: one line with a contrast word (but, however, yet). 3. *Contrarian Snapback*: a shocking on-topic sentence pointing the opposite way. Worked example (Vegas Sphere): "The tech in the Vegas Sphere is insane. Biggest screen ever built, 20x bigger than an IMAX. **But** get this: the screen is the least impressive part. [snapback] The audio is."
- Hook window ~4 s for shorts; 2-4 lines; staccato sentences early, longer later; visual hook = 3-5 bold words of on-screen text matching the spoken context; "visual-audio-visual sandwich".
- Six hook formats: Fortune Teller, Experimenter, Teacher, Magician (stun gun: "check this out"), Investigator, Contrarian.
- Power words: subject clarity, action, objective/end state, contrast (+ optional proof, time). "If I had to grow from zero to 100K subs in 90 days, here's how I'd do it."
- Four mistakes: Delay (topic by line 3), Confusion (use ~6th-grade words, active voice), Irrelevance (use "you", pain), Disinterest (no curiosity loop; imply contrast between belief and alternative).

**Galloway / Colin & Samir / creator panel** (edited transcripts) [E5·V3·2026-12]:
- First ~7 s: confirm the click (match thumbnail/title). ~10 s: personalize/credibility. By 15 s (DiGiovanni's team) or 30 s (usual guideline): introduce a **new hook** (e.g., "three tests he has to pass"). State the end condition ("A to Z": viewer knows when it ends; map graphics of remaining challenges).
- Ali Abdaal: frame the opening as a *promise* ("17 purchases that save me time"), not a "hook".
- George Blackman: each segment = new problem, solved, then another; leave no limbo between problems; "not pace of editing, pace of new problems".
- Linus Sebastian: narrow scope, give context for why a number matters, ordering physical/temporal/conceptual; deliver substance, avoid filler. Try Guys: three-act with dark-night second-act break; "once the final reveal happens the video is effectively over (30 s)".
- Galloway: first minute of a 10-min video deserves 20-30% of production attention (vs ~10% if even); a strong first 30 s predicts a strong rest; answer the thumbnail's question and open a new one; 80% rule (interest >=80% of your audience in each upload, break it ~1 in 5); listicles <=10 items, each unique, built as a puzzle; 30-40 title variants per video; "52-week test" for formats; predict a score before publishing.
- Colin: spend more of the time on idea/title/thumbnail (one channel moved from ~5% to ~30%).

### 14.3 Explainer and essay houses (what the process pages/interviews actually say)

- **Kurzgesagt** (official process page) [E2·V2·2026-12]: deep research from books/papers + expert consultation; a **sourcesheet per video**; script described as "the backbone"; about **a dozen drafting rounds** cutting unnecessary parts; narration sets timing for animators; principles: balance facts with story, cut anything unnecessary, offer a new perspective, teach without the viewer noticing. Search snippets add (secondhand): topics scrapped if facts aren't surprising enough; ~1,200 h/video [E5].
- **Veritasium** (Scientific American) [E5·V1]: misconception first; the viewer commits to a wrong prediction (street interviews), then probing collapses confidence ("some level of discomfort seems to be essential"); stories built as a chain of linked puzzles; greenlight test: will this make viewers rethink how they see the world?; titles are provocative questions/claims promising a mystery.
- **Johnny Harris** (podcast summaries only; Perell episode not read) [E5·V3]: writes the script while visually directing (color-coded notes for visual assets and fact-checks); 3-4 days on writing/visual direction/outline; ~4-month cycle; active language "who did what" to create visual moments. Treat as pointer, verify.
- **Lemmino**: no usable interview found. Anything said earlier about Lemmino's pacing is [K].

### 14.4 Retention data and benchmarks (vidIQ, own sample) [E5·V3·2026-12]

>=60% at 30 s is the working floor, >65% strong; ~30% APV typical for 6-9 min explainers; chain hook->mini-payoff->next hook "so the curve stays flat after the intro"; cut logo animation, "welcome back", and subscribe reminders from the first 15 s. One guide: losing >40% in first 30 s means the intro needs work (so the same ~60% floor). Hook-rate benchmarks for ads (3-second view rate) were not found; treat as account-specific.

### 14.5 AI-prose evidence (Reuters Institute summary of Juzek & Ward, Yakura et al.) [E1·V3·2026-12]

Overused: delve, resonate, navigate, commendable, comprehend, boast, swift, meticulous; repeated sentence structures; avoidance of contractions/slang/passive; sweeping claims with little substance ("isn't just a tool, it's a revolution"); em dash = weak, contested signal; humans now avoid "delve"/"nuanced", so markers decay. Detectors are unreliable. Rule: lint on **clusters + rhythm statistics** (Section 16.12) and rely on source-checking, not detectors.

### 14.6 Ad scripts (UGC guides) [E5·V3·2026-12]

- Framework Hook -> Problem -> Solution -> Value prop -> Social proof -> CTA; hook 2-3 s; whole script under ~20 s / ~60 words for Reels (15 s) and up to 30 s for Facebook; or 30 s = hook 3 / problem 5 / solution+proof 10 / CTA 2 with ~60-75 words and ~10 s of B-roll/pacing. Hook types: auditory, visual (before/after, unboxing, split-screen), word (text overlay, "POV"). Problem formulas: struggle statement, pain amplification (stat), frustration factor. Value prop categories: time/convenience, speed of results, quality/trust, value/price. Demo = shot list of actions, not descriptions. Produce 3-5 hook variants over the same body. Avoid passive CTAs.

## 15. Arabic research (second pass)

### 15.1 Al Daheeh (الدحيح) writing room [E5·V2·2026-12]

- Ahmed Al-Ghandour (interview via Instagram, reported by e3lam): production team ~50-100 people; each script written by **10-15 people**; he wrote everything alone in year 1, now writes only every ~6-12 months; having someone **dictate** the script to him halved recording time (~4 h to ~2 h) because he retains by hearing. (https://www.e3lam.com/708581/)
- Workshop by two writers (via search summary): idea selection -> first draft -> rigorous source research -> **source list at the end of each episode**; scientific editor/fact-checker (Dr. Ahmed Jamal Saad El-Din) and content editor-in-chief (Dr. Ahmed Ragab); the opening **comedy sketch** has its own writer; writers call each other after release to review.
- Al-Ghandour (Al Bayan): audience suggestions drive topics; no agenda; he calls himself a "seeker of knowledge" rather than a scholar.
- Style evidence (Shorouk review of the book *الدحيح: ما وراء الكواليس*, mimicking episode scripts): short scripted segments; clear linear narration with no flashbacks; **MSA narration mixed with colloquial Egyptian dialogue**; wordplay in titles ("كريستوفر نولان الغلابة"), proverb riffs, self-aware irreverence; chapter "الكنز في المصادر" (the treasure is in the sources). The show opens with the greeting "أهلا وسهلا بيكم".
- Take-away rules for our Arabic explainer voice: (1) comedy sketch/cold open then the topic; (2) every claim traceable to a source list shown or published; (3) mix MSA connective tissue with colloquial punchlines; (4) dictate/read-aloud the script to the VO talent rather than handing silent text; (5) team structure maps to our pipeline: writer, scientific fact-checker, comedy punch-up, editor.
- Caveat: Egyptian dialect is the show's colour; for a Saudi/Gulf audience mirror the *structure*, not the dialect.

### 15.2 Thmanyah and Arabic documentary narration

- Thmanyah blog (search snippet; page fetch returned HTTP 429) [E5·V2]: a writer there says writing for visual programs differs from audio; listeners lose focus when a presenter talks too long; **read paragraphs aloud to test them on the ear and shorten long ones**. No Thmanyah "house style" document was found; earlier descriptions of Thmanyah as "unhurried, immersive, careful MSA/white language with Saudi flavour" remain [K].
- Al Jazeera Institute article on documentary VO [E2·V1]: enrich the image (don't describe it; don't repeat interviewees); fluent, easy-to-pronounce wording; factual not purely literary; one continuous thread across segments; avoid padding (الحشو); shorten long sentences and replace heavy constructions; remove repeated ideas; in investigative films do not reveal the conclusion early ("burns" the film); avoid exaggerated, sensational phrasing; vary breath and intensity, balance pause (الوقف) and connection (الوصل), articulate word endings; script writer should attend the recording; narration should fit alongside interviews rather than dominate.

### 15.3 Register: MSA vs white language vs Gulf dialect

- Leiden thesis on Qassim youth (search snippet) [E5·V2]: "white language" (اللغة البيضاء) = a speech mode used when a speaker thinks the local dialect is hard for outsiders; the term is used with multiple meanings; its defining trait is fluidity. An Emirati article (snippet): a middle ground between colloquial and fusha that eases cross-dialect understanding. No study of register choice on Saudi YouTube was found.
- Provider docs (Sestek) [E2·V3]: TTS defaults to MSA; dialect can only be steered by vocabulary; don't mix dialects in a sentence; keep consistent across turns (their example: "now" = الآن MSA / دلوقتي Egyptian / الحزّة Kuwaiti).
- Decision rule (default, E5): documentary/history/religion/news = MSA with simple syntax (Al Jazeera guidance); explainer/edutainment = white language: MSA nouns and verbs, dialect connectors/punchlines (بس، طيب، كذا، يعني، وش); ads/social shorts for a Saudi audience = Najdi/Hijazi-flavoured white language, never mixing a second dialect; character comedy = dialect. Always pick the register **before** the TTS voice and then test the voice on 10 sentences of that register.

### 15.4 Tashkeel and normalization for TTS [E2·V3·2026-12]

- Sestek/Knovvu: unvowelled input is auto-diacritized by the engine; explicit tashkeel forces a reading ("دخل أحمد البنك" is ambiguous); ambiguous words like علم may ignore manual diacritics, so rephrase; **avoid overusing diacritics**; numbers: rewrite long ones in words or group digits (3-3-4 / 2-2-2) with 200-300 ms breaks; dates in supported formats only (1/5/2025 or "1 مايو 2025"); times like 9:45; currency codes (USD) unsupported, define as abbreviations; write "د. أحمد" for "دكتور أحمد"; define brand abbreviations with Arabic-script pronunciation; split long paragraphs; use commas for clarity; no emotion tags (so punctuation/pauses shape delivery).
- Microsoft Azure: model-based diacritic prediction cut word-level errors by 78%; deployed for Ar-SA and Ar-EG voices; English words in Arabic script read as English was "available online soon".
- ElevenLabs docs: write numbers/dates/symbols in words; `apply_text_normalization` on/off/auto (latency cost); `language_code` for short/ambiguous text. (No Arabic-specific ElevenLabs diacritic guidance found.)
- Habibi (preprint, authors' own model) [E5·V3]: modern dialect TTS works without diacritized text; on Saudi (Najdi/Hijazi/Khaliji) benchmark ElevenLabs v3 (alpha) had higher subjective dialect score (DMOS 3.70 vs 3.58) but the open model had lower WER-O (16.87 vs 18.94); on UAE the open model beat it on WER (5.33 vs 7.61). => no engine wins everywhere; **A/B the two or three candidate engines on 10 sentences of your own dialect text, listening by a native speaker**.
- Operational rule: keep `vo` undiacritized and natural; add tashkeel only to (a) ambiguous words, (b) names/loanwords, (c) words the engine got wrong in the test render; write numbers as words; use "،" and "." as pause control; keep a per-voice `pronunciation_overrides` dictionary and re-render only changed beats.

### 15.5 Arabic rhythm and length

Derived (K): Arabic needs ~15-25% fewer written words than English for the same content; target mean sentence 8-12 words for Gulf white language, 10-14 for MSA documentary; place the key word last; avoid chains of إضافة (idafa) and long relative clauses. Calibrate with first-3-beat render (Section 3.2). The worked Arabic examples below use 2.4 words/s (Gulf white) and 2.1 words/s (MSA doc).


## 16. Copy-paste prompt pipeline (LLM multi-pass)

Conventions: `{{double-braces}}` = variables the director fills. Every pass returns **only** the requested structure (YAML/JSON), so the next pass can parse it. Use a different model/session for passes 7-8 than for 4-5 (writer != critic). Variables used throughout: `{{topic}}`, `{{audience}}`, `{{language}}` (en|ar), `{{register}}`, `{{format}}`, `{{runtime_s}}`, `{{wpm}}`, `{{word_budget}}`, `{{structure}}`, `{{persona}}`. Evidence/quality tagging inside prompts follows the methodology (E1-E5/K).

### 16.0 Global system prompt (prepend to every pass)

```
You are a senior video scriptwriter and editor for a voice-over-driven studio.
RULES: Write for the EAR. Spoken language, contractions allowed (English), one idea per sentence.
Mean sentence length {{sent_len_target}} words; hard max 25 (Arabic: 12-14 mean 8-12 for shorts).
Every beat has a producible visual. Prefer concrete nouns, named people, numbers with units.
Connect beats with BUT / THEREFORE, never "and then". No meta-commentary ("in this video we will").
NEVER invent facts, sources, quotes, or statistics. If unsure, write "UNVERIFIED:" before the claim and add it to sources[] with confidence: low.
BANNED: delve, tapestry, testament, realm, pivotal, meticulous, game-changer, seamless, robust, leverage, harness, unlock, journey,
"in today's fast-paced world", "let's dive in", "it's important to note", "in conclusion", "have you ever wondered", "imagine a world",
"not just X but Y" (max once per video), reflexive three-item lists, em dashes in VO, rhetorical-question chains.
Output ONLY the requested format. No preamble, no apology, no explanation.
```

### 16.1 Pass 0 - Brief

```
Turn this request into a brief. Ask nothing; fill sensible defaults and mark each default with "assumed".
REQUEST: {{raw_request}}
Return YAML: topic, audience (who, what they already know, where they watch), language, register (msa|gulf-white|gulf-dialect|en-explainer|en-doc|en-energetic|ad),
platform, format, runtime_s, aspect, tone (3 adjectives), single_promise (<=15 words), desired_viewer_action (one), constraints (taboos, legal, brand), tools_available.
Compute: word_budget = runtime_s/60 * wpm using wpm = {en: doc 135, explainer 155, energetic 170; ar-msa: 125, ar-white: 145, ad: 160}.
```

### 16.2 Pass 1 - Research (needs web tools)

```
Act as a research editor for a video titled by this promise: "{{single_promise}}". Topic: {{topic}}. Audience: {{audience}}.
Search the web and open pages (do not rely on snippets). Produce YAML:
facts: [ {id, claim, number_with_unit, date, named_person_or_place, source_url, source_type: primary|secondary, confidence: high|med|low} ]  # >=12 facts, >=8 distinct sources
surprising: [ids of 5 facts a smart viewer wouldn't know]
misconceptions: [ {belief, truth, fact_id} ]
villain_or_obstacle: one sentence
visualizable: [10 concrete things/places/processes that can be shown]
open_questions: [what you could not verify]
Rules: prefer primary sources; if two sources disagree, list both under conflicts[]. Quote nothing you did not read. No fact without a URL.
```

### 16.3 Pass 2 - Angle

```
Using this research YAML:
{{research_yaml}}
Propose 5 distinct angles for a {{format}} of {{runtime_s}} s. For each: working_title (<=60 chars), hook_line (<=15 words, concrete noun + number or action),
curiosity_gap (what the viewer must wait to learn), payoff (final reveal), thumbnail_concept, why_now, scores {novelty, stakes, visualizability, feasibility} each 1-10.
Then pick ONE (highest sum, tie -> visualizability) and justify in 2 sentences. Output YAML with `chosen:` key.
For each of the 5, also write 3 alternative hooks drawn from different types: outcome-first, contradiction/misconception, number-shock, in-medias-res, challenge-constraint.
```

### 16.4 Pass 3 - Outline (structure picker built in)

```
Create a beat sheet for a {{runtime_s}}-second {{format}} on the chosen angle:
{{chosen_angle}}
Structure: {{structure}}  (if blank choose: youtube-long->problem-stakes-mechanism-payoff; short->hook-turn-payoff-loop; ad->UGC hook-problem-demo-proof-cta; doc->cold-open+chapters).
Return YAML list of beats: id, section, function(tease|context|conflict|consequence|reveal|callback|cta), seconds, pct_of_runtime, one_line_content, transition_in (but|therefore|so|meanwhile), fact_ids[], loop_open|loop_close.
Constraints: pct sums to 100 (+-1); hook <= 15 s (<=3 s for shorts); >=60% of transitions are but/therefore; at least one new question/twist every 30-45 s (long-form);
re-engagement beat by 3:00 and ~6:00 on videos >6 min; <=3 loops open at once; biggest payoff at 85-95% of runtime; ending <= 10-15 s with no recap.
Also output loops[] ledger and a one-sentence thesis.
```

### 16.5 Pass 4 - Draft (run per section, 3-6 beats at a time)

```
Write beats {{beat_ids}} of the script in the schema below. Persona/voice: {{persona}}. Language/register: {{language}}/{{register}}.
Word budget for these beats: {{section_word_budget}} (+-8%). Per beat max {{max_words_per_beat}} words (45 long-form, 20 short).
For each beat produce: vo, est_words, est_duration_s (= words / (wpm/60) + 0.4), visual {desc, tool: ai_video|ai_image_motion|remotion|blender|stock|screen_capture, prompt (subject, setting, camera, lighting, style tokens), shot{type,camera,duration_s}},
on_screen_text[] (every number spoken must also appear), sfx[], music{cue,level_db}, transition_out, loop_open|loop_close, sources[] (fact ids), confidence.
Rules: the VO must NOT narrate what the picture already shows; visual must add, contrast or prove. Use only facts from the research YAML. Each beat ends with either a new question or a consequence leading to the next beat.
Context so far (previous beats, for continuity and callbacks): {{previous_beats_yaml}}
Outline for these beats: {{outline_slice}}
Output YAML only.
```

### 16.6 Pass 5 - Punch-up

```
You are a ruthless script editor. Edit this script YAML without changing facts:
{{script_yaml}}
Tasks, in order: (1) cut 15-20% of VO words without losing information; (2) replace every abstraction with a concrete image, number, or named thing;
(3) rewrite any two consecutive beats joined by "and then" as but/therefore; (4) vary rhythm: each paragraph needs one sentence <=6 words and one >=14; (5) make the first sentence <=15 words with a concrete noun and a number or action;
(6) ensure each section ends with a pull-forward; (7) remove banned phrases and AI tells (list in system prompt); (8) keep the persona voice consistent.
Return the full revised YAML plus `changelog:` (beat id -> what changed, max 12 words each). Do not add new facts.
```

### 16.7 Pass 6 - Read-aloud / TTS prep

```
Act as a narrator preparing to record. For each beat: flag sentences >20 words, tongue-twisters, ambiguous homographs, hard-to-say numbers/acronyms, awkward plosive/sibilant clusters, and places where a breath is impossible. Rewrite only flagged sentences.
English TTS: write numbers/dates/symbols as words; spell acronyms as letters with hyphens where letter-by-letter (S-E-C); add `pause_ms` after beats where drama needs it.
Arabic TTS: keep `vo` undiacritized; add `vo_tashkeel` ONLY for ambiguous words, names, and words in `known_mispronunciations`; write numbers as words; replace "د." forms per voice docs; no mixing of dialects inside one sentence; add `pronunciation_overrides: {surface: respelling}`.
Return YAML with, per beat: vo (final), vo_tashkeel (optional), pause_ms, notes.
```

### 16.8 Pass 7 - Fact-check (separate session, web tools)

```
Verify every claim in this script against its cited source AND one independent source. Open pages; do not rely on memory.
{{claims_yaml}}
Return YAML: [ {claim_id, verdict: supported|partly|unsupported|unverifiable, quote_from_source (<=25 words), url, independent_url, corrected_wording, severity: block|fix|note} ].
Block on any unsupported number, date, name, causal claim, or superlative ("first", "biggest", "only"). If a claim rests on one secondary source, propose "reportedly" phrasing. List anything you could not open.
```

### 16.9 Pass 8 - QA critic (separate model, score blind)

```
You are a skeptical YouTube retention editor. Score this script on each criterion 1-10 with a 1-sentence reason citing the beat id:
hook_strength (20%), clarity (12%), specificity (12%), pacing (15%), visual_ability (13%), emotional_arc (13%), ending_cta (7%), naturalness_ai_tells (8%).
Anchors: 10 = concrete promise+proof+stakes in <=15 s; 6 = interesting but generic. Be harsh; most drafts score 5-7.
Then: weighted_total, pass (>=7.5 and hook >=8 and no criterion <6), the 3 weakest beats with a line-level rewrite each, and 10 alternative hooks across types if hook <8. Quote the 5 lines that sound most AI-generated.
SCRIPT: {{script_yaml}}
```

### 16.10 Pass 9 - Storyboard / shot list

```
Convert this final script into a shot list. For each beat: split VO >6 s into 2-3 shots (wide -> medium -> close, vary subject and angle; no two consecutive shots with identical framing).
Choose tool by rule: real-world proof -> stock/screen_capture; cinematic/impossible -> ai_video (3-8 s per generation); historical/illustrative -> ai_image_motion; data/diagram/text -> remotion; mechanism/3D -> blender.
Emit: shot_id, beat_id, start_s, duration_s (from measured audio), tool, prompt (subject, setting, camera move, lens, lighting, style_tokens "{{style_tokens}}", aspect), negative_prompt, first_frame_prompt (for approval), on_screen_text, sfx, transition.
Flag shots where AI video is risky (faces, hands, readable text) and replace with overlay or cutaway.
```

### 16.11 Arabic variants (swap in for passes 4-6 when language = ar)

```
اكتب النص الصوتي للمشاهد {{beat_ids}} بالمستوى اللغوي: {{register}} (فصحى مبسّطة | لغة بيضاء خليجية | لهجة).
القواعد: جمل قصيرة (٨-١٢ كلمة للشورتس، ١٠-١٤ للوثائقي)، فكرة واحدة في الجملة، الكلمة المهمة في آخر الجملة، لا تخلط لهجتين في جملة واحدة.
اربط المشاهد بـ «لكن» و«لذلك» (أو «بس» و«عشان كذا» في اللغة البيضاء) لا بـ «ثم» المتكررة.
ممنوع: «في عالم اليوم سريع التطور»، «لا شك أن»، «من الجدير بالذكر»، «في الختام»، «هل تعلم أن»، «رحلة»، والترجمة الحرفية من الإنجليزية.
الأرقام تُكتب بالحروف. لا تضف تشكيلًا في vo؛ ضعه في vo_tashkeel للكلمات الملتبسة والأعلام فقط.
أخرج YAML بنفس المخطط: vo, vo_tashkeel(اختياري), est_duration_s (≈ عدد الكلمات ÷ ٢٫٤ للبيضاء أو ÷ ٢٫١ للفصحى + ٠٫٤), visual, on_screen_text (بأرقام عربية أو غربية حسب الاتفاق), sfx, music, sources.
```

### 16.12 Tested lint (T) - banned phrases, long sentences, em dash density, uniform rhythm

Saved as scratch tool; ran on a planted-tells sample and on all five worked examples [T·V2·python3 + PyYAML 6.0.3, 2026-12]. It flags clusters, never proves AI authorship (see 14.5). Copy to `video-studio/tools/` when promoted.

```python
#!/usr/bin/env python3
"""Usage: ailint.py script.yaml|beats.txt [en|ar]  -> prints (beat, rule, detail) + word count / est. seconds @155 WPM"""
import re, sys, statistics
BAN = [r"\bdelve\w*", r"\btapestry\b", r"\btestament\b", r"\bin today'?s (fast[- ]paced|digital) world\b",
 r"\blet'?s (dive|unpack)\b", r"\bit'?s (important|worth) to note\b", r"\bin conclusion\b", r"\bat the end of the day\b",
 r"\b(game[- ]changer|seamless(ly)?|robust|leverage[ds]?|harness(es|ed|ing)?|unlock(s|ed|ing)?)\b",
 r"\bnot (just|only|merely)\b.{0,60}\bbut\b", r"\bhave you ever wondered\b", r"\bimagine a world\b",
 r"\b(ever-evolving|rapidly evolving) landscape\b", r"\bjourney\b", r"\brealm\b", r"\bpivotal\b", r"\bmeticulous(ly)?\b"]
BAN_AR = [r"في عالم اليوم", r"لا شك أن", r"من الجدير بالذكر", r"في الختام", r"هل تعلم أن", r"رحلة"]
def words(t): return re.findall(r"[\w']+", t, flags=re.U)
def lint(beats, lang="en", wpm=155):
    out=[]; allv=" ".join(beats)
    for i,b in enumerate(beats,1):
        for pat in (BAN if lang=="en" else BAN_AR):
            for m in re.finditer(pat,b,flags=re.I|re.U): out.append((i,"BAN",m.group(0)))
        for s in [s for s in re.split(r"[.!?؟]+",b) if s.strip()]:
            if len(words(s))>25: out.append((i,"LONG_SENTENCE",len(words(s))))
        if len(words(b))>45: out.append((i,"BEAT_TOO_LONG",len(words(b))))
    n=len(words(allv)); em=allv.count("—")
    if n and em/n*150>1: out.append((0,"EM_DASH_DENSITY",round(em/n*150,2)))
    sl=[len(words(s)) for s in re.split(r"[.!?؟]+",allv) if s.strip()]
    if len(sl)>5 and statistics.pstdev(sl)<4: out.append((0,"UNIFORM_RHYTHM",round(statistics.pstdev(sl),2)))
    tri=len(re.findall(r"\w+, \w+,? and \w+",allv))
    if n and tri/n*200>1: out.append((0,"TRICOLON_DENSITY",tri))
    return out, n, round(n/wpm*60,1)
if __name__=="__main__":
    f=sys.argv[1]; lang=sys.argv[2] if len(sys.argv)>2 else "en"
    if f.endswith((".yaml",".yml")):
        import yaml; d=yaml.safe_load(open(f,encoding="utf-8")); beats=[b["vo"] for b in d["beats"]]
    else: beats=[l.strip() for l in open(f,encoding="utf-8") if l.strip()]
    issues,n,sec=lint(beats,lang)
    for i in issues: print(i)
    print(f"words={n} est_seconds@155wpm={sec}")
```

Test result: planted sample ("In today's fast-paced world, we delve into a tapestry... not just a tool, but a revolution") produced BAN x4, EM_DASH_DENSITY 4.84, TRICOLON_DENSITY 1. Worked examples: Examples 2, 4, 5 clean; Examples 1 and 3 (Arabic) flagged only UNIFORM_RHYTHM (pstdev 3.91 / 3.88, borderline, since short Arabic ellipsis-split lines are similar in length; accepted, fix by merging two lines or adding one 3-word sentence if QA agrees).

Pipeline gating (director): (1) after Pass 3 run the structure validator (pct sum, but/therefore ratio >=60%, loops closed); (2) after Pass 5 run `ailint.py` until zero BAN; (3) after Pass 6 render TTS, write `audio.measured_s`, recompute totals, accept if within +-5% of target; (4) Pass 7 `severity: block` items must be zero; (5) Pass 8 pass criteria met, <=3 loops; (6) human approval on hook + title/thumbnail concept before any paid video generation.



## 17. Five complete worked scripts (machine-readable beat format)

All five parse as YAML (PyYAML 6.0.3) and were run through the lint in 16.12 [T]. **Facts in these examples are demonstrations of the format, not verified claims**: each carries `sources[]` with `status: pending`/`confidence`, and Pass 7 must clear them before production (the Mikimoto, Shaybah, Bose and fleet-size figures in particular are [K]). Durations are estimates at the stated WPM; replace with `audio.measured_s` after TTS.

### 17.1 Example 1 - 45 s Arabic short (Gulf white language), loop ending

Design notes: hook = contradiction + scale (أكبر من فرنسا / ولا مدينة) in 12 words; number appears on screen as Arabic-Indic digits with the spoken number written in words for TTS; one turn ("بس تحت هالرمل كان فيه سر") closes the loop opened by the hook; last line re-enters the first line for loop viewing; no CTA. Register: MSA nouns, Najdi-flavoured connectors (بس، فيه، هالرمل), no second dialect. [E5·V2 design; facts K]

```yaml
meta:
  id: rub-al-khali-45s
  language: ar
  register: gulf-white          # MSA nouns/verbs, Najdi-flavoured connectors; no second dialect
  format: short
  aspect: "9:16"
  target_runtime_s: 45
  wpm_target: 144               # ~2.4 words/s, recalibrate after first 3 beats of TTS
  word_budget: 100
  tts: {engine: elevenlabs-v3, voice: "TBD native Saudi male", speed: 1.0, normalization: auto, language_code: ar}
  captions: {burn_in: true, font: "IBM Plex Sans Arabic", max_words_per_caption: 4}
sources:
  - {id: s1, claim: "Rub' al Khali ~650,000 km2, largest continuous sand desert", confidence: low, status: pending}
  - {id: s2, claim: "Shaybah field started production late 1990s", confidence: low, status: pending}
  - {id: s3, claim: "Shaybah access road ~640 km", confidence: low, status: pending}
loops:
  - {id: L1, opened: b01, question: "why does nobody live there / what's under it", closed: b04}
beats:
  - id: b01
    section: hook
    vo: "فيه صحراء في السعودية أكبر من فرنسا كلها… وما فيها ولا مدينة."
    vo_tashkeel: "فِيهْ صَحْرَاءْ فِي السُّعُودِيَّة أَكْبَرْ مِنْ فَرَنْسَا كُلِّهَا… وَمَا فِيهَا وَلَا مَدِينَة."
    est_duration_s: 4.5
    visual: {tool: ai_video, desc: "slow drone push over endless red dunes, no structures, golden hour", shot: {camera: forward-glide, duration_s: 4.5}}
    on_screen_text: [{text: "أكبر من فرنسا", at_s: 1.2, style: big-pop-ar}]
    sfx: [{name: wind-low, at_s: 0}]
    music: {cue: "sparse oud + sub drone in", level_db: -24}
    loop_open: L1
  - id: b02
    section: setup
    vo: "اسمها الربع الخالي. حوالي ست مئة وخمسين ألف كيلومتر مربع… رمل، وبس."
    est_duration_s: 6.0
    visual: {tool: remotion, desc: "map of Arabia, Rub' al Khali polygon fills; France silhouette overlaid at scale, polygon larger", props: {overlay: france, label_ar: "٦٥٠ ألف كم²"}}
    on_screen_text: [{text: "٦٥٠,٠٠٠ كم²", at_s: 2.5, style: number-pop}]
    sources: [s1]
  - id: b03
    section: escalation
    vo: "والحرارة فيها توصل فوق الخمسين في الصيف… والمطر؟ مرة بالسنين. وإذا تعطّلت سيارتك هنا… ما أحد يسمعك."
    est_duration_s: 8.5
    visual: {tool: ai_video, desc: "heat shimmer over dune crest, thermometer-style overlay rising", shot: {camera: static-macro, duration_s: 8.5}}
    on_screen_text: [{text: "+٥٠°", at_s: 1.5, style: number-pop}]
  - id: b04
    section: turn
    vo: "بس تحت هالرمل كان فيه سر. في آخر التسعينات بدأ الإنتاج من حقل الشيبة… في قلب هالفراغ."
    est_duration_s: 7.0
    visual: {tool: ai_image_motion, desc: "cutaway: cross-section of sand over dark oil reservoir, glowing seam, slow zoom", style_tokens: "flat cinematic, teal-amber"}
    music: {cue: "swell + hit on 'سر'", level_db: -20}
    loop_close: L1
    sources: [s2]
  - id: b05
    section: escalation
    vo: "والمشكلة؟ ما فيه طريق. فبنوا طريق طوله حوالي ست مئة وأربعين كيلومتر… وسط الكثبان."
    est_duration_s: 7.0
    visual: {tool: remotion, desc: "single line draws across dune map from highway to field, km counter ticks up", props: {counter_to: 640}}
    on_screen_text: [{text: "٦٤٠ كم", at_s: 4.0, style: number-pop}]
    sources: [s3]
  - id: b06
    section: payoff
    vo: "يعني أكبر صحراء رملية متصلة في العالم… صارت من أهم نقاط الطاقة على الخريطة."
    est_duration_s: 6.0
    visual: {tool: ai_video, desc: "night aerial: lone lit facility glowing in the dark sea of dunes", shot: {camera: orbit, duration_s: 6}}
  - id: b07
    section: outro
    vo: "وكل هذا… في صحراء ما فيها ولا مدينة."
    est_duration_s: 3.5
    visual: {tool: ai_video, desc: "same opening drone shot reversed, dunes only", shot: {camera: reverse-glide, duration_s: 3.5}}
    note: "last line grammatically re-enters b01 for loop viewing; no CTA (shorts: retention > CTA)"
```

### 17.2 Example 2 - 60 s English short (explainer, energetic)

Design notes: hook states a contradiction in 15 words, second beat gives the number (a quarter pressure, ~1,000 lb), then a but-turn (three layers), mechanism in 3 beats, a second-job twist, and a closing line that echoes the hook. 167 words ~ 60.7 s at 165 WPM. [E5·V2 design; facts need Pass 7]

```yaml
meta:
  id: window-hole-60s
  language: en
  register: energetic
  format: short
  aspect: "9:16"
  target_runtime_s: 60
  wpm_target: 165
  word_budget: 160
  tts: {engine: elevenlabs, voice: TBD, speed: 1.0}
sources:
  - {id: s1, claim: "cruise-altitude outside pressure ~1/4 of sea level; cabin held at 6-8k ft equivalent", confidence: medium, status: pending}
  - {id: s2, claim: "bleed hole in middle pane: pressure equalization, fail-safe, fog/frost drain", confidence: medium, status: pending}
beats:
  - id: b01
    section: hook
    vo: "That tiny hole in your airplane window is not a mistake. It's a safety system."
    est_duration_s: 4.5
    visual: {tool: stock_or_ai_video, desc: "extreme macro of airplane window, finger points to pin-sized hole, clouds behind"}
    on_screen_text: [{text: "NOT A MISTAKE", at_s: 2.0, style: stamp}]
  - id: b02
    section: setup
    vo: "At cruising altitude, the air outside is about a quarter of the pressure inside the cabin. So every window is being pushed outward with roughly a thousand pounds of force."
    est_duration_s: 10.5
    visual: {tool: remotion, desc: "cutaway diagram: cabin vs outside, arrows pushing on window, force counter", props: {counter_to: 1000, unit: lb}}
    sources: [s1]
  - id: b03
    section: turn
    vo: "So each window is really three layers. An outer pane. A middle pane. And a plastic shield that you can touch."
    est_duration_s: 8.0
    visual: {tool: remotion, desc: "exploded view slides apart into three labeled layers, one beat per layer"}
  - id: b04
    section: escalation
    vo: "Here's the trick. The hole sits in the middle pane. It lets cabin air leak into the gap behind the outer pane."
    est_duration_s: 8.5
    visual: {tool: remotion, desc: "tiny particles flow through the hole into the gap, highlighted in orange"}
    sources: [s2]
  - id: b05
    section: escalation
    vo: "So the outer pane carries the entire load, on purpose. If it ever cracks, the middle pane is already in place to take over."
    est_duration_s: 8.5
    visual: {tool: remotion, desc: "outer pane glows blue under load; a crack animates; middle pane glows green and holds"}
  - id: b06
    section: turn
    vo: "And the hole does a second job. It drains moisture so your window doesn't fog or frost between the panes."
    est_duration_s: 7.5
    visual: {tool: ai_video, desc: "close-up of window frosting at edges while center stays clear, time-lapse"}
  - id: b07
    section: payoff
    vo: "Three layers. One tiny hole. Designed so a single broken window never becomes an emergency."
    est_duration_s: 6.0
    visual: {tool: remotion, desc: "the three layers snap together; green check overlay"}
  - id: b08
    section: outro
    vo: "That hole isn't a flaw. It's the reason your window is a fail-safe, not a single point of failure."
    est_duration_s: 6.0
    visual: {tool: stock_or_ai_video, desc: "back to opening macro; camera pulls out to reveal sleeping passengers"}
    note: "final line echoes b01 for loop viewing"
```

### 17.3 Example 3 - 8-min Arabic documentary-style (MSA): first 90 s written in full + outline

Design notes: cold open is a scene (Al Jazeera rule: enrich the image, don't describe it), then a scale number, then the *turn* ("لا بسبب حرب... بل بسبب لؤلؤة")—Parker/Stone but-structure—then the setup, a four-station promise, and a second loop (why did price collapse if cultured pearls are real?). Narration kept calm: 166 words for ~88 s of beats including pauses (~1.9 words/s, below the 2.1 planning rate on purpose, because of image-led beats). The outline shows chapter windows, a re-hook at each chapter end, closing of both loops in chapter 4, callback in chapter 5, and no recap. [E5·V2 design; Gulf pearling facts K, verify with historical sources]

```yaml
meta:
  id: pearl-collapse-8min
  title_ar: "اللؤلؤة التي أسقطت اقتصاد الخليج"
  language: ar
  register: msa-doc-calm        # simple MSA syntax, short sentences; Gulf terms kept (النوخذة، الطواش، الغوص)
  format: youtube-long
  aspect: "16:9"
  target_runtime_s: 480
  wpm_target: 126               # ~2.1 words/s MSA calm doc; recalibrate on measured TTS
  word_budget: 1000
  structure: cold-open + 4 chapters (each = mini ABT) + callback
  tts: {engine: TBD-A/B-test, voice: "MSA male, calm", speed: 1.0}
sources:
  - {id: s1, claim: "Gulf pearl fleet c.1907 ~4,500 boats, >70,000 men", confidence: low, status: pending, hint: "Lorimer Gazetteer 1908"}
  - {id: s2, claim: "diver tools: nose clip (فطام) of turtle shell/bone, stone weight, basket", confidence: medium, status: pending}
  - {id: s3, claim: "Mikimoto cultured pearls: first 1893; round pearls commercial ~1916", confidence: low, status: pending}
  - {id: s4, claim: "Bahrain oil discovery 1932; Great Depression 1929", confidence: medium, status: pending}
loops:
  - {id: L1, opened: b04, question: "how did a Japanese pearl end Gulf pearling?", closed: ch4}
  - {id: L2, opened: b07, question: "if cultured pearls are the same, why did price collapse?", closed: ch4}
beats_full_first_90s:
  - id: b01
    section: cold_open
    vo: "في صيف سنة ألف وتسعمئة وسبعة، وقف غوّاص بحريني على حافة قارب خشبي. وضع على أنفه قطعة صغيرة من عظم السلحفاة. وربط حجرًا بقدمه. ثم قفز."
    vo_tashkeel: "فِي صَيْفِ سَنَةِ أَلْفٍ وَتِسْعِمِئَةٍ وَسَبْعَة، وَقَفَ غَوَّاصٌ بَحْرَيْنِيٌّ عَلَى حَافَّةِ قَارِبٍ خَشَبِيّ. وَضَعَ عَلَى أَنْفِهِ قِطْعَةً صَغِيرَةً مِنْ عَظْمِ السُّلَحْفَاة. وَرَبَطَ حَجَرًا بِقَدَمِهِ. ثُمَّ قَفَز."
    est_duration_s: 11.5
    visual: {tool: ai_video, desc: "period-accurate wooden boom at dawn, weathered diver, nose clip close-up, rope tied to ankle, jump (back view)", style_tokens: "desaturated sepia-teal, 35mm grain, handheld", shot: {duration_s: 11.5, cuts: 3}}
    sfx: [{name: "waves, creaking wood, rope", at_s: 0}]
    music: {cue: "solo oud, sparse, -26 dB", level_db: -26}
    sources: [s2]
  - id: b02
    section: cold_open
    vo: "ثلاثون ثانية في العتمة. ربما دقيقتان. يجمع المحار بيديه. ثم يشدّ الحبل، فيسحبه رفيقه إلى السطح. ثم يعيد الكرّة… عشرات المرات في اليوم."
    est_duration_s: 11.0
    visual: {tool: ai_video, desc: "underwater murk, hands scooping oysters into basket, rope pulled taut, bubbles ascend; cut to hands hauling rope"}
    on_screen_text: [{text: "٣٠ ثانية – دقيقتان", at_s: 1.0, style: lower-third-ar}]
    sfx: [{name: "muffled underwater, heartbeat", at_s: 0}]
  - id: b03
    section: cold_open
    vo: "في ذلك العام، كان في الخليج نحو أربعة آلاف وخمسمئة قارب. وعلى متنها أكثر من سبعين ألف رجل، يفعلون الشيء نفسه."
    est_duration_s: 10.0
    visual: {tool: remotion, desc: "map of Gulf coast; hundreds of small boat dots populate; counter 4,500 boats / 70,000 men", props: {counter_boats: 4500, counter_men: 70000}}
    on_screen_text: [{text: "٤٥٠٠ قارب", at_s: 2}, {text: "+٧٠٬٠٠٠ رجل", at_s: 6}]
    sources: [s1]
  - id: b04
    section: hook_turn
    vo: "وبعد ثلاثين سنة، كاد كل هذا يختفي. لا بسبب حرب. ولا بسبب كارثة طبيعية. بل بسبب لؤلؤة… صنعها رجل في اليابان."
    est_duration_s: 11.5
    visual: {tool: ai_image_motion, desc: "boats dissolve into empty harbour; final shot: a single round white pearl on dark velvet, slow push-in"}
    music: {cue: "drone swell, hit on 'لؤلؤة'", level_db: -20}
    loop_open: L1
  - id: b05
    section: setup
    vo: "لكي نفهم كيف حدث ذلك، علينا أن نعرف أولًا ماذا كانت تعني هذه اللؤلؤة. لم تكن زينة فقط. كانت المال، وكانت العمل. وكانت الدَّيْن الذي يربط الغوّاص بالنوخذة طوال عمره."
    est_duration_s: 17.0
    visual: {tool: ai_image_motion, desc: "three-panel slow reveal: pearl merchant's scale and cloth; ledger book with debts; nawkhatha (captain) at the stern", style_tokens: "same as b01"}
    on_screen_text: [{text: "اللؤلؤ = مال · عمل · دَيْن", at_s: 8, style: kinetic-ar}]
  - id: b06
    section: promise
    vo: "في هذه الحلقة، سنتبع اللؤلؤة في أربع محطات. القاع. ثم السوق. ثم المختبر الياباني. ثم لحظة الانهيار."
    est_duration_s: 13.0
    visual: {tool: remotion, desc: "four-station horizontal route line with icons (shell, scales, flask, falling chart) lighting in sequence", props: {stations: [القاع, السوق, المختبر, الانهيار]}}
  - id: b07
    section: re_hook
    vo: "لكن قبل أن نبدأ، اسأل نفسك سؤالًا واحدًا. إذا كانت اللؤلؤة المزروعة حقيقية مثل الطبيعية… فلماذا انهار السعر كله؟"
    est_duration_s: 14.0
    visual: {tool: ai_image_motion, desc: "two pearls side by side, indistinguishable; price tag numbers falling off one"}
    music: {cue: "bed continues, silence 0.6 s before the question", level_db: -24}
    loop_open: L2
    note: "CLAIM: cultured pearls are real pearls (grown in oyster) - verify wording; difference = no natural nucleus formation by chance"
outline_remaining:
  - {ch: 1, title: "القاع", t: "1:30-3:00", beats: "a day on a boom: النهّام (singer), السيّب (rope-puller), the season (June-Sept), physical cost; BUT diver is in debt to nawkhatha, THEREFORE cannot leave", reveal: "advance-loan (سلفة) system", rehook: "end: 'والمشتري الذي ينتظرهم على الشاطئ لا يهتم بكل هذا.'"}
  - {ch: 2, title: "السوق", t: "3:00-4:30", beats: "الطواش grades pearls (size, shape, lustre); Bombay/Paris trade; price depends on a distant rich buyer; BUT prices rely on 'natural = rare' belief, THEREFORE any rival supply is lethal", rehook: "'وفي اليابان، كان رجل اسمه ميكيموتو يحاول شيئًا مجنونًا.'"}
  - {ch: 3, title: "المختبر", t: "4:30-6:00", beats: "Mikimoto: irritant nucleus inside oyster; first success 1893; round pearls scaled ~1916; skeptics (Paris jewelers) vs reveal; Remotion price-vs-supply chart", rehook: "'ثم جاءت سنة ألف وتسعمئة وتسع وعشرين.'"}
  - {ch: 4, title: "الانهيار", t: "6:00-7:20", beats: "Depression collapses luxury demand + cultured supply; prices fall; boats idle; debt remains; closes L1 and L2 (the market valued scarcity, not chemistry)", climax_line: "'لم تكن اللؤلؤة هي التي تغيّرت. تغيّر الشيء الوحيد الذي كان يمنحها قيمتها: الندرة.'"}
  - {ch: 5, title: "ما بعد البحر", t: "7:20-8:00", beats: "oil (Bahrain 1932) replaces pearl economy; callback to diver's nose clip in a museum case; final image: the same dive spot, a drilling platform; no recap; one-line forward hook", cta: "single soft CTA <=8 s"}
```

### 17.4 Example 4 - 30 s product ad (UGC: Hook -> Problem -> Demo -> Proof -> CTA)

Design notes: fictional product; every claim is flagged for substantiation; demo is written as a list of ACTIONS (guideline: demos are shot lists, not descriptions); product visible by ~8 s; 71 words ~ 27.5 s at 155 WPM plus pauses; three alternative hooks for A/B (produce 3-5 hook variants over one body). [E5·V3 per UGC guides]

```yaml
meta:
  id: hotbox-ugc-30s
  language: en
  register: ad-ugc
  format: ad
  aspect: "9:16"
  target_runtime_s: 30
  wpm_target: 160
  word_budget: 72
  framework: UGC Hook-Problem-Demo-Proof-CTA
  product: "FICTIONAL 'Hotbox Mini' self-heating lunch box (placeholder; replace brand + substantiate every claim)"
  legal: {claims_requiring_substantiation: [b03_still_steaming, b04_90_days], disclosure: "#ad if sponsored"}
beats:
  - id: b01
    section: hook
    vo: "Stop eating cold lunch at your desk."
    est_duration_s: 2.5
    visual: {tool: ugc_live_or_ai_avatar, desc: "creator holds up sad, congealed lunch; deadpan face, bright window light"}
    on_screen_text: [{text: "COLD LUNCH AGAIN?", at_s: 0.3, style: sticker}]
  - id: b02
    section: problem
    vo: "I used to microwave the same sad leftovers every day, and half the time the middle was still ice cold."
    est_duration_s: 5.5
    visual: {tool: ugc_live, desc: "quick cuts: office microwave queue, fork poking frozen center, grimace"}
    sfx: [{name: microwave-beep, at_s: 3.0}]
  - id: b03
    section: demo
    vo: "This is the Hotbox Mini. I pack it at seven a.m., press this button once, and at one o'clock... look. Still steaming."
    est_duration_s: 9.0
    visual: {tool: ugc_live, desc: "ACTIONS: lid open, food in, button press (close-up), time-lapse clock 7:00 to 1:00, lid lifted with steam visible"}
    on_screen_text: [{text: "7:00 AM -> 1:00 PM", at_s: 4.0, style: label}]
  - id: b04
    section: proof
    vo: "Ninety days in, it's survived my bag, my commute, and the dishwasher."
    est_duration_s: 5.0
    visual: {tool: ugc_live, desc: "bag toss, commute montage, dishwasher rack; star-rating screenshot overlay (only if real)"}
  - id: b05
    section: cta
    vo: "Link's below. Use code LUNCH15 for fifteen percent off."
    est_duration_s: 4.5
    visual: {tool: ugc_live, desc: "creator points down at link sticker; product in hand"}
    on_screen_text: [{text: "CODE: LUNCH15 - 15% OFF", at_s: 1.0, style: end-card}]
notes:
  hook_variants: ["Your lunch break shouldn't taste like leftovers.", "POV: your coworker's lunch smells better than yours.", "I stopped microwaving lunch. Here's why."]
  budget_check: "~66 words; product visible by 8 s (b03); single CTA"
```

### 17.5 Example 5 - 3-min animated explainer (Remotion-led)

Design notes: Problem -> Stakes -> Mechanism -> Twist (limits) -> Payoff -> Callback; the opening loop (how can anti-sound erase noise?) closes at b05 exactly when music drops out for the word "Silence"; the twist (why voices get through) opens a second loop that is closed by the passive/active split; consistent colour semantics (cyan = noise, magenta = anti-noise, white = silence) so the visuals teach without VO; Veritasium-style misconception is replaced by the intuitive-but-wrong idea "block it with foam". 374 words ~ 145 s at 155 WPM, ~162 s with beat pauses, ~170 s with end card. [E5·V2 design; facts need Pass 7]

```yaml
meta:
  id: anc-explainer-3min
  title: "How Noise-Cancelling Headphones Create Silence"
  language: en
  register: explainer          # warm, curious, contractions, mean sentence ~11 words
  format: explainer
  aspect: "16:9"
  target_runtime_s: 180
  wpm_target: 155
  word_budget: 400   # measured draft = 374 words; est 162 s + ~12 s breaths/end card; if TTS render < 170 s add ~40 words to b10-b12
  structure: Problem -> Stakes -> Mechanism -> Twist(limits) -> Payoff -> Callback
  style_tokens: "flat vector, deep navy bg #0B1B3A, cyan #19D3F3 = noise, magenta #FF4DA6 = anti-noise, white = silence; soft grain"
  tools_default: remotion
  tts: {engine: elevenlabs, voice: TBD, speed: 1.0}
sources:
  - {id: s1, claim: "ANC: mic -> inverted-phase signal -> speaker = destructive interference", confidence: high, status: pending}
  - {id: s2, claim: "works best on steady low-frequency noise; passive isolation handles highs", confidence: high, status: pending}
  - {id: s3, claim: "sound ~343 m/s = ~34 cm per ms", confidence: high, status: pending}
  - {id: s4, claim: "Bose conceived idea on a 1978 flight (anecdote)", confidence: low, status: pending}
  - {id: s5, claim: "WHO: ~1.1 billion young people at risk of hearing loss from unsafe listening", confidence: medium, status: pending}
  - {id: s6, claim: "typical airliner cabin noise ~80-85 dB", confidence: medium, status: pending}
loops:
  - {id: L1, opened: b01, question: "how can a sound that doesn't exist erase noise?", closed: b05}
  - {id: L2, opened: b08, question: "why do voices still get through?", closed: b09}
beats:
  - {id: b01, section: hook, vo: "Right now, headphones are playing a sound that isn't in any song. Not music. Anti-sound. A signal built to erase the noise around you before you hear it.", est_duration_s: 11, visual: {tool: remotion, desc: "cyan jagged waveform fills screen; magenta mirrored waveform slides in; both flatten to a white line", props: {wave: sine-mix}}, on_screen_text: [{text: "ANTI-SOUND", at_s: 4, style: kinetic}], loop_open: L1}
  - {id: b02, section: stakes, vo: "On a plane, engines hum at about eighty-five decibels for hours. So you crank the music to drown them out. And that habit is how hearing gets damaged.", est_duration_s: 11, visual: {tool: ai_image_motion, desc: "passenger in dim cabin, volume bar creeping up in corner; dB meter 85", style: tokens}, sources: [s6]}
  - {id: b03, section: stakes, vo: "The World Health Organization estimates over a billion young people risk hearing loss from unsafe listening. Quieter surroundings mean you can listen at lower volume.", est_duration_s: 11, visual: {tool: remotion, desc: "counter climbs to 1.1 billion with ear icon; caption source: WHO"}, sources: [s5]}
  - {id: b04, section: problem, vo: "You can't just block a deep rumble with foam. Low sounds are long waves, meters from peak to peak, and they slide through thin material. So engineers tried something stranger. Don't block the wave. Cancel it.", est_duration_s: 15, visual: {tool: remotion, desc: "long cyan wave passes through a foam wall unchanged; wall gets a red X; text: CANCEL IT"}, sources: [s2]}
  - {id: b05, section: mechanism, vo: "Sound is a pressure wave. Peaks of high pressure, valleys of low. Now add a second wave, the exact mirror image. Every peak meets a valley. Together, they flatten into a straight line. Silence.", est_duration_s: 15, visual: {tool: remotion, desc: "two sine waves overlay; sum drawn live below, goes flat; ear icon relaxes", props: {phase_deg: 180}}, sources: [s1], loop_close: L1, music: {cue: "all music drops out for 'Silence'", level_db: -40}}
  - {id: b06, section: mechanism, vo: "Inside each ear cup, a tiny microphone listens to the room. A chip flips that signal upside down. And a speaker plays the flipped version, millionths of a second later, right beside your ear.", est_duration_s: 15, visual: {tool: remotion, desc: "headphone cutaway: mic dot -> chip box (flip arrow) -> speaker; signal pulse travels along path", props: {path: [mic, chip, speaker]}}, sources: [s1]}
  - {id: b07, section: mechanism, vo: "Timing is everything. Sound travels about thirty-four centimeters every millisecond. If the anti-wave arrives late, it doesn't cancel anything. It adds noise. So the chip has to react in microseconds.", est_duration_s: 15, visual: {tool: remotion, desc: "stopwatch + ruler (34 cm per ms); late magenta wave shifted right -> sum gets bigger, flashes red; aligned -> flat green"}, sources: [s3]}
  - {id: b08, section: twist, vo: "But here's the catch. This works on steady, predictable sound, like engines, fans and air conditioners. A sudden clap, or a voice, changes too fast to predict. The headphones can't flip it in time.", est_duration_s: 15, visual: {tool: remotion, desc: "steady hum wave = fully cancelled; spiky speech wave passes through partly intact", props: {compare: [steady, spiky]}}, sources: [s2], loop_open: L2}
  - {id: b09, section: mechanism, vo: "So the work is split. Electronics erase the low hum. The ear cushions, plain foam and plastic, block the sharp, high sounds. Two completely different tricks, one quiet moment.", est_duration_s: 13, visual: {tool: remotion, desc: "frequency spectrum bar: left (low) painted magenta = ANC, right (high) painted white = cushions; overlap in middle", props: {split_hz: 1000}}, loop_close: L2, sources: [s2]}
  - {id: b10, section: mechanism, vo: "Better models use two microphones. One outside predicts the noise. One inside checks the result and corrects the error. Engineers call that hybrid.", est_duration_s: 11, visual: {tool: remotion, desc: "earcup cutaway with outer mic (feed-forward) and inner mic (feedback) loops animated, label HYBRID"}}
  - {id: b11, section: history, vo: "The idea is older than most gadgets. The story goes that engineer Amar Bose sketched a circuit on a flight in nineteen seventy-eight, annoyed by the roar.", est_duration_s: 11, visual: {tool: ai_image_motion, desc: "1970s airplane seat, napkin sketch of circuit with pen", style: tokens}, sources: [s4], note: "anecdote - label 'the story goes'; drop if fact-check fails"}
  - {id: b12, section: payoff, vo: "Which leads to the surprise. In a quieter bubble, you don't need to turn the volume up. Less volume, less strain on your ears. The silence isn't a luxury. It's protection.", est_duration_s: 13, visual: {tool: remotion, desc: "volume dial turns down while sound-quality bar stays; ear icon shows green shield"}}
  - {id: b13, section: outro, vo: "Silence isn't the absence of sound. It's sound, perfectly opposed.", est_duration_s: 6, visual: {tool: remotion, desc: "callback to b01 waveforms: cyan + magenta meet, flatten to white line, fade to end card"}, note: "callback; no recap, no 'thanks for watching'; end card 3 s with one next-video suggestion"}
notes:
  lint: "no em dashes in VO; contractions on; max 1 'But here's the catch' pivot"
```


## 18. Updated decision rules from the second pass

- If the first 7 s do not visibly deliver the thumbnail/title promise, move the strongest proof shot to second 0 (C-01-006).
- If the video is >6 min and no re-engagement beat exists at ~3:00 and ~6:00, add a twist, side story, or new stake there (C-01-004, C-01-005).
- If a hook is generic, run Kallaway's three steps: state the topic with one surprising fact, add a "But" line, then a contrary snapback (C-01-009).
- If the topic has a common misconception, open with it and make the viewer commit to the wrong answer first (C-01-011).
- If a script has no source list, it fails QA; publish a sources list or on-screen citations (Kurzgesagt sourcesheet; Al Daheeh end-of-episode sources) (C-01-012, C-01-021).
- If recording an Arabic VO with a human, have the writer present and dictate/read the script aloud (C-01-021, C-01-023).
- If the Arabic TTS engine mispronounces a word twice, add tashkeel/respelling for that word only; do not diacritize the whole script (C-01-017).
- If TTS duration differs from the plan by >5%, change words (not speed); speed sliders are not exact inverses (C-01-014).
- If ad hook rate is unknown, produce 3-5 hook variants over one body and let the platform decide (C-01-025).

## 19. Gaps and unverified (read before relying on this file)

1. **MrBeast handbook**: the PDF text was not read (Scribd/PDF Room copies exist, authenticity unconfirmed); numbers come from three summaries (Scrivner, DailyCMO, Chewning). Treat as E5 defaults.
2. **Kallaway**: only a third-party transcript summary was read; results (e.g. 8M views) are the creator's own claims.
3. **Galloway / Colin & Samir**: read edited compilation transcripts, not primary episodes; no Colin & Samir interview specifically about scripting was found. The vidIQ "Galloway viral formula" episode was not opened.
4. **Johnny Harris**: only podcast summaries (Perell "How I Write") were found; the Recapio page was closed (service ended 2026-12-01). **Lemmino**: nothing usable found. **Vox**: no primary source read. **Veritasium**: one Scientific American profile; TEDx talk not retrieved.
5. **Reddit** (r/NewTubers, r/PartneredYoutube, r/Screenwriting, r/copywriting, r/editors): searches returned no Reddit threads; no community evidence is included. This is a real hole in the brief.
6. **Arabic words-per-minute**: still no authoritative MSA-vs-Gulf figure; Aldholmi PDF could not be parsed by the fetch tool, so the ~4.5 syllables/s baseline comes from search-result text. All Arabic WPM values are derived defaults (K) and must be calibrated per voice.
7. **Thmanyah**: the blog page fetch returned HTTP 429; the audio-vs-visual writing advice is from search text. No Thmanyah documentary-narration analysis was found. **Al Daheeh**: language-register facts rely on one book review and one interview; the writers' workshop details are from a search summary; "Egyptian dialect" is the show's colour, not a guide for Gulf output.
8. **White language (اللغة البيضاء)** usage on Saudi YouTube: no empirical study found; the register decision rule is practitioner heuristic (E5).
9. **Habibi** preprint compares ElevenLabs v3 alpha (2026 preprint, authors' own model); engine versions have since changed (V3). Re-test engines before committing.
10. **Structures** (Pixar Story Spine, AIDA, PAS, 3-act percentages, ad percentages): from memory/convention [K] except Story Circle (fetched). Percentages in Section 4 are planning defaults, not measured optima.
11. **Retention numbers** (>=60% at 30 s, ~30% APV): vendor-sample (vidIQ) data; YouTube does not publish universal benchmarks. Use your own channel baseline.
12. **Fetched sources count**: 22 pages fetched in full or part this session (plus ~35 search result pages read as snippets). This is below the project's >=20 independent *fetched* sources only by a thin margin and several fetches were summaries; flagged honestly.
13. **Arabic TTS engines tested**: none (no TTS tool in this container). All TTS advice is from provider docs/papers, not listening tests. [T] status only for the lint script.
14. Worked-example facts (Rub' al Khali area/road, pearl fleet, Mikimoto dates, Bose anecdote, window pressure force, WHO figure) are [K] and flagged `pending` in `sources[]`.

## 20. Sources added in the second pass (fetched unless marked "snippet")

- MrBeast handbook summary (Scrivner): https://www.danielscrivner.com/how-to-succeed-in-mrbeast-production-summary/
- MrBeast handbook summary (DailyCMO): https://blog.dailycmo.net/mrbeast-employee-handbook/
- Hook frameworks (Kallaway transcript summary): https://sozai.app/transcript/create-hooks-better-than-99-percent-people/index.md
- Colin & Samir / creator panel compilation: https://thetranscriptdesk.substack.com/p/the-youtube-playbook-in-37-minutes
- Paddy Galloway edited transcript: https://thetranscriptdesk.substack.com/p/the-new-rules-of-youtube-2025-edited
- Kurzgesagt process page: https://kurzgesagt.org/youtube/
- Scientific American on Derek Muller: https://www.scientificamerican.com/article/how-youtube-star-derek-muller-of-veritasium-is-challenging-scientific/
- vidIQ retention benchmarks: https://vidiq.com/blog/post/increase-audience-retention-youtube/
- StudioBinder YouTube script format: https://studiobinder.com/blog/script-writing-on-youtube
- StudioBinder Story Circle: https://studiobinder.com/blog/dan-harmon-story-circle
- Typecast WPM and measured TTS example: https://typecast.ai/learn/words-per-minute-voice-over-script-length/
- UGC script structure: https://runneth.com/blog/how-to-write-ugc-ad-scripts
- Reuters Institute on AI prose markers: https://reutersinstitute.politics.ox.ac.uk/news/how-ai-generated-prose-diverges-human-writing-and-why-it-matters
- Sestek/Knovvu Arabic TTS best practices: https://docs.sestek.com/docs/arabic-voices-best-practices
- Microsoft Azure Arabic diacritic prediction: https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/azure-ai-voices-in-arabic-improved-pronunciation/4360306
- ElevenLabs numbers/normalization help: https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/why-are-numbers-dates-symbols-and-acronyms-not-properly-pronounced-or-spoken-in-the-correct-language
- Habibi (arXiv 2601.13802): https://arxiv.org/html/2601.13802v2
- Al Daheeh interview (e3lam): https://www.e3lam.com/708581/
- Al Daheeh (Al Bayan): https://www.albayan.ae/news/uae/dubai/1000397
- Al Daheeh book review (Shorouk): https://www.shorouknews.com/news/view.aspx?cdate=26112021&id=ed5a2a0e-ec5e-416c-a1e9-648e37dabb40
- Al Jazeera Institute, documentary voice-over: https://institute.aljazeera.net/ar/ajr/article/449
- Thmanyah blog "الصوت في مواجهة الصورة" (snippet only, fetch 429): https://thmanyah.com/post/1753_1jhggnmybp
- Leiden thesis on white language, Qassim (snippet): https://scholarlypublications.universiteitleiden.nl/access/item%3A3570492/view
- Aldholmi et al. Interspeech 2021 (PDF unreadable via fetch; snippet): https://faculty.ksu.edu.sa/sites/default/files/aldholmi_etal21_interspeech.pdf
- Scribd/PDF Room copies of the MrBeast PDF (seen in search, NOT read): https://www.scribd.com/document/771653234/How-to-Succeed-in-MrBeast-Production-PDF-Room-1
- Johnny Harris on Perell "How I Write" (snippet): https://castbox.fm/episode/Johnny-Harris%3A-Master-Storytelling-on-YouTube-|-How-I-Write-id5563709-id787324282
