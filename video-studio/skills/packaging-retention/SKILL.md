---
name: packaging-retention
description: Design and audit title/thumbnail packaging, hooks, retention structure, captions and platform specs (YouTube long-form, Shorts, TikTok, Reels, Snapchat, ads), including Arab-market timing and Arabic captions. Use before scripting (package-first), when reviewing a rough cut for retention risks, when preparing platform exports, or after release to read analytics.
---

# Packaging & Retention Engineering

> **Paths:** every path in this skill is relative to the framework root (the folder that holds `AGENTS.md`; this file is at `skills/<name>/SKILL.md` there; if you reached it through a symlink or plugin cache, resolve it with `realpath` first). Project files live in the user's workspace under `projects/<slug>/`.

> Evidence: `research/13-attention-retention-platforms.md` (claims C-13-001…030). Platform specs are **V3**: re-verify by 2027-03 before relying on numbers.

## Scope
- IN: package-first workflow (promise, titles, thumbnails), the timestamped retention checklist, captions/subtitles, platform export specs and safe zones, Arab-market release timing, and the post-release metric loop.
- OUT: sentence-level writing → `video-scriptwriting`; caption typography/fonts → `color-typography`; loudness and the mix itself → `sound-design`; file-level QC → `qc-review`.

## Inputs → Outputs
- Inputs: `brief.yaml` (audience, platform, register, promise), evidence assets, and the rough cut / export.
- Outputs:
  - `projects/<slug>/concept/package.yaml` — 12 titles, 6 thumbnail specs, scored pairs, top 3.
  - `qc/retention_audit.md` — checklist pass/fail with timecodes.
  - `deliver/<platform>/` exports + `deliver/specs.json`.
  - `log.md` — the post-release metrics row.

## Procedure
1. **Package before script** (G1). Write a one-sentence promise of ≤ 15 words, a target emotion, and the evidence asset that proves it. (→ 13§1 r1) [E2]
2. **Generate.** 12 titles across 6 patterns: outcome-first, number, contrarian, curiosity-gap, stakes/challenge, how-I/why-X. Include 2 deliberately literal ones. 40–60 chars, front-loaded key term, no Latin ALL CAPS. (→ 13§13.6)
3. **Generate 6 thumbnail specs:** subject, emotion, ≤ 3 elements, 0–3 words of text (Arabic ≤ 3–4, right-aligned), ≤ 3 colours with one saturated, RTL-aware composition, and the "delivered by 60 s" object. Then render them (see `ai-image-generation`); text is composited in code.
4. **Score each title × thumbnail pair** with the rubric below. Keep the top 3. Run 5 persona critiques as a lint only: target viewer, skeptic, competitor, elder-norm check, non-native reader.
5. **Hand the winning promise to `video-scriptwriting`.** The script must pay the promise off visibly within 60 s.
6. **Rough-cut audit.** Run the timestamped checklist and write `qc/retention_audit.md` with timecodes for every fail.
7. **Export per platform** (spec tables) and check safe zones in each app's draft preview.
8. **Release:** use YouTube Test & Compare with the top 3 variants. Shorts have no A/B, so post variants sequentially. Pick the Arab-market slot (Decision rules).
9. **Post-release loop:** record predicted score, CTR percentile vs the channel's last-10 median, 30-s retention, AVD %, and dips mapped to beat ids, then feed them back to the scriptwriter. After 20 videos compute Spearman ρ(score, outcome); if |ρ| < 0.3, rebalance the rubric weights. (→ 13§13.6 step 7)

## Rules (MUST)
- The package sets expectations and the video must deliver them. High CTR with low AVD can reduce recommendations, so treat deliverability as a **veto**. (→ C-13-009) [E2·V3]
- Choose the Test & Compare winner by **watch-time share, not CTR**. It tests up to 3 variants, runs on desktop Studio only, and a new test overwrites old results. (→ C-13-010) [E2·V3]
- Remove any visual element that carries no claim (coherence effect d ≈ 0.86). Signal structure with chapter cards and verbal transitions (signaling d ≈ 0.70; segmenting d ≈ 0.35–0.42). (→ C-13-015, C-13-016) [E1·V1]
- Put words near what they label (spatial contiguity d ≈ 0.72). (→ C-13-016) [E1]
- Treat "pattern interrupt every N s" as folklore. Change visual/information state where attention is predicted to sag, and never cut just for the sake of cutting. (→ 13§2.2, C-13-017) [E1 mechanism / no threshold]
- Burned-in or native captions on every vertical video, because sound-off is the majority in public viewing. Captions are the narration channel when sound is off, which overrides redundancy (d ≈ 0.10). (→ 13§1 r7, §13.7) [E3]
- Human-review Arabic subtitles. LLM-made Arabic subtitles cost +48 % fixations and +81.5 % reading time compared with professional ones. (→ C-13-019) [E1·V3]
- Never animate Arabic captions per character. Animate per word or per line through a shaping engine. (→ 13§6.3; tested in research/14) [T]
- 2026 public view counts are inflated: views count from the first frame since 2026-08-24, and Shorts since 2025-03-31. Analytics still use engaged views, so never compare raw views across eras. (→ C-13-002, C-13-003) [E2·V3]
- YouTube upload encode: MP4 faststart, H.264 High, closed GOP = fps/2, 2 B-frames, 4:2:0; AAC-LC 48 kHz stereo 384 kbps. 1080p SDR at 8 Mbps (≤ 30 fps) / 12 Mbps (48–60). (→ C-13-004, C-13-005) [E2·V3]
- Shorts are ≤ 3 min, uploaded at ≤ 1080p, with a title ≤ 100 chars. (→ C-13-001) [E2·V3]

