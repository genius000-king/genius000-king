# 14 — Color, Typography & Arabic Typography for AI-Directed Video

Scope: color theory/scripts, color management, grading recipes (ffmpeg/Python), motion typography, deep Arabic typography, layout, accessibility, design tokens, agent instructions.

Provenance (second pass, 2026-12-10): first draft was written from knowledge; this pass re-fetched primary sources (W3C WCAG/CSS Text, Netflix style guides, Remotion docs, Fontsource API for font licences/weights) and TESTED rendering/grading in this container (ffmpeg 6.1.1 with libfribidi+libharfbuzz+libass; Playwright Chromium; Python numpy/OpenCV). Tags follow 00-methodology/RESEARCH-METHOD.md: [T·V2·ffmpeg6.1.1] tested here; [E2] official source; [E4] expert consensus; [E5] single/vendor source; [K] unverified background. Remaining unverified items are in section 10.

---

## 0. Key claims (decision-relevant; tags per RESEARCH-METHOD.md)

| id | claim | value | tag | source |
|---|---|---|---|---|
| C-14-001 | ffmpeg drawtext joins Arabic correctly only with text_shaping=1; shaping off gives isolated forms + reversed order | text_shaping=1 mandatory | [T·V2·ffmpeg6.1.1] | tools tests, section 10 |
| C-14-002 | libass (`ass=` filter) shapes pure Arabic but lays out mixed AR+Latin lines with LTR base; RLM/RLE prefixes did not fix it | split events or use Chromium for mixed lines | [T·V2·ffmpeg6.1.1] | section 10 |
| C-14-003 | Chromium: per-letter spans break joining (isolated forms); per-word spans and clip-path reveals keep joining | animate by word/line/clip | [T·V3·playwright-chromium] | tools/type/arabic_text_test.mjs |
| C-14-004 | Chromium keeps Arabic letters joined under letter-spacing (only word gaps grow); spec says UA must not space cursive letters | still set letter-spacing:0 | [T·V3] + [E2·V2·2026-12] | https://www.w3.org/TR/css-text-3/#cursive-tracking |
| C-14-005 | Remotion @remotion/google-fonts: v4 loadFont() without args loads all subsets/weights; v5 requires non-empty weights+subsets | pass weights:[...], subsets:['arabic','latin'] | [E2·V3·2026-12] | https://www.remotion.dev/docs/google-fonts/load-font |
| C-14-006 | Remotion waits for CSS fonts automatically (v2.2+); manual FontFace needs delayRender/continueRender | — | [E2·V3·2026-12] | https://www.remotion.dev/docs/fonts |
| C-14-007 | Netflix Arabic: max 42 chars/line, 2 lines, adult 20 cps, children 17 cps, SDH 23/20; no italics; % spelled out; Western digits in examples | use as caption ceiling | [E2·V3·2026-12] | https://partnerhelp.netflixstudios.com/hc/en-us/articles/215517947 |
| C-14-008 | Netflix general: min 5/6 s, max 7 s per subtitle event, 2 lines max | — | [E2·V3·2026-12] | https://partnerhelp.netflixstudios.com/hc/en-us/articles/215758617 |
| C-14-009 | WCAG 2.3.1: <=3 general or red flashes per second; flash = opposing luminance change >=10% of max with darker state <0.80; area threshold 341x256 CSS px at 1024x768 (25% of 10 degree field) | 3 flashes/s | [E2·V2·2026-12] | https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html |
| C-14-010 | WCAG 1.4.3: 4.5:1 text, 3:1 large (>=18pt or >=14pt bold = 24px / ~18.5px); no rounding | 4.5 / 3 | [E2·V2·2026-12] | https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html |
| C-14-011 | All recommended Google Arabic families (Cairo, Tajawal, IBM Plex Sans Arabic, Noto Sans/Kufi/Naskh Arabic, Almarai, Readex Pro, Alexandria, Lalezar, Reem Kufi, Amiri, Aref Ruqaa, Marhey, El Messiri, Changa) are OFL-1.1 | free commercial/video use | [E2·V3·2026-12] | https://api.fontsource.org/v1/fonts/cairo (per-font) |
| C-14-012 | Variable: Cairo, Noto Sans/Kufi/Naskh, Readex Pro, Alexandria, Reem Kufi, Marhey, El Messiri, Changa. Static only: Tajawal, IBM Plex Sans Arabic, Almarai, Amiri, Aref Ruqaa, Lalezar | weight animation only on variable | [E2·V3·2026-12] | Fontsource API |
| C-14-013 | Thmanyah typeface is free to download for commercial use, no redistribution of files | check licence text | [E5·V3·2026-12] | https://ask.thmanyah.com/hc/en-001/articles/45993930027281-Thmanyah-Font-for-Everyone |
| C-14-014 | 29LT families (Bukra/Zarid/Azal) are commercial; desktop EULA limits installs; broadcast/embedding terms not confirmed | buy appropriate licence | [E5·V3·2026-12] | https://www.29lt.com , https://v-fonts.com/publishers/29lt |
| C-14-015 | Dubai Font: free under Dubai Executive Council EULA v1.00 with embedding conditions | read EULA | [E5·V2·2026-12] | https://www.fontsquirrel.com/license/dubai |
| C-14-016 | After Effects removed the Text Engine preference (Dec 2021); universal engine; RTL via Paragraph panel / Essential Graphics | — | [E4·V2·2026-12] | Adobe community threads (section 9) |
| C-14-017 | Resolve Text+/Fusion Arabic: only conflicting forum reports (R15 broken, R18 beta working); no vendor doc | render Arabic in Chromium, import as alpha | [E5·V3·2026-12] | https://forum.blackmagicdesign.com/viewtopic.php?p=579761 |
| C-14-018 | Vertical safe zones: no official spec; vendor guides agree ~900x1400 common center of 1080x1920; TikTok ~108/320/120 (top/bottom/right), Reels ~210/310/84, Shorts ~120/300/96 | use 250 top / 480 bottom conservative | [E5·V3·2026-12] | https://adaptlypost.com/en/blog/social-media-safe-zones-2026-complete-guide |
| C-14-019 | Rec.709 BT.1886 = gamma 2.4 dim room; sRGB ~2.2 bright; colorists split on which to grade for web; platforms inconsistent | test on target device | [E4·V2·2026-12] | https://lowepost.com/forums/topic/1144-resolve-gamma-24-vs-rec709-scene/ , W3C colorweb list |
| C-14-020 | Resolve: DaVinci Wide Gamut Intermediate in RCM is the recommended default over ACES unless ACES pipeline required (Cullen Kelly, Frame.io) | RCM+DWG | [E4·V2·2026-12] | https://blog.frame.io/2024/02/12/davinci-resolve-color-management-vs-aces-which-should-you-choose/ |
| C-14-021 | Identity .cube written with red-fastest ordering round-trips through ffmpeg lut3d with max error 1/255 | ordering correct | [T·V2·ffmpeg6.1.1] | tools/color/lut.py verify |
| C-14-022 | In ffmpeg chains, lutrgb/split after eq/colorbalance needs `format=gbrp` first; without it halation went magenta | insert format=gbrp | [T·V2·ffmpeg6.1.1] | tools/color/grade.py |
| C-14-023 | blend filter: first input is the TOP layer; opacity weights the first input, so LUT-strength blend needs [graded][orig] order | — | [T·V2·ffmpeg6.1.1] | tools/color/grade.py |
| C-14-024 | -colorspace/-color_trc/-color_primaries only tag; RGB->YUV conversion needs scale out_color_matrix=bt709; tags verified with ffprobe | — | [T·V2·ffmpeg6.1.1] (tag output) + [K] (swscale default bt601, docs fetch failed) | ffprobe test, section 10 |
| C-14-025 | Teal-orange via colorbalance at strong values (rs -0.10/bs +0.15/rh +0.12) oversaturates skin to orange; halved values usable | rs -0.05 bs 0.08 rh 0.06 | [T·V2·ffmpeg6.1.1] | test chart, section 10 |
| C-14-026 | Fontsource Arabic-subset files exclude Latin and some punctuation (em dash) | use full font or latin+arabic subsets | [T·V3·fontsource5.3.1] | section 10 |
| C-14-027 | Type scale: caption 4.0–5.0% frame height, title-safe 90% | defaults | [E4·V2] | EBU R95, practitioner consensus (not re-fetched) |
| C-14-028 | Arabic size +10–15% vs Latin and line-height 1.5–1.8 | defaults | [E5·V1] | design practice; not independently measured |

---

## 1. TL;DR — Operating Rules

### Color
1. Pick the palette BEFORE generating anything. One palette = 5 colors max (bg, surface, text, primary accent, secondary accent) + semantic (success/warn/error). Obey 60-30-10 (dominant 60 / secondary 30 / accent 10).
2. Hierarchy by value first, then saturation, then hue. Squint test: if converted to grayscale the key element must still be the most contrasting thing.
3. Every pixel pipeline is tagged Rec.709 / BT.1886-ish (gamma ~2.4 display, but sRGB-ish 2.2 on web/phone). Export H.264 `yuv420p`, limited range, with all three bt709 tags. Untagged output is the #1 cause of washed-out/oversaturated uploads.
4. Grade order: normalize -> balance (WB/exposure) -> shot-match -> creative look -> finishing (halation, grain, vignette). Never apply the creative LUT before normalization.
5. Skin tone sits on the skin-tone line (~123 degrees on a Resolve vectorscope, between R and Yl, approx. I-line) regardless of look. Protect it: when pushing teal into shadows, key out skin or limit shadows-only.
6. Blacks: target legal-range black ~Y 16 (code 64 on 10-bit) for "clean", lifted to ~20–30 (8-bit) for filmic/faded; whites peak <= 235 (100 IRE). Never crush to 0 unless stylistic.
7. AI-generated shots drift. Lock consistency by: (a) shared palette in the prompt, (b) normalize every shot to the same histogram/white-point, (c) one final unifying LUT + grain over the whole timeline.

### Typography (motion)
1. Body/caption text: >= 4.5% of frame height (1080p: ~48 px); titles 8–14%; hero 15–25%. Never below 3.2% (35 px @1080p) for anything meant to be read on a phone.
2. Safe areas: title-safe 90% (5% margins), action-safe 93.5%. For 9:16 vertical social, additionally keep clear of the platform UI: top ~10–14% and bottom ~20–25%, right ~12%.
3. Reading time: `duration = 0.6 s + words / 3.0` (EN, ~180 wpm) ; Arabic `duration = 0.7 s + words / 2.6`. Minimum 1.0 s any text; max 7 s on screen per caption.
4. Captions: 2 lines max, 32–42 chars/line (Latin), 28–36 for Arabic at same size; font weight Medium/SemiBold; contrast via box or 2–3 px stroke + soft shadow, not thin outlines alone.
5. Animate in 8–15 frames (@30 fps ~ 0.27–0.5 s) with ease-out; exit faster (6–10 frames) with ease-in. Hold >= reading time.

### Arabic (the critical part)
1. NEVER letter-space Arabic (`letter-spacing` must be 0 on Arabic runs; it breaks joining/cursive connection). Use kashida/tatweel (U+0640) or a font's own wide weight instead.
2. NEVER split Arabic into per-letter DOM elements — joining forms (isolated/initial/medial/final) are lost. Animate per WORD, per LINE, or via masks/clip-path/gradient wipes on the whole shaped run. Per-glyph animation only through a shaping-aware approach (Section 5.7).
3. Line-height 1.5–1.8 (vs 1.1–1.3 Latin) — tall ascenders/descenders + harakat. Size Arabic ~10–15% larger than the Latin partner at equal visual weight.
4. Direction: set `dir="rtl"` and `lang="ar"` on the Arabic container, not just `direction: rtl` on a child. Motion enters from the RIGHT and progresses right-to-left; progress bars fill right-to-left; reading order of multi-element layouts is mirrored.
5. Numerals: pick ONE convention per video — Eastern Arabic-Indic (٠١٢٣٤٥٦٧٨٩) for Gulf/Levant/Egypt editorial feel, Western (0123456789) for Maghreb, tech/finance, and mixed Latin content. Never mix within one data point.
6. Fonts: use fonts that ship full Arabic shaping and weights — Cairo, Tajawal, IBM Plex Sans Arabic, Noto Sans/Kufi/Naskh Arabic, Almarai, Readex Pro, Alexandria, Amiri, Reem Kufi, Aref Ruqaa, Lalezar (display). All OFL (free commercial use incl. video). Commercial (29LT, Lyon Arabic etc.) require license for broadcast/video — check.
7. Test every Arabic render with a shaping canary string (Section 5.9) — if letters appear disconnected/reversed, the pipeline is broken.
8. In ffmpeg, `drawtext` needs libfribidi + libharfbuzz (`text_shaping=1` default on in builds with them) — otherwise Arabic renders isolated + LTR. Prefer rendering Arabic text in Chrome (Remotion) or via ASS subtitles with libass+harfbuzz.

---

## 2. Color

### 2.1 Color psychology as operating tool (Bellantoni, Pixar color scripts)

Patti Bellantoni's "If It's Purple, Someone's Gonna Die" thesis: color carries emotional/ narrative meaning independent of the object, and shifts meaning with saturation/context; the same hue is both "good" and "bad" depending on usage. Operational translation for the studio:

