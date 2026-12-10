---
name: color-typography
description: Palette, color script, grading/LUTs, color-managed export, motion typography and Arabic text rendering (RTL, shaping, fonts, captions, numerals) for video. Use when defining brand.json/design tokens, grading or matching AI shots, exporting with correct color tags, placing any on-screen text, or rendering Arabic in Remotion/ffmpeg/libass.
---

# Color, Typography & Arabic Text

> **Paths:** every path in this skill is relative to the framework root (the folder that holds `AGENTS.md`; this file is at `skills/<name>/SKILL.md` there; if you reached it through a symlink or plugin cache, resolve it with `realpath` first). Project files live in the user's workspace under `projects/<slug>/`.

> Evidence: `research/14-color-typography-arabic.md` (C-14-001…028). Many Arabic rules are **T** (tested in this container: ffmpeg 6.1.1 + HarfBuzz/FriBidi/libass, Playwright Chromium).

## Scope
- IN: palette + color script, design tokens (`brand.json`), cross-shot consistency for AI clips, grading order and numeric targets, `.cube` LUTs, export color tags, type scale, reading time, safe areas, lower-thirds, captions, and all Arabic typography and rendering.
- OUT: caption chunking policy and platform safe zones per app → `packaging-retention`; animation timing curves → `motion-design-code`; flash/loudness compliance → `qc-review`.

## Inputs → Outputs
- Inputs: `brief.yaml` (mood, region → numerals, language), `bible/style.md`, shots/plates.
- Outputs:
  - `bible/brand.json` — tokens: colors, type scale, motion ease, spacing.
  - `bible/color_script.png` — one swatch per sequence.
  - `bible/show.cube` — the show LUT.
  - Graded shots in `shots/<id>/vNNN/graded.mov`.
  - `qc/color_audit.json`.

## Procedure
1. **Palette before any generation.**
   - ≤ 5 colors (bg, surface, text, accent1, accent2) plus semantic colors, in a 60-30-10 split.
   - Hierarchy by value, then saturation, then hue. Squint/greyscale test: the key element stays the highest-contrast thing.
2. **Color script.** One dominant hue and value per sequence, following the emotional arc (Pixar-style color script).
3. **Write `brand.json`.** Components read tokens only, never hard-coded hex or px.
4. **AI prompts.** Add a constant style suffix of color *words* plus a lighting recipe (e.g. "teal and amber, tungsten key 3200K, cool shadows, low saturation"); hex codes are weakly honoured. Ask for empty negative space where text will go, and **no text in the image**.
5. **Grade every shot, in this order:**
   1. probe (ffprobe tags, range, pix_fmt);
   2. normalize (range, gray-world WB, black/white points);
   3. match to the hero (Reinhard LAB transfer at 0.5–0.8);
   4. show LUT at 70–85 %;
   5. finishing (halation 0.2–0.3, grain, vignette);
   6. legal clamp.
6. **Audit numbers** per shot (see Quality gate) → `qc/color_audit.json`.
7. **Text.** Size from tokens (% of frame height), duration from the reading-time formula, position inside title-safe or the 9:16 safe box, contrast measured on the real footage region.
8. **Arabic canary.** Before any full render, render one still containing the canary string and **look at the PNG**. Letters must be joined and RTL ordered.
9. **Single final encode** with the export command below. Verify it with ffprobe and a frame-extraction range check.

