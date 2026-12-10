---
name: video-scriptwriting
description: Write, rewrite, lint or time a video script (VO + visuals) in Arabic or English — YouTube explainers, documentaries, shorts/reels, ads, cartoon episodes. Use when a brief needs to become script.yaml, when a script needs a hook, timing, AI-tell cleanup, or QA scoring before production.
---

# Video Scriptwriting (VO-first, machine-readable)

> **Paths:** every path in this skill is relative to the framework root (the folder that holds `AGENTS.md`; this file is at `skills/<name>/SKILL.md` there; if you reached it through a symlink or plugin cache, resolve it with `realpath` first). Project files live in the user's workspace under `projects/<slug>/`.

> Evidence tags follow `00-methodology/RESEARCH-METHOD.md`. Rules = T/E1–E4; Defaults = E5; `UNVERIFIED` = K.
> Main evidence: `research/01-scriptwriting.md` (§ refs below).

## Scope
- IN: brief → angle → outline → `script.yaml` (beats), hooks, timing math, register choice (MSA / white / dialect), tashkeel for TTS, AI-tell lint, QA scoring, script → shot list handoff.
- OUT: retention packaging/thumbnails/titles → `packaging-retention`; shot design & lenses → `visual-direction`; TTS rendering & mix → `sound-design`; production routing → `studio-director`.

## Inputs → Outputs (contract)
- Inputs: `projects/<slug>/brief.yaml` (G0: topic, platform, language, dialect, runtime_s, tone, CTA, audience, sources).
- Outputs:
  - `projects/<slug>/script/angle.md` — 3 angles × (title, thumbnail concept, hook line), the chosen one marked.
  - `projects/<slug>/script/outline.yaml` — sections with % of runtime, loop ledger (opened at beat → closed at beat).
  - `projects/<slug>/script/script.yaml` — conforms to `templates/script.schema.yaml`. One object per beat: `id, role, vo, vo_direction, on_screen_text, visual, method_hint, music_cue, sfx, est_s, retention_device, sources[]`.
  - `projects/<slug>/script/qa.json` — rubric scores + line-level fixes.
  - `projects/<slug>/script/lint.txt` — output of `ailint.py`.

## Procedure (multi-pass; never one-shot) (→ 01§8, §11, §16)
1. **Intake.** Read brief. Missing fields → assume: English, YouTube explainer, 480 s, 155 WPM; write assumptions into `log.md`.
2. **Budget.** `word_budget = runtime_s / 60 × WPM` (table below). Arabic: plan with the Arabic column, then **calibrate** at step 8.
3. **Research pass** (separate subagent). ≥ 8 sources with URLs and confidence. Reject if fewer.
4. **Angle pass.** 3 angles; score novelty × visualizability × promise-deliverability; pick one. Hook line obeys the First-sentence rules.
5. **Outline pass.** Pick a structure (Decision rules). Validate: section % sum = 100 ± 2; every loop has a closing beat; ≤ 3 loops open at once; biggest payoff at 85–95 % of runtime.
6. **Draft** `script.yaml`. Validators: schema; total words within ± 5 % of budget; each beat ≤ 45 words; every factual beat has `sources[]`.
7. **Punch-up pass** (different subagent from the writer). Apply but/therefore rewrite, specificity pass, then `ailint.py` until **0 BAN** hits.
8. **Read-aloud / TTS pass.** Render each beat separately; measure with ffprobe; write `audio.measured_s`. For Arabic: render the first 3 beats, compute real words/s, re-budget the rest. Accept total within ± 5 % of target; overrun > 10 % → cut VO, else adjust visuals first.
9. **Fact-check pass** (separate agent). Each number/date/causal claim → primary source; secondary-only → soften ("reportedly" / "بحسب"); unverifiable → cut. `severity: block` items must be 0.
10. **QA pass.** Score with the rubric → `qa.json`. Fail → return failing criteria with line fixes; ≤ 3 loops, then escalate to the user.
11. **Gate G2.** Show the user: hook options, title/thumbnail concept, beat summary, total duration. No paid generation before approval.
12. **Handoff.** Script → shot list (§8.6): split beats > 6 s into 2–3 shots (wide → medium → close), assign `method_hint`, write on-screen text, SFX, music cue.

