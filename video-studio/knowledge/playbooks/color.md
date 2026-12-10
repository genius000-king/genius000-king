# Colour and visual identity playbook

> Scope: colour as a system of decisions for identity, motion graphics, video, 3D, UI, social and Arabic/RTL work. Produced with `00-methodology/EXPERTISE-PROTOCOL.md` on 2026-12. Consumers: studio-director, color-typography, motion-design-code, blender-3d, ai-image-generation, ai-video-generation, visual-direction, qc-review, the intake layer.

## 1. Taxonomy

Practitioners split colour work by the decision being made, not by colour theory chapters. Each leaf says what job it solves.

**T1 Working models and gamut** — pick the model by the job.
- T1.1 Perceptual spaces (OKLab / OKLCH): build ramps, tints, shades and gradients where equal steps look equal. Job: scales and interpolation.
- T1.2 HSL / HSV: picker convenience only. Job: none in a system — its L is not perceived lightness (yellow and blue at "50 %" differ hugely).
- T1.3 Value / luminance (CIE L*, OKLab L, relative luminance Y): the hidden axis that carries hierarchy and legibility. Job: greyscale test, contrast.
- T1.4 Device spaces and gamut: sRGB (web/UI), Display P3 (modern phones, wide-gamut accents), Rec.709 / BT.1886 (SDR video delivery), CMYK / spot (print), Rec.2020/PQ (HDR, out of scope here). Job: deciding which colours survive the medium.

**T2 Relationships** — what a colour looks like is decided by its neighbours.
- T2.1 Value structure (light/dark pattern, notan): read first, at thumbnail size.
- T2.2 Temperature (warm/cool relative, never absolute).
- T2.3 Saturation / chroma hierarchy: who is allowed to be intense.
- T2.4 Hue relationships: harmony schemes (analogous, complementary, split, triad) as starting hypotheses; gamut masking.
- T2.5 Context effects: simultaneous contrast, assimilation, Bezold effect, Helmholtz–Kohlrausch (chroma reads brighter), Hunt/Stevens (bright surround raises perceived colourfulness/contrast).
- T2.6 Dominance and proportion: dominant / subordinate / accent area; 60-30-10 as a default, broken on purpose.

**T3 Palette construction**
- T3.1 Sources: brand meaning, subject matter, reference image, light of a place, materials of a culture, the product itself.
- T3.2 Roles: background, surface (1–3 elevations), ink (text), muted ink, border/divider, primary, secondary, accent, highlight, semantic (success/warning/danger/info), data.
- T3.3 Scales: 10–12-step tonal ramps in a perceptual space, with step jobs (bg, hover, border, solid, text).
- T3.4 Neutrals: tinted greys keyed to the brand hue.
- T3.5 Count: how many hues an identity carries; how many a frame carries.
- T3.6 Testing: greyscale test, contrast matrix, CVD simulation, in-context mockups, the "remove one colour" test.

**T4 Colour for storytelling (video, 3D, animation)**
- T4.1 Colour script: colour arc across beats; contrast/affinity changes track intensity.
- T4.2 Colour as cue: character, place, time, faction, memory/flashback.
- T4.3 Light colour vs object (local) colour: key/fill temperature, ambient bounce, atmospheric perspective.
- T4.4 Grading intent: normalise → match → look; skin-tone integrity; "look" as a story decision.

**T5 Identity systems**
- T5.1 Primary brand colour(s) and the secondary/expressive system.
- T5.2 Colour on photography and on video (overlays, duotone, tinting rules).
- T5.3 Light and dark modes / inversions.
- T5.4 Touchpoints: screen, social, motion, signage, print, merchandise; spec values per medium (HEX/RGB, CMYK, Pantone).
- T5.5 Guideline enforcement: do/don't, ratios, forbidden combinations.

**T6 Accessibility and legibility**
- T6.1 Text contrast: WCAG 2.x ratio (legal baseline) vs APCA Lc (perceptual, polarity-aware).
- T6.2 Colour-vision deficiency safety: redundancy (shape, position, label), lightness separation.
- T6.3 Captions and type over moving footage: boxes, scrims, shadows, local contrast.
- T6.4 Non-text contrast: icons, UI boundaries, data marks.

**T7 Medium specifics**
- T7.1 Screen: emissive colour, OLED black smear, gradient banding (8-bit), dithering/grain.
- T7.2 Video: legal/limited range, Rec.709 tags, skin-tone line, grading order, compression of saturated reds and gradients.
- T7.3 3D: albedo (base colour) ranges vs lit colour, view transform (AgX/Filmic), light temperature effect on material read.
- T7.4 Print: CMYK gamut loss, rich black, spot colours (brief).

**T8 Data and diagrams**
- T8.1 Categorical (distinct hues, matched lightness), T8.2 sequential (monotone lightness), T8.3 diverging (two hues around a neutral midpoint), T8.4 highlight-and-grey (one story colour, rest neutral).

**T9 Culture**
- T9.1 Arab and Gulf colour usage that matters in practice (national/sectoral colours, religious contexts, desert/sea light).
- T9.2 Myths: universal colour-meaning charts.

## 1b. Decision questions (written before search; each answered in §3/§4/§6)

Models and gamut
- DQ-01 Which space do I build scales and gradients in, and when is HSL acceptable?
- DQ-02 When should I use P3 colours, and what happens to them in Rec.709 video or sRGB?
- DQ-03 How do I check value structure quickly, and what does a failing greyscale look like?

Relationships
- DQ-04 When should a piece be monochrome/analogous vs carry a complementary accent, and how much area does the accent get?
- DQ-05 How do I use simultaneous contrast deliberately (make a colour look more saturated, warmer, lighter) instead of suffering from it?
- DQ-06 How do I set a saturation hierarchy so that the frame has one focal point?
- DQ-07 Are harmony schemes useful at all; how do I use them without producing a colour-wheel cliché?
- DQ-08 When is 60-30-10 right and when do I break it?

Palette construction
- DQ-09 Brief + subject + audience, no colours: exact steps to a defensible palette.
- DQ-10 How do I build a 6–10 role palette so each role has a job, and how do I test it?
- DQ-11 How do I derive a palette from a reference image or a real place without copying it?
- DQ-12 How do I build tonal scales (tints/shades) that look even, and how many steps?
- DQ-13 How do I make neutrals (greys, near-black, near-white) that belong to the brand?
- DQ-14 How many colours is too many (identity, single frame, data)?
- DQ-15 How do I avoid a palette that "could be anyone's" (default Tailwind/Material look)?

Storytelling
- DQ-16 How do I plan a colour script for a 60 s explainer and a 30 s dramatic short?
- DQ-17 How do I use colour to tag characters, places, time, and to signal change?
- DQ-18 How do I separate light colour from object colour so lit scenes still read as the brand?
- DQ-19 In what order do I grade (normalise, match, look), and what must never move (skin, brand colours)?
- DQ-20 When does orange/teal or any stock look help and when is it a tell?

Identity
- DQ-21 How do I specify a primary + secondary colour system with proportions that guidelines can enforce?
- DQ-22 How do brand colours behave on photography and on video (overlays, duotones, tints)?
- DQ-23 How do I make a dark mode / dark background feel rich, not muddy or "AI dark"?
- DQ-24 How do I keep one identity across 2D flat, 3D lit, live-action graded and UI?
- DQ-25 What makes a gradient cheap vs expensive?

Accessibility and legibility
- DQ-26 WCAG 2 or APCA: which do I use, with which thresholds, and when?
- DQ-27 How do I keep text and UI readable over moving footage (captions, lower thirds)?
- DQ-28 How do I make palettes colour-blind safe without making them dull?

Medium specifics
- DQ-29 How do I stop banding in gradients and dark backgrounds on screen and after compression?
- DQ-30 What breaks in video delivery (legal range, tags, saturated reds) and how do I prevent it?
- DQ-31 How do I set albedo values and light temperatures in 3D so materials read as the intended brand colour?
- DQ-32 What changes when the identity goes to print (CMYK, rich black, spot)?

Data
- DQ-33 How do I choose categorical, sequential and diverging palettes, and highlight-and-grey?

Culture
- DQ-34 Which colour meanings matter for Arab/Gulf audiences, and which "meaning charts" are myths?
- DQ-35 How do I source a palette from Arab material culture without orientalist cliché (gold+sand+arabesque)?

Diagnosis and critique
- DQ-36 What are the visible tells of AI/template colour, and what is the fix for each?
- DQ-37 What can I spot in a client brief that predicts colour failure, and what directions do I offer instead?
- DQ-38 How do I critique a frame's colour in 60 seconds (ordered checks)?

**Where each DQ is answered:** 01 MOD-01 · 02 MOD-03 · 03 MOD-04 · 04 §3.2 · 05 REL-01/02 · 06 REL-03 · 07 REL-04/05 · 08 §3.2, REL-06 · 09 §3.1, R1 · 10 PAL-02/07, R1 · 11 R2 · 12 PAL-03/04 · 13 PAL-05 · 14 PAL-06 · 15 PAL-08, AI-09 · 16 §3.3, R3 · 17 STO-05 · 18 STO-04, MED-04 · 19 §3.6, GRD-01/02 · 20 GRD-03, AI-08 · 21 ID-01/02 · 22 ID-03 · 23 R4, MED-02/03 · 24 §3.7, §7 · 25 AI-01, MOD-01, MED-01 · 26 §3.4, ACC-01 · 27 ACC-04/05, R7 · 28 ACC-03, R5 · 29 MED-01 · 30 GRD-05 · 31 MED-04, R6 · 32 MED-05 [K] · 33 §3.5, DAT-01..04, R5 · 34 CUL-01/02/04 · 35 CUL-03 · 36 §5.1 · 37 §9 · 38 §8.

**Application contexts** the answers must transfer to: identity, motion graphics, live-action video/grading, 3D/CG, UI (light/dark), social (feeds, thumbnails, vertical), print (brief), Arabic/RTL captions and layouts.

## 2. Principles (≤12)

Evidence keys used throughout: [S:xx] codes are expanded in the Appendix. `[T]` = computed in this session with the script described in the Appendix (OKLCH→sRGB, WCAG 2 ratio, APCA-W3 0.0.98G, Machado 2009 CVD matrices).

**P1. Value carries the picture; hue decorates it.** Hierarchy, depth and legibility live in lightness (OKLab L / luminance). Therefore: decide the light-dark pattern first, check every frame in greyscale, and never use hue alone to separate things that must be read. [S:BLOCK][S:BACHER][S:CRAMERI][S:APPLE-C]

**P2. Colour is relative.** The same swatch reads differently on different neighbours; a neutral reads as a hue inside a restricted gamut. Therefore: judge swatches only in the frame, never on a white artboard; design the *field* before the *accent*. [S:ALBERS][S:GURNEY-GM][S:APPLE-C]

**P3. Contrast spends attention; affinity saves it.** Visual intensity rises with difference (hue, value, saturation) and falls with similarity. Therefore: one place per frame gets the maximum difference; everything else is built from affinity. Reserve the largest colour contrast of a piece for its climax beat. [S:BLOCK][S:APPLE-C][S:PIET]

**P4. Harmony comes from shared hue and stepped lightness, not from "complementary" schemes.** Measured pair harmony rises with hue similarity; preferred pairs have lightness contrast; harmonious pairs are more desaturated. Therefore: build fields analogous and stepped in L; use a hue opposite only as a small accent. [S:SCHLOSS][S:GURNEY-GM][S:ITTEN]

**P5. Build in a perceptual space, then speak the medium's language.** HSL "lightness" is not perceived lightness (sRGB yellow at HSL 50 % has relative luminance 0.93; blue 0.07 [T]). Therefore: author scales, ramps and gradients in OKLCH/OKLab; convert to sRGB/Rec.709/CMYK at the edge; check gamut. [S:OTTOSSON][S:EM-OKLCH][S:STRIPE]

**P6. Every colour has a role and a reason.** A swatch without a job (ink, surface, accent, semantic, data) or without a source (subject, place, material, brand meaning) is noise. Therefore: name roles before choosing hues; write one sentence of provenance per hue. [S:RADIX][S:APPLE-C][S:SHIHAB][S:PIET]

**P7. Scarcity makes an accent.** An accent works by area and rarity. Therefore: the accent covers a small area of the frame, appears on one element per view, and never doubles as decoration. [S:APPLE-C][S:ITTEN][S:REFUI]

**P8. Neutrals belong to the brand.** Pure greys and pure #000/#FFF are the default of no decision. Therefore: tint neutrals toward the brand hue with very low chroma, keep the darkest dark above true black and the lightest text below pure white on screens. [S:RADIX][S:MAT-DARK]

**P9. Light colour and object colour are separate decisions.** The local colour of a thing is shifted by the colour of its light and environment. Therefore: specify brand/object colours as albedo or flat local colour, and specify light temperature separately; never "fix" a lit object by repainting its albedo. [S:GURNEY-CL][S:SUBST-PBR]

**P10. Colour must survive the pipeline.** Gamut clipping, 8-bit quantisation, codec re-encoding, look LUTs and CVD all destroy colour decisions. Therefore: every recipe ends with a measured check on the delivered file or simulated viewer, not on the design canvas. [S:EBU-R103][S:BORIS][S:MACHADO][T]

**P11. Meaning is local and specific, not a chart.** Colour–emotion links are broadly shared across nations but modulated by language, geography and gender; meaning charts do not predict a specific audience. Therefore: derive meaning from the subject and the audience's real material world, and test. [S:JONAUSK][S:ALRASHEED22][S:SHIHAB]

**P12. Defaults are anti-identity.** Framework palettes and model averages are what everyone else ships. Therefore: no framework default hue, no model-default gradient, no stock look survives into an identity without a written reason. [S:WATHAN][S:RADIX][S:TAILWIND]

## 3. Decision procedures