| Hue | Common film meaning | Danger/inverse | Typical use in our graphics |
|---|---|---|---|
| Red | passion, danger, power, urgency | rage, violence | CTA, warning, stat emphasis; keep <10% area |
| Orange | warmth, energy, vitality, social | aggression/cheap | accents, human/skin complement of teal |
| Yellow | optimism, attention, intellect | cowardice, sickness (desaturated/green-yellow) | highlights, price/sale, rating |
| Green | nature, growth, safety, money | toxic, envy (yellow-green sick) | success, eco, finance |
| Teal/Cyan | cool tech, calm, modern, shadows | cold, clinical | shadows of cinematic look, tech |
| Blue | trust, calm, authority, sadness | isolation | corporate, news, health |
| Purple | luxury, mystery, spiritual, royalty | decay/death (Bellantoni's famous point) | premium/fantasy accents |
| Pink/magenta | playful, intimate, vulnerability | — | youth, beauty |
| Black | power, elegance, void | death/evil | luxury bg, contrast |
| White | purity, clean, hospital, sterile | emptiness | minimal, medical |
| Brown/earth | grounded, heritage, craft | dullness | heritage/Arabic calligraphy, food |

Regional note for Arabic content: green carries Islamic/religious positive connotation (use deliberately, don't use random green for religious subjects unless intended); gold/black/deep-green/ivory read as heritage/luxury; avoid pure red+white+green+black combos unless a flag/national context is intended (Pan-Arab colors).

Pixar-style color scripts: thumbnail strip, one frame per story beat, showing color temperature/saturation/value arc. Practical studio method:
1. Write beats (hook, setup, tension, turn, resolution, CTA).
2. Assign each beat: dominant hue, temperature (K), saturation level (low/med/high), value key (low-key/high-key).
3. Generate a 1920x108 strip (one swatch per beat) as a JSON `colorScript` and feed to every prompt and the grade stage.
4. Arc rules: calm opening in lower saturation; raise saturation/contrast toward climax; resolution returns to the brand palette. Keep temperature change motivated (cool=tension/night, warm=safety/payoff).

Example color script (documentary explainer):
```json
[
 {"beat":"hook","hue":"#E8A33D","temp":"warm","sat":0.75,"key":"mid"},
 {"beat":"problem","hue":"#2B4C5E","temp":"cool","sat":0.45,"key":"low"},
 {"beat":"tension","hue":"#0B1F2A","temp":"cold","sat":0.35,"key":"low"},
 {"beat":"solution","hue":"#1FA39A","temp":"neutral","sat":0.7,"key":"mid"},
 {"beat":"payoff","hue":"#F2C94C","temp":"warm","sat":0.85,"key":"high"}
]
```

### 2.2 Harmony models with hex sets

Harmonies (HSL hue offsets): complementary 180; split-comp 150/210; analogous 30 steps (+-30); triadic 120; tetradic 90; monochrome (one hue, vary L/S) + a single accent.

Rules of use:
- Complementary / teal-orange: shadows teal (hue ~185–200, S 30–55%), highlights/skin orange (hue ~25–35). Works because skin (hue 15–35) is orange; teal is the maximum separation. Don't overdo: cap shadow saturation at ~30–40% in final grade or it looks cheap.
- Analogous: calm, cohesive (hero backgrounds, gradient). Add a complementary accent at 10%.
- Monochrome + accent: premium/minimal. Accent hue = complement or a single saturated tone; 90% neutral.

Mood/genre palettes (hex; bg / surface / text / accent1 / accent2):

| Mood / genre | bg | surface | text | accent1 | accent2 |
|---|---|---|---|---|---|
| Cinematic teal-orange | #0B1620 | #12303B | #F2EDE4 | #E8892B | #2EC4B6 |
| Corporate trust | #0A2540 | #123A63 | #F5F8FC | #2F80ED | #F2C94C |
| Premium / luxury (gold on black) | #0B0B0C | #17171A | #F4EFE6 | #C9A24A | #8C6D2F |
| Tech / futuristic | #070B14 | #0F1A2E | #E6F1FF | #00D4FF | #7C4DFF |
| Documentary warm | #1C1612 | #2C2219 | #F3E9D8 | #D98E3A | #7A9E7E |
| Horror / thriller | #050607 | #101315 | #D9DDD8 | #B3121E | #3A5A52 |
| News / broadcast | #0D1B2A | #1B263B | #FFFFFF | #E63946 | #FFD60A |
| Wellness / calm | #F4F1EA | #E6E0D2 | #26332E | #6B9080 | #CCE3DE |
| Kids / playful | #FFF8E7 | #FFE8A3 | #2B2D42 | #EF476F | #06D6A0 |
| Islamic heritage / Ramadan | #0E2A24 | #14403A | #F5EBD3 | #D4AF37 | #1F7A5C |
| Gulf modern luxury | #12100E | #221E19 | #F7F1E6 | #C8A165 | #0F6B5B |
| Finance / data | #0F172A | #1E293B | #F1F5F9 | #22C55E | #38BDF8 |
| Sports / energy | #0A0A0A | #1A1A1A | #FFFFFF | #FF3D00 | #FFEA00 |
| Sunset / romance | #2B1B2E | #4A2545 | #FFEFE0 | #FF7A59 | #FFB4A2 |
| Eco / nature | #0F2417 | #1B3B27 | #EFF5E8 | #7BC950 | #E9C46A |

### 2.3 60-30-10, saturation and value hierarchy
- 60% dominant (background/neutral), 30% secondary (panels, large shapes), 10% accent (CTA, highlights, key word). In motion, accent area can pulse briefly above 10% during emphasis then return.
- Saturation hierarchy: reserve the highest saturation for the single thing the viewer must see; everything else saturation 0–40% of max. Background saturation <= 35% when text on top.
- Value hierarchy: three tiers — background (darkest or lightest), mid (surfaces), focus (opposite extreme). Text vs bg contrast >= 7:1 for body, >= 4.5:1 minimum.
- Dark UIs: use not-pure-black (#0B0B0C–#12100E) and not-pure-white (#F4EFE6) text to avoid halation/eye strain and compression banding.

### 2.4 Keeping a consistent palette across AI-generated shots
Problem: image/video models drift in white balance, saturation, contrast and palette between generations. Method:
1. Palette in the prompt: hex codes are weakly honored; color WORDS + lighting recipe are honored better ("teal and amber, tungsten key light 3200K, cool shadows, low saturation"). Keep an identical "style suffix" across all prompts.
2. Reference images / image-to-image / style reference (Midjourney `--sref`, Flux/Kontext reference, Runway/Veo reference frames) for look continuity; use the same seed family where supported.
3. Post normalization (deterministic, scriptable): for each clip compute mean/median luma, per-channel means (gray-world white-point), and percentile black/white points; remap to a common target (Section 3.5, Python `normalize_clip`). Then apply one show LUT.
4. Histogram/color matching: Reinhard (LAB mean/std transfer) from a hero reference frame to every shot — cheap and effective for AI clips (code in 3.9). Limit strength to 0.5–0.8 to avoid mud.
5. Unify with grain + halation + vignette applied across the timeline (adjustment-layer logic) — shared texture hides differences.
6. Verify numerically: compute average Lab color/ luma of each shot; flag |dL| > 8 or |dE| > 12 from reference for re-grade.
7. Generate at the highest resolution/bit depth available; avoid re-encoding repeatedly (use ProRes/PNG intermediates, final encode once).

---

## 3. Color Management & Grading Recipes

### 3.1 Spaces and transfer functions (cheat sheet)

| Space | Primaries | White | Transfer | Use |
|---|---|---|---|---|
| Rec.709 (BT.709) | 709 | D65 | OETF ~0.45 camera; display BT.1886 gamma 2.4 | HD video delivery |
| sRGB | 709 (same) | D65 | piecewise ~2.2 (2.2 approx; true curve has linear toe) | web, images, UI, Remotion canvas |
| Display P3 | P3 | D65 | sRGB curve (web) or 2.6 (DCI) | Apple devices, wide-gamut |
| Rec.2020 / HDR10 / HLG | 2020 | D65 | PQ (ST2084) / HLG | HDR delivery |
| ACES AP0/AP1 (ACEScg/ACEScct) | AP1 | ~D60 | linear / log | scene-referred grading |

Key facts:
- sRGB and Rec.709 share primaries; difference is the transfer curve. BT.1886 display gamma 2.4 on a dark-room reference monitor; sRGB ~2.2 piecewise is what phones/browsers/laptops show. Result: a Rec.709 video graded on a gamma 2.4 monitor looks slightly lighter/lower contrast on a 2.2 sRGB display (shadows lifted). That is the major "washed out" source in dark-heavy grades. Practical rule: grade on gamma 2.4 reference if the delivery is TV/cinema; for web/social-first content, consider grading to gamma 2.2/sRGB (Resolve: Timeline Color Space "Rec.709 (Scene)" vs output "Rec.709 gamma 2.4" vs "sRGB"), or check the result on a phone. (Debated among colorists; QuickTime/Apple applies a gamma-1.961 quirk on tagged content in some versions — historically the cause of Mac-vs-Windows differences. Always test on target device.)
- Limited (video/legal/TV) range: 8-bit Y 16–235, CbCr 16–240. Full (PC) range 0–255. Metadata flag mismatch is the source of "crushed/washed" mistakes: full-range data flagged limited looks crushed contrast ↑; limited data flagged full looks washed (gray blacks).
- H.264/yuv420p web: limited range, bt709. Use `-color_range tv`.

### 3.2 ffmpeg tagging and washed-out avoidance

Correct final export (SDR, from RGB/PNG sequence or from Remotion output):
```bash
ffmpeg -i in.mov \
  -vf "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p" \
  -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart -c:a aac -b:a 192k out.mp4
```
Notes:
- `-colorspace/-color_primaries/-color_trc` only write metadata (VUI) in the bitstream; they do NOT convert. Conversion is by `scale ... out_color_matrix` or `zscale`. For libx264, also pass `-x264-params colorprim=bt709:transfer=bt709:colormatrix=bt709:range=tv` for belt and braces.
- RGB -> YUV default matrix in swscale is bt601 unless told otherwise. ALWAYS specify `out_color_matrix=bt709` (or `zscale=matrix=709`) on RGB sources. Missing this = slightly shifted hues (reds orange, greens yellow).
- PNG/sRGB frames to Rec.709 video: sRGB curve vs BT.709 curve difference is minor; most pipelines treat as identical and rely on tags. If you want strict, use zscale: `zscale=transfer=bt709:primaries=bt709:matrix=709:range=limited` from `transferin=iec61966-2-1`.
- Check result: `ffprobe -v error -show_entries stream=pix_fmt,color_range,color_space,color_transfer,color_primaries -of default=nw=1 out.mp4`.
- Test the washed-out issue: extract a frame `ffmpeg -i out.mp4 -vf "scale=in_range=tv:out_range=full" -frames:v 1 t.png` and verify black ~ (0..3) and white ~ (252..255) for a clip that includes black/white.
- Preview players: VLC/Chrome honor tags; some social uploaders ignore them and assume bt709 limited (so tag to match). Instagram/TikTok re-encode: deliver at 1080x1920 (9:16) high bitrate (e.g. 15–25 Mbps) to survive.

Convert full-range yuvj420p/webcam or phone footage:
```bash
ffmpeg -i phone.mov -vf "scale=in_range=pc:out_range=tv" -color_range tv out.mov
```

Do not use `-vf format=yuv420p` alone on RGB input without matrix control; do not mix `yuvj420p` deprecated pix_fmt with limited flags.

### 3.3 HDR caveats
- HDR10 (PQ, BT.2020, 10-bit, x265, mastering display SEI) vs HLG. Most social platforms (Instagram, TikTok, YouTube Shorts) tone-map HDR variably; HDR iPhone clips (HLG Dolby Vision profile 8.4) appear washed/gray when treated as SDR. Convert to SDR for graded deliverables:
```bash
ffmpeg -i hdr.mov -vf "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" -c:v libx264 -crf 16 -colorspace bt709 -color_primaries bt709 -color_trc bt709 out_sdr.mp4
```
(Requires zscale/libzimg — present here.) Better quality: libplacebo `tonemapping=bt.2390` or an official Dolby/Apple LUT (iPhone HLG -> 709 LUT) via lut3d.
- Graphics generated in code are sRGB; do not place them in an HDR timeline without conversion (they'll look dim; use diffuse white ~203 nits for PQ). Default: stay SDR unless the client demands HDR.
- Never mix HDR clips and SDR graphics in one SDR export without tone-mapping first.

### 3.4 Blender AgX/Filmic -> Rec.709
- Blender 4.x default view transform is AgX (Filmic before 4.0); "Standard" is sRGB OETF clip. For renders going to video: render to OpenEXR (scene-linear Rec.709 primaries, "Linear Rec.709") or PNG 16-bit with the View Transform baked. Typical pipeline: Look = "None"/"Medium High Contrast", View = AgX, display = sRGB -> output is sRGB-encoded; treat as Rec.709-tagged in ffmpeg. For grading latitude, export EXR and transform in OCIO (Blender's config) with ACES/AgX-to-709 in Resolve or via `ociodisplay`/`ocioconvert`.
- Reference: AgX base "Linear Rec.2020 -> AgX Base -> sRGB 2.2 display". In ffmpeg only apply tags; no gamma remap needed.
- To avoid double transform: if you render with AgX baked, do NOT also apply a Rec.709-to-sRGB conversion later.
- Troy Sobotka's AgX design: desaturates/compresses highly saturated highlights gracefully; good for emissive/neon scenes. Use "Punchy" or "Golden" looks sparingly.

### 3.5 Normalize and shot-match (numeric targets)
Targets for SDR graded footage (legal range, 100 IRE scale):
- Black point: 3–5 IRE (~Y 20–25 8-bit) for natural; <=2 IRE for punchy; never clip below 0 (waveform floor).
- Diffuse white/ skin highlights: skin mid at 55–70 IRE (light skin 60–70, medium 45–60, dark 25–45); specular peaks to 90–95; absolute max 100 IRE (Y 235).
- Mid-gray ~ 40–45 IRE in Rec.709 (18% gray ~ 40 IRE at gamma 2.4 view).
- Skin tone: on the vectorscope the skin tone line is ~ 11 o'clock-ish (between R and Yl, approx 123 degrees from the +I axis marker); saturation of skin 20–35% radius, all ethnicities land on the same line; adjust only luminance.
- Saturation limits: broadcast legal chroma peak not exceeding 100% on vectorscope targets; creative maximum for most colors ~75% of target boxes; keep per-channel RGB parade within 0–100 and avoid hard clipping of any channel (blue/red clip first).
- White balance: neutral gray/white card elements R=G=B on parade; use "gray world" for AI clips when no reference.

Order of operations (Resolve node tree analog): 1) input transform / CST to working space; 2) exposure/WB (Primary offset/gain); 3) contrast & black/white point (curves/lift-gain); 4) secondary: skin, sky, noise reduction; 5) shot-match to hero; 6) creative look (LUT or build); 7) finishing: halation, glow, grain, vignette, sharpening; 8) output transform + legal clamp.

### 3.6 Core ffmpeg filter recipes

eq (basic): `eq=brightness=0.02:contrast=1.08:saturation=1.1:gamma=0.95`
- brightness range -1..1 (additive, small 0.02–0.05), contrast -1000..1000 (default 1; use 1.05–1.2), saturation 0..3 (default 1), gamma 0.1..10 (default 1; per-channel gamma_r/g/b also available). Operates in whatever RGB/YUV the filter chain has; eq works on luma in YUV so saturation affects chroma only. Prefer curves/colorchannelmixer for fine control.

colorbalance (shadows/mids/highs, -1..1): teal-orange quickly:
`colorbalance=rs=-0.08:gs=0.00:bs=0.12:rm=0.05:gm=0.0:bm=-0.04:rh=0.10:gh=0.02:bh=-0.10`
(shadows pushed to blue/cyan, highlights toward red/yellow). Add `:pl=1` (preserve lightness, `colorbalance` has no pl in older builds — use `colorlevels` / `colortemperature` alternatives).