## Rules (MUST)
**Arabic rendering (tested)**
- ffmpeg `drawtext` needs `text_shaping=1` and a build with libharfbuzz + libfribidi. Without them: isolated letters and reversed order. Check with `ffmpeg -hide_banner -buildconf | grep -E "fribidi|harfbuzz"`. (→ C-14-001) [T]
- libass shapes pure Arabic lines but lays out **mixed Arabic + Latin lines LTR**; RLM/RLE did not fix it. For mixed lines, split the events or render in Chromium. (→ C-14-002) [T]
- Never split Arabic into per-letter elements: joining breaks in Chromium. Animate per **word**, per **line**, or by **clip-path / mask reveal** of the whole shaped run. (→ C-14-003) [T]
- `letter-spacing: 0` on Arabic runs. Chromium keeps the joins but only widens word gaps, and spacing disables optional `liga`. Stretch with tatweel (≤ 1 per word, only after joining letters, never inside lam-alef) or a width axis instead. (→ C-14-004) [T + E2]
- Remotion fonts: `loadFont('normal', {weights:[...], subsets:['arabic','latin']})`. v4 with no arguments loads everything; v5 requires both arguments. A manual FontFace needs `delayRender`/`continueRender`. (→ C-14-005, C-14-006) [E2·V3]
- Fontsource Arabic-only subsets omit Latin and some punctuation (em dash), so load latin + arabic together. (→ C-14-026) [T]
- Set `dir="rtl" lang="ar"` on the Arabic container. Motion enters from the right, wipes run right → left, and progress bars fill right → left. Do not mirror media icons, clocks, logos, maps, numerals, Latin brand names or photos. (→ 14§5.8) [E4]
- Never let an image or video model render text that must be correct, Arabic above all. Composite it in code. (→ 14§8 r3, research/07) [T]
- No italics or synthetic oblique on Arabic. No all-caps-style emphasis. Emphasize with weight, color, size, or a marker box. (→ 14§5.12) [E4]
- Masks and reveals around Arabic need 0.25 em of vertical padding, or dots and harakat get clipped. (→ 14§5.4) [E4]
- Write comparisons in Arabic words («نحو 10 ثوانٍ», «أقل من 4»), not symbols. Inside an RTL run, `<` mirrors and `≈ 10` reads backwards to an Arabic reader, even in an LTR `<bdi>`. (→ POC poc-shot-length style frame B) [T]

**Color pipeline (tested)**
- `-colorspace/-color_trc/-color_primaries` only **tag**. The RGB→YUV conversion needs `scale=...:out_color_matrix=bt709`; the swscale default is bt601, which shifts hues. (→ C-14-024) [T]
- Before `lutrgb`/`split` that follows `eq`/`colorbalance`, insert `format=gbrp`; otherwise halation goes magenta. (→ C-14-022) [T]
- In ffmpeg `blend`, the first input is the TOP layer. For LUT strength use `[graded][orig]blend=all_mode=normal:all_opacity=S`. (→ C-14-023) [T]
- `.cube` data runs red-fastest. `tools/color/lut.py` round-trips through `lut3d` with max error 1/255. (→ C-14-021) [T]
- The classic teal/orange values (rs −0.10, bs +0.15, rh +0.12) push skin orange. Use rs −0.05, bs 0.08, rh 0.06, or key out skin. (→ C-14-025) [T]
- Never apply the creative LUT before normalization. (→ 14§1 color r4) [E4]

**Accessibility (standards)**
- Text contrast ≥ 4.5:1, or ≥ 3:1 for large text (≥ 24 px, or ≥ 18.5 px bold). Measure against the 90th-percentile bright pixel of the region under the text, not the mean. (→ C-14-010) [E2]
- ≤ 3 general or red flashes per second. Avoid saturated red flashes. (→ C-14-009, research/15 BT.1702) [E2]

**Subtitles (Netflix Arabic as the ceiling)**
- ≤ 42 chars/line, 2 lines, adults 20 cps / children 17 cps, no italics, events 5/6 s to 7 s. (→ C-14-007, C-14-008) [E2·V3]