### 3.1 Brief → defensible palette (DQ-09, DQ-10, DQ-15)
1. **Extract three meaning words** from the brief (what the client must feel/believe), and **one forbidden word** (what they must not resemble — usually the main competitor or the category cliché).
2. **Convert each word into a physical referent** in the subject's world: a material (mudbrick, anodised aluminium, date-palm fibre), a light (Riyadh noon, Gulf dusk, fluorescent clinic), an object the audience handles. Photograph or find 3–5 references per referent. No mood-board screenshots of other brands.
3. **Sample referents in OKLCH** (median of a region, not a single pixel). Record L, C, h.
4. **Decide the key**: high-key (dominant field L ≥ 0.85) or low-key (dominant field L ≤ 0.25), from the subject and the delivery context (UI/print ⇒ usually high-key; cinema-like video, night, premium ⇒ low-key). Mid-key fields (L 0.45–0.65) are allowed only for imagery, never for text-bearing backgrounds (see AP-07).
5. **Draw a gamut mask**: pick 2–3 hue anchors within ~90° of each other for the field and support; optionally one accent hue outside the mask (typically 120–180° away). [S:GURNEY-GM]
6. **Assign roles** (bg, surface ×2–3, line, ink, ink-muted, primary, accent, semantic ×4) and their L targets first (Recipe R1 table), then fit hue/chroma.
7. **Gamut-check and adjust chroma** so every role is inside sRGB (and Rec.709 for video); keep an optional P3 accent variant. [S:EM-OKLCH]
8. **Run the test sheet** (Rule PAL-07): greyscale, contrast matrix (WCAG 2 + APCA), CVD simulation, in-context mockups (one UI card, one 16:9 frame, one 9:16 frame with captions, one photograph overlay), the "remove a colour" test.
9. **Write the provenance line** per hue and the forbidden-use list. If a hue has no provenance, delete it.

### 3.2 Monochrome / analogous vs complementary accent (DQ-04, DQ-08)
- IF the message is a single mood, a premium product, or the footage itself is colourful ⇒ **analogous field (≤60° span) + neutral**, accent optional. Accent area ≤ ~5 % of frame. [E5]
- IF the piece must point at one thing per frame (explainer, UI, data highlight) ⇒ **analogous/neutral field + one opposite-hue accent**; accent area 2–10 % of frame, on exactly one element class (the CTA, the highlighted data, the speaker word). [E5 default; mechanism P3/P7]
- IF two forces are in conflict in the story (two characters, two cities, before/after) ⇒ **two hue families**, each analogous internally, split by beat or by screen side; never mixed in the same object. [S:BLOCK][S:PIXAR-UP]
- IF the client says "vibrant/colourful" ⇒ still one dominant: raise chroma of the field in one family, keep the others at low chroma; do not equalise. (See §9.)
- Proportion check: the stronger (higher-chroma, lighter-on-dark) colour gets the smaller area (Itten "extension": yellow balances violet at about 1:3 by area). 60-30-10 is an interior-decorating convention without measured basis — use it as a sanity check, not a target. [S:ITTEN][E5 for 60-30-10]