## Rules (MUST)
- VO is the spine: every VO line has a paired visual, or an explicit "VO over black/previous". The script is a table of beats, never prose. (→ 01§1 r1) [E4]
- First line makes the title/thumbnail promise concrete: promise + proof + stakes in ≤ 15 s (≤ 3 s for shorts). No greeting, channel name or "in this video". (→ 01§1 r4, §5.2, C-01-010) [E4]
- State the most interesting thing (outcome, contradiction, number) first, then rewind. (→ 01§1 r5) [E4]
- Connect beats with **but / therefore**, never "and then". Target ≥ 60 % of beat transitions as but/therefore. (→ 01§1 r7, §16.12) [E4]
- Show, don't tell. When VO says a number, the screen shows it; when VO says "huge", the visual shows a scale reference. Never "as you can see". Visuals add or contrast. (→ 01§1 r13) [E4]
- Fact-check every number, keeping its source URL in `sources[]`. (→ 01§1 r20, §8.5) [E4]
- Arabic timing is planned in syllables/s (MSA synthetic baseline ≈ 4.5 syl/s), since WPM is a poor unit for Arabic. Always calibrate on the real voice. (→ 01§3.2, C-01-016) [E1]
- Arabic TTS input: keep `vo` undiacritized and natural. Add tashkeel only to (a) ambiguous words, (b) names and loanwords, (c) words the engine misread in the test. Write numbers as words, split long numbers with breaks, use "،" and "." as pause controls. Keep a per-voice `pronunciation_overrides` dictionary. (→ 01§15.4) [E2·V3·2026-12]
- Do not mix dialects inside a sentence. Choose the register **before** choosing the TTS voice, then test that voice on 10 sentences in the register. (→ 01§15.3) [E2·V3]
- Never write Arabic text to be rendered *inside* AI-generated video. All on-screen Arabic is composited in code. (→ research/07, research/14) [T]
- `ailint.py` must report 0 BAN before QA. It flags clusters only and never proves AI authorship. (→ 01§16.12) [T]
- Payoff honesty: every promise in the hook is paid off. (→ 01§1 r8, r23) [E5 → enforced as policy]

## Defaults (tunable)
| Parameter | Default | Range | Why | Ref |
|---|---|---|---|---|
| EN WPM, calm doc | 140 | 130–145 | practitioner norms | 01§3.1 [E5] |
| EN WPM, explainer | 155 | 150–165 | | 01§3.1 [E5] |
| EN WPM, energetic/ads | 175 | 165–185 | | 01§3.1 [E5] |
| AR words/min, MSA doc | 125 | 120–145 | derived; **UNVERIFIED** until calibrated | 01§3.2 [K] |
| AR words/min, Gulf white explainer | 145 | 130–160 | **UNVERIFIED** | 01§3.2 [K] |
| AR words/min, dialect ads | 165 | 155–180 | **UNVERIFIED** | 01§3.2 [K] |
| AR vs EN word count for the same meaning | −20 % | −15…−25 % | **UNVERIFIED** | 01§3.2 [K] |
| Hook length | 10–15 s long-form; ≤ 3 s shorts | | | 01§5.4 [E5] |
| First sentence | ≤ 15 EN / ≤ 12 AR words, with a concrete noun + number or action | | | 01§5.2 [E5] |
| Sentence length | mean 10–14 EN (8–12 AR white, 10–14 AR MSA); hard max 25 | | vary short–long–short | 01§1 r10, §15.5 [E5] |
| New info / twist cadence | every 20–45 s (long-form) | | | 01§1 r6 [E5] |
| Re-hooks | end of each section; big ones at 25–35 % and 60–70 % | | typical drop zones | 01§5.5 [E5] |
| Mini-payoffs | every 60–90 s | | | 01§5.5 [E5] |
| Max open loops | 3 | | | 01§1 r8 [E5] |
| Specificity | ≥ 1 number or proper noun per 2 sentences (explainers) | | | 01§1 r9 [E5] |
| Static image max | 6 s, then add movement or a text change | | | 01§1 r12 [E5] |
| Shorts word budgets (EN 165 WPM) | 15 s ≈ 40, 30 s ≈ 80, 60 s ≈ 160 | | | 01§1 r14 [E5] |
| Ads | PAS / AIDA / Hook→Problem→Demo→CTA; one CTA; product by 30–40 % | | | 01§4.11 [E5] |
| Outro | ≤ 10–15 s: payoff → reframe → forward hook; no recap | | | 01§5.5 [E5] |
| TTS beat tail | measured + 0.2–0.4 s | | | 01§3.4 [E5] |
| QA pass | weighted ≥ 7.5, hook ≥ 8, no criterion < 6 | | my rubric, **UNVERIFIED** calibration | 01§8.4 [K] |