## Defaults (tunable)
| Parameter | Default | Ref |
|---|---|---|
| Type scale, 16:9, as % of frame height | hero 14–22 · H1 9–12 · H2 5.5–7 · body 4.4–5 · caption 4.0–5.0 · footnote 2.6–3 · **min 2.6** | 14§4.1, C-14-027 [E4] |
| 9:16 scale | base on frame **width**: caption 44–52 px at 1080 wide (Arabic 52–60) | 14§4.1 [E4] |
| Modular ratio | 1.25–1.333 | 14§4.1 [E5] |
| Arabic vs Latin size | × 1.10–1.15 (Cairo, Tajawal, Almarai +8–12 %; Amiri, Naskh +15–20 %; Readex, Alexandria +5–10 %) | C-14-028 [E5] |
| Line height | Latin display 1.0–1.15, body 1.3–1.45 · Arabic body 1.5–1.7, headlines 1.25–1.4, with full harakat 1.8–2.0 | 14§5.4 [E5] |
| Tracking (Latin) | display ≥ 100 px −1…−3 %, all-caps small +4…+10 %; **Arabic 0 always** | 14§4.2 |
| Reading time | EN `0.6 + words/3.0` s · AR `0.7 + words/2.6` s · min 1.0 s, max 7 s; text static ≥ 80 % of its life | 14§4.3 [E5] |
| Social Arabic burned-in captions | 12–15 cps; 2 lines × 28–36 chars; never leave و / في at a line end | 14§5.11 [E5] |
| Text in/out | in 8–15 frames @30 with ease-out; out 6–10 frames with ease-in; word stagger 2–4 frames, total < 0.6 s; slide 20–60 px | 14§4.4 [E5] |
| Safe areas 16:9 | title-safe 90 % (x 96–1824, y 54–1026 @1080p), action-safe 93.5 % | 14§4.5 [E4] |
| 9:16 text box | x 60–920, y 250–1440; Arabic right margin ≥ 160 px in lower areas (TikTok rail) | C-14-018 [E5] |
| Lower third @1080p | plate 110–150 px, name 48–56 SemiBold, role 30–36 at 70–80 % opacity; in 0.4 s, hold 4–6 s, out 0.3 s; Arabic mirrored (anchored right, slides in from the right) | 14§4.6 [E5] |
| Caption legibility | white + 2–3 px stroke (Arabic: stroke ≤ 8 % of font size) or box rgba(0,0,0,.55–.7) r 8–12; caption weight ≥ 500 (4:2:0 smears thin strokes) | 14§4.7, §5.11 [E5] |
| Black point | 3–5 IRE natural, ≤ 2 punchy, 20–30 (8-bit) lifted/filmic; peak ≤ 100 IRE (Y 235) | 14§3.5 [E4] |
| Skin | on the skin-tone line (~123° vectorscope); light skin 60–70 IRE, medium 45–60, dark 25–45; adjust luminance only | 14§3.5 [E4] |
| Mid grey | 40–45 IRE | 14§3.5 [E4] |
| Shot-match tolerance | ΔL ≤ 8, ΔE ≤ 12 against the hero | 14§2.4 [E5] |
| Social upload bitrate | 15–25 Mbps 1080×1920 (survives re-encode) | 14§3.2 [E5] |
| Banding | 1–2 % grain/dither; 10-bit for archive, 8-bit for social | 14§8 r13 [E5] |

## Decision rules
- **Numerals.**
  - Gulf social, prices, stats, finance, tech → Western 0–9.
  - Heritage, religious or poetic editorial → Arabic-Indic ٠–٩.
  - **One system per video**, converted at the content layer, never through a font trick. (→ 14§5.10) [E5]
- **Arabic rendering tool.**
  - Remotion/Chromium is best.
  - ASS through libass + HarfBuzz is good for pure-Arabic captions.
  - drawtext with text_shaping works for simple single lines.
  - Pillow + raqm works for stills.
  - Never Lottie or OpenCV `putText`. (→ 14§8 r9)
- **Arabic font by mood** (all OFL-1.1, free for video, C-14-011):
  - modern UI/explainer → Cairo, Tajawal, IBM Plex Sans Arabic, Readex Pro;
  - editorial/elegant → Amiri, Noto Naskh;
  - display/bold → Lalezar, Reem Kufi, Alexandria, Changa;
  - calligraphic accent → Aref Ruqaa.
  - Weight animation only on variable fonts: Cairo, Noto, Readex, Alexandria, Reem Kufi, El Messiri, Changa (C-14-012).
  - Commercial fonts (29LT, Lyon), Dubai Font and Thmanyah → flag for a licence check before delivery (C-14-013…015).