## Defaults (tunable)
| Parameter | Default | Ref |
|---|---|---|
| 30-s retention (long-form) | **alarm < 50 %**, target 60 %, stretch 70 %; always compared with the channel's own typical band | C-13-007 [E5, contradiction resolved] |
| Shorts viewed-vs-swiped | ≥ 70 % viewed; < 60 % → rewrite the hook | 13§1 r4 [E5] |
| AVD % (long-form) | 40–55 % for 5–15 min; 30–45 % for 15–30 min; 25–35 % for > 30 min | 13§1 r5 [E5] |
| CTR | half of channels sit at 2–10 %; judge by percentile vs your own last 10 | C-13-008 [E2] |
| Thumbnail | ≤ 3 elements, ≤ 3 words (28 % of breakouts have none), legible at 120×68 px; a face is a default for people-led niches, not a law | C-13-020/021 [E3/E5] |
| Title | 40–60 chars, key term first, title and thumbnail add *different* information | 13§4.3 [E5] |
| Shorts length | 15–45 s default; 90–179 s only for story/tutorial; never > 180 s on Reels (−49 % reach) | C-13-012 [E3] |
| Universal vertical safe box | 900×1400 centred in 1080×1920, plus 80 px extra bottom margin | C-13-013 [E5] |
| Meta ads | hook rate (3-s plays ÷ impressions) > 30 % good, 25 % floor; hold (ThruPlays ÷ 3-s plays) 40–50 % | C-13-024 [E5] |
| Vertical captions | 2–4-word chunks; cap height ≥ 5–6 % of frame (Arabic +10–15 %); y between 55–72 % of frame height; ≤ 2 lines; ≤ 32 chars/line in Arabic; white/yellow fill with ≥ 6 px black stroke; ≤ 17 chars/s | 13§6.2 [E5] |
| Loudness | −14 LUFS integrated, ≤ −1 dBTP (YouTube normalizes down only) | 13§5 [E5] |
| Numerals (Gulf social) | Western digits 0–9 for stats and prices | 13§6.3 [E5] |

### Packaging rubric (0–5 each × weight; max 95)
| # | Criterion | W |
|---|---|---|
| 1 | Promise clarity: a stranger can state the promise after 1 s | 3 |
| 2 | Curiosity gap: specific, answerable, credible (Loewenstein, C-13-018) | 3 |
| 3 | **Deliverability**: key claim or object shown within 60 s (**VETO if < 3**) | 4 |
| 4 | Title and thumbnail complement each other | 2 |
| 5 | Mobile legibility at 120×68 px | 2 |
| 6 | Emotional salience | 2 |
| 7 | Audience fit (register, cultural pass) | 2 |
| 8 | Distinct from the feed and from the last 5 uploads | 1 |

Pass: ≥ 65/95 and Deliverability ≥ 3. The weights are **UNVERIFIED** until the step-9 calibration.

## Timestamped retention checklist (binary; run on script, rough cut and final)
**Long-form 16:9**
- **0:00–0:03:**
  - The first frame is meaningful: no black, logo or bumper.
  - The first word lands by 0.5 s.
  - The promise or its strongest evidence is on screen.
- **0:03–0:15:**
  - The promise is shown or restated, the stakes are stated, and one open loop is created.
  - FAIL if the thumbnail's key object or claim has not appeared by 0:15.
- **0:15–0:30:**
  - A credibility element (evidence, number, demo or access), not self-praise.
  - No subscribe ask.
  - The first mini-payoff is teased with a concrete detail.
- **0:30–1:00:**
  - First payoff or visible progress.
  - New information or a new visual state every 10–15 s.
  - No sponsor and no housekeeping.
- **Every 60–90 s:**
  - One micro-loop closes and one opens.
  - Stronger re-engagement beats at about 3:00 and 6:00. [E5]
- **Chapter boundaries:**
  - A segmenting cue (card or verbal transition). [E1]
- **40–60 % of runtime:**
  - A planned peak.
  - Sponsor or CTA only after a payoff, never before a known dip.
- **Final 60 s:**
  - Close the main loop.
  - ≤ 10 s of wrap-up.
  - One related-video handoff.
  - End screen 5–20 s with no dead air.