colorchannelmixer (3x3 matrix by output channel): desaturate toward grayscale: `colorchannelmixer=.3:.4:.3:0:.3:.4:.3:0:.3:.4:.3` ; sepia: `rr=.393:rg=.769:rb=.189:gr=.349:gg=.686:gb=.168:br=.272:bg=.534:bb=.131`. Bleach bypass (see 3.7).

curves: `curves=r='0/0 0.25/0.22 0.5/0.5 0.75/0.8 1/1':g='0/0.02 1/0.98':b='0/0.04 0.5/0.5 1/0.94'` ; preset `curves=preset=increase_contrast`; lifted/ faded blacks `curves=all='0/0.06 1/1'`; S-curve `curves=all='0/0 0.25/0.20 0.75/0.82 1/1'`. Point syntax: x/y pairs in 0..1.

hue / vibrance: `hue=s=1.1`; `vibrance=intensity=0.3` (intensity -2..2; selective low-sat boost, safer than saturation for skin).

colortemperature: `colortemperature=temperature=5200` (K 1000–40000; default 6500) — warm up a cool AI clip: 5500; cool: 7500.

colorlevels (black/white points) : `colorlevels=rimin=0.06:gimin=0.06:bimin=0.06:rimax=0.96:gimax=0.96:bimax=0.96` stretches range (levels input min/max).

lut3d: `lut3d=file=look.cube:interp=tetrahedral` (tetrahedral preferred over trilinear for smoothness; default is tetrahedral in recent versions but set explicitly). lut3d expects the LUT input domain to match current RGB: apply in RGB (insert `format=gbrp` or `format=rgb24` before to avoid matrix surprises): `format=gbrp,lut3d=file=look.cube,format=yuv420p`.

Vignette: `vignette=angle=PI/4:mode=forward` (angle in radians, smaller = tighter fall-off; `eval=frame` allows animation). For custom control: use geq/overlay with a radial gradient PNG blended multiply (blend=all_mode=multiply:all_opacity=0.5).

Grain: `noise=alls=12:allf=t+u` (strength 0–100; 8–18 for fine film grain; `t` temporal (varies per frame), `u` uniform). Better filmic grain: generate noise, blur slightly, blend overlay at 8–15% opacity:
```bash
ffmpeg -i in.mp4 -f lavfi -i "color=gray:s=1920x1080,noise=alls=40:allf=t+u,gblur=sigma=0.7,format=gbrp" \
 -filter_complex "[0:v]format=gbrp[a];[a][1:v]blend=all_mode=overlay:all_opacity=0.12" out.mp4
```
Grain size should scale with resolution (sigma 0.6–1.0 at 1080p; 1.2–1.8 at 4K). Add grain AFTER scaling/upscaling and before final encode; heavier grain costs bitrate (raise CRF headroom or bitrate 30%).

Halation (glow around highlights, red-orange): 
```bash
ffmpeg -i in.mp4 -filter_complex "[0:v]split[a][b];[b]lutrgb=r='if(gt(val,200),val,0)':g='if(gt(val,200),val*0.5,0)':b=0,gblur=sigma=18[h];[a][h]blend=all_mode=screen:all_opacity=0.45" out.mp4
```
(thresholded highlights, tinted red/orange, heavy blur, screen blend). Keep opacity 0.2–0.5. Tweak threshold 200–235. TESTED GOTCHA [T·V2·ffmpeg6.1.1]: after any YUV-domain filter (eq, colorbalance, curves can renegotiate to yuv) you MUST insert `format=gbrp` before `split` / `lutrgb`, otherwise lutrgb thresholds act on the wrong planes and the glow turns magenta; `tools/color/grade.py` does this.

Bloom/glow general: split -> threshold -> gblur sigma 20–40 -> screen at 0.15–0.35.

Sharpen modestly (`unsharp=5:5:0.4:5:5:0.0`) after scaling; AI video often over-sharpened: reduce or add `gblur=sigma=0.4`.

Letterbox 2.39:1 on 16:9: `crop=iw:iw/2.39,pad=iw:ih:0:(oh-ih)/2` (crop then pad black).

### 3.7 Film looks

Kodak 2383 print emulation (neutral-ish projection print: warm highlights, teal-green shadows, strong contrast, rolled-off highlights, slightly desaturated blues). Best done via a real 2383 LUT (Resolve ships "Kodak 2383 D55/D60/D65 to Rec709"; the DCTL/LUT packs; FilmConvert/Dehancer for look+grain). Approximate in ffmpeg:
```bash
curves=all='0/0.02 0.18/0.14 0.5/0.5 0.82/0.88 1/0.97',colorbalance=rs=-0.03:bs=0.05:rm=0.03:bm=-0.02:rh=0.05:bh=-0.05,eq=saturation=0.92:contrast=1.05
```
Look characteristics: black floor ~ 2–4% (code ~ 22–28 on 8-bit), white ceiling ~ 95–97%, highlight shoulder soft, shadows slightly cyan/green, highlights slightly warm, saturation 85–95% of source.

Bleach bypass (retain silver: high contrast, low sat, gritty): blend desaturated luma over color in overlay:
```bash
ffmpeg -i in.mp4 -filter_complex "[0:v]split[c][g];[g]hue=s=0,curves=all='0/0 0.4/0.33 0.6/0.67 1/1'[gl];[c][gl]blend=all_mode=overlay:all_opacity=0.5,eq=saturation=0.75:contrast=1.1" out.mp4
```
Or simply `eq=saturation=0.55:contrast=1.2` + S-curve. Use for war/thriller/doc gritty.

Teal & orange (see Section 2.2) — ffmpeg:
```bash
-vf "colorbalance=rs=-0.05:bs=0.08:rm=-0.01:bm=0.02:rh=0.06:gh=0.015:bh=-0.06,eq=saturation=1.05:contrast=1.05,vignette=PI/5"
(TESTED: the original, stronger values (rs=-0.10 bs=0.15 rh=0.12 bh=-0.12) pushed skin tones to saturated orange and mid-grays to yellow on a test chart; the halved values above are the usable default. For a stronger look use the generated LUT at 70–100% strength instead: `python3 -I tools/color/lut.py teal_orange x.cube`.)
```
Protect skin: apply the cool push to shadows only (rs/gs/bs) and keep mids neutral; limit total `eq` saturation <=1.15.

Other looks (numbers): 
- Day-for-night (cheap): exposure -2 stops (`eq=brightness=-0.25:contrast=1.1`), colorbalance toward blue `bs=0.2 bm=0.15`, saturation 0.6.
- Faded/matte: black lift `curves=all='0/0.07 1/0.95'`, saturation 0.85.
- Vintage/Polaroid: warm `colortemperature=temperature=5000`, lifted blacks, magenta-green shift `gm=-0.03`, grain 15, vignette.
- Cyberpunk neon: boost sat 1.25, shadows magenta/blue, highs cyan, bloom 0.3 opacity.
- Noir: `hue=s=0,eq=contrast=1.25`, black 0–2 IRE, strong vignette.
- Gulf luxe / gold: warm highlights `colortemperature=temperature=4800` + `rh=0.06 gh=0.03 bh=-0.08`, saturation 1.0, subtle halation.

### 3.8 Generating .cube LUTs in Python
.cube format (Adobe/Iridas): header `TITLE "name"`, `LUT_3D_SIZE 33`, optional `DOMAIN_MIN 0 0 0` / `DOMAIN_MAX 1 1 1`; then N^3 lines "r g b" floats. Ordering: RED varies fastest, then green, then blue (loop blue outermost, red innermost). Sizes: 17 (draft), 33 (standard), 65 (high quality / large transforms). Resolve/ffmpeg/OBS all read it.

```python
import numpy as np

def write_cube(path, fn, size=33, title="studio_look"):
    # fn maps float array (...,3) in [0,1] -> (...,3)
    g = np.linspace(0, 1, size)
    # red fastest: iterate b (outer), g, r (inner)
    B, G, R = np.meshgrid(g, g, g, indexing="ij")
    rgb = np.stack([R, G, B], axis=-1).reshape(-1, 3)   # order: b,g,r loops -> r fastest
    out = np.clip(fn(rgb), 0, 1)
    with open(path, "w") as f:
        f.write(f'TITLE "{title}"\nLUT_3D_SIZE {size}\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
        for r, g_, b in out:
            f.write(f"{r:.6f} {g_:.6f} {b:.6f}\n")

def s_curve(x, k=0.35):          # contrast S-curve around 0.5
    return x + k * (x - 0.5) * (1 - np.abs(2 * x - 1)) * 1.0

def teal_orange(rgb, shadow_t=(-0.03, 0.01, 0.06), high_t=(0.05, 0.015, -0.05), sat=1.05):
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722])
    lum = lum[:, None]
    shadows = np.clip(1 - lum * 2, 0, 1)     # weight 1 at black -> 0 at mid
    highs   = np.clip(lum * 2 - 1, 0, 1)     # weight 0 at mid -> 1 at white
    out = rgb + shadows * np.array(shadow_t) + highs * np.array(high_t)
    out = s_curve(out)
    gray = (out @ np.array([0.2126, 0.7152, 0.0722]))[:, None]
    out = gray + (out - gray) * sat
    return out

write_cube("teal_orange.cube", teal_orange, 33)
```
Validate: `ffmpeg -i in.mp4 -vf "format=gbrp,lut3d=teal_orange.cube" -frames:v 1 test.png`. Identity check: write the LUT with `fn=lambda x:x` and confirm output == input (verifies channel ordering). Also generate 1D shaper LUTs for log inputs when needed.

Applying a LUT to log footage: convert first (CST) — a Rec.709 creative LUT on S-Log/LogC footage will look wrong. For AI/Remotion (already display-referred) apply creative LUTs directly; maintain intensity by mixing: `[0:v]split[a][b];[b]lut3d=...[l];[a][l]blend=all_mode=normal:all_opacity=0.7`.

### 3.9 Python shot-matching and normalization (OpenCV/NumPy)
```python
import cv2, numpy as np

def lab_stats(img):  # img BGR uint8
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    return lab.reshape(-1, 3).mean(0), lab.reshape(-1, 3).std(0)

def reinhard_match(src, ref, strength=0.7):
    sm, ss = lab_stats(src); rm, rs = lab_stats(ref)
    lab = cv2.cvtColor(src, cv2.COLOR_BGR2LAB).astype(np.float32)
    matched = (lab - sm) * (rs / (ss + 1e-6)) + rm
    out = lab * (1 - strength) + matched * strength
    return cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)

def gray_world(img):
    b, g, r = [img[..., i].mean() for i in range(3)]
    k = (b + g + r) / 3
    return np.clip(img * np.array([k / b, k / g, k / r]), 0, 255).astype(np.uint8)

def percentile_levels(img, lo=0.5, hi=99.5, black=0.04, white=0.96):
    l = np.percentile(img, [lo, hi]); 
    out = (img.astype(np.float32) - l[0]) / (l[1] - l[0])
    return np.clip(black + out * (white - black), 0, 1)
```
Apply per sampled frame, derive a per-clip correction (ffmpeg `colorbalance`/`colorlevels`/`eq` values) and apply it with ffmpeg to the whole clip; do not process every frame in Python unless needed (slow, flicker). Smooth any per-frame parameters (EMA) to avoid flicker.

### 3.10 Resolve / OCIO notes (for completeness)
- Color-managed pipeline options: DaVinci YRGB Color Managed (RCM) with Timeline = DaVinci WG/Intermediate, or ACES (ACEScct). Cullen Kelly's guidance: use DWG/Intermediate or ACES with a single well-defined output transform; don't stack multiple tone-maps; keep ODT last; use CST nodes explicitly instead of LUTs for conversions; LUTs only for creative looks.
- OpenColorIO: `ociobakelut` bakes transforms to .cube; `ocioconvert in.exr out.exr ACEScg "Output - sRGB"`; use ACES 1.3 or 2.0 config (ACES 2.0 released 2024; Resolve 19.1+/20 supports). Blender 4.x ships OCIO with AgX and Filmic.
- Resolve scripting (Python API) can render with preset "H.264 Master"; Studio version needed for external scripting/GPU effects.

---

## 4. Typography for Motion

### 4.1 Type scale (percent of frame height; px at 1080p / 2160p / 1920 wide x 1080 tall; 9:16 = 1080x1920)

Base the scale on frame HEIGHT for 16:9 and on frame WIDTH for 9:16 (vertical has narrow width, so relate to width). Modular ratio 1.25–1.333 (major third/perfect fourth) for video (bigger jumps than web because of viewing distance).

| Role | % frame height (16:9) | 1080p px | 4K px | 9:16 (1080 wide) px | Weight | Line-height (Latin) |
|---|---|---|---|---|---|---|
| Hero / title card | 14–22% | 150–240 | 300–480 | 130–200 | Bold/Black | 1.0–1.1 |
| H1 headline | 9–12% | 100–130 | 200–260 | 90–120 | Bold | 1.1 |
| H2 subhead | 5.5–7% | 60–76 | 120–150 | 56–72 | SemiBold | 1.2 |
| Body / explainer text | 4.4–5% | 48–54 | 96–108 | 44–52 | Regular/Medium | 1.3–1.4 |
| Lower-third name | 4.5–5.5% | 48–60 | 96–120 | 48–60 | SemiBold | 1.15 |
| Lower-third title/role | 3.0–3.5% | 32–38 | 64–76 | 32–38 | Regular | 1.2 |
| Caption (burned-in) | 4.0–5.0% (16:9); 4.0–4.8% of width (9:16) | 44–54 | 88–108 | 44–52 | Medium/SemiBold | 1.25–1.3 |
| Footnote / source | 2.6–3% | 28–32 | 56–64 | 28–32 | Regular | 1.3 |
| Minimum ever | 2.6% | 28 | 56 | 28 | — | — |

Arabic: multiply by 1.10–1.15 (see 5.3) and use the Arabic line-heights from 5.4.