### Words per duration (plan here, then replace with the measured voice rate)
| Duration | EN 155 | EN 175 | AR MSA ≈125 | AR Gulf white ≈145 |
|---|---|---|---|---|
| 15 s | 39 | 44 | 31 | 36 |
| 30 s | 78 | 88 | 62 | 72 |
| 60 s | 155 | 175 | 125 | 145 |
| 90 s | 233 | 263 | 188 | 218 |
| 5 min | 775 | 875 | 625 | 725 |
| 10 min | 1550 | 1750 | 1250 | 1450 |

## Decision rules
- **Register (Arabic)** (→ 01§1 r17, §15.3):
  - documentary / history / religion / news → MSA with simple syntax;
  - explainer / edutainment → white language (MSA nouns and verbs, dialect connectors: بس، طيب، كذا، يعني);
  - Saudi ads and shorts → Najdi- or Hijazi-flavoured white language, never mixing in a second dialect;
  - character comedy → full dialect.
- **Structure picker** (→ 01§4):
  - explainer → Hook–Setup–Payoff with escalating "ladder" sections;
  - misconception topic → misconception-first (show the wrong belief, let the viewer agree, then dismantle it) (C-01-011);
  - story or documentary → cold open in medias res, then a three-act structure with a midpoint twist at ≈ 50 %;
  - short → 1 idea, 1 payoff, ≤ 3 setup beats, with a loop ending that connects to the first line;
  - ad → PAS for a pain-driven product, Hook→Problem→Demo→CTA for UGC.
- **Hook type** (→ 01§5.1): choose by what the topic has.
  - A result → outcome-first. A myth → contradiction. A surprising stat → number shock. A scene → in medias res. A product pain → direct problem in the viewer's own words.
  - "#N will surprise you" only when N is specific.
- **Visual method per beat** (→ 01§8.6; final routing by `studio-director`): factual → stock or screen capture; impossible or cinematic → AI video, 3–8 s per generation; historical → AI image + motion; data, diagram or text → Remotion; mechanism or 3D → Blender; recurring character → `cartoon-animation`.
- IF a 60 s stretch adds no new information, number, twist or visual change → rewrite or cut it. (→ 01§1 r6)
- IF measured TTS overruns > 10 % → cut VO words; IF ≤ 10 % → re-time visuals and keep the VO. (→ 01§1 r25)
- IF QA fails 3 times → stop and escalate to the user with the failing criteria. Do not keep looping.

## AI-tell lint (living list) (→ 01§8.3)
- **Banned (EN):**
  - Words: delve, tapestry, testament, realm, pivotal, journey, seamless, robust, leverage, harness, unlock, game-changer, meticulous.
  - Phrases: "in today's fast-paced world", "let's dive in / unpack", "it's important to note", "have you ever wondered", "imagine a world", "in conclusion", "at the end of the day", "ever-evolving landscape".
- **Banned (AR):** في عالم اليوم، لا شك أن، من الجدير بالذكر، في الختام، هل تعلم أن، رحلة، "عالم من…"، and stiff calques of English.
- **Rationed:**
  - "not just X but Y": ≤ 1 per video.
  - Em dash: ≤ 1 per 150 words.
  - Rhetorical question: ≤ 1 per section.
  - Tricolon: ≤ 1 per 200 words.
  - Sentence-length standard deviation: ≥ 4 words.