**Short-form 9:16**
- **0:00–0:01:**
  - Frame 0 is the feed thumbnail: motion, an emotional face, or the outcome.
  - Hook text ≤ 6 words inside the safe box.
  - The first word lands by 0.3 s.
- **0:01–0:03:**
  - A promise or a sharp question in ≤ 12 spoken words.
  - No greeting. In Arabic, greet after the hook, not before it.
- **0:03–0:10:**
  - First evidence.
  - A visual change every 1.5–4 s.
  - Captions on.
- **0:10 to end:**
  - Beats of 2–4 s.
  - Payoff at 70–85 % of runtime.
  - The last line completes the cold-open line so the video loops.

**Ads:**
- Hook ≤ 2 s; product or problem by 3 s.
- 3 hook variants per concept.

## Platform export table (verify V3 before each delivery)
| Target | Container/codec | Res / fps | Length | Notes |
|---|---|---|---|---|
| YouTube long-form | MP4 faststart, H.264 High, AAC 48k 384k | 1080p (8/12 Mbps) or 4K (35–45 Mbps) | — | chapters: start at 0:00, ≥ 3 chapters, each ≥ 10 s; thumbnail 1280×720 ≤ 2 MB |
| YouTube Shorts | same | 1080×1920, 30 fps | ≤ 3 min | 16:9 is not eligible |
| TikTok | MP4 H.264 | 1080×1920 | ads ≤ 10 min, ≥ 516 kbps, ≤ 500 MB; **organic upload limit unresolved, so design for ≤ 3 min** | use TikTok's separate **Arabic RTL safe-zone** file (C-13-011) |
| Reels | MP4 H.264 AAC | 1080×1920, 30 fps | recommended to non-followers only if ≤ 3 min | grid preview crops to 3:4 |
| Snapchat Spotlight | MP4 | 1080×1920 | 15–30 s recommended | Saudi reach 25.3 M (C-13-026) |
| X | MP4 H.264 | 1280×720 / 1080p | 140 s on free accounts | autoplay is muted, so captions are mandatory |

## Decision rules
- IF people-led niche → test face vs object thumbnails. IF finance → lean towards faces; IF business → test without faces. Multiple faces beat a single face. (→ C-13-020) [E3]
- IF the audience is Saudi or GCC → plan Arabic + English subtitle tracks (uploaded SRT/VTT, not burned in, for long-form). Fnjan: 74 % of views came from outside Saudi and 21 % used English subtitles. (→ C-13-028) [E2]
- IF releasing during Ramadan → target 20:00–02:00 local; 38 % of engagement happens after Taraweeh and 24 % before suhoor. (→ C-13-027) [E5]
- IF planning Saudi reach → use DataReportal ad-reach numbers (YouTube 27.5 M, TikTok 38.6 M aged 18+, Snapchat 25.3 M, Instagram 18.2 M), not the inflated 95 % claims. (→ C-13-026) [E3]
- IF 30-s retention < 50 % → it is a packaging or hook failure: rewrite the first 30 s before changing anything else.
- IF a dip appears at a known timestamp → map it to the beat id in `script.yaml` and log the cause: missing re-hook, a sponsor before the payoff, or a static visual held > 6 s.

## Quality gate
- [ ] `package.yaml` has the top 3 pairs scoring ≥ 65, each with Deliverability ≥ 3, and the "delivered at" timecode is real in the cut.
- [ ] Retention checklist: 0 fails in 0:00–0:30; every other fail is justified in the audit.
- [ ] Thumbnails previewed at 120×68 px; text composited in code, not generated.
- [ ] Vertical: all text and faces sit inside the 900×1400 safe box, checked in each app's drafts.
- [ ] Captions: Arabic shaping verified (no isolated letters) and human-reviewed.
- [ ] `ffprobe` export matches the platform row: codec, fps, resolution, faststart.

## Failure modes → fixes
| Symptom | Cause | Fix |
|---|---|---|
| High CTR, low AVD | the package over-promises | make the package literal, or deliver the promise by 0:15 |
| Low CTR, good AVD | weak or illegible package | regenerate thumbnails, test 3 variants by one variable class |
| Shorts swiped at 1 s | logo, fade-in or slow frame 0 | open on the outcome or motion; text by frame 1 |
| Arabic captions broken | per-letter animation or no shaping | per-word chunks through HarfBuzz/libass/Chromium |
| Captions hidden by the UI | outside the safe zone | move into the 900×1400 box at 55–72 % height |
| End-screen cliff | telegraphed outro | payoff first, ≤ 10 s wrap-up |

## References
- research/13 §1 rules, §2 attention science, §3 algorithms, §4 hooks/packaging, §5 specs, §6 captions, §8 Arab audience, §13.5 checklist, §13.6 scoring, §13.7 contradictions, §13b gaps.
- knowledge/CONTRADICTIONS.md (30-s floor, faces, TikTok limits).