- **Resolve Arabic Text+ is unreliable** (forum reports only), so render Arabic in Chromium and import it with alpha. (→ C-14-017)
- **Resolve color management:** RCM + DaVinci Wide Gamut Intermediate, unless the job requires an ACES pipeline. (→ C-14-020) [E4]
- **Grading for the web vs a dim room:** Rec.709 BT.1886 assumes gamma 2.4; phones and the web are about 2.2. Check on the target device. (→ C-14-019)
- **Busy AI plate behind text** → always a scrim (bottom gradient .65 → 0 over 35–45 % of the frame, or a brand-tinted scrim at 70–85 % alpha) or a blur panel.
- **Bilingual captions:** main language nearest the bottom, the second at 70–80 % size, each in its own `dir` block. Use Arabic punctuation ، ؛ ؟ « ».

## Export (SDR delivery; tested tags)
```bash
ffmpeg -i in.mov -vf "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p" \
  -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -x264-params colorprim=bt709:transfer=bt709:colormatrix=bt709:range=tv \
  -movflags +faststart -c:a aac -b:a 192k out.mp4
ffprobe -v error -show_entries stream=pix_fmt,color_range,color_space,color_transfer,color_primaries -of default=nw=1 out.mp4
```
Phone or webcam full-range input: `-vf "scale=in_range=pc:out_range=tv" -color_range tv`.

## Quality gate
- [ ] `brand.json` exists; every token pair passes the contrast script.
- [ ] Each style frame passes `design_audit.py` hard checks; the chosen palette is written as `spec.theme` (preset + `color` roles: bg, surface, ink, mute, primary, secondary, accent, highlight). [T]
- [ ] Per shot: luma P0.5 at 3–6 % of range, P99.5 at 92–97 %, clipping < 0.5 % of pixels in any channel, ΔE to the hero < 12, skin hue within roughly 15–35° HSV where faces appear.
- [ ] ffprobe shows yuv420p, tv range, bt709 ×3. The range check on an extracted frame gives black ≈ 0–3 and white ≈ 252–255.
- [ ] Arabic canary still viewed: joined, RTL, harakat not clipped, punctuation on the correct side, one numeral system.
- [ ] All text sits inside title-safe or the 9:16 box, never crosses a face, and holds ≥ its reading time.
- [ ] A native-speaker review of every customer-facing Arabic string is logged.

## Failure modes → fixes
| Symptom | Cause | Fix |
|---|---|---|
| Washed-out upload | missing tags or range mismatch, double tone mapping | export command above, then re-check ffprobe |
| Crushed blacks | full-range content flagged as limited | `scale=in_range=pc:out_range=tv` |
| Reds turn orange | bt601 matrix on RGB→YUV | `out_color_matrix=bt709` |
| Disconnected Arabic letters | per-letter spans, no shaping, or letter-spacing | word/line/clip animation, `text_shaping=1`, spacing 0 |
| Reversed Arabic word order | no `dir=rtl` or a non-bidi renderer | set dir/lang on the container; use Chromium |
| Tofu boxes | missing subset | load arabic + latin subsets or the full font |
| Text flickers on the first frames | font not loaded before render | Remotion font loader, or delayRender |
| Halation turns magenta | missing `format=gbrp` | insert it before lutrgb |
| AI shots don't match | per-generation drift | normalize → Reinhard 0.6 → one show LUT plus timeline grain |
| Gradient banding | 8-bit with no dither | 1–2 % grain; 10-bit for the archive |

## Tools & commands
- `python3 -I tools/color/grade.py IN OUT --look teal_orange|bleach|kodak2383|faded|noir|none [--lut x.cube --lut-strength 0.8] [--grain 12] [--halation 0.3] [--vignette 1] [--dry]` [T]
- `python3 -I tools/color/lut.py ...` — `.cube` generator and identity check. See the file header. [T]
- `PLAYWRIGHT_PATH=/opt/node-tools/node_modules/playwright node tools/type/arabic_text_test.mjs` — Arabic shaping canary in Chromium. [T]
- `python3 -I tools/qc/design_audit.py FRAME.png audit.json --out audit.report.json [--strict]` — contrast, palette share in Lab, 60-30-10, modular scale, zones, squint. [T]
- Token template (EN + AR): research/14 §7. Python shot-matching (Reinhard, normalize_clip): research/14 §3.9.

## References
- research/14 §0 claims, §1 rules, §2 color, §3 management and grading, §4 motion type, §5 Arabic (deep), §6 layout/accessibility, §7 tokens, §8 agent checklist, §10 test log and gaps.