- **Then a critic prompt:** "Where does this sound written by an AI? Quote the lines." Do not use AI detectors; they produce false positives.

## QA rubric (score 1–10, weighted) (→ 01§8.4) [K — calibrate with 3 known-good and 3 known-bad scripts]
| Criterion | W | 10 = |
|---|---|---|
| Hook | 20 % | concrete promise + proof + stakes in ≤ 15 s, matching title/thumbnail |
| Pacing | 15 % | new info every 20–45 s, no dead 60 s |
| Visual-ability | 13 % | every beat producible and varied; shows rather than tells |
| Arc | 13 % | stakes escalate, payoff earned, callback lands |
| Clarity | 12 % | understood on first hearing |
| Specificity | 12 % | names, numbers and places in every beat |
| Naturalness | 8 % | read-aloud natural, AI-tell free |
| Ending/CTA | 7 % | strong payoff, one CTA, no cliff |

## Quality gate (before G2)
- [ ] `script.yaml` validates against `templates/script.schema.yaml`.
- [ ] `python3 tools/script/ailint.py script.yaml [en|ar]` → 0 BAN, 0 LONG_SENTENCE, 0 BEAT_TOO_LONG.
- [ ] Words within ± 5 % of the budget. After TTS, measured total within ± 5 % of `runtime_s`.
- [ ] but/therefore transitions ≥ 60 %; loop ledger fully closed; ≤ 3 loops open at once.
- [ ] Every factual beat has a source URL; fact-check `block` items = 0.
- [ ] `qa.json`: weighted ≥ 7.5, hook ≥ 8, min ≥ 6.
- [ ] Arabic: register declared in the brief; 10-sentence voice test logged; `pronunciation_overrides` saved.
- [ ] No beat asks AI video to render Arabic text.

## Failure modes → fixes
| Symptom | Cause | Fix |
|---|---|---|
| Retention cliff in the first 30 s | greeting or slow establishing shot under the hook | open with the payoff tease plus visual proof (01§5.3) |
| Mid-video sag at 25–35 % or 60–70 % | no re-hook | insert a question or twist and a format change (01§5.5) |
| "Sounds like ChatGPT" | tell clusters, uniform rhythm | run ailint, vary sentence lengths 4/18/9, use concrete nouns |
| Arabic TTS mispronounces words | ambiguous homographs, loanwords | selective tashkeel, Arabic-script respelling, overrides dictionary |
| Arabic VO overruns | budgeted with EN WPM | 3-beat calibration, then re-budget (01§3.2) |
| VO and visual say the same thing | "as you can see" writing | make the visual add contrast, a scale reference or a number |
| Ending drop-off | recap or "thanks for watching" | payoff → one-line reframe → forward hook, ≤ 10 s |
| Shot list unproducible | vague `visual` field | give each beat a subject, setting, camera and method_hint (01§8.6) |

## Tools & commands
- `python3 tools/script/ailint.py <script.yaml|beats.txt> [en|ar]` — tested [T·2026-12]; needs PyYAML for .yaml input.
- TTS duration: `ffprobe -v error -show_entries format=duration -of csv=p=0 beat_03.wav`
- Local TTS draft: `tools/audio/tts_local.py` (see `sound-design`).
- Five worked example scripts (2 Arabic, 3 English) with YAML: research/01 §17.
- Copy-paste pass prompts (research → angle → outline → draft → punch-up → fact-check → QA): research/01 §16.0–16.11.

## References
- research/01-scriptwriting.md: §0 claims, §1 the 25 rules, §3 timing, §4 structures, §5 hooks/retention, §7 Arabic, §8 LLM pipeline/QA, §11 agent procedure, §15 Arabic second pass, §16 prompts + lint, §17 examples.
- research/13-attention-retention-platforms.md (platform retention data).
- research/06-sound-music-voiceover.md (TTS engines, Arabic voices).