### 4.2 Hierarchy, pairing, tracking, leading
- 3 levels max per scene (primary/secondary/tertiary). Differentiate by size ratio >= 1.5x AND weight or color, not by size alone.
- Pairing: one display + one text family, ideally superfamily or same design logic. Pair by contrast of structure (geometric display + humanist text), same x-height ratio, same stroke contrast level. Max 2 families (+ mono for data). For bilingual use a designed pair (Section 5.2).
- Tracking (Latin): large display (>= 100 px) -1% to -3%; body 0; ALL-CAPS small +4% to +10%; light-on-dark increase +1–2%. Arabic: always 0 (see 5.5).
- Leading: tight for display (1.0–1.15), 1.3–1.45 for body/caption. Optical alignment: hang punctuation, align large type to visual not box edge.
- Dark mode text: avoid thin weights (<400) below 48 px at 1080p because video compression (chroma subsampling 4:2:0, H.264 deblocking) smears thin strokes; prefer weight >= 500 for captions.
- Color text over 4:2:0: saturated red/blue text on dark backgrounds bleeds due to chroma subsampling; prefer light neutrals with brand-colored accents only on large shapes (> 40 px strokes).
- Butterick rules transferable to video: use real quotes/dashes (" " ' – —), one space after period, no faux bold/italic (use real weights), avoid all-caps for long text, limit line length (45–75 chars in print; on screen 32–42 per caption line), small caps/ligatures where supported, don't underline for emphasis (use weight/color).

### 4.3 Reading-time and duration rules
- Word-based: Latin `t = 0.5 s + words/3.0`; (e.g. 8 words -> 3.2 s). Fast readers/social: words/3.5. Slow/complex or Arabic with harakat: words/2.5.
- Character-based (subtitles standard): 15–17 characters/sec (Netflix adult: 17 cps; children 13 cps); Netflix ARABIC guide: max 42 chars/line, 2 lines, adult 20 cps / children 17 cps (SDH adult 23 / children 20) [E2·V3·2026-12]; Netflix general guide: 2 lines max, min 5/6 s, max 7 s per event [E2·V3·2026-12], min duration 5/6 s (0.83 s), max 7 s per subtitle, 2 lines max, 42 chars/line Latin.
- Min on-screen: 1.0 s for 1–2 words; hero title that is only recognized, 1.5–2 s; add 0.3–0.5 s entry before reading starts.
- Don't animate while the user needs to read: text must be static >= 80% of its life; the entrance (0.3–0.5 s) + exit (0.2–0.3 s) are extras on top.
- Reading speed table (for planning): 1 word = ~0.33 s; 5 words = 2.0 s; 10 words = 3.8 s; 15 words = 5.5 s; 20 words = 7.2 s (split across two cards past that).

### 4.4 Kinetic typography rules
1. One idea per beat; sync cut/animation to audio onset (word start, drum hits). Emphasize the semantic key word via scale (1.15–1.3x), color (accent), or weight shift, not all three.
2. Easing: ease-out cubic/quint for entrances (fast start, soft land), ease-in for exits; spring (stiffness 100–200, damping 12–20, mass 1) for playful. Avoid linear (robotic) except for scrolling credits/tickers.
3. Stagger: 2–4 frames per word (@30 fps) for word reveals; 1–2 frames per character for Latin typewriter; limit stagger total < 0.6 s.
4. Offsets small: slide 20–60 px or 5–8% of height plus opacity 0->1; larger travel (> 15% height) reads as a swipe.
5. Motion blur on fast moves (shutter 180 degrees); Remotion: `@remotion/motion-blur` `<CameraMotionBlur>` or `<Trail>` [K·V3] (not re-checked).
6. Text over footage: ensure that moving text never crosses faces; keep logos & text in safe areas; consider 3-frame hold at end before cut for legibility.
7. Never rotate/scale Arabic through non-uniform scaling that distorts the baseline; rotations OK for display words; keep baseline continuous.
8. Easing consistency: one easing family per project (design token `motion.ease`).
9. Frame rate: 24 (cinematic), 25/30 (news/social), 60 only for UI-like crisp motion; keep text positions on integer pixels at rest (avoid subpixel shimmer) — use `translate3d` rounding or snap at end of animation.
10. Frame-level legibility check: render a still at the first and last frames of every text hold; verify no clipping/overflow with bounding boxes inside title-safe.

### 4.5 Safe areas
- Broadcast: action-safe 93.5% (3.25% margin each side), title-safe 90% (5% margin). 1920x1080: title-safe box x 96–1824, y 54–1026 (title safe = 1728 x 972). Action-safe: x 62–1858, y 35–1045.
- Modern streaming/web: 5% margin acceptable; use 6–8% for rounded/OLED phones.
- 9:16 (1080x1920) social safe zones (TikTok/Reels/Shorts, vendor guides agree on a ~900x1400 common center in 1080x1920; per-app margins TikTok ~108 top/320 bottom/120 right, Reels ~210/310/84, Shorts ~120/300/96 [E5·V3·2026-12]; no official platform spec; preview each upload): keep text within x 60–960 (right 120 px reserved for like/share rail on TikTok/Reels, so content x <= 920 for text near bottom), top 250 px free (status bar/search/tabs), bottom ~ 480 px free (caption, handle, CTA bar). Center safe rect approx x 60–920, y 250–1440. Captions sit at 60–70% down: y approx 1150–1350.
- Square 1:1 (1080): 5% margins, caption at 75–85% height.
- RTL: mirror the interface rails: the TikTok engagement rail is on the right regardless of text direction, so Arabic right-aligned text on the right edge collides with it; keep Arabic right margin >= 160 px on 9:16 for lower areas.

### 4.6 Lower-thirds spec (1080p)
- Position: left edge at title-safe x=96 (Arabic: right edge at x=1824), baseline of block at y approx 840–930 (lower third of frame, above bottom title-safe 1026 minus 100 for platform).
- Bar/plate height 110–150 px; name 48–56 px SemiBold; role 30–36 px Regular, 70–80% opacity; accent bar 6–8 px wide (or 4 px underline) in accent1; padding 20–28 px; plate opacity 0.75–0.9 or gradient scrim.
- Timing: in 0.4 s (ease-out slide 40 px + fade), hold 4–6 s (min 3 s), out 0.3 s; first appearance 1–2 s after the speaker starts, never in first 0.5 s of a cut.
- Name and role from data; auto-fit: shrink font to fit max width 55% of frame; truncate with ellipsis only on role (never on names).
- Arabic version: mirror — plate anchored right, accent bar on the right edge, text right-aligned; slide in from the right.

### 4.7 Captions spec
- Font: sans, Medium/SemiBold; 4.2–4.8% of frame height (45–52 px at 1080p; for 9:16 ~ 48–56 px at 1080 width — larger because phone small).
- Chars/line: 32–42 Latin (target <= 37 for vertical); Arabic 28–36; max 2 lines; break at phrase boundaries (not after articles/prepositions; keep names together); balanced lines (bottom line shorter or equal).
- Position: bottom center, 8–12% from bottom in 16:9; vertical 9:16: y approx 62–72% down; keep consistent per video; move up when lower-third present.
- Legibility: Option A white text + 8–12 px black stroke (stroke-linejoin round; paint-order stroke fill) + soft shadow (0 2 8 rgba(0,0,0,.6)); Option B semi-opaque box rgba(0,0,0,0.55–0.7) with padding 0.3em 0.5em radius 8–12 px; Option C (word-highlight "karaoke" style): current word in accent color/scale 1.08 with others 70% opacity; highlight box animating behind the active word (very trending for social).
- Highlight rules: 1 word at a time active; max 3–4 highlight colors; do not change layout (no per-word reflow) — reserve space by laying out the full line and changing color/opacity only.
- Timing: caption lead 0–100 ms before audio; min duration 1.0 s; max 7 s; gap >= 2 frames between consecutive captions.
- Accessibility: also deliver separate SRT/VTT for platforms (sidecar) in addition to burned-in when possible.
- Emoji: render via Noto Color Emoji; test in Chrome render.

### 4.8 Legibility over footage
- Scrim: gradient from bottom `linear-gradient(to top, rgba(0,0,0,.65) 0%, rgba(0,0,0,.35) 40%, transparent 100%)` over the bottom 35–45% of the frame; for top titles invert. Tinted scrim (brand bg color at 70–85% alpha) looks more designed than black.
- Backdrop blur panel: `backdrop-filter: blur(16–28px) saturate(1.2)` + rgba(10,10,12,0.35–0.5) — in Remotion/Chrome works in video frames; in ffmpeg use `boxblur`/`gblur` on a cropped region then overlay.
- Dim footage: `eq=brightness=-0.08` or multiply layer 0.7 behind the text zone.
- Rule: measure contrast under the text region: compute mean luma of the region (Python) and choose text color: if L* > 60 use dark text/ scrim; else white. Require >= 4.5:1 worst-case (use the 90th percentile bright pixel, not mean).
- Don't use thin outlines alone; no drop shadow with hard offset (retro); keep shadow blur 6–12 px, opacity 0.4–0.6.
- Text on busy AI imagery: always scrim or panel; never rely on the image being dark.

---

## 5. ARABIC TYPOGRAPHY IN VIDEO (deep)

### 5.1 Why Arabic is different (mechanics you must respect)
- Script is cursive, right-to-left, with contextual shaping: each letter has up to 4 forms (isolated, initial, medial, final). The shaping engine (HarfBuzz in Chrome/Skia, FreeType+HarfBuzz in ffmpeg/libass) selects forms and applies OpenType features: `init`, `medi`, `fina`, `isol`, `rlig` (required ligatures like lam-alef), `liga`, `calt`, `mark`/`mkmk` (diacritic placement), `curs` (cursive attachment), `kern`, optionally `salt`, `ss01..` (stylistic sets, e.g. Naskh vs Ruqaa variants).
- Letters connect on the baseline; vertical metrics are large: dots, hamza, and harakat (fatha U+064E, damma U+064F, kasra U+0650, shadda U+0651, sukun U+0652, tanwin U+064B–064D) sit above/below and need extra leading.
- Diacritics (tashkeel) are optional; for video, use full harakat for religious/Quranic/poetry/children's content; omit for news/business (improves legibility at small size).
- Persian/Urdu variants (Farsi: پ چ ژ گ; ک ی; Urdu Nastaliq style) need font support; do not use an Arabic-only font for Persian text (letter forms ي vs ی, ك vs ک differ).

### 5.2 Recommended fonts by mood (licensing)
All items below are on Google Fonts under SIL Open Font License (OFL) unless stated — free for commercial use incl. video, embedding, modification; cannot sell the font itself standalone. Licence re-checked via Fontsource API (all listed Google families = OFL-1.1) [E2·V3·2026-12]. Weights verified there: Cairo 200–900 (variable), Tajawal 200/300/400/500/700/800/900 (static), IBM Plex Sans Arabic 100–700 (static), Noto Sans/Kufi Arabic 100–900 (variable), Noto Naskh 400–700 (variable), Almarai 300/400/700/800 (static), Readex Pro 200–700 (variable), Alexandria 100–900 (variable), Lalezar 400, Reem Kufi 400–700 (variable), Amiri 400/700, Aref Ruqaa 400/700, Marhey 300–700 (variable), El Messiri 400–700 (variable), Changa 200–800 (variable).

| Font | Style/mood | Weights | Notes / Latin pairing |
|---|---|---|---|
| Cairo | modern, clean geometric-Kufi/Naskh hybrid; neutral, versatile; excellent for UI, titles, news | 200–1000 variable | Latin part is Source Sans-ish (built in); fits corporate/news/social |
| Tajawal | clean, slightly condensed, good for captions and UI; wide weight range | 200–900 | Pairs with Inter/Poppins |
| IBM Plex Sans Arabic | technical, neutral, corporate/tech, great legibility, matches IBM Plex Sans Latin | 100–700 | Best "designed bilingual pair" with IBM Plex Sans; tech/finance/explainers |
| Noto Sans Arabic / Noto Kufi Arabic / Noto Naskh Arabic | most complete coverage, Naskh for body, Kufi for geometric headlines, Sans UI | 100–900 | Safe fallback; Noto Naskh for long-text readability |
| Almarai | rounded-ish friendly modern, good bold weights | 300–800 | Social/lifestyle |
| Readex Pro | extended Lexend-based, highly readable, variable (incl. wide "HEXP" axis) | 160–700 | Education/readability-focused content; pairs w/ Lexend |
| Alexandria | geometric, versatile, variable, modern/trendy | 100–900 | Marketing, social; Latin is geometric |
| Lalezar | heavy display, chunky, expressive | 400 | Titles/hero words only (not body) |
| Reem Kufi | Kufi geometric, strong, modern-heritage | 400–700 | Titles, logos, Ramadan/heritage-modern |
| Amiri | classical Naskh (Bulaq press inspired), elegant, supports full harakat | 400,700 | Books, Quran-adjacent, poetry, heritage, long form |
| Aref Ruqaa | Ruqaa (handwriting) style, compact, friendly, flowing | 400,700 | Friendly headlines, greetings, kids, social |
| Marhey | playful variable round, quirky | 300–700 | Kids/fun |
| El Messiri | Latin-Arabic display (Messiri), contemporary calligraphic feel | 400–700 | Branding, headlines, culture |
| Harmattan, Lateef, Scheherazade New | Naskh/Nastaliq-leaning, long text and extended Unicode coverage | — | Scheherazade New: scholarly; Lateef: Sindhi/Urdu-like |
| Changa / Changa One, Mada, Baloo Bhaijaan 2, Rubik (Arabic subset in Rubik) | display/rounded/geometric | various | Rubik Arabic coverage not re-checked [K] |
| Katibeh, Lemonada, Mirza, Jomhuria, Vibes, Rakkas | display/decorative | 400 | Short titles only |
| Noto Nastaliq Urdu | Nastaliq (Urdu/Persian poetry) | 400–700 | Needs very tall line-height (1.9–2.2) |
| Playpen Sans Arabic / Gulzar / Blaka | handwritten/ display | — | casual [K] availability not checked |
| Thmanyah typeface ("Line Eight" / خط ثمانية, from Thmanyah media) | contemporary editorial | — | Free download (email gate) from the official page; commercial use allowed per FAQ (logos, branding, web, apps, print); NO redistribution of font files; do not imply endorsement; not on Google Fonts/Monotype [E2·V3·2026-12, help-center summary only; read the full licence before delivery] |
| 29LT Bukra / Zarid (Sans, Serif, Text, Slab) / Azal / Kaff | high-end contemporary Arabic-Latin families (Pascal Zoghbi, 29 Letters) | many | COMMERCIAL: purchase "video/broadcast/app" license; desktop license does NOT cover embedding or broadcast unless stated. Excellent Latin+Arabic harmony |
| Lyon Arabic (Commercial Type) | editorial serif, Naskh-informed, with Lyon Latin | — | COMMERCIAL |
| Frutiger Arabic, DIN Next Arabic, Helvetica Neue Arabic, Neue Haas Grotesk Arabic, Sharp Sans Arabic, Tahoma/Segoe UI (OS fonts) | Monotype/Linotype foundry | — | COMMERCIAL; check broadcast license; Tahoma/Segoe are OS-licensed, not redistributable |
| Dubai font (Dubai Font by Dubai government) | free of charge under the Dubai Executive Council EULA v1.00 with conditions on embedding in commercial products/e-publications (Wikipedia lists "Proprietary"; aggregators say free) [E5·V2·2026-12] — read EULA before embedding; modern, clean | 4 weights | Common in UAE |
| STC / Mobily / Etisalat brand fonts | proprietary | — | Do not use |

Mood to font quick map:
- News/business/corporate: IBM Plex Sans Arabic, Cairo, Noto Kufi Arabic, Tajawal.
- Tech/futuristic: IBM Plex Sans Arabic, Alexandria, Readex Pro, Noto Kufi.
- Premium/luxury/editorial: Amiri (serif), Noto Naskh Arabic, 29LT Zarid Serif/Lyon Arabic (commercial) ; pair with a high-contrast Latin serif (Playfair/Cormorant) at gold-on-black.
- Heritage/Ramadan/Islamic: Amiri, Reem Kufi (geometric Kufi), El Messiri, Aref Ruqaa for greetings; Thuluth/Diwani calligraphy as images/vector (not fonts) for logos & Eid/Ramadan titles.
- Friendly/social/kids: Almarai, Marhey, Aref Ruqaa, Baloo Bhaijaan 2, Lalezar for punchy hooks.
- Education/readability: Readex Pro, Noto Naskh Arabic, Tajawal.
- Captions: Tajawal Medium/Bold, Cairo SemiBold, IBM Plex Sans Arabic SemiBold, Almarai Bold, Noto Kufi Arabic SemiBold — high x-height, open counters, clear dots.
- Poetry/Quran text: Amiri Quran, Scheherazade New, Noto Naskh Arabic with full tashkeel; never use decorative fonts for Quranic text, and always check text accuracy with an Arabic-proficient reviewer.

Calligraphy styles (what, when):
- Naskh: clear, regular, the default text face (printing, Quran in many editions). Use for body, subtitles-in-heritage content.
- Thuluth: monumental, curvy with stacked compositions; mosque inscriptions, titles for religious/official content, logos. Typically artwork, not fonts. (Fonts: "Thuluth" display designs exist; check.)
- Diwani / Jali Diwani: Ottoman chancery; ornamental, dense, rising lines; invitations, greetings, historical docs; hard to read, use short phrases.
- Kufi: geometric, angular; modern headline/logos; Square Kufic for tile-like designs (Allah/Muhammad, Ramadan graphics).
- Ruqaa (Riq'a): fast handwritten, compact; everyday writing; friendly titles, comics, ads, Egyptian/Levant feel.
- Nastaliq: Persian/Urdu poetry; hanging diagonal baseline; very tall line spacing.
- Maghribi: North African/Andalusian; heritage content from Morocco/Algeria/Tunisia.
- Muhaqqaq/Rayhani: formal classical Quran; rarely needed.
Rule: calligraphy-as-art (Thuluth/Diwani/Square Kufic) = produce as SVG/PNG assets or from a licensed calligrapher/library; do not synthesize from random fonts. Keep calligraphic text <= 4 words and ensure the translation/subtitle is shown in readable Naskh/Sans.

### 5.3 Size adjustment vs Latin
- Arabic glyph bodies are smaller on the same em box (small x-height relative to em; the baseline-to-top letter height ("alef height") is about 70–75% of Latin cap height at the same font-size in many fonts). Rule of thumb: Arabic font-size = Latin font-size x 1.10–1.20 for equal visual size; for Cairo/Tajawal/Almarai +8–12%; Amiri/Naskh +15–20%; Reem Kufi +10%; Readex Pro/Alexandria +5–10% (they're built with larger bodies).
- Verify by measuring: render the Latin word (x-height) and Arabic (height of medial letters e.g. ب body "tooth", and alef height) side by side; adjust `size-adjust` in `@font-face` (CSS descriptor `size-adjust: 112%`) per font to normalize — best practice when mixing runs inline (Remotion/Chrome supports `size-adjust`).
- Weight pairing: Arabic often appears one weight heavier at the same nominal weight vs Latin; match by stroke thickness — pair Arabic 500 with Latin 400 in light-on-dark; check by eye.
- Baseline alignment in mixed lines: Latin and Arabic baselines differ in optical center; the Arabic baseline sits visually lower; adjust with `vertical-align`/`transform: translateY(-0.04em)` on the Arabic run for inline mixing, or use separate boxes.
- Minimum Arabic caption size: 4.4–5% of frame height (48–54 px at 1080p), because tiny dots and diacritics vanish in compression.

### 5.4 Line-height, spacing, alignment
- Line-height: body/captions 1.5–1.7; headlines 1.25–1.4 (Arabic headlines can't go as tight as Latin 1.0–1.1 without collisions with dots/hamza/shadda); with full harakat 1.8–2.0; Nastaliq 1.9–2.2; Kufi headlines may go 1.2.
- Paragraph spacing: >= 0.6em; letter-spacing: 0 (see 5.5); word-spacing: +0–10% fine for justification (use `word-spacing: 0.05em` sparingly).
- Alignment: right-aligned by default (`text-align: start` with `dir=rtl` gives right). Centered titles OK. Never justify short video text (rivers). If justification used, use kashida justification (`text-justify: inter-character` ... in CSS3, `text-justify: kashida` is not generally supported in Chrome) — avoid.
- Containers: widths measured to fit up to 28–36 chars per line; Arabic words are long-ish; prefer width 60–70% for center cards.
- Clip/overflow: bounding box of Arabic text must include diacritic overhang: add padding-top/bottom 0.25em to any `overflow:hidden` mask or animation mask, otherwise dots/harakat get cut (common bug in reveal masks).

### 5.5 Letter-spacing, kashida/tatweel, justification
- `letter-spacing` != 0 on Arabic: CSS Text 3 says a UA that cannot stretch cursive text without breaking joins "must not apply spacing between any pair of that script's typographic letter units at all" [E2·V2·2026-12]. TESTED in headless Chromium (Playwright, 2026-12): `letter-spacing:.12em` on Arabic kept letters joined and only widened word gaps (spec-compliant) [T·V3·chromium-playwright]. Caveat: non-default letter-spacing turns off optional `liga` in browsers, so fonts that implement lam-alef via `liga` (not `rlig`) can lose it; Firefox/Safari/other engines and bug reports vary [E5]. Policy: set `letter-spacing: 0 !important` for `:lang(ar)`/Arabic runs; apply tracking tokens only to Latin runs. If tracking is part of the brand, use `letter-spacing` on the Latin span only.
- To widen/stretch a word (headline fills width, "justified title"): use kashida (tatweel U+0640, ـ) inserted between joinable letters — rules: only after letters that join to the next (ب ت ث ج ح خ س ش ص ض ط ظ ع غ ف ق ك ل م ن ه ي), not after non-joiners (ا د ذ ر ز و), usually insert at the preferred points (before final form of ي/ن/ة? rules: Kashida is usually placed in the middle-lowest priority: after seen/sheen/sad/dad strokes first; never at the end of a line; never before alef/lam-alef... avoid within lam-alef ligature; at most 1 per word (2 for long words), proportionally distributed, not in short words). Font-quality: tatweel looks good only if the font's connection is horizontal on the baseline; it may disconnect in some fonts (test).
- Better: choose a font with width axis (Readex Pro HEXP, Cairo variable? (no width), "Noto Kufi Arabic"), or switch weight to alter extension; or scale the line horizontally via `transform: scaleX(1.05)` max +-5% (distorts; keep small).
- Do not use fake kashida via repeated U+0640 beyond 3 consecutive.
- OpenType `jalt` (justification alternates) and `cswh`, `calt` exist in premium fonts; enable with `font-feature-settings: "jalt" 1` if font supports (Amiri has some contextual alternates), verify visually.

### 5.6 Harakat (diacritics) rules
- Use font with correct `mark/mkmk` positioning (Amiri, Scheherazade New, Noto Naskh, Cairo, Tajawal OK); test with fully vocalized strings.
- Add line-height >= 1.8; avoid text-shadow with large blur that fills diacritics; stroke width <= 8% of font-size so marks don't blob.
- Don't apply `text-transform` (no effect on Arabic anyway) nor `font-variant: small-caps`.
- When removing harakat for stylistic reasons: do it only with the author's approval (changes meaning in some words, e.g. دَرَسَ vs دُرِسَ).
- Normalize input: strip tatweel/hidden characters when searching; keep U+200F (RLM) controls where needed.
- Quranic text: use Unicode Quranic annotation signs with dedicated fonts (Amiri Quran, KFGQPC Uthmanic Hafs — license: licence not checked [K]); verify text accuracy against Tanzil.net/King Fahd Complex data.

### 5.7 Animating Arabic without breaking ligatures
Problem: splitting a string into one `<span>` per character (the common GSAP SplitText/Remotion per-letter pattern) breaks contextual shaping — each span is shaped alone -> isolated forms, disconnected letters (and may even reverse order if the container isn't RTL). Correct approaches (ordered by safety):
1. Per-WORD animation: split on spaces, wrap each word in `display:inline-block` span (inside `dir="rtl"` container). Joining stays intact inside a word. Stagger direction: first word is on the RIGHT, so index order in DOM order of RTL flow runs right-to-left naturally (DOM order = logical order). Use `unicode-bidi: isolate` on spans if mixing.
2. Per-LINE reveal with mask/clip: `clip-path: inset(0 0 0 100%)` -> `inset(0 0 0 0%)` animating the clip edge from right to left (reveal direction matches reading) — do NOT use `inset(0 100% 0 0)` direction. Add vertical padding for diacritics.
3. Gradient wipe (mask-image linear-gradient with `to left`), opacity and blur reveals, and typewriter-by-clip: reveal progressively by clipping the whole shaped line (the text is already laid out in final form; reveal is a clip) — the safe "typewriter" for Arabic; it will reveal visually-complete shapes without re-shaping (note: the letters appear in final contextual form even before "typed", which looks right).
4. True per-glyph animation (letter bounce) with correct shaping: extract glyph outlines via HarfBuzz (harfbuzzjs / opentype.js with shaping (opentype.js lacks full shaping; use `harfbuzzjs` + `fontkit`) -> get positioned glyph IDs & clusters; convert to SVG paths per glyph; animate paths. Joined glyphs overlap/touch in cursive; animating them independently shows the cursive shapes (they're already contextual glyph forms because the SHAPING happened on the whole string first). This preserves forms. Alternatively use DOM with `Range.getClientRects()` per grapheme cluster measured from the whole shaped line and overlay clipped copies: render the full line N times, each clipped (`clip-path: inset()`) to one glyph's rect, then animate each clipped copy — keeps shaping since each copy is the full string. Cheap and robust for <= 20 letters.
5. Using `Intl.Segmenter('ar', {granularity: 'grapheme'})` to get user-perceived characters (keeps base + diacritics together) when needing char-level splits for non-visual purposes (counting, caret) — NOT for per-element rendering.
6. Avoid `transform: scale/rotate` on individual letter spans; avoid `text-rendering: optimizeSpeed` (can disable shaping/kerning); keep `text-rendering: optimizeLegibility` and `font-kerning: normal`; `-webkit-font-smoothing` irrelevant.
7. Variable-font weight animation (`font-variation-settings: "wght" 400->800`) on a whole Arabic line is safe and elegant (Cairo, Tajawal static? choose variable: Cairo, Alexandria, Readex Pro, per Fontsource metadata, variable axes exist for Cairo, Alexandria, Readex Pro, Noto Sans/Kufi/Naskh, Reem Kufi, El Messiri; Tajawal, IBM Plex Sans Arabic, Almarai, Amiri are static only [E2·V3·2026-12]).
8. Word-by-word karaoke captions: highlight by changing color on each word span (not per letter), width stays constant if weight/size don't change.
9. In motion graphics tools (After Effects): modern AE uses a universal text engine (the old Preferences > Type > Text Engine switch was removed Dec 2021 [E4·V2·2026-12]; legacy projects may still need the "Middle Eastern and South Asian" engine); set RTL via the Paragraph panel button/Essential Graphics; "Animators" per-character use whole-word shaping? — in AE, per-character animators operate on characters with shaping preserved to an extent but joined letters separate visually when offset; recommended: animate per word/line there as well. Avoid Arabic in legacy "Latin" engine (disconnected letters). Premiere/AE no longer expose a Text Engine preference (removed Dec 2021; universal engine) [E4·V2·2026-12].
10. Always run a "shaping canary" frame render and compare against Chrome's static render (Section 5.9).

### 5.8 RTL layout and motion direction
- Layout mirroring: logo placement, lower-third plate, bullet lists, timelines, progress bars, charts' axis (time flows right-to-left in many Arabic infographics; bar charts: first category on the right; but number lines/charts using Western numerals typically remain LTR in practice — pick convention per publication; for Arabic news, time axes run right-to-left more often than not [K] confirm per client style).
- Motion: entries from right edge toward left (slide-in `translateX(+60px -> 0)`), exits to the left; carousel advances leftward; wipes right-to-left; "next" arrows point left, "back" right; counters/progress fill from right.
- Don't mirror: images of people/products, play/pause icons (media control triangles don't flip), clocks, logos, charts of real-world direction (maps), phone/camera UI, numerals, Latin brand names, code, video timelines (play head moves LTR in tools), mathematical graphs.
- Mixed bidirectional: keep a block-level direction per element; for mixed-script paragraphs, set `dir="rtl"` base on Arabic paragraphs, wrap Latin names with `<bdi>` or `<span dir="ltr">`; put `unicode-bidi: plaintext` for user-provided content of unknown direction; use isolates (U+2066 LRI, U+2067 RLI, U+2068 FSI, U+2069 PDI) rather than legacy embeddings (LRE/RLE) when inserting strings programmatically.
- Common bidi bugs: trailing punctuation jumping to the wrong side ("Hello!" at the end of Arabic sentence; ensure `dir=rtl` so the period appears on left end); parentheses mirrored incorrectly in neutral runs; numbers with separators (1,000.50; 12:30; 5-10; +966 50 123 4567; percentages 20% vs %20) — Arabic percent `٪` (U+066A) vs `%`; Arabic decimal separator `٫` (U+066B) and thousands `٬` (U+066C). URL/email inside Arabic: wrap with `dir=ltr` span + `unicode-bidi: isolate`. A Latin word at the end of an Arabic line followed by punctuation: wrap in LRM/RLM, or `bdi`.
- Truncation: ellipsis on the left end; use `text-overflow: ellipsis` with `direction: rtl`.

### 5.9 Rendering Arabic: Chrome/Remotion, ffmpeg, AE, Resolve, canvas
Remotion (Chromium headless, shaping by HarfBuzz via Skia) — Arabic works natively if:
1. Fonts loaded before render: use `@remotion/google-fonts/Cairo` with `loadFont("normal", {weights:["400","700"], subsets:["arabic","latin"]})` (pass `subsets:['arabic','latin']`; per Remotion docs v4 calling loadFont() with no args loads ALL subsets/weights (heavy, many network requests), and from v5 `weights` and `subsets` arrays are mandatory or it throws [E2·V3·2026-12]. Fontsource-style subset files split Arabic and Latin, and the Arabic subset lacks e.g. the em dash and Latin letters, producing tofu or fallback glyphs [T·V3·fontsource5.3.1]). Or `@remotion/fonts` `loadFont({family, url: staticFile('...woff2'), weight})`, or CSS `@font-face` with `delayRender`/`continueRender` to await `document.fonts.ready` — fonts loading late produce fallback frames flicker.
2. Set `lang="ar"` and `dir="rtl"` on the text container (Remotion's root is a div; set attributes in your component). `lang` drives font fallback and locale-specific forms (e.g., Urdu/Persian digits and glyph variants).
3. Provide a fallback stack: `font-family: "Cairo", "Noto Sans Arabic", "Noto Naskh Arabic", sans-serif;` and install Noto fonts in the render container (Linux Docker images lack Arabic fonts: `apt-get install fonts-noto-core fonts-noto-ui-core fonts-hosny-amiri fonts-kacst` or ship fonts explicitly). Missing fonts -> tofu boxes or disconnected glyphs.
4. Avoid CSS that breaks shaping: `letter-spacing != 0`, `font-variant-ligatures: none`, `text-rendering: optimizeSpeed`, `-webkit-text-stroke` big widths (stroke each glyph overlapping at joins visible: use `paint-order: stroke fill` and moderate stroke or use text-shadow outline ring instead), `text-transform`, splitting into char spans.
5. SVG `<text>` in Chrome shapes Arabic fine; `<textPath>` Arabic works but joins can degrade on tight curves; Canvas `fillText` in Chrome shapes Arabic and supports `direction="rtl"`, `ctx.lang` (Chrome), `ctx.letterSpacing` must be "0px" for Arabic. Three.js `TextGeometry`/troika-three-text: troika supports bidi/shaping with some caveats (it implements its own via `typr.js`? partial Arabic support [K]) — prefer rendering Arabic text to a texture from DOM/Canvas for WebGL.
6. Lottie/Skia/Rive: Lottie (bodymovin) text layers do not shape Arabic reliably (Lottie web renders text as SVG per glyph — joins broken unless converted to outlines). Convert to outlines/shapes before export; Rive RTL/shaping support not checked [K].
7. Canary string test (render this and eyeball the PNG): `بسم الله الرحمن الرحيم — لا إله إلا الله — ١٢٣٤٥ 12345 — مرحبًا Hello — كَتَبَ` expected: connected letters, lam-alef ligature (لا), shadda/fatha marks correctly on top, numerals sequence order preserved, `Hello` kept LTR inside the RTL line. Plus `لله` (lam-lam-ha with the Allah ligature in some fonts).
8. Server rendering consistency: pin the Chromium version (Remotion downloads its own) because HarfBuzz/font fallback differ; embed fonts; keep a regression test comparing Arabic reference frames (SSIM) after dependency upgrades.

ffmpeg `drawtext`:
- TESTED [T·V2·ffmpeg6.1.1+harfbuzz+fribidi]: with `text_shaping=1` Arabic joins correctly, is RTL, and harakat (fatha/shadda) attach (Amiri, Cairo, Tajawal, Noto Naskh, IBM Plex Sans Arabic all OK). With `text_shaping=0` letters render in isolated forms and the word order is reversed (LTR). A missing/invalid `fontfile` silently draws NOGLYPH boxes. WOFF must be converted to TTF/OTF first (fontTools `font.flavor=None`). Requires `--enable-libfreetype --enable-libharfbuzz --enable-libfribidi` (this machine: yes). `text_shaping=1` default (when available). Arabic works with `text_shaping=1` and a font file having Arabic glyphs: 
```bash
ffmpeg -i in.mp4 -vf "drawtext=fontfile=/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf:text='مرحبا بالعالم':fontsize=64:fontcolor=white:x=(w-text_w)/2:y=h-160:borderw=3:bordercolor=black:text_shaping=1" out.mp4
```
- Limitations: no automatic line breaking/justification; bidi mixed lines depend on fribidi default paragraph direction (auto-detected from first strong char); multi-line via `textfile=`; shadow/box okay; `fontfile` must be an installed path (TTF/OTF; variable fonts need instance picking — drawtext can't select variation axes in older builds; use static instances); emoji not supported in color. Escaping: use `textfile=` with UTF-8 to avoid shell/quote issues.
- TESTED libass/`ass=` filter [T·V2·ffmpeg6.1.1]: pure-Arabic lines shape and join correctly with `fontsdir=`; BUT mixed Arabic+Latin+digits lines were laid out with an LTR base direction (Arabic words in RTL order inside, yet Latin/digits placed to the right of the Arabic and `(20%)` mis-ordered) and prefixing U+200F (RLM) or wrapping in U+202B/U+202C did NOT change it. Workaround: keep Arabic and Latin in separate events/positions, or render mixed lines in Chromium (correct bidi, see section 10). Note the Arabic-only Fontsource subset has no Latin glyphs, so Latin fell back to another font.
- Better path for subtitles: libass (ASS) with `subtitles=file.ass:fontsdir=fonts` or `ass=file.ass` — libass uses HarfBuzz shaping (libass >= 0.14 with harfbuzz) and fribidi; ASS `\fn`, `\fs`, `\bord`, `\shad`, `\an2/\an8` alignments; for RTL put `{\rtl}`? (not supported — rely on auto-detect; use RLM U+200F at line start to force RTL paragraph). ASS style `Encoding: 178` (Arabic) is a legacy; use 1 (default) with UTF-8. For karaoke: `\k` tags operate per word fine; per-letter `\k` breaks joins? libass applies `\k` per run of chars; splitting inside a word with inline tags changes styles and can break shaping — keep tag boundaries at word boundaries (libass shapes across style runs only if the font/size equal; color changes alone preserve shaping in newer versions, but avoid).
- SRT burn-in: `subtitles=in.srt:force_style='FontName=Tajawal,FontSize=26,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=1,MarginV=60,Alignment=2'` (ASS font size is relative to PlayResY 288 by default for SRT conversions -> scale: use `original_size=1920x1080` argument or convert to ASS with PlayResY=1080).
- PIL/Pillow: needs libraqm for Arabic shaping (`ImageFont.truetype(..., layout_engine=ImageFont.Layout.RAQM)`); without raqm, letters are unshaped. Preprocess option: `arabic_reshaper` + `python-bidi` (`get_display`) produce presentation-form strings for non-shaping renderers (OpenCV putText cannot do Arabic; use PIL path). These produce Presentation Forms-B (U+FE70–FEFF) which lose harakat positioning quality and can't be selected/searched; use only as last resort.
- OpenCV `cv2.putText` — no Arabic (Hershey). MoviePy TextClip (ImageMagick/Pillow) — shaping depends on backend/pango (ImageMagick with pango = OK).
- Cairo/Pango (`pangocairo`) shapes and bidi-handles properly; good for Python renders.

After Effects / Premiere / Resolve / CapCut:
- AE: Preferences > Type > Text Engine = "Middle Eastern and South Asian" (the "World-Ready Layout" composer; — NOTE: Adobe removed the Text Engine preference in the Dec 2021 release; a universal text engine now handles all scripts and RTL/LTR is set in the Paragraph panel / Essential Graphics [E4·V2·2026-12, Adobe community/release-notes reports; no official help page retrieved]); Paragraph panel RTL button (Right-to-left text direction) ; for Arabic digits setting in Character panel "Digits: Hindi/Arabic"(Hindi digits). Premiere: Text Engine selection in Preferences; Essential Graphics text with RTL toggle; MOGRT keeps text engine of authoring.
- DaVinci Resolve: Text+ supports Arabic shaping but RTL direction support has been inconsistent (Fusion Text+ needs a font with good support and can reverse order or leave letters disconnected in some builds. Evidence is forum-only and conflicting (Resolve 15: Fusion Arabic unconnected; a Resolve 18 beta tester reports native Arabic working) [E5·V3·2026-12]; no Blackmagic doc found — test on the installed build). Workaround: render Arabic text as PNG/ProRes 4444 alpha from Chrome/Remotion and import as media. Fusion `Text3D` similar issues.
- CapCut / Canva: support Arabic reasonably for captions; limited font control.

### 5.10 Mixing Arabic, English, numerals
- Pair fonts by shared metrics; set Arabic font first in `font-family` so Arabic glyphs come from the Arabic font while Latin falls to the second (or define Latin range via `unicode-range` `@font-face`). Better: use Arabic fonts with integrated Latin designed together (IBM Plex Sans Arabic has no Latin? — it includes Latin in newer releases? Fontsource ships a Latin subset for IBM Plex Sans Arabic [E2·V3·2026-12]; Cairo, Tajawal, Almarai, Alexandria, Readex Pro include Latin).
- Digits: Arabic-Indic (U+0660–0669) ٠١٢٣٤٥٦٧٨٩ vs Extended Arabic-Indic (Persian/Urdu U+06F0–06F9) ۰۱۲۳۴۵۶۷۸۹ (۴ ۵ ۶ differ from Arabic ٤ ٥ ٦). Choose by audience: Egypt/Levant/Gulf commonly Arabic-Indic in editorial but Western digits dominate in Gulf UI/brands, social, prices; Maghreb: Western. Iran: Persian digits. Rule: one numeral system per video; charts/data/dates for finance: Western; religious/heritage/poetic: Arabic-Indic.
- Convert programmatically (`str.translate` with mapping) at the content layer, not by font hack; font `locl`/`lnum` features don't convert digits.
- Number animation (counters): Arabic-Indic digits are fine to tick, but each digit changes width differently — use tabular figures (`font-variant-numeric: tabular-nums`) if font supports; else fixed-width containers per digit with `direction:ltr` (numbers read left-to-right as written even in Arabic text: "١٢٣" is read in order of most significant digit first, displayed left-to-right as bidi treats digits as weak LTR).
- Units/currency: SAR "ر.س", AED "د.إ", EGP "ج.م", USD "$": place per local convention; ensure number+currency isn't reordered: wrap as one `bdi` isolate and test.
- Dates: Gregorian vs Hijri: label both when relevant; names of months differ by region (Levant: كانون الثاني/شباط; Gulf/Egypt: يناير/فبراير). Use `Intl.DateTimeFormat('ar-SA'|'ar-EG'|'ar-AE', {calendar:'islamic-umalqura'})` — default `ar-SA` yields Hijri calendar with Arabic-Indic digits; add `-u-nu-latn` to force Western digits (`ar-EG-u-nu-latn`).
- Dialect/tone: MSA for broadcast; keep dialect only for casual social; ensure typography check by a native reviewer — typos in Arabic text are costly. Never auto-translate then ship without review.

### 5.11 Arabic captions styling specifics
- Font: Tajawal Bold/Medium, Cairo SemiBold, IBM Plex Sans Arabic SemiBold, Almarai Bold; size 4.4–5% of frame height (1080p: 48–54 px; 9:16: 52–60 px).
- Max 2 lines x 28–36 chars; breaks at phrase boundaries; do not break between a proclitic (و، ف، ب، ل، ك، ال) and its word (the clitic is attached; the break is by word spacing anyway but avoid leaving "و" or "في" at line end: keep with next word); no hyphenation in Arabic.
- Reading speed: Netflix Arabic spec allows up to 20 cps adult / 17 kids (SDH 23/20) [E2·V3·2026-12]; for burned-in social captions plan 12–15 cps (E5 default). Provide `dur = 0.7 + words/2.6`.
- Stroke/shadow: outline 2–3 px at 1080p (or box) — thick strokes break diacritics; no stroke wider than 8% font-size; prefer box (rgba(0,0,0,.6), radius 10) or soft shadow on busy footage.
- Highlight: karaoke by word color (accent). For emphasis in the middle of RTL, bold the word via weight (variable) while ensuring width doesn't reflow (reserve extra width/with `font-synthesis: none` to prevent faux bold).
- Bilingual captions (Arabic + English): Arabic line top? Convention: the main language nearest the bottom; second language above or below in 70–80% size, lighter weight; each as separate block with its own dir.
- Punctuation: Arabic comma ، (U+060C), semicolon ؛, question mark ؟ (U+061F) — use these, not Latin , ; ? (look wrong mid-RTL in fonts and mirror oddly). Quotation marks « » (they mirror automatically); Arabic ellipsis ... as three dots fine. Parentheses ( ) auto-mirror by bidi.
- Sidecar files: WebVTT supports `align:right`/bidi; SRT with UTF-8 BOM-less; mark RTL via `‫`(RLE) legacy or RLM at start of lines to avoid trailing-punctuation issues on players that don't auto-detect.

### 5.12 Arabic motion-design style conventions
- Visual identity: geometric patterns (girih/arabesque/mashrabiya, 8-fold stars) as backgrounds at 5–12% opacity; gold (#C8A165/#D4AF37) on deep green/black/navy; keep patterns low-contrast behind text.
- Entry from right; staggered word reveals right-to-left; lines wipe from right; counters rolling; calligraphy "draw-on" reveals via stroke-dashoffset on outlined paths (for Thuluth/Diwani artwork assets) — draw order follows actual stroke order only if the artwork was traced stroke-wise; otherwise use mask reveals.
- Avoid: mirrored Latin text (flipping a LTR layout by `scaleX(-1)` mirrors the glyphs — never flip the canvas); Latin-style tight tracking; ALL-CAPS-style emphasis (no equivalent; use weight/color/size); italics (no Arabic italic; slanting Arabic is considered typographically wrong — use weight/color instead) — ensure `font-style: italic` not applied to Arabic (synthetic oblique distorts joins).
- Emphasis devices in Arabic: color, weight, size, underline highlight box (marker), enclosing in a pill; not italics, not letter-spacing, not all-caps.

---

## 6. Layout, Composition & Accessibility

### 6.1 Grids (16:9 1920x1080)
- 12-column grid: outer margin 96 px (5% title-safe horizontally; 5% of height vertical = 54 px but use 96 for consistency), gutter 24 px, column width = (1920 - 2*96 - 11*24)/12 = (1728 - 264)/12 = 122 px. Baseline grid 8 px (spacing scale multiples of 8; 4 for hairlines). 4K: multiply x2 exactly (so design in 1080p units, scale with `deviceScaleFactor`/CSS zoom 2 in Remotion `scale` option).
- Vertical 9:16 (1080x1920): 6-column grid, margin 60–72 px, gutter 24 px, col width = (1080 - 2*72 - 5*24)/6 = (936-120)/6 = 136 px; vertical safe: top 250, bottom 480 (see 4.5).
- Square 1:1 (1080): 6 columns, margin 60.
- RTL: grid mirrors; columns numbered from the right; the "primary" side is the right.
- Rule of thirds + golden section for subject; text blocks align to column edges; optical center slightly above geometric center (45% down).
- Alignment: one strong alignment axis per scene (left in LTR; right in RTL); center only for titles/CTAs.

### 6.2 Visual hierarchy and reading patterns
- Z-pattern (sparse layouts: logo top-left -> CTA top-right -> diagonal -> bottom right) and F-pattern (text-heavy) are web studies; for video, attention goes (1) motion, (2) faces, (3) high contrast/saturated areas, (4) text. Use motion + contrast to direct, and one focal element per beat.
- For RTL audiences the scanning patterns mirror: Z becomes mirrored-Z (starts top-right) and F becomes mirrored-F — place logo top-right, CTA bottom-left for Arabic layouts (but keep CTA near the reading end).
- Negative space: at least 35–45% of the frame empty in typographic cards; minimum padding around text blocks = 1x cap height (Latin) / 1x font-size (Arabic); line length 55–65% frame width for headlines.
- Layer depth order: bg (blur/dim) -> mid graphics -> text -> highlight; use at most 3 depth levels.
- Rhythm: keep recurring elements (logo bug, lower third, captions) in identical positions across scenes; change only on purpose.

### 6.3 Design tokens (scales)
- Spacing (px at 1080p): 4, 8, 12, 16, 24, 32, 48, 64, 96, 128 (x2 for 4K).
- Radii: 4 (tags), 8 (chips/buttons), 16 (cards), 24 (panels), 999 (pills). Match the rounded-ness to the typeface (geometric fonts = rounder radii).
- Shadow levels (video-ready: softer & larger because of dark footage): e1 `0 2 8 rgba(0,0,0,.25)`, e2 `0 8 24 rgba(0,0,0,.30)`, e3 `0 16 48 rgba(0,0,0,.35)`; glow `0 0 32 accent@.35`.
- Stroke widths: 2 (hairline), 4, 8 (thick), consistent with font weight.
- Logo bug: 4–6% of frame width, top-right (LTR) / top-left (RTL), 70–85% opacity, within title-safe.
- Brand kit components: logo (SVG primary + mono + reversed), color tokens, type tokens, motion tokens, lower-third template, caption style, title card, end card, background loops, audio sting.

### 6.4 Accessibility
- WCAG 2.2 contrast: body text >= 4.5:1; large text (>= 24 px regular or >= 18.66 px bold in CSS px; in video use >= 5% frame height) >= 3:1; UI components/graphics >= 3:1; (WCAG 3 / APCA: target Lc 75+ for body, Lc 60+ for large; video text on busy backgrounds -> use APCA with scrim). Compute: L = 0.2126 R + 0.7152 G + 0.0722 B (linearized sRGB: c<=0.04045? c/12.92 : ((c+0.055)/1.055)^2.4); ratio = (L1+0.05)/(L2+0.05).
```python
def lum(hexc):
    h=hexc.lstrip('#'); r,g,b=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    f=lambda c: c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4
    return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b)
def contrast(a,b):
    la,lb=sorted((lum(a),lum(b)),reverse=True); return (la+0.05)/(lb+0.05)
```
- Examples: #F4EFE6 on #0B0B0C ~ 17:1; #C9A24A (gold) on #0B0B0C ~ 8.6:1; #D4AF37 on #0E2A24 ~ 7:1; #2F80ED on #0A2540 ~ 3.1:1 (large only). Run the check in CI on every palette pair.
- Color-blind safety (8% of men; ~4.5% of people): never encode meaning by red vs green alone; add shape/label/pattern; use Okabe-Ito palette (categorical, safe for deuteranopia/protanopia/tritanopia): black #000000, orange #E69F00, sky blue #56B4E9, bluish green #009E73, yellow #F0E442, blue #0072B2, vermillion #D55E00, reddish purple #CC79A7. For sequential: viridis/cividis; diverging: blue-orange (not red-green). Simulate with `colorspacious`/`daltonlens` Python libs or Resolve's/ffmpeg `colorblind` pipelines (ffmpeg has no built-in; use matrices via colorchannelmixer: deuteranopia approx `rr=.625:rg=.375:gr=.7:gg=.3:bg=.3:bb=.7`, protanopia `rr=.567:rg=.433:gr=.558:gg=.442:bg=.242:bb=.758`).
- Photosensitivity (Harding FPA / WCAG 2.3.1 / ITU-R BT.1702, Ofcom): no more than 3 flashes in any one second (a flash = pair of opposing luminance changes of >= 10% of max relative luminance where the darker is below 0.80; red flashes: saturated red transitions are stricter); flashing area limit: below 25% of the 10-degree visual field (approx 341x256 CSS px at 1024x768 viewing); avoid regular patterns (stripes/checkerboards/spirals) of high contrast covering large screen area; avoid rapid full-screen strobing cuts, white flash transitions (limit to <= 2 flashes/sec and soften with 6+ frame ease/decay and 30% opacity peak); test with the free PEAT (Trace Center) or Harding FPA (commercial). Add automated check: compute per-frame mean luminance and count sign changes >= 0.1 within sliding 1 s windows.
- Motion sensitivity: avoid sustained large-scale parallax/zoom/shake > 5 s; provide calmer variant.
- Captions/subtitles as accessibility: always provide; audio descriptions optional; provide sufficient reading time; avoid text only in color; keep text size >= 4% frame height.
- Language tag metadata: set `language=ara` on the audio/subtitle streams via ffmpeg `-metadata:s:a:0 language=ara`.

---

## 7. Design-Token Template (video brand kit, EN + AR)

```json
{
  "$schema": "video-brand-kit/1.0",
  "name": "Studio Default",
  "canvas": {
    "landscape": {"w": 1920, "h": 1080, "fps": 30, "safe": {"title": 0.90, "action": 0.935}, "grid": {"cols": 12, "margin": 96, "gutter": 24}},
    "portrait":  {"w": 1080, "h": 1920, "fps": 30, "safe": {"top": 250, "bottom": 480, "left": 60, "right": 120}, "grid": {"cols": 6, "margin": 72, "gutter": 24}},
    "color": {"space": "rec709", "range": "tv", "pix_fmt": "yuv420p"}
  },
  "color": {
    "bg":        {"value": "#0B1620", "role": "background 60%"},
    "surface":   {"value": "#12303B", "role": "panels 30%"},
    "text":      {"value": "#F2EDE4"},
    "textMuted": {"value": "#B8B2A7"},
    "accent1":   {"value": "#E8892B", "role": "CTA/emphasis 10%"},
    "accent2":   {"value": "#2EC4B6"},
    "success": "#22C55E", "warning": "#F2C94C", "danger": "#E63946",
    "scrim": "linear-gradient(to top, rgba(11,22,32,.80) 0%, rgba(11,22,32,.35) 45%, rgba(11,22,32,0) 100%)",
    "contrastChecks": {"text/bg": 15.2, "accent1/bg": 7.0, "min": 4.5}
  },
  "typography": {
    "en": {"display": {"family": "Poppins", "weight": 700, "tracking": "-0.02em", "lh": 1.1},
           "text":    {"family": "Inter", "weight": 500, "tracking": "0", "lh": 1.35},
           "mono":    {"family": "JetBrains Mono"}},
    "ar": {"display": {"family": "Cairo", "weight": 800, "tracking": "0", "lh": 1.35, "sizeAdjust": 1.10},
           "text":    {"family": "Tajawal", "weight": 500, "tracking": "0", "lh": 1.65, "sizeAdjust": 1.10},
           "caption": {"family": "IBM Plex Sans Arabic", "weight": 600, "tracking": "0", "lh": 1.6, "sizeAdjust": 1.08},
           "heritage":{"family": "Amiri", "weight": 700, "lh": 1.8, "sizeAdjust": 1.18},
           "fallback": ["Noto Sans Arabic", "Noto Naskh Arabic", "sans-serif"],
           "numerals": "latn", "numeralsAlt": "arab", "kashida": "off", "diacritics": "off"},
    "scale_pct_of_height": {"hero": 0.16, "h1": 0.10, "h2": 0.062, "body": 0.046, "caption": 0.046, "lowerName": 0.05, "lowerRole": 0.032, "footnote": 0.028},
    "letterSpacingArabic": 0
  },
  "layout": {"spacing": [4, 8, 12, 16, 24, 32, 48, 64, 96, 128], "radius": {"chip": 8, "card": 16, "panel": 24, "pill": 999},
             "shadow": {"e1": "0 2px 8px rgba(0,0,0,.25)", "e2": "0 8px 24px rgba(0,0,0,.30)", "e3": "0 16px 48px rgba(0,0,0,.35)"},
             "logoBug": {"widthPct": 0.05, "anchorLTR": "top-right", "anchorRTL": "top-left", "opacity": 0.8}},
  "direction": {"en": "ltr", "ar": "rtl", "entryFrom": {"ltr": "left", "rtl": "right"}, "mirrorIcons": ["arrow", "chevron", "back", "next"], "neverMirror": ["logo", "play", "clock", "photo", "numerals"]},
  "motion": {
    "fps": 30,
    "ease": {"in": "cubic-bezier(0.4,0,1,1)", "out": "cubic-bezier(0,0,0.2,1)", "inOut": "cubic-bezier(0.65,0,0.35,1)", "spring": {"stiffness": 140, "damping": 16, "mass": 1}},
    "durations_frames": {"textIn": 12, "textOut": 8, "stagger": 3, "lowerThirdIn": 12, "lowerThirdHold": 150, "lowerThirdOut": 9, "transition": 12},
    "readingTime": {"baseSec": 0.6, "wordsPerSec": {"en": 3.0, "ar": 2.6}, "minSec": 1.0, "maxSec": 7.0},
    "arabicAnimation": {"unit": "word", "revealDirection": "right-to-left", "perLetter": false, "maskPaddingEm": 0.25},
    "flashLimitPerSec": 3
  },
  "captions": {"fontPctOfHeight": 0.046, "maxLines": 2, "maxCharsPerLine": {"en": 38, "ar": 32}, "style": "box", "box": {"bg": "rgba(0,0,0,.6)", "radius": 10, "padX": 0.5, "padY": 0.3},
               "stroke": {"widthPct": 0.05, "color": "#000"}, "highlight": "word-color", "position": {"landscape": 0.88, "portrait": 0.68}},
  "grade": {"lut": "luts/studio_look.cube", "lutStrength": 0.8, "blackIRE": 4, "whiteIRE": 95, "saturationMax": 1.15,
            "finishing": {"grain": {"alls": 12, "opacity": 0.12, "sigma": 0.8}, "halation": {"threshold": 210, "blur": 18, "opacity": 0.3}, "vignette": "PI/5"}},
  "export": {"codec": "libx264", "crf": 16, "preset": "slow", "tags": {"colorspace": "bt709", "color_primaries": "bt709", "color_trc": "bt709", "color_range": "tv"}, "audio": {"codec": "aac", "bitrate": "192k", "lufs": -14, "truePeak": -1.0}}
}
```

Remotion usage sketch (reading tokens, RTL aware):
```tsx
import {loadFont} from '@remotion/google-fonts/Cairo';
const {fontFamily} = loadFont('normal', {weights: ['400','700','800'], subsets: ['arabic','latin']});
export const ArTitle: React.FC<{text: string; frame: number}> = ({text, frame}) => {
  const words = text.split(/\s+/);                      // per-WORD split only
  return (
    <div dir="rtl" lang="ar" style={{fontFamily, letterSpacing: 0, lineHeight: 1.4, fontSize: 108 * 1.1,
         display:'flex', flexWrap:'wrap', gap:'0 0.3em', justifyContent:'flex-start'}}>
      {words.map((w, i) => {
        const p = Math.min(1, Math.max(0, (frame - i * 3) / 12));
        return <span key={i} style={{display:'inline-block', opacity:p, transform:`translateX(${(1-p)*40}px)`}}>{w}</span>;
      })}
    </div>);
};
```
(In an RTL flex container, the first word sits on the right; positive translateX start means entering from the right.)

Shaping canary helper (Python, Pillow+raqm) to assert pipeline correctness:
```python
from PIL import Image, ImageDraw, ImageFont, features
assert features.check("raqm"), "install libraqm for Arabic shaping"
f = ImageFont.truetype("Cairo-Regular.ttf", 72, layout_engine=ImageFont.Layout.RAQM)
im = Image.new("RGB",(1400,200),"black"); d=ImageDraw.Draw(im)
d.text((1380,40),"بسم الله الرحمن الرحيم", font=f, fill="white", anchor="ra", direction="rtl", language="ar")
im.save("canary.png")
```

---

## 8. Agent Instructions (operational checklist for Claude Code as director)

1. Brief intake: determine language(s) (AR/EN/both), audience region (Gulf/Levant/Egypt/Maghreb) -> numeral system, dialect, fonts, mood palette. Choose a palette from 2.2 or build one (hue + harmony), write a color script (2.1) and design tokens (Section 7) BEFORE any asset generation. Save tokens as `brand.json`; every component reads from it (no hard-coded hex/px).
2. Prompting AI visuals: append the style suffix derived from the palette (color words + lighting + saturation), constant across shots; request clean negative space where text will go (e.g., "empty dark area in left third"); for Arabic content request no text in the generated image (models mangle Arabic script) — all Arabic text is composited in code.
3. NEVER let an image/video model render Arabic (or any) text that must be correct; generate plates without text and composite text in Remotion.
4. Grade pipeline per shot: ingest -> probe (ffprobe color tags/range/pix_fmt) -> normalize (range/WB/black-white via colorlevels, gray-world) -> match to hero (Reinhard strength 0.6) -> apply show LUT at 70–85% -> finishing (halation 0.2–0.3, grain, vignette) -> audit.
5. Audit numbers (automated): for each shot sample frames; compute luma percentile P0.5 (target 3–6% of range), P99.5 (target 92–97%), mean Lab distance to hero (< 12), clipping (< 0.5% pixels at 0 or 255 in any channel), skin-tone hue check where faces (hue angle ~15–35 deg HSV range). Fail -> re-grade.
6. Export: single encode with the 3.2 command; verify with ffprobe; verify washed-out check via frame extraction; deliver both 16:9 and 9:16 variants with their own safe areas.
7. Text: scale from tokens (percent of frame height), compute reading time (4.3), check inside title-safe, check contrast vs actual footage region (4.8) and add scrim if < 4.5:1, ensure no overlap with platform UI (9:16).
8. Arabic hard rules: lang/dir attributes; Arabic-capable font loaded with the arabic subset; letter-spacing 0; per-word or mask animation only; line-height >= 1.5; size +10%; right-aligned, entries from right; one numeral system; Arabic punctuation; no italics; no Latin-style all-caps; no per-letter spans; padding for diacritics in masks; render canary frame first and visually inspect it (view the PNG) before rendering a full video; keep a native-speaker QA step for any customer-facing Arabic copy.
9. Tool choice for Arabic: Remotion/Chrome (best) > ASS via libass+harfbuzz (good for captions) > ffmpeg drawtext w/ text_shaping (ok for simple single-line) > Pillow+raqm (ok for stills) > Lottie/OpenCV (no). Verify with `ffmpeg -hide_banner -buildconf | grep -E "fribidi|harfbuzz"` before using drawtext.
10. Accessibility gates: contrast script on every token pair; flash detector on final video (<= 3 flashes/s; avoid red flashes); color-blind sim for charts; always ship captions (SRT/VTT) alongside.
11. When uncertain about a font license, default to OFL Google Fonts; flag commercial families (29LT, Lyon, Monotype) for human licensing check before delivering broadcast work.
12. Keep outputs reproducible: store LUTs, brand.json, ffmpeg command lines and font files with the project; pin Remotion + Chromium versions; log hashes of fonts.
13. Common failure triage: washed-out -> check range flags/tags & double tone mapping; crushed blacks -> full-range flagged limited; disconnected Arabic letters -> per-letter spans or non-shaping renderer or letter-spacing; reversed Arabic word order -> missing dir/rtl or non-bidi renderer; tofu boxes -> missing font subset in container; clipped diacritics -> mask padding; flicker in text -> fonts not loaded before frame render (delayRender); banding in gradients -> add 1–2% noise/dither (grain) and encode 10-bit (`-pix_fmt yuv420p10le`, profile high10) for archives, 8-bit for social.

---

## 9. Sources (with URLs)

Sources 1–48 are the first-pass reference list (not all re-fetched; see section 9b for what was actually fetched in the second pass and section 10 for gaps).

Color theory & psychology
1. Patti Bellantoni, "If It's Purple, Someone's Gonna Die" (Focal Press) — https://www.routledge.com/If-Its-Purple-Someones-Gonna-Die/Bellantoni/p/book/9780240805412
2. Pixar color scripts (The Art of Pixar / Lou Romano, Pixar) — https://www.pixar.com/ and https://www.artofpixar.com (overview); Domee Shi/Ralph Eggleston color script discussions
3. Wikipedia Color script — https://en.wikipedia.org/wiki/Color_script
4. Adobe Color / color harmonies — https://color.adobe.com
5. Okabe-Ito palette — https://jfly.uni-koeln.de/color/
6. Color-blind simulation (Machado 2009) — https://www.inf.ufrgs.br/~oliveira/pubs_files/CVD_Simulation/CVD_Simulation.html

Color management & grading
7. DaVinci Resolve Reference Manual (Color management, scopes) — https://www.blackmagicdesign.com/products/davinciresolve/training
8. Mixing Light (Patrick Inhofer) — https://mixinglight.com
9. Cullen Kelly, Lowepost & YouTube channel — https://www.cullenkelly.com
10. ACES documentation — https://docs.acescentral.com
11. OpenColorIO docs — https://opencolorio.readthedocs.io
12. Blender manual, Color Management (AgX/Filmic) — https://docs.blender.org/manual/en/latest/render/color_management.html
13. Troy Sobotka AgX — https://github.com/sobotka/AgX
14. ffmpeg filters documentation (lut3d, colorbalance, colorchannelmixer, curves, eq, vignette, noise, zscale, colortemperature, colorlevels) — https://ffmpeg.org/ffmpeg-filters.html
15. ffmpeg colorspace/ range wiki — https://trac.ffmpeg.org/wiki/colorspace
16. Adobe/Iridas .cube spec — https://wwwimages2.adobe.com/content/dam/acom/en/products/speedgrade/cc/pdfs/cube-lut-specification-1.0.pdf
17. Kodak Vision Premier 2383 print stock — https://www.kodak.com/en/motion/product/print-film/2383/
18. FilmConvert — https://www.filmconvert.com ; Dehancer — https://www.dehancer.com
19. ITU-R BT.709 / BT.1886 / BT.2100 — https://www.itu.int/rec/R-REC-BT.709 , https://www.itu.int/rec/R-REC-BT.1886
20. Reinhard et al., "Color Transfer between Images" (2001) — https://www.cs.tau.ac.il/~turkel/imagepapers/ColorTransfer.pdf

Typography & motion
21. Matthew Butterick, Practical Typography — https://practicaltypography.com
22. EBU R95 / R 95 safe areas; BBC/ITU safe-area guidance — https://tech.ebu.ch/docs/r/r095.pdf
23. Netflix Timed Text Style Guide (general + Arabic) — https://partnerhelp.netflixstudios.com/hc/en-us/articles/215758617
24. Remotion docs (fonts, @remotion/google-fonts, rendering, i18n) — https://www.remotion.dev/docs/fonts and https://www.remotion.dev/docs/google-fonts
25. Material Design motion (easing/duration) — https://m3.material.io/styles/motion
26. Apple HIG Typography & right-to-left — https://developer.apple.com/design/human-interface-guidelines/typography and https://developer.apple.com/design/human-interface-guidelines/right-to-left
27. Reddit communities: r/colorists, r/typography, r/graphic_design, r/MotionDesign (threads on Arabic text in After Effects, washed-out exports, safe zones) — https://www.reddit.com/r/colorists/ , https://www.reddit.com/r/typography/ , https://www.reddit.com/r/MotionDesign/

Arabic typography
28. Google Fonts Arabic catalogue — https://fonts.google.com/?subset=arabic
29. Google Fonts Knowledge: Arabic script — https://fonts.google.com/knowledge/glossary/arabic_script (and introducing Arabic script guides)
30. Unicode UAX #9 Bidirectional Algorithm — https://www.unicode.org/reports/tr9/ ; UAX #53 Arabic Mark Rendering — https://www.unicode.org/reports/tr53/
31. W3C Arabic Layout Requirements (alreq) — https://www.w3.org/TR/alreq/
32. W3C i18n bidi articles (isolates, bdi) — https://www.w3.org/International/articles/inline-bidi-markup/
33. HarfBuzz & OpenType Arabic shaping spec — https://learn.microsoft.com/en-us/typography/script-development/arabic ; https://harfbuzz.github.io
34. Khatt Foundation (Arabic type) — https://www.khtt.net
35. 29LT (Bukra, Zarid, Azal) — https://29lt.com
36. Lyon Arabic (Commercial Type) — https://commercialtype.com/catalog/lyon_arabic
37. IBM Plex Sans Arabic — https://github.com/IBM/plex
38. Amiri — https://github.com/aliftype/amiri ; Cairo — https://github.com/Gue3bara/Cairo ; Tajawal — https://github.com/aliftype/tajawal (repo owners not re-checked)
39. SIL Open Font License — https://openfontlicense.org
40. Adobe After Effects: Middle Eastern and South Asian text engine — https://helpx.adobe.com/after-effects/using/creating-editing-text-layers.html (search "Middle Eastern")
41. Pillow ImageFont layout engines (raqm) — https://pillow.readthedocs.io/en/stable/reference/ImageFont.html
42. FFmpeg drawtext docs (text_shaping) — https://ffmpeg.org/ffmpeg-filters.html#drawtext-1
43. libass — https://github.com/libass/libass
44. MDN: CSS `letter-spacing`, `unicode-bidi`, `size-adjust`, `Intl.Segmenter` — https://developer.mozilla.org/en-US/docs/Web/CSS/letter-spacing , .../unicode-bidi , .../@font-face/size-adjust , .../Intl/Segmenter
45. CSS Text Module Level 3 (letter-spacing & cursive scripts) — https://www.w3.org/TR/css-text-3/#letter-spacing-property

Accessibility
46. WCAG 2.2 (1.4.3 Contrast, 2.3.1 Three Flashes) — https://www.w3.org/TR/WCAG22/
47. Harding FPA & ITU-R BT.1702 — https://www.itu.int/rec/R-REC-BT.1702 ; Trace PEAT — https://trace.umd.edu/peat/
48. APCA contrast — https://git.apcacontrast.com/documentation/APCA_in_a_Nutshell.html

---
### 9b. Sources fetched in the second pass (2026-12)
- https://www.remotion.dev/docs/google-fonts/load-font ; https://www.remotion.dev/docs/fonts ; https://www.remotion.dev/docs/captions
- https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html ; https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- https://www.w3.org/TR/css-text-3/#cursive-tracking
- https://partnerhelp.netflixstudios.com/hc/en-us/articles/215517947 (Arabic) ; https://partnerhelp.netflixstudios.com/hc/en-us/articles/215758617 (general) ; https://backlothelp.netflix.com/hc/en-us/articles/215274938 (Arabic 50 cpl QC ceiling per search summary)
- https://api.fontsource.org/v1/fonts/{cairo,tajawal,ibm-plex-sans-arabic,noto-sans-arabic,noto-kufi-arabic,noto-naskh-arabic,almarai,readex-pro,alexandria,lalezar,reem-kufi,amiri,aref-ruqaa,marhey,el-messiri,changa}
- https://ask.thmanyah.com/hc/en-001/articles/45993930027281-Thmanyah-Font-for-Everyone
- https://www.fontsquirrel.com/license/dubai ; https://en.wikipedia.org/wiki/Dubai_(typeface)
- https://v-fonts.com/publishers/29lt ; https://www.29lt.com
- https://forum.blackmagicdesign.com/viewtopic.php?p=579761 (Resolve Arabic RTL) ; https://community.adobe.com/t5/after-effects-discussions/text-engine-missing-from-my-after-effects-type-preferences/m-p/13613045
- https://adaptlypost.com/en/blog/social-media-safe-zones-2026-complete-guide ; https://reap.video/blog/short-form-video-safe-zones ; https://vidpros.com/vertical-video-safe-zone/
- https://blog.frame.io/2024/02/12/davinci-resolve-color-management-vs-aces-which-should-you-choose/ ; https://lowepost.com/forums/topic/1144-resolve-gamma-24-vs-rec709-scene/
- Bugzilla/WebKit letter-spacing+Arabic reports: https://bugs.webkit.org/show_bug.cgi?id=195745 ; https://bugzilla.mozilla.org/show_bug.cgi?id=1342835
- Not retrievable (blocked/empty): trac.ffmpeg.org/wiki/colorspace (Anubis), helpx.adobe.com AE text page (403), developer.chrome.com letter-spacing (404), ffmpeg.org filters doc (only first 100k chars returned), fonts.google.com knowledge pages (JS).

---

## 10. Test log (this container, 2026-12-10) and Gaps

Tools saved: `video-studio/tools/color/lut.py`, `video-studio/tools/color/grade.py`, `video-studio/tools/type/arabic_text_test.mjs` (usage at top of each file). Fonts: Fontsource npm packages (@fontsource/cairo, tajawal, ibm-plex-sans-arabic, noto-naskh-arabic, amiri 5.3.1) unpacked to the scratchpad and WOFF->TTF converted with fontTools; github.com/google/fonts raw returned 403 via the proxy, npm worked.

Findings (screenshots viewed):
1. drawtext + text_shaping=1: all five fonts rendered "بسم الله الرحمن الرحيم" joined, RTL, with kashida-free ligatures and lam-alef correct; harakat on كَتَبَ correct. text_shaping=0: isolated letters, LTR order. Em dash missing in subset -> tofu box. [T]
2. ASS via `ass=...:fontsdir=`: Arabic joins; mixed-direction lines wrong base direction; RLM/RLE no effect. Digits ١٢٣٤ render in the font's Arabic-Indic form. [T]
3. Chromium (Playwright): row-by-row canary - normal OK; letter-spacing .12em joined (word gaps wider); per-letter spans broken (isolated/disconnected forms); per-word OK; clip-path inset reveal from the right OK; mixed bidi line (dir=rtl, lang=ar) laid out correctly with Latin kept LTR, digits and "(20%)" correct. [T]
4. `.cube`: identity LUT error 1/255; teal-orange LUT at 100% gives cool shadows / warm highlights, skin to orange-amber; usable at 70–80%. Full chain (LUT 70% + look + halation 0.3 + vignette PI/5 + grain 10) renders correct after format=gbrp fix; vignette PI/5 is strong on small frames (use PI/4 for subtler). Output mp4 verified by ffprobe: yuv420p, tv, bt709/bt709/bt709. [T]

Gaps & unverified:
- [K] ffmpeg swscale default RGB->YUV matrix = bt601 when unspecified (ffmpeg docs fetch blocked/empty; commonly reported). Always pass out_color_matrix=bt709.
- [K] BT.1886 vs sRGB "washed out" magnitude and Apple/QuickTime gamma behaviour; sources are forum/mailing-list only.
- [K] Kodak 2383 numbers (black floor 2–4%, white 95–97%) are practitioner approximations; the ffmpeg 2383 recipe is an approximation, not a measured emulation.
- [K] Vectorscope skin-line angle (~123 deg) and IRE targets: practitioner convention, not re-fetched.
- [K] Google Fonts pages themselves (specimen pages are JS apps) were not fetched; licence/weights came from Fontsource API mirroring Google Fonts.
- [K] Quranic fonts (Amiri Quran, KFGQPC) licences; Rubik Arabic coverage; Noto Nastaliq/Playpen availability; Remotion motion-blur API version.
- [E5] Platform safe zones are vendor-derived; platforms change UI and now auto-captions overlay in 2026.
- [E5] Resolve Arabic Text+ behaviour on current builds not tested (no Resolve here).
- [K] Pillow raqm path tested only for availability (features.check('raqm') True), not rendered.
- [K] After Effects/Premiere behaviour: forum-derived; no Adobe help page retrieved.
- Not tested: Remotion render itself (a separate agent owns tools/remotion-kit); Lottie/Rive/troika Arabic support; Netflix cps applies to subtitles, not burned-in social captions.
- Several first-draft numbers remain defaults (E5/K): size multipliers, kashida rules, reading-time formulas, type-scale percentages; treat as overridable defaults, not rules.