### 3.3 Colour script for a timed piece (DQ-16, DQ-17)
1. List beats with an intensity number 1–5 from the script (the story's own curve).
2. Map intensity to colour contrast: low intensity ⇒ affinity (narrow hue span, low chroma, narrow value range); high intensity ⇒ contrast (wider value range, opposite hue enters, chroma peak). [S:BLOCK]
3. Fix the **home palette** (beat 1 and final beat share it, or the final beat deliberately differs to show change).
4. Choose one **withheld element**: a hue or a value extreme that is not used until the climax (or is removed at the low point and returns at the resolution). [S:PIXAR-UP][S:BLENDER-CS]
5. Paint one thumbnail per beat at 160–320 px wide, flat shapes only, no detail. Line them up; read the strip as one image. [S:BACHER][S:PIXAR]
6. Check: does the strip's contrast curve match the intensity curve? Does any beat look like a different film (unmotivated)? Is the accent hue present in more than ~1/3 of beats (then it is not an accent)?

### 3.4 Which contrast metric (DQ-26)
- Legal/compliance deliverable (website, app, public sector) ⇒ WCAG 2.x ratio is the pass/fail gate (4.5:1 body, 3:1 large text ≥18pt/14pt bold, 3:1 non-text). [S:W3C]
- Design decisions, dark mode, video captions, any text on dark ⇒ ALSO compute APCA Lc and design to it (|Lc| ≥ 75 body/fluent text, ≥ 60 subtitles/labels/UI text, ≥ 45 large headlines, ≥ 30 non-essential spot text). WCAG 2 overrates dark pairs: dark-mode muted text oklch(0.74 0.015 80) on oklch(0.18 0.012 60) passes WCAG at 8.2:1 but scores only Lc −56 [T]. [S:APCA]
- When they disagree, ship the stricter of the two.

### 3.5 Data colour (DQ-33)
- Unordered categories ⇒ categorical hues with **staggered lightness** (spread ≥ 0.06 OKLab L between neighbours), ≤ 6 hues; more categories ⇒ group into "other" grey or use direct labels/small multiples. [S:DATAWRAPPER][S:CARBON][T]
- Ordered values, story about the high end ⇒ single-hue (or two-hue) sequential ramp, lightness monotone; light theme darkest = largest, dark theme lightest = largest. [S:CARBON][S:CRAMERI]
- Values around a meaningful midpoint (zero, average, 50 %) ⇒ diverging: two hues, light neutral midpoint. [S:DATAWRAPPER][S:CRAMERI]
- One series is the story ⇒ highlight-and-grey: story series in the accent, all others neutral grey. [S:DATAWRAPPER]
- Never rainbow/jet. [S:CRAMERI]

### 3.6 Grade order (DQ-19)
Input transform (log/AgX/sRGB → working space) → exposure → contrast → white balance/balance → saturation → secondaries (skin, sky, brand objects) → shot match to hero → scene/timeline look → output transform (Rec.709 gamma 2.4 broadcast; 2.2/sRGB-viewed web check) → graphics and brand elements composited after the look → legal-range check. [S:KELLY][S:RESOLVE][S:EBU-R103]

### 3.7 One identity across 2D, 3D, live action, UI (DQ-24)
1. The identity is the **role structure + L relationships + hue provenance**, not the hex codes.
2. Flat 2D/UI: use role tokens directly (sRGB hex from OKLCH).
3. 3D: brand colours become **albedo** within physically plausible range (non-metal sRGB ≥ 30–50 and ≤ 240 per channel), judged under neutral white light with a view transform that preserves base colour (Blender: Standard or Khronos PBR Neutral for product truth; AgX desaturates bright saturated colours by design). Story light temperature is added by lights, not by albedo. [S:SUBST-PBR][S:BLENDER-CM]
4. Live action: grade to the home palette's **key and temperature** (high/low key, warm/cool), not to the hexes; graphics carry the exact hexes and are composited after the look.
5. Check: a contact sheet with one frame from each medium, desaturated, shows the same value structure; saturated, shows the same hue families.


## 4. Rules

MUST = evidence E4 or better. DEFAULT = E5/K, overridable with a written reason.

### 4.1 Models and gamut (MOD)

RULE MOD-01 (MUST): Build every scale, ramp, hover/pressed state and gradient in OKLCH/OKLab; never derive tints with HSL lightness or `lighten()/darken()`.
  Cue: palette steps that jump unevenly in brightness; a yellow and a blue "at the same lightness" that clearly are not; gradients with a grey or purple-ish middle.
  Action: author in OKLCH (L 0–1, C 0–~0.37, h°). Steps = fixed list defined up front. Hover = `oklch(from var(--c) calc(l + 0.1) c h)` style relative change of L only.
  Why: HSL L ignores the eye's luminance weighting (sRGB yellow at HSL 50 % has Y 0.93, blue Y 0.07 [T]); CIELAB mispredicts blue hue (blue drifts purple when lightened). OKLab predicts lightness, chroma and hue well and stays well behaved numerically.
  Boundary: OKLab assumes normal well-lit viewing; it is not a full appearance model (no surround, no H-K). Very dark yellows do not exist — a perceptual system will show "holes".
  Contrast: ✓ Stripe/Radix-style ramps where step 9 of every hue has the same contrast with white. ✗ A Sass `lighten($brand, 20%)` ramp where the yellow tint vanishes and the blue tint stays dark.
  Check: In greyscale, do equal step numbers across hues have (nearly) equal lightness?
  Source: [E4] S:OTTOSSON, S:EM-OKLCH, S:STRIPE, S:REFUI ("don't use lighten/darken"), S:STROM.

RULE MOD-02 (MUST): Control contrast through L; vary hue and chroma at fixed L when you need siblings that must behave the same.
  Cue: a set of badges, categories, semantic states or speaker colours where some read loud and some weak.
  Action: pick one L per role level (e.g. tag backgrounds L 0.93, tag text L 0.40) and rotate h only; re-check gamut per hue and lower C where needed.
  Why: perceived lightness drives text contrast; equal-L siblings give equal contrast, so swapping a hue never breaks legibility.
  Boundary: equal L is wrong for categorical data that must survive CVD (see DAT-02: there you stagger L on purpose).
  Contrast: ✓ Stripe badges: shifting background and text by one level keeps contrast across all hues. ✗ Five "status pills" picked from a colour wheel at full saturation: yellow unreadable, blue fine.
  Check: Do all siblings at the same level pass the same contrast threshold?
  Source: [E4] S:STRIPE, S:EM-OKLCH (fixed L ≥ 0.87 ⇒ black text reads), S:HARMONIZER.

RULE MOD-03 (MUST): Gamut-check every colour; give an sRGB value for every token and treat Display P3 as an optional enhancement.
  Cue: OKLCH values with C above ~0.15 at very high or very low L; gradients that look clipped on a laptop; two P3 accents that become identical on sRGB.
  Action: compute max in-gamut C for (L,h); clamp C (keep L,h) for the sRGB token; add a P3 variant only inside `@media (color-gamut: p3)` or the asset catalogue; do not rely on P3-only distinctions.
  Why: max chroma differs per hue and lightness; browsers often clip RGB channels instead of reducing chroma, which shifts hue. Similar P3 colours can collapse on sRGB; P3 gradients can clip.
  Boundary: video delivery in Rec.709 uses the sRGB primaries — P3 accents are lost in SDR video, so design video graphics inside sRGB.
  Contrast: ✓ oklch(0.52 0.105 235) = #12719C, in gamut [T]. ✗ oklch(0.52 0.12 235) — out of sRGB (max C 0.110 at that L,h) [T]; the browser clips it to a shifted cyan-blue.
  Check: Is every token in sRGB gamut (script or picker warning off)?
  Source: [E4] S:EM-OKLCH, S:APPLE-C (colour management), [T].

RULE MOD-04 (MUST): Read the value structure before anything else — desaturate the frame (or thumbnail at 160 px) and judge it.
  Cue: a frame that "feels busy" or "flat" but you cannot say why; focal element not found in under a second.
  Action: view greyscale (OKLab L or luminance). Verify: (a) 3–4 value groups, not a continuous mush; (b) the focal element sits on the largest local value contrast; (c) text zones have a single value behind them.
  Why: hierarchy, depth and legibility are carried by lightness; hue differences at equal lightness vanish in peripheral vision, at small sizes and for CVD viewers.
  Boundary: deliberately low-contrast moods (fog, dream) still need one value anchor at the focal point.
  Contrast: ✓ Disney/Bacher layouts reduced to foreground, one or two middle values and background. ✗ AI frames where subject and background share the same mid-value and separate only by hue.
  Check: In greyscale, can you find the focal element and read all text?
  Source: [E4] S:BLOCK (tone), S:BACHER ("reduce middle tones to three"), S:CRAMERI (greyscale readability), S:APPLE-C.

### 4.2 Relationships (REL)

RULE REL-01 (MUST): Judge every swatch in the frame it will live in — never approve colours on a white artboard or as isolated chips.
  Cue: a palette that looked right in a swatch sheet and wrong in the shot; a "grey" that turns green or pink in context.
  Action: approve palettes only on in-context mockups (UI card, 16:9 frame, 9:16 frame, photo overlay). When a colour misbehaves, change its neighbour before changing the colour.
  Why: identical colours look different on different grounds (simultaneous contrast); a neutral inside a restricted gamut is read as a hue (subjective neutral); translucency and artwork shift nearby colour.
  Boundary: brand spec values are still fixed numbers; context changes perception, not the spec.
  Contrast: ✓ Albers' "one colour as two" plate used as a tool to make a logo grey look warmer on a cool field. ✗ Signing off a palette PDF, then discovering the accent looks dull on the real dark background.
  Check: Was every role approved on at least one real frame per medium?
  Source: [E4] S:ALBERS, S:GURNEY-GM (subjective neutral), S:APPLE-C ("artwork and translucency affect nearby colors").

RULE REL-02: Use context to push a colour instead of adding chroma: lower the chroma of an accent's surroundings and shift them toward its opposite to make it look more saturated; put a neutral inside a cool gamut to make it read warm.
  Cue: the accent looks weak, and the reflex is to raise chroma (which then clips or vibrates).
  Action: lower chroma of the field around the accent and shift the field's hue toward the accent's opposite; keep the accent's own value. For a warm neutral, cool the surrounding field slightly.
  Why: simultaneous contrast exaggerates differences in hue and saturation between neighbours; Gurney's warm/cool gamut examples show the same grey read as sky-blue in one gamut and yellow in another.
  Boundary: does not rescue an accent that lacks value contrast; check MOD-04 first.
  Contrast: ✓ A saffron CTA on a slightly blue-grey field reads vivid at C 0.15. ✗ The same CTA on a beige field pushed to C 0.2+ and still flat.
  Check: Is the accent's field lower in chroma and opposite in temperature?
  Source: [E4] S:ALBERS (S1) + S:GURNEY-GM (S1) + mechanism (simultaneous contrast).

RULE REL-03 (MUST): One chroma peak per frame. The focal element owns the highest chroma (and usually the strongest value contrast); everything else steps down.
  Cue: every element equally saturated; eye ping-pongs; "vibrant but cheap".
  Action: rank elements (focal, secondary, field). Default chroma budget: focal 100 % of the piece's chroma ceiling, secondary ≤ 50–60 %, field ≤ 20–30 % [E5 numbers]. Apply accent colour to the background of the one primary action only.
  Why: intensity follows difference; if all elements share high saturation they share affinity and nothing wins. Apple reserves colour for status and primary actions and rejects tinting multiple controls.
  Boundary: data with many equal categories (use DAT rules); children's or festival content may raise the whole budget but still keeps one peak.
  Contrast: ✓ HIG toolbar with only the Done button tinted. ✗ AI explainer frame with neon icons, neon text and neon background shapes at the same chroma.
  Check: Is there exactly one highest-chroma element in the frame, and is it the focal point?
  Source: [E4] S:BLOCK, S:APPLE-C, S:PIET (designers rank dominant → secondary → detail).

RULE REL-04: Build harmony from shared hue and stepped lightness; use complementary hues only as small accents, never as two equal fields.
  Cue: brief or tool proposes "complementary scheme"; two opposite hues sharing half the frame each.
  Action: field and support within ~60–90° hue span, stepped ΔL ≥ 0.15 between figure and ground; opposite hue limited to accent area.
  Why: measured pair harmony rises with hue similarity; strongly contrasting hues are judged neither harmonious nor preferred; preferred pairs show lightness contrast; harmonious pairs are more desaturated.
  Boundary: a figure colour is itself rated better on a contrasting-hue ground — which is exactly why the opposite hue works as accent on an analogous ground.
  Contrast: ✓ Warm sand field, terracotta support, small blue accent. ✗ 50/50 orange and blue split-screen "for energy".
  Check: Does any opposite-hue colour exceed ~10–15 % of the frame?
  Source: [E4] S:SCHLOSS (S3), S:GURNEY-GM (S1).

RULE REL-05: Restrict each piece to a gamut mask (a shape on the hue/chroma wheel); allow at most one deliberate excursion.
  Cue: palette drawn from "everything that looks good"; colours from five unrelated families.
  Action: choose a triangle (three subjective primaries) or a band (two) on the wheel; set its chroma ceiling below full; mix all frame colours inside it; mark the one excursion (accent) explicitly.
  Why: a restricted gamut produces unity and mood; colours outside the mask are excluded unless chosen on purpose.
  Boundary: UI semantic colours (error red) may sit outside the mask; keep their chroma low except at the exact moment of use.
  Contrast: ✓ Gurney's warm and cool Las Vegas versions mapped into two masks. ✗ A palette generator's "random harmonious palette" used as-is.
  Check: Can every colour in the frame be placed inside one drawn mask (plus at most one marked excursion)?
  Source: [E4] S:GURNEY-GM, S:KRITA (tool implementation).

RULE REL-06: Size colours by strength: the stronger (higher chroma, or lighter on dark / darker on light) a colour, the smaller its area.
  Cue: accent fills large shapes; frame looks loud and cheap.
  Action: target accent ≤ ~10 % of frame area in steady states; yellow-family accents need even less area than violet-family ones (Itten balance about 1:3 for yellow:violet). Use 60-30-10 only as a smoke test.
  Why: area multiplies the strength of a colour; balance needs inverse proportion (contrast of extension).
  Boundary: a single "colour flood" frame (full-screen accent) as a deliberate transition or climax beat is a contrast device, not a steady state.
  Contrast: ✓ Full-bleed dark field with a 3 % saffron highlight on the key number. ✗ Half the frame in the accent colour (AI-10).
  Check: Does the accent stay under ~10 % of the area outside designated flood moments?
  Source: [E4] S:ITTEN (S1) + mechanism, S:APPLE-C; 60-30-10 [E5] (interior-decorating convention, no measured basis).

RULE REL-07: Default figure/ground: lighter figure on darker ground for display and video; warmer figure on cooler ground.
  Cue: choosing which of two colours is background.
  Action: put the higher-L, warmer colour on the subject/text; the darker, cooler colour on the field. Reverse for long-form reading (dark text on light paper-like field).
  Why: measured preference favours lighter figures on darker grounds and warmer figures on cooler grounds; warm advances, cool recedes.
  Boundary: long body text reads well dark-on-light; UI with dense text usually high-key.
  Contrast: ✓ Warm-lit subject against cool dusk. ✗ Cool pale subject lost on a hot orange field.
  Check: Is the figure lighter and/or warmer than its ground?
  Source: [E4] S:SCHLOSS (S3) + S:GURNEY-CL (warm light/cool shadow logic).

### 4.3 Palette construction (PAL)

RULE PAL-01 (DEFAULT, client-mandated): Every hue needs a written provenance from the subject, place, material, product or brand meaning — not from a trend or a favourite.
  Cue: brief says "modern, techy, premium"; designer proposes colours without saying where they come from.
  Action: write one line per hue: "Saffron oklch(0.78 0.15 70): the wet-sand highlight at 17:30 on the Corniche; used only for the key number." Delete hues with no line.
  Why: colour should be chosen because it evokes the meaning, not because it is a favourite; MG designers choose palettes from story tone, brand impression and audience and test them on style frames; sourced colour is specific, therefore distinctive.
  Boundary: semantic UI colours (error, success) are functional, not provenance-based — but still tune their hue/L to the palette.
  Contrast: ✓ Diriyah Tan: one colour named after and derived from Najdi mudbrick, used as the core identity tone. ✗ "Indigo because it looks techy."
  Check: Does every hue have a one-line, specific source?
  Source: [E5] S:PIET (S3 interview study, 6 designers) + S:SHIHAB (S4) + S:DIRIYAH (S4 case). No S1/S2 states it as a rule; enforced because the client rejected unsourced "AI style" colour (see §10 red-team).

RULE PAL-02 (MUST): Define roles before hues: bg, surface 1–3, line, ink, ink-muted, primary, on-primary, accent, semantic (danger, warning, success, info), data.
  Cue: palette delivered as "five nice colours" with no rules; same colour used for a link and for decoration.
  Action: write the token table (R1). Each role gets: job, L target (light and dark modes), allowed pairings ("on-X is only used on X"), forbidden uses.
  Why: semantic roles let colours change without breaking meaning; using the same colour to mean two things confuses users.
  Boundary: a pure film/3D piece has roles too (key light, shadow fill, character A, character B, threat accent) — same idea, different names.
  Contrast: ✓ Radix steps 1–12 each with a designed job; Apple's semantic labels (label, secondary label, separator). ✗ Brand blue used for links, headings, icons and backgrounds.
  Check: Can every colour on screen be named by role, and does each role mean one thing?
  Source: [E4] S:RADIX, S:APPLE-C ("avoid using the same color to mean different things"), S:M3.

RULE PAL-03 (MUST): Define tonal scales as a fixed set (9–12 steps per hue, 3–5 for accents in simple systems) and never generate shades on the fly.
  Cue: ad-hoc tints appear in every file; "almost the same" greys proliferate.
  Action: for each hue, set darkest (text) and lightest (bg tint) first, then the base (button) step, then fill gaps (e.g. 900, 500, 100, then 700/300, then the rest). Freeze the table; add steps only by review.
  Why: undisciplined palettes give the effect of no system; fixed steps make contrast predictable (Stripe: steps ≥5 levels apart pass small-text contrast; ≥4 for large text/icons).
  Boundary: data-viz continuous ramps are generated, but from a fixed formula in a perceptual space.
  Contrast: ✓ Refactoring UI edge-then-fill method. ✗ 23 slightly different greys in one deck.
  Check: Is every colour in the deliverable present in the frozen scale table?
  Source: [E4] S:REFUI, S:STRIPE, S:RADIX.

RULE PAL-04: Shape the scale, not just its lightness: chroma peaks in the middle steps and falls at both ends; hue drifts a few degrees across the scale.
  Cue: light tints look chalky/grey, darkest shades look dirty or flat, or yellows go olive when darkened.
  Action: chroma curve ≈ inverted parabola over the scale (peak at the base step); shift hue ~3–10° across the ramp (blues/reds toward violet as they darken; yellows/oranges toward yellow as they lighten); reduce maximum chroma for neutrals to ~20 % of the accent peak.
  Why: Bezold–Brücke and gamut shape: hue appearance shifts with luminance; gamut narrows at extremes, so constant chroma is impossible and constant hue looks wrong.
  Boundary: brand-critical base step stays exactly on spec; drift only the others.
  Contrast: ✓ Ström-style parabolic chroma with 5° hue drift. ✗ A dark yellow step that reads as mustard-green because hue was held constant.
  Check: Do the darkest and lightest steps still read as the same colour family as the base?
  Source: [E5] S:STROM (S2, single author) + mechanism (Bezold–Brücke); corroborated in practice by Radix scales [K].

RULE PAL-05 (MUST): Tint neutrals toward the brand hue (OKLCH C ≈ 0.005–0.02 for backgrounds, up to ~0.03 for dark ink); never ship pure greys as the identity's neutrals.
  Cue: UI or frame feels "template"; greys look cold or dead next to a warm accent.
  Action: neutrals take the hue of the primary or of the dominant field (warm sand h≈60–90, cool slate h≈230–260), low chroma. Keep text neutrals slightly more chromatic than background neutrals only if contrast stays above target.
  Why: tinted greys pair naturally with their accent and create a more harmonious, specific look; saturated greys become a problem in dark mode with many colourful components.
  Boundary: high-chroma tinted greys fight colourful content (photography, data) — drop to C ≤ 0.008 there; a pure neutral may be correct for photographic galleries.
  Contrast: ✓ Radix "natural pairing" (sage with green, sand with amber). ✗ #F5F5F5 / #333333 under a saffron brand.
  Check: Are background and ink neutrals measurably tinted (C > 0) toward a palette hue?
  Source: [E4] S:RADIX, S:STROM, S:REFUI (warm/cool greys, via summary).

RULE PAL-06: Keep counts small: identity = 1 primary + 1 accent + tinted neutrals (+ functional semantics); a single frame = ≤ 3 visible hue families + neutrals; categorical data = ≤ 6 hues.
  Cue: palette sheet with 8+ brand hues; frames that use all of them.
  Action: if a new hue is requested, retire or demote one; extra hues go to illustration/data sub-palettes with lower chroma.
  Why: motion designers start from 3–5 colour palettes; more hues dilute dominance and memorability; categorical palettes beyond ~6 become hard to tell apart.
  Boundary: complex products may need more semantic/data scales (Refactoring UI allows up to ~10 accent scales in complex UIs) — they are not identity colours.
  Contrast: ✓ A logistics brand with ink, sand neutrals, pool-blue primary, saffron accent. ✗ "Brand palette" of 12 equally weighted hues.
  Check: How many hue families are visible in this frame (≤ 3 + neutrals)?
  Source: [E4] S:PIET, S:APPLE-C (tvOS "limited color palette"), S:REFUI; numbers [E5].

RULE PAL-07 (MUST): Test the palette before use with the five-part test sheet.
  Cue: palette about to be handed to production.
  Action: (1) greyscale of all mockups; (2) contrast matrix of every text/background role pair — WCAG 2 ratio and APCA Lc; (3) CVD simulation (deutan, protan, tritan) of the data/semantic sets; (4) in-context mockups: UI card, 16:9 frame, 9:16 frame with captions, photo with overlay, dark and light; (5) remove-one-colour test — delete each hue; if nothing is lost, it was not needed.
  Why: colour fails in context, in greyscale, for CVD viewers and in the pipeline; each test catches a different failure.
  Boundary: pure illustration for a one-off still needs only (1), (4), (5).
  Contrast: ✓ Palette shipped with a test PDF showing APCA/WCAG numbers. ✗ Palette shipped as a swatch strip.
  Check: Is there a test sheet with all five parts attached to the palette?
  Source: [E4] S:APCA, S:W3C, S:MACHADO, S:CRAMERI, S:REFUI.

RULE PAL-08 (DEFAULT, client-mandated): Never use a framework's default palette (Tailwind indigo/violet, Material baseline purple, Bootstrap blue) as identity colours.
  Cue: hexes such as #6366F1 / indigo-500, violet-600, Material #6750A4; "it was already in the template".
  Action: replace with sourced hues (PAL-01) and custom scales; if a framework is used, override its theme tokens entirely; keep framework scales only for internal tooling.
  Why: these defaults are what models and templates reproduce; the Tailwind author publicly apologised (Aug 2025) for the indigo default that now saturates AI-generated UI. A default carries zero distinctiveness.
  Boundary: framework neutrals/semantics can be used under a custom identity if retinted.
  Contrast: ✓ Custom OKLCH scale defined in `@theme`. ✗ Landing page with indigo-500 buttons and indigo→purple hero gradient.
  Check: Do any brand tokens equal a framework default value?
  Source: [E5] S:WATHAN (S4: author's own statement, via press report) + S:RADIX (S2: "add custom scales alongside") + mechanism P12. Enforced as a client requirement, not as an evidence-graded MUST.

### 4.4 Storytelling (STO)

RULE STO-01 (MUST): Plan a colour script (one flat thumbnail per beat) before style frames or prompts.
  Cue: a piece with more than ~3 scenes and no colour plan; shots generated one by one.
  Action: run §3.3. Deliver a strip of beat thumbnails with intensity numbers and the home palette marked.
  Why: the colour script maps colour over the whole film so each scene's colour and value relate to the others; lighting and colour keys follow it.
  Boundary: a single-shot social loop needs only a key frame and a still palette.
  Contrast: ✓ Pixar's Up script: rich colour, drained to grey after loss, colour returning with adventure. ✗ 20 AI shots each "beautiful" alone, random as a sequence.
  Check: Is there a beat strip, and does each shot reference its beat?
  Source: [E4] S:PIXAR (Eggleston via MoMA listing), S:PIXAR-UP, S:BACHER, S:PIET.

RULE STO-02 (MUST): Track story intensity with colour contrast: affinity for setup and calm, rising contrast toward the climax, maximum contrast only at the climax.
  Cue: every beat equally saturated and contrasty (no build), or the climax visually quieter than the intro.
  Action: set per-beat budgets: value range, hue span, chroma ceiling (R3 table). The climax is the only beat with the full value range and the opposite hue at its largest area.
  Why: contrast increases visual intensity, affinity decreases it; intensity change supports story structure.
  Boundary: comedic or ironic pieces may invert (calm colour under chaotic action) — but deliberately.
  Contrast: ✓ A pastel scene inside a saturated film becomes intense because it differs. ✗ A 60 s explainer at full neon from frame 1.
  Check: Plot beat contrast vs beat intensity — do they rise and fall together?
  Source: [E4] S:BLOCK (S1) + S:BACHER ("color mood curve").

RULE STO-03: Withhold one colour (or a value extreme) and spend it at the turning point.
  Cue: nothing changes visually at the story turn.
  Action: choose the withheld element at script stage; it must not appear before its beat; when it appears, nothing else changes at the same time.
  Why: novelty after absence maximises contrast at the moment that matters; colour that disappears and returns becomes a carrier of meaning.
  Boundary: brand accent in ads must appear early enough to be recognised — withhold its area, not its existence.
  Contrast: ✓ Up: colour leaves with Ellie, returns with adventure. ✗ Accent visible in every frame, so the reveal has no weight.
  Check: Is there a colour/value that first appears at the turn?
  Source: [E4] S:PIXAR-UP (S4) + S:BLENDER-CS (S2 snippet) + S:BLOCK mechanism.

RULE STO-04 (MUST): Decide the light colour separately from object colour; keep one light logic per scene (warm key ⇒ cooler shadows/fill, or the reverse) and restrict the opposite temperature in the lit areas.
  Cue: lit objects in random temperatures; shadows painted black or grey; brand object recoloured to "fix" lighting.
  Action: write the light key per beat: key temperature (e.g. 3200 K tungsten, 5600 K day, 8000 K+ shade/sky), fill/ambient colour from the environment (sky blue, ground bounce). Object/brand colour stays in albedo/local colour.
  Why: local colour is altered by light and environment; sunlight with sky fill gives cool shadows; cool key from below reads artificial.
  Boundary: stylised flat motion graphics without a light model need only the value structure, not temperature logic — but a fake shadow should still take a darker, cooler (or warmer) version of the ground, not black.
  Contrast: ✓ Gurney-style warm sunlit fronts with sky-tinted shadows. ✗ Drop shadows of #000 at 50 % on a saffron field (dirty grey).
  Check: Can you state the key and fill temperatures for this shot, and do all lit surfaces obey them?
  Source: [E4] S:GURNEY-CL (S1, via summaries) + physics of illumination.

RULE STO-05 (MUST): Colour-code characters, places, factions or data series once, keep the code constant, and back it with a second cue (shape, position, label, texture).
  Cue: two characters/series distinguished only by hue; code changes between scenes.
  Action: assign hue families per entity in the colour script; ensure ΔL between entities ≥ ~0.1 OKLab; add a non-colour cue.
  Why: colour alone fails for CVD viewers and in small sizes; inconsistent codes destroy the meaning they were meant to carry.
  Boundary: the code may be deliberately broken at a story turn (character's colour shifts when they change) — that is STO-03.
  Contrast: ✓ Character A warm, B cool, different silhouettes. ✗ Two speakers' captions in red and green of equal lightness.
  Check: Does each code survive greyscale/CVD simulation and appear the same in every scene?
  Source: [E4] S:APPLE-C ("avoid relying solely on color"), S:CRAMERI, S:MACHADO.

### 4.5 Grading and video (GRD)

RULE GRD-01 (MUST): Grade in order: input transform → exposure → contrast → balance → saturation → secondaries → match → look → output transform; graphics after the look.
  Cue: LUT dropped on raw/log footage first; saturation used to rescue flat images.
  Action: build nodes/layers in that order (see §3.6). Exposure before contrast; luminosity-only contrast node so colour does not move; saturation in its own node.
  Why: each step changes how later controls behave; a look on unnormalised shots amplifies differences; saturation is often reached for when exposure, contrast or balance is the real problem.
  Boundary: AI-generated clips have no log/raw state — treat input transform as "neutralise" (white balance, black point) and keep the order.
  Contrast: ✓ Cullen Kelly's template: Prime (exposure→contrast, luminosity mode) → Balance → Saturation → secondary branch → timeline look → output transform. ✗ Teal/orange LUT at 100 % on mixed-camera footage, then fixing skin per shot.
  Check: Is the look applied after balance and match, and graphics after the look?
  Source: [E4] S:KELLY (S2), S:RESOLVE (S2), S:VANHURKMAN (S1 structure).

RULE GRD-02 (MUST): Keep skin hue on the vectorscope skin-tone line (within a few degrees) across all looks; change skin only in lightness and saturation.
  Cue: faces drift orange, magenta or green after a look; skin differs between shots of the same person.
  Action: isolate skin in a secondary; sample bare skin (neck, arm), not make-up; place its hue on the I-line; typical saturation is modest (Van Hurkman's guide values ~15–40 % on his scale; treat as guidelines, not absolutes).
  Why: skin hue is remarkably consistent across people (blood under skin); lightness and saturation vary with melanin; viewers judge an image's honesty by skin first.
  Boundary: stylised looks (horror, sci-fi) may move skin deliberately — once, for a reason, and consistently.
  Contrast: ✓ A warm look where the skin hue stays on the line while the background goes amber. ✗ Orange-teal look pushing faces to "reality-show orange".
  Check: On the vectorscope, does sampled skin sit on the skin-tone line in every shot?
  Source: [E4] S:VANHURKMAN (S1 via S:JORDAN), S:ADOBE-VS (scope docs), S:MIRO (failure case, S4).

RULE GRD-03: Use stock looks (teal/orange, film emulations) only when the story asks for them, at partial strength, and check skin and brand colours after.
  Cue: the same look on every project; "cinematic" requested with no story reason.
  Action: if used, mix at 60–80 % [T: teal-orange LUT at 100 % pushes skin to orange-amber; usable at 70–80 %], protect skin via secondary, composite brand graphics after.
  Why: complementary push separates skin from background quickly but became a preset associated with genre blockbusters; it pushes some skin tones too orange and flattens palettes into two hues.
  Boundary: action/blockbuster parody or genre homage where the look is the point.
  Contrast: ✓ A dusk sequence warmed only in highlights with cool shadows motivated by the sky. ✗ Office interview graded teal/orange.
  Check: Is the look strength < 100 %, skin on the line, and is there a written story reason?
  Source: [E5] [T: research/14 §10 test log] + S:MIRO (S4) + S:REDSHARK (S4).

RULE GRD-04 (MUST): Brand colours and on-screen graphics must not pass through the creative look; composite them after the grade in display space and verify their values in the delivered file.
  Cue: logo or brand accent looks different in every shot; lower thirds shift hue with the scene grade.
  Action: put graphics on top of the timeline look (or render them as a separate layer composited after the LUT); check the logo's average colour in a frame grab of the final encoded file against spec (OKLab ΔE ≤ ~0.03 as a working tolerance [E5]).
  Why: a look LUT is a hue/saturation transform; anything under it is recoloured; guidelines require primary brand colours at 100 % and untinted.
  Boundary: diegetic brand objects (a branded can in the scene) are part of the picture and are graded with it — handle them with a secondary instead.
  Contrast: ✓ Graphics layer above the timeline look. ✗ Logo baked into the plate before the LUT.
  Check: Does the logo colour in the final MP4 frame match spec within tolerance?
  Source: [E4] mechanism + S:GMCA ("always used at 100%, never as a tint") + S:KELLY (timeline-level look layer).

RULE GRD-05 (MUST): Deliver SDR video as Rec.709, limited range, correctly tagged; keep levels within EBU R103 tolerance; verify with ffprobe and a frame grab.
  Cue: washed-out or crushed blacks after upload; hues shifted (reds orange) after RGB→YUV conversion.
  Action: convert with an explicit BT.709 matrix and range (see research/14 §3.2 command); tag colour_primaries/transfer/space = bt709 and range = tv; check probe output; check a black and white patch in a decoded frame.
  Why: tag/matrix mismatches cause the most common "my colours changed" failures; EBU R103 sets tolerances for broadcast (v1.1: RGB −5 % to 105 %, luma −1 % to 103 %; v2+ expresses them as digital ranges).
  Boundary: HDR deliverables follow different rules (not covered).
  Contrast: ✓ ffprobe shows yuv420p, tv, bt709/bt709/bt709 [T in research/14]. ✗ Untagged MP4 that looks right in one player and grey in another.
  Check: Does ffprobe report bt709 primaries/transfer/matrix and tv range?
  Source: [E2] S:EBU-R103; [T] research/14 §3.2, §10.

### 4.6 Identity systems (ID)

RULE ID-01 (MUST): Specify each identity colour per medium in one table (OKLCH master → sRGB hex → Rec.709 note → CMYK/Pantone), and state that the primary is always used at 100 %, never tinted, never under a filter.
  Cue: brand book gives only a hex; print and video vendors guess.
  Action: one row per colour: role, OKLCH, sRGB hex, P3 (optional), CMYK (from the print profile, proofed), spot (if any), Rec.709 note ("graphics composited post-grade"), allowed tints (data/illustration only), forbidden uses.
  Why: real guidelines enforce 100 % primary use and restrict tints to data/secondary use; each medium has a different gamut and the master must be translatable.
  Boundary: secondary/expressive palettes may allow tints for backgrounds where contrast is checked.
  Contrast: ✓ GMCA: primaries always 100 %, tints only for data graphics. ✗ A brand book with one RGB hex and no rules.
  Check: Does the spec table give every medium's value and the forbidden uses?
  Source: [E4] S:GMCA, S:TCD (tints not for text/interactive where contrast is required), S:BMJ.

RULE ID-02 (MUST): State colour proportion in the guideline as a measurable weighting (e.g. "neutrals ≥ 70 % of area; primary ≤ 20 %; accent ≤ 5 %; secondary palette supports only").
  Cue: applications of the identity look like different brands; secondary colours creep into dominance.
  Action: define per touchpoint type (social post, deck slide, video frame, UI screen) the dominant role and the maximum share of each role. Audit by pixel-counting a sample of outputs.
  Why: identity recognition is driven by the dominant colour and its consistency; guidelines that weight toward the primary palette (e.g. Stirling's 90 % weighting) keep applications on-brand.
  Boundary: campaign sub-identities may flip proportions inside a frame but keep the master proportion across the campaign.
  Contrast: ✓ Designit/Stirling: stated weighting. ✗ "Use our colours creatively."
  Check: Does a pixel count of five recent outputs match the stated weights?
  Source: [E4] S:STIRLING, S:DESIGNIT, S:PERFORCE (brand guideline documents); numbers [E5].

RULE ID-03: Choose one treatment for colour on photography/video per campaign — (a) untouched photo + brand graphics in clear zones, (b) full duotone/tritone in brand tones, (c) tinted scrim in the brand's dark neutral — and never lay a flat saturated brand colour at partial opacity over faces.
  Cue: photos "branded" by a 40 % purple overlay; skin turns grey-violet.
  Action: for (b) map shadows to the brand's darkest ink and highlights to its lightest neutral or accent, mid-tones by luminance; for (c) use the dark neutral at 60–85 % in a gradient zone only behind text.
  Why: partial flat overlays shift skin off its hue line and reduce contrast without adding hierarchy; a mapped duotone keeps the value structure of the photograph.
  Boundary: documentary/news photography — no colour treatment of the image itself; brand lives in graphics only.
  Contrast: ✓ Payter-style overlay used consistently; duotone posters keeping full value range. ✗ Random-opacity brand-colour wash over portraits.
  Check: Is the same treatment used across the campaign, and are faces outside any flat colour wash?
  Source: [E5] S:PAYTER (S4 guideline) + S:BOLTON (photography as focus) + GRD-02 mechanism.

RULE ID-04 (MUST): Ship every custom colour with light, dark and increased-contrast variants; do not invert the palette — re-solve it.
  Cue: dark mode made by inverting the light palette; brand primary unchanged on dark backgrounds.
  Action: for dark mode, keep hue, raise L of colours used as text/marks (e.g. primary L 0.52 → 0.74, chroma reduced), raise surfaces in steps by elevation, re-run the contrast matrix.
  Why: dark palettes need dimmer backgrounds and brighter foregrounds; saturated colours "vibrate" against dark surfaces; WCAG 2 misjudges dark pairs.
  Boundary: video and film frames are a single mode — but still provide a "dark field" and "light field" version of graphics.
  Contrast: ✓ Apple: light, dark and increased contrast variants per custom colour; Material: lighter, less saturated tones on dark. ✗ #12719C link colour reused on #16100C (too dark to read).
  Check: Does every colour token have a dark-mode value whose contrast has been measured?
  Source: [E4] S:APPLE-C, S:MAT-DARK, S:APCA.

RULE ID-05 (MUST): One meaning, one colour, everywhere; never use the interactive/primary colour for decoration.
  Cue: brand blue on links, headings, icons and illustrations alike; viewers can't tell what is clickable or important.
  Action: reserve the primary for action/emphasis; decorative illustration uses the neutral scale or a lower-chroma sibling hue.
  Why: colour used for two meanings destroys both; consistent semantic use helps people learn the interface and the identity.
  Boundary: a monochrome brand may use its one hue everywhere — then emphasis must come from value/weight.
  Contrast: ✓ HIG: accent colour on the prominent button background only. ✗ Accent in every icon, bullet, border and headline.
  Check: Does the primary colour appear only on elements that share one meaning?
  Source: [E4] S:APPLE-C, S:M3 (role pairing), S:RADIX (semantic aliases).

### 4.7 Accessibility and legibility (ACC)

RULE ACC-01 (MUST): Text contrast: pass WCAG 2 (4.5:1 body, 3:1 large ≥ 18 pt / 14 pt bold) AND design to APCA (|Lc| ≥ 75 body, ≥ 60 labels/subtitles, ≥ 45 large display); when they disagree, the stricter wins.
  Cue: dark mode, coloured buttons, mid-tone backgrounds, captions.
  Action: compute both for every text/background pair (R1 test sheet). Raise L of light text on dark until |Lc| target is met even if WCAG already passes.
  Why: WCAG 2 is the legal baseline but overrates dark colour pairs and is polarity-blind; APCA models polarity and spatial frequency. Example [T]: muted text oklch(0.74 0.015 80) on oklch(0.18 0.012 60) = WCAG 8.2:1 (passes AAA) but Lc −56 (below the 60 needed for labels).
  Boundary: APCA is not yet a W3C recommendation; it cannot replace WCAG for compliance.
  Contrast: ✓ Dark muted ink raised to L 0.78 ⇒ Lc −63 [T]. ✗ Saturated blue oklch(0.45 0.25 264) on dark bg: Lc −15, invisible text [T].
  Check: Does every text pair meet both WCAG 2 and the APCA level for its size?
  Source: [E4] S:W3C (E2), S:APCA (author docs), [T].

RULE ACC-02 (MUST): Non-text information (icons, chart marks, input borders, focus rings) ≥ 3:1 against adjacent colours.
  Cue: hairline dividers and chart lines that disappear on projectors and phones in sunlight.
  Action: decorative dividers may be lower; any boundary that carries meaning must meet 3:1.
  Why: WCAG 1.4.11; displays and ambient light reduce effective contrast (colours look darker/more muted in bright surroundings).
  Boundary: purely decorative separators are exempt.
  Contrast: ✓ Chart marks at ≥ 3:1 with grid at lower contrast. ✗ Input border oklch(0.83 0.02 75) on bg 0.975: 1.57:1 [T] used as the only field boundary.
  Check: Do all meaningful non-text elements reach 3:1?
  Source: [E2] S:W3C, S:APPLE-C (lighting conditions).

RULE ACC-03 (MUST): Never rely on colour alone; anything distinguished by colour also differs in lightness and has a second cue.
  Cue: legend-only charts, red/green status dots, speaker identity by caption colour only.
  Action: add labels, icons, patterns, position; stagger L between categorical colours.
  Why: ~8 % of men and ~0.5 % of women have a colour-vision deficiency (operating reason: about one viewer in twelve men); equal-lightness hues collapse under deuteranopia: a naive equal-L six-hue palette fell to OKLab ΔE 0.008 between blue and purple under simulation; an L-staggered palette kept ≥ 0.083 [T].
  Boundary: decorative colour with no information is exempt.
  Contrast: ✓ Status = icon + label + colour. ✗ Red/green dot only.
  Check: Remove colour (greyscale): is all information still available?
  Source: [E4] S:APPLE-C, S:CRAMERI (CVD prevalence), S:MACHADO, [T].

RULE ACC-04 (MUST): Text over images or moving footage is measured at its worst case (brightest/busiest region under the text across the whole clip), not the average; if worst case fails, add a box or scrim.
  Cue: captions or titles placed on "dark enough" footage; contrast checked on one still.
  Action: sample every frame (or every 0.5 s) under the text box; take the 90th-percentile luminance; compute contrast vs text; if below target, add a box/scrim (R7) or move the text.
  Why: WCAG gives no method for gradients/images; the practical method is testing where contrast is lowest; glass/translucent elements must meet contrast on every background they cross.
  Boundary: very short (< 1 s) decorative words in motion graphics are spot text (Lc 30 minimum) — not for captions.
  Contrast: ✓ Caption box at ≥ 75 % alpha (gamma-space blend) keeps off-white text at Lc ≈ −85 even over pure white [T]. ✗ Off-white text with no box over a pale sky: Lc −20 [T].
  Check: Has worst-case contrast under each text zone been measured across the clip?
  Source: [E4] S:WEBAIM, S:NNG-GLASS, S:APPLE-MAT (35 % dimming layer behind clear glass), [T].

RULE ACC-05 (MUST): Captions: off-white text on a dark, semi-opaque box clipped to the text width; colour for speaker identity limited to a few high-luminance colours (white, yellow, cyan, green family) and never as the only cue.
  Cue: brand-coloured captions; thin outline-only captions; coloured captions on busy footage.
  Action: box = brand-tinted near-black, alpha per R7; text L ≥ 0.94; emphasis word may use the accent only if its Lc on the box ≥ 60.
  Why: broadcaster guidelines (BBC, as reproduced by design systems) specify white text on a semi-transparent black box and a short list of high-contrast colours; outlines alone fail on busy backgrounds.
  Boundary: platform-native captions are user-styled; this applies to burned-in captions.
  Contrast: ✓ Shelter design system 75 % box; BBC-style white on black box. ✗ Brand-purple captions with 2 px stroke over a crowd.
  Check: Is every caption line on a box/scrim, and does the emphasis colour meet Lc 60 on it?
  Source: [E4] S:BBC-SUBS (via S:TEPAPA), S:SHELTER, S:GLASGOW, [T].

### 4.8 Medium specifics (MED)

RULE MED-01 (MUST): Prevent banding: build gradients and dark fields at ≥ 16-bit/float, add fine grain/dither before the final 8-bit quantisation, encode once at high bitrate, and check the platform re-encode.
  Cue: stepped rings in skies, vignettes, dark backgrounds, glows, especially after upload.
  Action: render at 16-bit/float; add monochromatic grain/noise ~1–2 % amplitude (forum practice: 5–8 % with AE Noise on strong gradients) before export; avoid long low-contrast gradients in deep shadows; higher bitrate; avoid multiple compressions; review the YouTube/Instagram file.
  Why: 8-bit has 256 levels per channel; smooth, dark, slow gradients expose steps; lossy codecs and platform re-encodes amplify them; noise breaks the steps into a texture the eye integrates.
  Boundary: grain on flat UI screenshots can look dirty — use only on gradients/fields.
  Contrast: ✓ Dark brand gradient with subtle grain surviving YouTube. ✗ Clean 8-bit radial glow that bands after upload (AI-tell).
  Check: In the platform-downloaded file at 200 % zoom, are gradients free of visible steps?
  Source: [E4] S:BORIS (S2), S:ADOBE-FORUM (S4 practice), mechanism (quantisation).

RULE MED-02 (MUST): No pure #000000 fields and no pure #FFFFFF text on screen-first dark designs; use a tinted near-black (OKLCH L ≈ 0.14–0.22) and off-white text (L ≈ 0.92–0.96 or ~87 % white).
  Cue: dark UI or video frames with absolute black backgrounds and white text; smearing when scrolling on OLED; text halo.
  Action: bg oklch(0.18 0.012 h_brand) family; ink oklch(0.94 0.012 h); elevate surfaces by +0.03–0.05 L per level.
  Why: Material uses #121212 rather than black and 87 % white for high-emphasis text because bright white "vibrates" on dark; shadows/elevation are invisible on black; OLED black-to-grey transitions take several refreshes and smear.
  Boundary: cinema letterbox bars and true black fades in video are fine; OLED power saving is a product decision, not a visual one.
  Contrast: ✓ #16100C bg with #EFEBE2 ink: WCAG 15.8:1, Lc −94 [T]. ✗ #000 with #FFF (Lc −108, harsh, smears).
  Check: Is the darkest field above L 0 and tinted, and is body text below pure white?
  Source: [E4] S:MAT-DARK, S:APPLE-C (dimmer backgrounds, brighter foregrounds), S:LOOKUP (S4 OLED smear), S:BLURBUSTERS (mechanism).

RULE MED-03 (MUST): On dark grounds, use lighter, lower-chroma versions of brand colours for text and marks; keep the full-chroma brand colour only for large fills.
  Cue: saturated brand blue/red text on dark; "neon" edges that fizz.
  Action: raise L to ≥ 0.70 and reduce C ~20–30 % for any colour used as text/lines on dark; check Lc.
  Why: saturated colours visually vibrate against dark backgrounds; H-K makes saturated colours look brighter than their luminance, so they seem readable while their measured contrast is low (sat blue on dark: Lc −15 [T]).
  Boundary: large non-text fills can keep brand chroma.
  Contrast: ✓ Primary oklch(0.74 0.10 230) on dark: Lc −57 for large labels [T]. ✗ oklch(0.45 0.25 264) electric blue text on dark.
  Check: Are text/line colours on dark at L ≥ 0.70 and passing Lc targets?
  Source: [E4] S:MAT-DARK, S:HK (S3 mechanism), [T].

RULE MED-04 (MUST): In 3D, set brand colours as albedo within plausible ranges and judge them under neutral light through a colour-faithful view transform; add story temperature with lights.
  Cue: "the brand red looks orange/pink in render"; albedo pushed to 255 or to 0; saturated object glowing.
  Action: non-metal albedo per channel within sRGB ~30–50 to 240 (Substance), painted surfaces linear ~0.2–0.8 (Unity); preview under white light; use Blender Standard or Khronos PBR Neutral when brand hue fidelity matters, AgX for photoreal scenes (accepting it desaturates bright saturated colours); compare a rendered swatch to spec.
  Why: physically implausible albedo produces unrealistic light response; view transforms tone-map and shift saturated colours; light colour multiplies albedo.
  Boundary: stylised toon/emissive looks may break albedo ranges intentionally; metals use different rules (raw metal may be 0 albedo).
  Contrast: ✓ Product shot with brand red at sRGB (200, 40, 45) albedo, neutral key, warm rim for mood. ✗ Albedo (255,0,0) under orange key: reads orange, clips.
  Check: Under neutral light, does the rendered brand swatch match spec within tolerance?
  Source: [E4] S:SUBST-PBR (S2), S:UNITY-BP (S2), S:BLENDER-CM (S2 via search excerpt).

RULE MED-05: For print, proof the CMYK conversion of every identity colour against the actual paper profile; expect saturated RGB blues, greens and oranges to dull, and specify a spot colour where the primary is out of CMYK gamut.
  Cue: identity built on a high-chroma screen colour.
  Action: soft-proof; choose a CMYK build or spot (Pantone) per colour; define rich black separately from text black.
  Why: CMYK gamut is smaller than sRGB in saturated blues, greens and oranges.
  Boundary: screen-only identities can skip.
  Contrast: ✓ Spot colour for an out-of-gamut primary. ✗ Auto-converted brand cyan that prints dull.
  Check: Has every identity colour been soft-proofed on the target paper?
  Source: [K] (print was out of scope for this research cycle; verify before relying).

### 4.9 Data and diagrams (DAT)

RULE DAT-01 (MUST): Choose palette type from the data: categorical for unordered, sequential for ordered, diverging for a meaningful midpoint, highlight-and-grey when one series is the story.
  Cue: categories coloured with a gradient, or values coloured with random hues.
  Action: §3.5.
  Why: hues say "not worth more or less"; lightness says "more"; a colour bar is an axis and needs equal perceptual steps.
  Boundary: publications sometimes use sequential palettes for categories deliberately — with direct labels.
  Contrast: ✓ Election map with diverging scale around 50 %. ✗ Income in six unrelated hues.
  Check: Does the palette type match the data's structure?
  Source: [E4] S:DATAWRAPPER, S:CARBON, S:CRAMERI.

RULE DAT-02 (MUST): No rainbow/jet maps; sequential ramps must be monotone in lightness; categorical sets stagger lightness.
  Cue: rainbow heatmaps; yellow band in the middle grabbing attention.
  Action: sequential L from ~0.95 to ~0.30 (light theme) in one or two hues; categorical L spread ≥ 0.06 between neighbours [T]; verify with CVD simulation.
  Why: rainbows create false boundaries, hide variation, have no intuitive order, and the yellow band draws the eye regardless of data.
  Boundary: cyclic data (angle, time of day) needs a cyclic map.
  Contrast: ✓ Scientific colour maps (batlow etc.). ✗ Jet.
  Check: In greyscale, do sequential values still read in order and categories still separate?
  Source: [E4] S:CRAMERI (S3), S:CARBON, [T].

RULE DAT-03: Apply categorical colours in a fixed curated order and use predefined shorter sets when the count is known.
  Cue: categories coloured in palette order that puts two similar hues side by side.
  Action: define the order to maximise contrast between neighbours; keep order constant across all charts of a piece.
  Why: adjacent contrast aids differentiation; consistency lets viewers carry the code between charts.
  Boundary: when categories have semantic colours (party colours), use them and fix contrast by L.
  Contrast: ✓ Carbon 14-colour sequence applied strictly. ✗ Re-shuffled colours on every slide.
  Check: Is the same category the same colour in every chart?
  Source: [E2] S:CARBON.

RULE DAT-04: In light themes the darkest colour is the largest value; in dark themes the lightest is the largest; diverging palettes keep the same direction in both.
  Cue: dark-mode charts that flip meaning.
  Action: build two sequential ramps (light/dark theme) and one diverging set.
  Why: magnitude reads as contrast against the background.
  Boundary: domain conventions (e.g. depth maps) may override.
  Contrast: ✓ Carbon light/dark sequential palettes. ✗ Light-theme ramp reused on dark, largest value nearly invisible.
  Check: Does the largest value have the most contrast against the background?
  Source: [E2] S:CARBON.

### 4.10 Culture (CUL)

RULE CUL-01 (MUST): Do not use colour-meaning charts as evidence; derive meaning from the subject and test with the actual audience.
  Cue: "green = growth, blue = trust" arguments; "in Arab culture X means Y" without a source.
  Action: replace chart claims with (a) the subject's real material/visual world, (b) the client's sector conventions, (c) a 5-person audience check of two palette options.
  Why: colour–emotion associations show strong cross-national agreement (pattern similarity ~0.88) but nation, language, geography still shift them; in a Saudi sample of 409, ecological valence explained at most half of colour preference, and male and female preferences did not correlate (females: strong purple liking, brown dislike); the overall Saudi curve resembled Western results with a minimum at dark yellow.
  Boundary: legal/religious/national symbols are not "meanings" — they are rules (CUL-02).
  Contrast: ✓ Palette justified by the client's own city light and materials, checked with audience. ✗ "Gold = luxury in the Gulf, so gold."
  Check: Is every meaning claim backed by subject provenance or audience test, not a chart?
  Source: [E4] S:JONAUSK (S3), S:ALRASHEED22 (S3), S:ALRASHEED15 (S3).

RULE CUL-02 (MUST): Never place the Saudi flag, the Shahada or the national emblem in commercial work (products, packaging, ads, trademarks); treat national green as a strong state signifier, not a neutral "brand green".
  Cue: national-day campaign briefs; requests for "flag colours".
  Action: use national green only with a clear reason and away from flag-like compositions (green field + white script + sword); check current regulations for the client's country.
  Why: Saudi authorities prohibit commercial and trademark use of the flag and (per reporting) of national and religious symbols; the official flag guideline specifies emerald green and white.
  Boundary: official government clients follow their own identity guidelines.
  Contrast: ✓ National-day piece using the city's architecture and light with a restrained green note. ✗ Product packaging with a green field and white calligraphy echoing the flag.
  Check: Does any frame resemble the flag, Shahada or emblem?
  Source: [E2] S:SAUDI-FLAG (ministry statement + official guideline), S:GULFNEWS-BAN (S4 report). V3: re-verify regulations.

RULE CUL-03: For Arab/Gulf identities, source colour from specific contemporary material and place (a named district's stone, a specific craft, the actual light), not from the orientalist kit (gold + arabesque + dunes/palms/camels).
  Cue: brief or model output with gold on deep green/navy, girih pattern at low opacity, sunset dunes.
  Action: run PAL-01 with local referents (e.g. Najdi mudbrick → a tan like Diriyah Tan; Jeddah coral stone; Gulf sea at noon; neon of a specific souq at night). Let Arabic typography lead identity.
  Why: practitioners in the region describe these motifs as arbitrary appropriation and patronising cliché; specific sourced colour is distinctive and locally recognisable.
  Boundary: heritage clients (museum, religious, calligraphy) may legitimately use historical ornament and gold — with purpose and a contemporary interpretation.
  Contrast: ✓ Diriyah's single earth tone derived from At-Turaif mudbrick. ✗ "Arabic style" template: gold foil, navy, mosque silhouette, dunes.
  Check: Can each Arab-identity colour be traced to a named place/material, and is the frame free of the stock motif kit?
  Source: [E5] S:SHIHAB (S4), S:INTERSTATE (S4), S:DIRIYAH (S4) — three regional practitioner voices agree, no S1/S2. Contradiction with research/14 §5.12 logged in §10.

RULE CUL-04: Check direction-of-meaning colours (up/down, gain/loss) for the market; do not assume green = up universally.
  Cue: finance/market charts for cross-market audiences.
  Action: confirm with client; pair colour with arrows/labels.
  Why: Apple's HIG shows the same stock chart green in English locale and red in Chinese locale.
  Boundary: Gulf markets broadly follow green-up (verify per platform) [K].
  Contrast: ✓ Arrow + colour + sign. ✗ Colour only.
  Check: Is the up/down meaning encoded by more than colour and confirmed for the market?
  Source: [E2] S:APPLE-C; Gulf convention [K].


## 5. Anti-patterns and the AI-tell catalogue

Why the whole family reads as cheap: **no hierarchy** (everything equally loud), **no source** (colours come from the model's average or a framework default), **no meaning** (colour carries no role, so it cannot change at the story turn), **template feel** (the viewer has seen the same values thousands of times). Each entry: Symptom (visible in a frame) → Cause → Fix → Check.

### 5.1 AI-tell catalogue

AI-01 Purple-to-blue / teal / magenta gradient default
  Symptom: hero background or text fill sweeping indigo → violet → pink/cyan, often diagonal, often behind a centred headline.
  Cause: statistical average of training data; Tailwind UI's indigo-500 default and 2020–21 gradient trends propagated into templates and then into models (author's public apology, Aug 2025); RGB/HSL interpolation adds a desaturated or hue-drifted middle.
  Fix: delete the gradient; if a gradient is wanted, use two neighbouring hues from the sourced palette (≤ 40–60° apart), interpolate in OKLab/OKLCH, and give it a physical reason (light falloff, sky, material).
  Check: Is any gradient spanning > 90° of hue, and can its endpoints be traced to the palette provenance?
  Source: [E4] S:WATHAN, S:EM-OKLCH, S:COMEAU; why it reads cheap: P12.

AI-02 Neon on near-black "tech"
  Symptom: cyan/magenta/electric-lime lines and glows on #000–#0A0A0A, bloom on every edge, thin neon text.
  Cause: model and stock "futuristic" prior; H-K effect makes saturated light look bright, so it seems legible; no value hierarchy.
  Fix: tinted near-black field (L 0.14–0.22); one emissive accent only, used on one element; text in off-white, not in neon; glow radius small and only where the story has a light source.
  Check: Is neon chroma used on more than one element class, or on body text? (Measure: saturated blue text on dark ≈ Lc −15 [T].)
  Source: [E4] S:MAT-DARK, S:HK, [T].

AI-03 Glassmorphism stacked on glassmorphism
  Symptom: frosted translucent cards on frosted cards over a blurred gradient blob; low-contrast white text; 1 px white borders everywhere.
  Cause: template trend; models copy "premium UI" screenshots.
  Fix: glass only for one functional layer floating over rich content (controls/navigation), never in the content layer; regular (more opaque) variant when text is present; dark dimming layer (~35 %) over bright content; otherwise solid surfaces.
  Check: Is there more than one translucent layer in the stack, or translucent material behind body text?
  Source: [E4] S:APPLE-MAT ("Don't use Liquid Glass in the content layer"; "use sparingly"), S:NNG-GLASS ("best when utilized sparingly"; contrast across all backgrounds).

AI-04 Rainbow "vibrant" palette with no dominant
  Symptom: 5–8 fully saturated hues in equal amounts; icons each a different colour; confetti feel.
  Cause: prompt words "vibrant/colourful/playful"; palette generators; no proportion decision.
  Fix: one dominant hue family by area, one support, one accent (§3.2); reduce chroma of all non-focal colours; if many categories are needed, stagger L and use labels.
  Check: Does one hue family clearly own > 50 % of the coloured area?
  Source: [E4] S:SCHLOSS, S:ITTEN, S:CRAMERI.

AI-05 Every element at the same saturation
  Symptom: background, cards, icons and text all at similar chroma; nothing pops even though everything is colourful.
  Cause: palette applied by "pick from swatches" without a chroma budget.
  Fix: chroma budget per rank (REL-03); desaturate the field first, then decide the one peak.
  Check: Is there exactly one chroma peak, on the focal element?
  Source: [E4] S:BLOCK, S:APPLE-C.

AI-06 Pure #000 / #FFF with no tint
  Symptom: absolute black backgrounds, pure white text or pure white page; harsh, sterile, "default".
  Cause: tool defaults.
  Fix: MED-02 and PAL-05 values: tinted near-black, off-white, tinted paper white (e.g. oklch(0.975 0.008 h)).
  Check: Are the extreme neutrals non-zero chroma and inside L 0.14–0.98?
  Source: [E4] S:MAT-DARK, S:RADIX.

AI-07 Muddy mid-grey background
  Symptom: large fields at L 0.45–0.65 with near-zero chroma; text on them feels weak in either polarity; the frame looks overcast.
  Cause: "neutral, not too dark, not too light" compromise; desaturated AI renders.
  Fix: commit to a key: high-key (field L ≥ 0.85) or low-key (L ≤ 0.25); if a mid-tone is needed, give it hue and keep text in a box.
  Check: Is any text-bearing field between L 0.45 and 0.65? [T: on a grey of OKLCH L 0.60, black text = Lc 37, white = Lc −72 / WCAG 3.95 — neither reaches comfortable body levels.]
  Source: [E4] S:APCA + [T] + S:BACHER (value grouping).

AI-08 Orange-and-teal grading on everything
  Symptom: teal shadows, orange skin in every shot regardless of story, location or time of day; faces too orange.
  Cause: preset LUT as "cinematic" default.
  Fix: GRD-01 order; derive the look from the colour script; protect skin (GRD-02); if used, partial strength.
  Check: Is there a story reason for the look, and is skin on the skin-tone line?
  Source: [E5] S:MIRO (S4), S:REDSHARK (S4), [T] research/14.

AI-09 Default framework colours as identity
  Symptom: Tailwind indigo/violet/slate, Material baseline purple, Bootstrap blue as "brand".
  Cause: template inheritance.
  Fix: PAL-08.
  Check: Do any brand tokens equal framework defaults?
  Source: [E5] S:WATHAN, S:RADIX; client mandate.

AI-10 Accent colour on half the frame
  Symptom: the "accent" fills panels, backgrounds and text; nothing is accented.
  Cause: accent confused with brand primary; "make it more on-brand".
  Fix: REL-06 area cap (≤ ~10 % steady state); move brand presence into the dominant tinted neutral and the logo.
  Check: Pixel-count: accent area ≤ ~10 % outside flood transitions?
  Source: [E4] S:ITTEN, S:APPLE-C.

AI-11 Blurred colour-blob "aurora" backgrounds
  Symptom: soft out-of-focus blobs of purple/blue/pink drifting behind content; no light source, no subject.
  Cause: model and template default for "modern"; fills empty space without design.
  Fix: background is either the subject's world (place, material, product texture) or a flat/tinted field; any gradient must be motivated light.
  Check: Can you say what physical light or material the background represents?
  Source: [E5] S:PRG (S4 essay) + P6/P12 mechanism.

AI-12 Banded glow and gradients
  Symptom: visible rings in radial glows, vignettes and dark gradients, worse after upload.
  Cause: 8-bit rendering, no dither, platform re-encode.
  Fix: MED-01.
  Check: Platform file at 200 %: steps visible?
  Source: [E4] S:BORIS.

AI-13 Generic sunset duotone landscape (centred mountains, orange-to-purple sky)
  Symptom: symmetric mountain silhouettes, gradient sky, sun disc in the centre, two-tone palette unrelated to the subject.
  Cause: "flat illustration" prior; landscape used as filler.
  Fix: replace with the subject's real place (specific architecture, coastline, street) and its real light time; colour from PAL-01.
  Check: Could this background belong to any other client? If yes, replace.
  Source: [E5] client rejection brief + P6.

AI-14 Grey/black drop shadows on colour
  Symptom: 50 % black shadows under cards and characters on a coloured field — dirty grey halos.
  Cause: default shadow colour.
  Fix: shadow = darker, slightly more chromatic, temperature-shifted version of the ground (cool under warm light), or no shadow.
  Check: Does every shadow share the hue family of the surface it falls on?
  Source: [E4] S:GURNEY-CL (S1) + S:MAT-DARK (shadows don't read on dark; use elevation tone).

AI-15 Shot-to-shot colour drift in AI video
  Symptom: same character/location changes white balance, saturation and black level between shots.
  Cause: each generation has its own random grade.
  Fix: normalise each clip (black point, white balance), match all to a hero frame, then apply one scene look (GRD-01); pass the palette and hero frame as references in generation.
  Check: On a contact sheet, are black levels and skin hue consistent across the scene?
  Source: [E4] S:KELLY, S:RESOLVE (match before look).

AI-16 Plastic over-saturated skin and "HDR" micro-contrast
  Symptom: glowing orange/pink skin, crunchy local contrast, saturated everything.
  Cause: generator aesthetics bias toward saturation.
  Fix: secondary on skin: hue to the line, saturation down; global saturation last (GRD-01).
  Check: Is skin saturation within normal range on the vectorscope?
  Source: [E4] S:VANHURKMAN (via S:JORDAN), S:KELLY.

AI-17 Orientalist "Arabic style" kit
  Symptom: gold on deep green/navy, arabesque at 10 % opacity behind everything, dunes, palms, crescents, camels.
  Cause: model and template shortcut for "Arab"; outsider romanticism.
  Fix: CUL-03.
  Check: Is the frame free of the stock motif kit unless the subject is heritage?
  Source: [E5] S:SHIHAB, S:INTERSTATE.

AI-18 Inconsistent meaning of colour
  Symptom: the accent marks a button in one frame, a decoration in the next, a warning in a third.
  Cause: colour applied per frame for "balance".
  Fix: ID-05; role table enforced across the piece.
  Check: Does each colour keep one meaning across all frames?
  Source: [E4] S:APPLE-C.

### 5.2 Craft anti-patterns (non-AI)

AP-01 HSL-built tints (yellow tint invisible, blue tint heavy) → MOD-01. Check: equal L per step across hues.
AP-02 Approving palettes on white artboards → REL-01. Check: in-context approval.
AP-03 Complementary 50/50 split as a "scheme" → REL-04. Check: opposite-hue area ≤ ~15 %.
AP-04 Repainting albedo to fix lighting in 3D → P9, MED-04. Check: brand swatch under neutral light matches spec.
AP-05 Saturation as the first grading move → GRD-01. Check: saturation node after exposure/contrast/balance.
AP-06 Brand-colour wash over faces → ID-03. Check: faces outside flat overlays.
AP-07 Text on mid-tone fields → AI-07. Check: no text field in L 0.45–0.65 without a box.
AP-08 Captions coloured in the brand hue with an outline only → ACC-05. Check: box present; Lc ≥ 60.
AP-09 Rainbow heatmaps / equal-L categorical sets → DAT-02, ACC-03. Check: greyscale and CVD simulation.
AP-10 Inverted light palette as dark mode → ID-04. Check: dark values measured, not inverted.
AP-11 Colour-meaning charts as justification → CUL-01. Check: provenance or audience test cited.
AP-12 Look LUT over logos and graphics → GRD-04. Check: logo colour in final file matches spec.


## 6. Recipes

All OKLCH values below were converted and measured in this session [T] (script: Appendix A2). They are a **worked example** of the method for a fictional brief ("water utility in a desert city": limestone, date-wood, pool water, late-sun saffron). Do not reuse the hues for another client — reuse the L/C structure and the checks.

### R1. Palette from a brief, in OKLCH, with roles and a test sheet
Inputs: brief, subject, audience, delivery media. Output: token table + test sheet.
1. Run §3.1 steps 1–5 (meaning words → referents → sampled OKLCH → key → gamut mask).
2. Fill the role table by **L first** (these L targets are the reusable part):

| Role | Light mode oklch(L C h) → hex | Dark mode oklch(L C h) → hex | Job |
|---|---|---|---|
| bg | 0.975 0.008 85 → #F9F6F1 | 0.18 0.012 60 → #16100C | page / frame field |
| surface1 | 0.945 0.012 85 → #F0ECE4 | 0.22 0.014 60 → #201914 | cards, panels |
| surface2 | 0.905 0.016 80 → #E5DFD4 | 0.26 0.016 60 → #2A221C | raised / selected |
| line | 0.83 0.02 75 → #CFC6B9 (decorative only) | 0.42 0.016 60 → #544B44 | dividers |
| ink | 0.24 0.025 55 → #291C14 | 0.94 0.012 85 → #EFEBE2 | body text |
| ink-muted | 0.48 0.025 60 → #695B50 | 0.78 0.015 80 → #BCB7AD | secondary text |
| primary | 0.52 0.105 235 → #12719C | 0.74 0.10 230 → #61B7DE | actions, links |
| on-primary | 0.985 0.005 85 → #FCFAF6 | 0.18 0.012 60 → #16100C | text on primary |
| accent | 0.78 0.15 70 → #F4A437 (fill only) | 0.80 0.14 72 → #F5AE4B | the one highlight |
| danger | 0.55 0.17 28 → #C13D34 | (raise L to ~0.70) | errors only |

3. Gamut-check: the first draft primary oklch(0.52 0.12 235) was **out of sRGB** (max C 0.110 at that L,h) and was clamped to C 0.105 [T]. Do this for every token.
4. Contrast matrix (measured [T]):
   - Light: ink/bg 15.4:1, Lc 98 · ink-muted/bg 6.1:1, Lc 78 · on-primary/primary 5.2:1, Lc −79 · primary/bg 5.0:1, Lc 72 · ink/accent 8.0:1, Lc 62 (labels on accent OK) · accent/bg 1.9:1 ⇒ accent is never text on bg · line/bg 1.6:1 ⇒ decorative only (ACC-02).
   - Dark: ink/bg 15.8:1, Lc −94 · ink-muted/bg 9.4:1, Lc −63 (first draft L 0.74 gave WCAG 8.2:1 but only Lc −56 — raised) · primary/bg 8.4:1, Lc −57 (large labels/links ≥ 24 px only; raise to L ~0.78 for small text).
5. Test sheet (PAL-07): greyscale of 4 mockups; the matrix above; CVD of semantic/data sets; mockups (UI card, 16:9, 9:16 with captions, photo with scrim); remove-one-colour test.
6. Write provenance and forbidden uses per hue.
Expected result: a palette whose structure is defensible line by line. Verify: every text pair meets ACC-01; every token in gamut; accent area ≤ 10 % in mockups; greyscale mockups keep hierarchy.

### R2. Palette from a reference image or a real place (without copying it)
1. Collect 3–5 photographs of the *place/material* (not other designs), same time of day as the intended mood.
2. Downsample each to ~200 px wide; convert pixels to OKLab; cluster (k-means, k = 8–12) in OKLab; record each cluster's L, C, h and area share.
3. Sort clusters by area. The largest low-chroma cluster → **field/neutral hue** (keep its h; set C to 0.005–0.02 for UI neutrals). The darkest cluster → **ink hue** (L 0.20–0.28). The most chromatic small cluster → **accent candidate**.
4. Transform, do not copy — change at least two of: (a) rotate hues ±5–15° toward the brand meaning, (b) re-key L to the chosen key (§3.1 step 4), (c) cut field chroma 20–40 % and raise the accent's relative chroma, (d) change proportions (the photo's 5 % accent may become the identity's primary).
5. Draw the gamut mask around the result; remove any colour outside it except the one accent.
6. Rebuild roles with R1's L targets.
Verify: side-by-side greyscale of the photo and a mockup share a family resemblance in value grouping, but a hue-by-hue comparison shows ≥ 2 deliberate transformations; no swatch is a raw sampled pixel. [Method: E5 default; mechanisms S:GURNEY-GM mapping + S:OTTOSSON clustering in a perceptual space.]

### R3. Colour script for a 6-beat explainer (60 s) — and the 30 s dramatic variant
Inputs: script beats with intensity 1–5; R1 palette. Output: 6 thumbnails + table.

| Beat | Intensity | Key / value range | Hue span | Chroma ceiling | Accent | Light |
|---|---|---|---|---|---|---|
| 1 Hook | 3 | home key, medium range | home field + primary | 70 % | 1 element (the hook object) | home |
| 2 Problem | 2→3 | compress range, slightly darker | narrow (field only) | 40 % | none — withheld | cooler |
| 3 Cause/mechanism | 3 | home range | field + primary as diagram ink | 60 % | data highlight only | neutral |
| 4 Turn / solution | 5 | full range (darkest ink to lightest field) | field + accent at largest area | 100 % | accent's first full appearance | warmer |
| 5 Proof | 4 | home range | home | 70 % | key number only | home |
| 6 CTA / resolution | 3 | home key | home field + primary | 70 % | CTA only | home |

Steps: paint each beat as a 240 px flat thumbnail (3–4 value shapes, no detail); line them up; compare the contrast curve with the intensity column; adjust until they move together (STO-02). Dramatic 30 s short: 4–5 beats; the home palette is broken at the climax (opposite temperature or a withheld hue) and the final beat either returns to home (closure) or stays changed (consequence) — decide which, by story. [S:BLOCK][S:PIXAR-UP][S:BACHER]
Verify: strip read as one image shows a clear peak at the turn; the accent appears in ≤ 1/3 of beats before the turn; greyscale strip shows value range widening toward beat 4.

### R4. Dark palette that does not look like AI
1. Field: oklch(0.16–0.20, 0.008–0.016, h = brand neutral hue) — never 0, never untinted. Example #16100C.
2. Elevation: +0.03–0.05 L per level (surface1 0.22, surface2 0.26); no white glows for elevation.
3. Ink: oklch(0.92–0.96, ≤ 0.015, warm or cool to match field). Muted ink ≥ L 0.78 (ACC-01 example).
4. Brand colours used as text/lines: L ≥ 0.72, C reduced ~20–30 % from the light-mode value (MED-03). Full-chroma brand colour only in large fills.
5. One accent, one element per view. No second "glow" colour.
6. Texture: 1–2 % monochrome grain on gradients/fields (MED-01); if a gradient exists, ≤ 0.06 L difference over the frame, same hue family, interpolated in OKLab.
7. No glass layers in content; no neon outlines; no bloom unless an in-world light source justifies it.
Verify: APCA |Lc| ≥ 75 for body, ≥ 60 for labels [T values in R1]; banding check on the platform-encoded file; AI-tell checks AI-02, AI-03, AI-06, AI-11 all "no".

### R5. Data-visualisation palette
Categorical (6, L-staggered, tested [T]): blue oklch(0.50 0.105 235) #046B96 · saffron (0.78 0.15 70) #F4A437 · brick (0.58 0.15 30) #C35141 · green (0.66 0.11 160) #4CA77B · plum (0.42 0.09 320) #623B6B · olive-light (0.86 0.09 110) #D4D791. Minimum pairwise OKLab ΔE: normal 0.128, deuteranopia 0.083, protanopia 0.102, tritanopia 0.145 (Machado 2009 full-severity simulation). Compare: a "naive" six-hue set at equal L ≈ 0.63–0.72 drops to ΔE 0.008 (blue vs purple) under deuteranopia — indistinguishable [T].
Sequential (light theme, one hue, monotone L, chroma parabola with 35 % floor, hue drift −6°) [T]: #DEF2FF (L .95) → #90D6FE → #4FB7EA → #0E97CA → #08769D → #045673 → #173745 (L .32). WCAG vs bg from 1.07 to 11.7 — the first two steps are too light for thin marks; use them as area fills only.
Diverging: brick ramp ← light neutral midpoint (use the palette's bg-neutral, e.g. oklch(0.95 0.01 h_neutral)) → blue ramp; equal L at equal distance from the midpoint on both sides.
Highlight-and-grey: story series = accent or primary; others = ink-muted at 40–60 % opacity or a neutral L 0.75.
Verify: greyscale keeps order (sequential) and separability (categorical); CVD simulation ΔE ≥ ~0.06 between any two categories [E5 working threshold]; marks ≥ 3:1 vs background (ACC-02); same category = same colour across all charts (DAT-03).

### R6. Grade for a 3D render that keeps the identity
1. Materials: brand colours entered as albedo from the OKLCH master converted to sRGB, kept within ~30–240 per channel (non-metal) [S:SUBST-PBR]; confirm under a neutral white key with Standard or Khronos PBR Neutral view (brand truth check) and save a reference swatch render.
2. Lighting: story temperature goes into lights (warm key/cool fill or the reverse), not into albedo (STO-04). Keep the brand object's key within ~±1000 K of neutral if its colour must read exactly [E5].
3. Render scene-linear EXR (16-bit half) with an object/material ID pass for the brand object and logo.
4. Grade in order (GRD-01): view/output transform (AgX or PBR Neutral) → exposure/contrast → balance → look; use the ID matte to exclude or limit the look on the brand object (or apply a counter-secondary).
5. Composite logo/graphics after the look (GRD-04).
6. Deliver Rec.709 tagged (GRD-05).
Verify: frame-grab the final MP4; average the brand surface under the neutral-lit area; OKLab ΔE to the reference swatch ≤ ~0.03–0.05 [E5 working tolerance]; logo ΔE ≤ ~0.02; skin (if any) on the skin line.

### R7. Colour on Arabic captions over video
1. Box: brand-tinted near-black, e.g. oklch(0.16 0.012 h_neutral) #110C08, padding ~0.25–0.35 em, radius small, clipped to line width, never full-width bars unless the style demands.
2. Box opacity by compositing model [T, worst case = pure white behind the box]: gamma-space blending (browser/Remotion, ffmpeg overlay on 8-bit): α 0.60 ⇒ off-white text Lc −72; α 0.70 ⇒ Lc −82; α 0.78 ⇒ Lc −89. Linear-light compositors (Blender, Nuke, linear AE): α 0.78 ⇒ only Lc −63; α 0.85 ⇒ Lc −72. Default: α 0.75 (gamma) / 0.85 (linear).
3. Text: off-white oklch(0.96 0.008 85) #F4F1EC, never pure white; no outline-only captions; if an outline is required, keep it thin so dots and harakat stay clear (stroke ≤ ~8 % of font size — E5 from research/14 §5.11).
4. Emphasis word: accent oklch(0.84 0.15 75) #FFBB49 reaches Lc −56 at α 0.70 and Lc −63 at α 0.78 (gamma) [T] ⇒ emphasis needs α ≥ 0.78, or emphasise by weight instead of colour. Never letter-space or recolour per letter (Arabic shaping).
5. Speaker colours (if any): off-white, a pale yellow and a pale cyan only, each passing Lc 60 on the box, plus a name label.
6. Measure ACC-04 on the actual clip: 90th-percentile luminance under the box region over time.
Verify: worst-case |Lc| ≥ 60 for caption text and emphasis; Arabic canary render shows joined letters and intact dots; caption colour identical across the piece.


## 7. Transfer across contexts

What stays constant everywhere: the role structure, the L relationships between roles, the gamut mask, the provenance of each hue, the one-peak chroma budget, and the checks. What changes is the medium's gamut, its compositing model and where colour lives (pixel, albedo, light, ink).

| Context | What changes | Must-do |
|---|---|---|
| Identity | Master in OKLCH; per-medium spec table | ID-01, ID-02, proportions measured |
| Motion graphics | Colour over time; compositing in gamma space; 8-bit delivery | Colour script (STO-01), banding (MED-01), graphics after grade (GRD-04) |
| Live action / AI video | Colour comes from light and grade, not tokens | Grade order (GRD-01), skin line (GRD-02), match before look (AI-15) |
| 3D / CG | Brand = albedo; mood = lights; view transform shifts saturated colour | MED-04, R6 |
| UI | Light/dark/increased contrast; interaction states | MOD-02, ID-04, ACC-01/02 |
| Social / thumbnails | Small size, feed context, platform re-encode, phone viewed outdoors | Value test at 160 px (MOD-04), one peak (REL-03), banding check on platform file |
| Print (brief) | CMYK/spot gamut, paper white | MED-05 [K] |
| Arabic / RTL | Captions and text blocks on video; dots and harakat sensitive to thick strokes; culture | R7, CUL-01..03, never recolour/animate per letter |

Translation rule: when an identity moves from flat 2D to lit 3D or graded footage, carry the **key** (high/low), **temperature relationship** (warm figure/cool ground or the reverse), **hue families** and **accent rarity** — not the hex codes. Hex codes stay exact only on graphics and logos, which are composited last.

## 8. Critique rubric (ordered by impact; QC uses as written)

1. In greyscale/160 px thumbnail, is the focal element found in < 1 s and is all text readable? (MOD-04)
2. Does every text pair meet WCAG 2 AND its APCA level, measured at worst case over footage? (ACC-01, ACC-04)
3. Is there exactly one chroma peak per frame, on the focal element? (REL-03)
4. Is the accent ≤ ~10 % of area and on one element class? (REL-06, AI-10)
5. Can every hue be traced to a written provenance, and is none a framework/model default? (PAL-01, PAL-08)
6. Is the frame free of the AI-tells AI-01..AI-18 (gradient default, neon-on-black, glass-on-glass, aurora blobs, generic landscape, orientalist kit)? (§5.1)
7. Does the sequence follow the colour script, with contrast rising to the turn? (STO-01, STO-02)
8. Are skin tones on the skin-tone line and consistent across shots? (GRD-02, AI-15)
9. Do logo and brand graphics in the final encoded file match spec (not under the look)? (GRD-04)
10. Are neutrals tinted, with no pure #000 fields or pure #FFF body text on screen? (PAL-05, MED-02)
11. Is information never carried by colour alone, and do categorical colours survive CVD simulation? (ACC-03, DAT-02)
12. Are data palettes of the right type and free of rainbow maps? (DAT-01, DAT-02)
13. Are gradients interpolated in OKLab/OKLCH and free of banding in the platform file? (MOD-01, MED-01)
14. Is the light logic of each shot statable (key/fill temperature) and obeyed by shadows? (STO-04, AI-14)
15. Do dark-mode values exist and pass measurement (not inverted)? (ID-04)
16. Does each colour keep one meaning across the piece? (ID-05)
17. Is the delivered file tagged bt709 / tv range? (GRD-05)
18. Arabic captions: box, off-white text, emphasis Lc ≥ 60, intact dots/harakat? (R7)


## 9. Intake diagnostics (detectable in a brief, script or request)

Format: Signal → rule broken → one-sentence explanation to the client → three alternatives to offer.

D-01 "Vibrant, colourful, eye-catching" → REL-03, AI-04. Say: "If every colour is loud, none is — we'll make one thing unmistakable and keep the rest calm so it pops." Offer: (a) analogous field + one saturated accent; (b) one hue family at high chroma, everything else neutral; (c) a colour "flood" moment at the climax inside a calmer piece.

D-02 "Techy, futuristic, modern, AI" → AI-01, AI-02, AI-11. Say: "Purple gradients and neon on black are what every AI product already uses; they make you look like a template." Offer: (a) material-led: the actual hardware/finish of the product (anodised metal, warm white, one signal colour); (b) high-key "lab": paper-white field, ink, one precise accent; (c) low-key "night city": tinted near-black, one emissive accent motivated by a real light source.

D-03 "Premium / luxury" + "gold" → AI-17, PAL-01. Say: "Gold signals luxury to everyone, so it distinguishes no one; restraint and material truth read as premium." Offer: (a) monochrome warm neutral with one deep hue; (b) the real material of the product (leather, stone, oud wood) as the palette source; (c) low-key with a single metallic only on the logo.

D-04 "Arabic / Saudi / Gulf feel" → CUL-03, CUL-02. Say: "Dunes, arabesque and gold say 'tourist poster'; your city's real stone, light and signage say 'here'." Offer: (a) a named district's material palette (e.g. Najdi mudbrick, coral stone, Gulf sea at noon); (b) contemporary Gulf street/night palette from real signage; (c) let Arabic typography lead with a near-monochrome palette.

D-05 "Use our brand colours everywhere / make it more on-brand" → REL-06, ID-02, AI-10. Say: "Brand recognition comes from a consistent dominant and a rare accent, not from covering the frame." Offer: (a) brand neutral as dominant, primary on actions only; (b) one full-brand-colour flood transition per piece; (c) logo/end-card carries full colour, body stays restrained.

D-06 "Cinematic look / like a movie" → GRD-03, AI-08. Say: "'Cinematic' is a story decision, not an orange-teal filter." Offer: (a) colour script with a motivated light key per scene; (b) naturalistic grade with skin truth and one stylised sequence; (c) limited-palette look derived from the location's real light.

D-07 "Dark mode / dark and sleek" → AI-06, AI-07, MED-02. Say: "Dark works when it is rich and tinted, with readable text; pure black with grey text looks cheap and tires eyes." Offer: R4 dark palette; (b) high-key alternative for long reading; (c) dark field with warm light pools (story lighting) instead of flat black.

D-08 "Glass / frosted / Apple-style UI" → AI-03. Say: "Glass works on one control layer over rich content; stacked glass kills contrast." Offer: (a) solid surfaces with tonal elevation; (b) one glass control bar over imagery; (c) opaque cards with a subtle tinted scrim.

D-09 Brief gives a competitor or category as the reference ("like Careem / like Netflix") → P12, PAL-01. Say: "Copying their colour makes you their echo." Offer: (a) adjacent-but-distinct hue with sourced provenance; (b) opposite key (if they are dark, go light); (c) differentiate by proportion and accent.

D-10 Many data series or "show all the numbers in colour" → DAT-01, ACC-03. Say: "Colour can separate about six things; beyond that we label or highlight the one that matters." Offer: (a) highlight-and-grey; (b) small multiples; (c) direct labels with a muted categorical set.

D-11 Captions "in brand colour" or "no background, cleaner" → ACC-05, R7. Say: "Captions must stay readable over every frame, including bright sky." Offer: (a) dark box at measured alpha; (b) bottom scrim gradient + off-white text; (c) brand colour only on the emphasis word, if it passes contrast.

D-12 Client supplies AI-generated mood board or a palette from a generator → PAL-01, AI-catalogue. Say: "These palettes have no source in your world; we'll keep what you like about the mood and rebuild it from your material." Offer: (a) R2 from photos of the client's place/product; (b) keep the key and temperature of the mood board, replace hues; (c) two sourced options side by side for an audience check (CUL-01).

D-13 Script has no emotional turn, or the turn is not visual → STO-02, STO-03. Say: "Colour can make the turn felt, but only if we reserve something for it." Offer: (a) withheld accent revealed at the turn; (b) key change (low→high key); (c) temperature flip at the turn.

D-14 National-day / religious occasion with flag or Shahada imagery requested → CUL-02. Say: "Commercial use of the flag and religious symbols is restricted; we'll celebrate through place and people instead." Offer: (a) city architecture at the occasion's real light; (b) restrained national-green note away from flag composition; (c) typography-led message.


## 10. Open questions and contradictions

Contradictions (decision + reason):
- C-1 WCAG 2 vs APCA. WCAG 2 passes dark pairs that APCA fails (dark muted text 8.2:1 vs Lc −56) and, in mid-tones, passes black text APCA rates weak (black on L 0.60 grey: 5.3:1 vs Lc 37) [T]. Decision: WCAG 2 for compliance gates, APCA as the design target, ship the stricter.
- C-2 research/14 §5.12 recommends gold on deep green/navy with girih patterns at 5–12 % opacity as the Arabic motion-design convention; regional practitioners (S:SHIHAB, S:INTERSTATE) call this kit arbitrary appropriation/cliché. Decision: this playbook supersedes for identity work (CUL-03); heritage subjects excepted. Should be logged in knowledge/CONTRADICTIONS.md by the maintainer (not edited here per instruction).
- C-3 Compositing model changes caption contrast: the same 0.78 box alpha gives Lc −89 (gamma-space blend) or −63 (linear-light) [T]. Decision: specify alpha per compositor (R7).
- C-4 60-30-10 vs measured evidence: the rule is decorating folklore; Itten's extension and Apple's restraint guidance support small accents but no fixed split. Decision: smoke test only.
- C-5 Gradient fixes: Comeau recommends HSL-style hue routing to avoid the grey dead zone; OKLCH/OKLab interpolation does the same with better lightness. Decision: OKLab for two-hue blends, OKLCH when hue travel is intended; check for over-bright mid-yellows.
- C-6 AgX vs brand fidelity: AgX is better for photoreal light but desaturates bright saturated colours; PBR Neutral/Standard keeps base colour. Decision: PBR Neutral or Standard for brand-critical product shots; AgX elsewhere, with ID-matte correction.

Phase E red-team log (what was cut or changed):
- Deleted as platitude/unsupported while drafting: "use contrast", a colour-meaning chart ("blue = trust"), a generic "keep it simple" principle, 60-30-10 as a target (kept only as a smoke test).
- Downgraded: PAL-01 and PAL-08 from MUST to client-mandated DEFAULT [E5] (no S1/S2 states them as rules); CUL-03, AI-09 [E5]; numeric budgets in REL-03/REL-06 [E5].
- Generic-look risk in this playbook's own example: R1 pairs a blue primary with a saffron accent — complementary, close to the orange/teal cliché. Kept only because the accent is fill-only, ≤ 10 % area, on a warm neutral field; agents must not reuse these hues (stated in the §6 header).
- Not carried over from research/14: glow/bloom parameters, mesh-gradient backgrounds, the backdrop-blur glass caption panel (§4.8) — they reproduce AI-02/03/11.
- Weak support: rules resting on books seen only via summaries (Gurney light/colour, Block, Bacher, Itten, Van Hurkman) are E4 by S1 + mechanism; their exact wording is unverified (see Gaps).
- Process incident: a parallel agent's scratch file overwrote this playbook's §4.1–4.2 draft during assembly; detected in red-team, the foreign "Timing and spacing" rules were removed and MOD/REL restored (no other section affected; verified by heading and rule-ID audit).

Gaps (honest):
- Primary texts of Albers, Itten, Gurney, Block, Bacher, Calahan and Van Hurkman were not readable in this session (paywalls/403/binary PDFs); their rules here rest on official pages, publisher sample pages, teaching pages and secondary summaries. Rules citing them are marked accordingly; re-verify wording against the books.
- BBC subtitle guidelines and Material 3 roles pages were not fetchable; caption rules rely on design systems that reproduce BBC guidance.
- No peer-reviewed Gulf-specific data on colour meaning (mourning, luxury); Saudi studies are student samples. Gulf finance up/down colour convention unverified [K].
- Print (CMYK/spot) not researched (MED-05 is [K]).
- HDR colour (PQ/HLG, P3 video) out of scope.
- Numeric tolerances ΔE_ok ≤ 0.03–0.05 (brand match) and ΔE_ok ≥ 0.06 (CVD separability) are working defaults [E5], not standards.
- Chroma-budget percentages (REL-03) and accent area (≤ 10 %) are [E5] defaults derived from mechanism, not measured.
- Pixar/Disney colour-script process: only interviews/press summaries (MoMA, AWN, fxguide pages blocked).


## Appendix: search log

### A1. Method
Phase A (taxonomy + DQ-01..38) written before any search. Three query families per decision cluster (practitioner / failure / mechanism), English; Arabic-world sources sought for culture. 55 web searches, ~45 page fetches (9 blocked: 403/host/binary). Saturation reached for: OKLCH/scales (Ottosson, Evil Martians, Stripe, Radix, Ström, Refactoring UI agreed; Harmonizer, Tailwind added nothing new), contrast metrics, data palettes (Datawrapper, Carbon, Crameri agreed), dark mode, glass. Not saturated: colour script process (primary talks blocked), Arab/Gulf meaning, print.

### A2. Tested evidence [T]
Script written in session scratchpad (not committed): OKLCH→OKLab→linear sRGB (Ottosson matrices), sRGB encoding, gamut test and max-chroma search; WCAG 2 contrast; APCA-W3 0.0.98G constants (sanity: black on white Lc 106, white on black Lc −107.9); Machado 2009 full-severity CVD matrices; alpha compositing in gamma and linear space. All [T] numbers in §2–§6 come from it. Re-run before relying on them in another environment.

### A3. Sources kept (key → tier → what it settled)
S1 canon (accessed via official pages, publisher samples, teaching pages or summaries — see Gaps)
- S:ALBERS — Albers, *Interaction of Color*; Albers Foundation "One color becomes two" workshop; Brown CS092 plate explanations. Relativity of colour.
- S:GURNEY-GM — James Gurney, *Color and Light* + gurneyjourney.blogspot.com (2011 gamut-masking series, part 3). Gamut masks, subjective neutral.
- S:GURNEY-CL — Gurney, *Color and Light*, local vs light colour, warm light/cool shadow (via artistsnetwork/summary pages).
- S:BLOCK — Bruce Block, *The Visual Story*, contrast & affinity (O'Reilly ToC + betterposters review).
- S:BACHER — Hans Bacher, *Dream Worlds* (worldofleveldesign summary): three middle values, colour mood curve.
- S:ITTEN — Itten contrast of extension (Getty Bauhaus pages, course handouts).
- S:REFUI — Refactoring UI, "Building your color palette" (refactoringui.com preview).
- S:VANHURKMAN — Van Hurkman, *Color Correction Handbook* (Pearson sample ToC) via S:JORDAN (larryjordan.com reproduction of skin targets).
S2 practice / official
- S:OTTOSSON — bottosson.github.io/posts/oklab. S:EM-OKLCH — evilmartians.com "OKLCH in CSS". S:STRIPE — stripe.com/blog/accessible-color-systems. S:STROM — mattstromawn.com/writing/generating-color-palettes. S:RADIX — radix-ui.com colors docs (scale, composing a palette). S:HARMONIZER — evilmartians.com/opensource/harmonizer. S:TAILWIND — tailwindcss.com/docs/colors. S:M3 — developer.android.com Material 3 colour. S:MAT-DARK — Google codelab "Design a dark theme with Material". S:APPLE-C / S:APPLE-MAT — developer.apple.com HIG Color, Materials (full text). S:APCA — github.com/Myndex/apca-introduction. S:W3C — w3.org WCAG Understanding 1.4.3/1.4.11. S:WEBAIM — webaim.org/articles/contrast. S:NNG-GLASS — nngroup.com/articles/glassmorphism. S:COMEAU — joshwcomeau.com/css/make-beautiful-gradients (+ Chrome developers colour-spaces doc). S:CARBON — carbondesignsystem.com data-visualization colour palettes. S:DATAWRAPPER — datawrapper.de/blog/which-color-scale-to-use-in-data-vis. S:KELLY — blog.frame.io (Cullen Kelly node template, 2024). S:RESOLVE — Blackmagic Resolve colorist guides. S:EBU-R103 — tech.ebu.ch R 103 v1.1–v3.0. S:BORIS — borisfx.com banding article. S:SUBST-PBR — Adobe/Allegorithmic *PBR Guide* part 2. S:UNITY-BP — Unity manual, believable visuals (albedo). S:BLENDER-CM — Blender manual 4.5 colour management (search excerpt; page 403). S:KRITA — docs.krita.org gamut masks. S:TEPAPA / S:SHELTER / S:GLASGOW — design systems reproducing BBC-style caption guidance. S:GMCA / S:TCD / S:STIRLING / S:DESIGNIT / S:PERFORCE / S:BMJ / S:PAYTER / S:BOLTON — published brand guidelines. S:SAUDI-FLAG — Saudi Gazette (Interior Ministry statement) + cms.saudiflag.sa guideline. S:BLENDER-CS — Blender Studio "color scripting" (snippet; page 403). S:ADOBE-VS — Adobe/Kdenlive vectorscope docs.
S3 science
- S:CRAMERI — Crameri, Shephard & Heron 2020, Nat. Commun. 11:5444 (PMC7595127). S:SCHLOSS — Schloss & Palmer 2011, Atten. Percept. Psychophys. (PMC3037488). S:JONAUSK — Jonauskaite et al. 2020, Psychol. Sci. 31(10). S:ALRASHEED15 — Al-Rasheed 2015, Front. Psychol. (PMC4311615). S:ALRASHEED22 — Al-Rasheed et al. 2022, Front. Psychol. 10.3389/fpsyg.2022.1010108. S:MACHADO — Machado, Oliveira & Fernandes 2009, IEEE TVCG 15(6). S:HK — Helmholtz–Kohlrausch: SMPTE Motion Imaging J. 2023 paper on background luminance (listing). S:PIET — "Piet: Facilitating Color Authoring for Motion Graphics Video", arXiv 2403.02199 (interviews with 6 MG designers).
S4 critique / case
- S:PIXAR / S:PIXAR-UP — MoMA Eggleston audio/transcript listing; slashfilm on Lou Romano's *Up* colour script. S:MIRO / S:REDSHARK — orange-teal critiques (Todd Miro via diyphotography; RedShark). S:SHIHAB — Luma Shihabeldin, communicateonline.me "The art in contemporary Arabic branding". S:INTERSTATE — Interstate (Bahrain) interviews on "Aladdin arabesque". S:DIRIYAH — Arab News on Diriyah Tan (Pantone page 403). S:WATHAN — Adam Wathan's Aug 2025 post, via aibase report. S:LOOKUP — Lookup design (Medium) on OLED smear. S:BLURBUSTERS — forum mechanism of OLED transitions. S:PRG — prg.sh essay on AI purple gradients. S:GULFNEWS-BAN — Gulf News on symbol ban. S:ADOBE-FORUM — Adobe community banding threads.

Counts kept: S1 8 · S2 38 · S3 8 · S4 14 (68 total). Internal: research/14 [T] test log.

### A4. Sources rejected (reason)
SEO/listicle/content farm: uxpin.com, toptal, clueso, figma resource-library pages, cursa.app, fiveable, descript, skillshare listings, moonb, b2w, blitzcutai, convertaudiototext, tailkits, colorkit, tessl, ixdf/uxpilot/webflow/clay glassmorphism posts, livingetc/homes&gardens/bobvila 60-30-10 articles (decorating content, no basis). Self-published unverifiable statistics: dev.to and Medium "AI purple" posts (incl. "95.4 % of AI colours at 240°"), vandelay, superdesign, gradientshub, 925studios. AI-generated or unverifiable: skillsmp skill file (invented skin tolerances), jsdelivr contrast-advanced.md (contradicts APCA author), claude-skills OLED page. Vendor marketing: pixflow, adobe.com creative-cloud explainer. Pirated book copies: fliphtml5, scribd uploads. Contradictory/low quality: slideshare Itten deck (reversed ratio). Empty/unfetchable: Spectrum dataviz page (no content), m2.material.io, m3.material.io roles, BBC (host blocked), biopen.bi.no (host blocked). Total rejected: 37.
