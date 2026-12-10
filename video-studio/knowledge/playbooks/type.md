# Typography, Arabic type and layout playbook

> Scope: choosing, pairing, setting, animating and rendering Arabic + Latin type for video: titles, kinetic type, captions, thumbnails, explainer frames, lower-thirds and identity type systems. Produced with `00-methodology/EXPERTISE-PROTOCOL.md` on 2026-12. Consumers: studio-director, arabic-typographer (color-typography + motion-design-code skills), motion-designer, packaging-strategist (thumbnails), editor (captions), qc-reviewer, intake layer.
>
> **The decision in one paragraph.** The house family is **Readex Pro** (OFL, Arabic + harmonised Latin, variable weight 160–700 plus a joined-width axis). It covers everything the viewer must *read*: captions, lower-thirds, explainer text, data and most titles. Add **at most one** mood face per project from the vetted list in §3.2. The default mood face is **Alexandria 800–900** for punch: thumbnails, hero words and sport/hype. The other mood faces are Amiri or Noto Naskh Arabic for heritage/drama, Reem Kufi for Ramadan-modern display and Aref Ruqaa for informal phrases. Readex wins on measurement, not taste:
> - It has the largest readable central band of the Naskh-informed sans faces tested (§4 R-FAM-01).
> - Its marks and Arabic punctuation are complete [T].
> - Its width axis (HEXP) stretches *the joins*, not the gaps. It is the only safe "tracking" an Arabic word can have [T].
> - Its designers built it from Arabic legibility research.
>
> Evidence tags follow `RESEARCH-METHOD.md` §2. `T` means tested in this container on 2026-12-10, with HarfBuzz via Pillow 13 + libraqm and with Chrome for Testing 158 headless.

## 1. Taxonomy

Practitioner divisions. Each leaf is stated by the job it solves.

### 1.1 Arabic script styles → type descendants → what they are for
| Style | Communicates | Fit in type | Unfit for |
|---|---|---|---|
| **Naskh (نسخ)** | Literacy, editorial trust, seriousness, religion (book hand) | Text faces, subtitles, long quotes, vocalised text; "neo-Naskh" sans for screens | Nothing in reading jobs. It looks "bookish" when the brief wants tech or hype |
| **Kufi (كوفي) / geometric Kufi** | Structure, modernity, state/corporate authority when heavy; heritage when ornamented | Display, logos, signage, UI labels, data; low-contrast Kufi-sans for screen text | Long vocalised text. Ornamental Kufi for anything read at speed |
| **Thuluth (ثلث)** | Monumental, sacred, ceremonial | Lettering/artwork for titles, emblems and religious/state ceremony | Any text read under time pressure (captions, data, lower-thirds) |
| **Ruq'ah (رقعة)** | Everyday handwriting, warmth, informality, street voice | Short display phrases, friendly headlines, greetings | Formal/legal/news text; long paragraphs in video |
| **Diwani (ديواني)** | Ornament, ceremony, invitation | Artwork for ≤4-word ceremonial phrases | Anything read at speed |
| **Maghribi (مغربي)** | North-African regional heritage | Regional heritage display | A Gulf audience default |
| **Nastaliq (نستعليق)** | Persian/Urdu poetry | Persian/Urdu only | Arabic-language video (wrong register; very tall leading) |

### 1.2 Arabic type classification for working designers
- **Calligraphic-faithful vs simplified/modernised.** Fidelity buys warmth and authority. Simplification buys speed of reading. Word-formation complexity (vertical stacking, optional ligatures) measurably slows reading [E1 Chahine 2012].
- **Contrast.** High-contrast (Naskh/Thuluth-derived) suits display. Low-contrast faces survive small sizes, compression and plates. Caption optical sizes reduce contrast and open the spacing between dots and marks [E2 Typotheque/Harir].
- **Proportions.** Think in three heights:
  - the **central band / "tooth" height** (the height of medial س teeth and the bowls), which is what sets apparent size;
  - **alef height**, the ascender;
  - **descender depth**.
  Tooth height varies from 0.20 to 0.54 em across professional fonts [T]. "Same px" means nothing across Arabic families.
- **Kashida behaviour.** This covers whether the joins can be lengthened (tatweel, `jalt`, a width axis) without breaking.
- **Mark (harakat) support.** This covers GPOS `mark`/`mkmk` anchors on every base, stacking of shadda + vowel, and vertical room.
- **Ligature set.** Some faces have only the required lam-alef (`rlig`). Others carry traditional sets that are beautiful and slower to read.
- **Arabic–Latin relationship.** A harmonised one-family design (shared metrics, stroke and colour) is one thing. Pairing two independent families is another.

### 1.3 Font landscape (decision, not catalogue)
- House family. One family covers about 80% of jobs.
- Mood faces. Choose one per project, by job.
- Avoid list. Each entry has a letterform, shaping or licence reason.

### 1.4 Pairing and systems
- Optical size match, weight match, central-band/x-height and baseline alignment.
- The family budget (≤2) and the weight budget (≤3 per family).
- The type scale for 16:9, 9:16, thumbnails and UI-in-video.
- Hierarchy built from size, weight, colour and space. Italic, caps and tracking are not available in Arabic.

### 1.5 Layout and composition
- RTL grid, eye entry at top-right, start alignment (right), and centring as a deliberate exception.
- Numerals: Arabic-Indic vs European. Mixed-direction runs, punctuation and mirroring.

### 1.6 Kinetic typography
- Safe units of motion: line, word, mask/clip, baseline, whole-block transforms, weight axis, width axis (HEXP).
- Forbidden: per-letter split of joined script, letter-spacing animation, per-glyph opacity.
- Reading-time budget and emphasis inside a moving line.

### 1.7 Captions and subtitles
- Characters per line, lines per event, breaks by syntax, reading rate, plate/outline/shadow, safe zones per platform.

### 1.8 Titles and thumbnails
- Drama title cards vs explainer title cards. Thumbnail words, size and contrast. When to use lettering and when to use type.

### 1.9 Rendering pitfalls
- Shaping engine, isolated forms, fallback fonts/subsets, mark clipping, fake bold/italic, stroke artefacts, bidi.

### 1.10 Decision questions (Phase A, answered in the section shown)
**A. Style and family**
1. Given tone and audience, which Arabic family, and why? → DP-1
2. Calligraphic lettering, display face, or a text face set large? → DP-2
3. Which style signals which register, and where is each unfit? → 1.1, R-STY-01..03
4. What single house family covers most jobs, and why that one? → R-FAM-01
5. Which popular fonts must be avoided, and what in their letterforms or shaping disqualifies them? → §5.3
6. How do I verify a font before use (shaping, marks, punctuation, Latin, licence)? → Recipe 0
7. When is a commercial licence worth it over OFL? → R-FAM-05

**B. Letterform quality**
8. How do tooth height and counters decide readability at caption size? → R-LEG-01
9. Low or high contrast for compressed phone video? → R-LEG-02
10. When are harakat needed, and when do they hurt? → R-MRK-01
11. When is kashida allowed, and how much? → R-KSH-01

**C. Pairing and systems**
12. How do I pair Arabic with Latin as one voice? → R-PAIR-01
13. How many families and weights does a video identity need? → R-SYS-01
14. How do I size Arabic to match Latin optically? → R-PAIR-02
15. Which type scale for 16:9, 9:16 and thumbnails? → Recipe 2
16. How do I build emphasis without italic, caps or tracking? → R-SYS-03

**D. Layout**
17. Where does the eye enter an RTL frame, and how do I lay the grid? → R-LAY-01, Recipe 6
18. Right-aligned or centred? → R-LAY-02
19. Arabic-Indic or European digits, and how do I stop numbers reordering? → R-NUM-01..02
20. How do I handle mixed Arabic/Latin lines, brand names, code and URLs? → R-BIDI-01
21. What mirrors in RTL and what never mirrors? → R-LAY-03
22. What line-height for display, body and vocalised text? → R-LEG-03

**E. Kinetic**
23. How do I animate an Arabic headline without breaking the script? → R-KIN-01..02, Recipe 3
24. Which motion direction for reveals and staggers? → R-KIN-03
25. How long must Arabic text hold to be read? → R-KIN-04
26. How do I emphasise a word inside a moving line? → R-KIN-05

**F. Captions**
27. Characters per line and lines per caption? → R-CAP-01
28. Where do I break Arabic caption lines? → R-CAP-02
29. What reading rate? → R-CAP-03
30. Plate, outline or shadow, and with what parameters? → R-CAP-04
31. Where do captions sit in 9:16 and 16:9? → R-CAP-05, Recipe 4

**G. Titles and thumbnails**
32. How many words and what size for an Arabic thumbnail? → R-THB-01, Recipe 5
33. What differs between a drama title card and an explainer title card? → R-TTL-01
34. When do I commission lettering instead of setting type? → DP-2

**H. Rendering**
35. How do I catch fallback fonts and broken shaping before the client does? → R-RND-01, Recipe 0
36. Why do marks get clipped, and how do I size the box? → R-RND-02
37. Which renderers shape Arabic correctly? → R-RND-03
38. How do I avoid fake bold, fake italic and stroke damage? → R-RND-04..05

### 1.11 Application contexts
Video titles and lower-thirds; kinetic and motion graphics (Remotion, After Effects); 3D type (Blender); captions and subtitles; thumbnails; identity systems; social 9:16; UI-in-video; stills and posters. Arabic/RTL applies throughout (see §7).

## 2. Principles (≤12)

1. **Arabic is shaped as words, not as letters.** Each letter's form depends on its neighbours.
   - Therefore the smallest unit you may split for motion, colour runs or styling is the word. Marks belong to their base. Anything that isolates letters (spans, per-character animators, letter-spacing in non-compliant engines) destroys the script.
2. **Apparent size is set by the central band, not the font-size number.** Tooth height runs from 0.20 em (Amiri) to 0.54 em (Alexandria 900) [T].
   - Therefore specify Arabic size as a target tooth height in px. Re-derive the px when you swap a family. Never inherit a Latin px scale.
3. **Arabic needs vertical room that Latin does not.** Vocalised ink reaches 1.1–1.4 em above the baseline and about 0.5–0.6 em below it [T].
   - Therefore every line-height, mask and plate is computed from the font's real ink extents. Tight Latin leading or a mask clips the marks, and sometimes changes the spelling (a hamza under إ disappears) [T].
4. **Simplicity reads faster; ornament is for looking.** Word-formation complexity raises reading cost [E1 Chahine 2012]. Diacritics add processing time even while they clarify [E1 Hermena 2021].
   - Therefore text faces for reading jobs are simplified Naskh-informed or Kufi-sans. Calligraphic styles are confined to a few words of display. Harakat are used only where they change meaning.
5. **One voice: one house family, at most one mood face.**
   - Therefore hierarchy comes from size, weight and colour inside one family. A new font is a new speaker, and that is a story decision, not a styling one.
6. **The Arabic and the Latin must be designed together, or matched by measurement.**
   - Therefore prefer families whose Latin was drawn with the Arabic. Otherwise match the central band to the x-height, stroke to stroke and colour to colour by rendering both side by side (Recipe 0).
7. **Emphasis in Arabic is weight, colour, size, a plate, or a stretched join. It is never italic, caps or tracking.** Netflix forbids italics in Arabic subtitles [E2]. CSS forbids inter-letter spacing that breaks joins [E2]. alreq lists stretching (kashida) as the native emphasis [E2].
8. **RTL is a reading order, not a mirror image.**
   - Therefore mirror the layout and flow, and the direction of progress and motion. Never mirror digits within a number, logos, photos, media-control glyphs or the glyphs themselves [E2 Apple HIG].
9. **Readers must finish before the cut.** Arabic maximum silent reading is about 171 standard words per minute, ±27 [E1].
   - Therefore budget on-screen Arabic text at or below about 15 characters per second for text-only cards, and at or below 20 cps for VO-synced subtitles [E2 Netflix]. Phrase-based line breaks cut cognitive load [E1].
10. **The frame is shared with platform UI.**
    - Therefore keep text inside the union of the platform safe zones. For 9:16 that union is: top 15%, bottom 35%, right 18%, left 5% [E2 Google ad safe zones].
11. **Licence is part of the type choice.**
    - Therefore OFL families or properly licensed commercial families only. Pirated Arabic copies (for example the circulating GE SS files) are excluded whatever their quality.
12. **Look at the pixels.** Shaping is decided by the font, the shaping engine and the subset loaded.
    - Therefore every project renders a canary frame before any full render (Recipe 0). Specimens and screenshots from other tools are not evidence.

## 3. Decision procedures

### DP-1 Font choice (the decision tree, also Recipe 1)
Inputs: the job (what is read, how long, at what size), the tone, the audience, the licence budget and the renderer.

1. **Is the text read under time pressure?** This covers captions, lower-thirds, data, explainer body and UI-in-video.
   → **Readex Pro** 400–600 (house). Stop. *Exception:* the client already owns a brand family with complete Arabic. Use it after Recipe 0 passes.
2. **Is it a title, hero word or thumbnail?** Decide by tone:
   - Explainer, tech, news, product, education → **Readex Pro 700**. If it needs more mass (thumbnail, sport, hype, launch) → **Alexandria 800–900**.
   - Drama, documentary, prestige → a Naskh voice: **Amiri 400** for classical/heritage/poetic, or **Noto Naskh Arabic 600–700** for contemporary drama and documentary quotation.
   - Ramadan, heritage-modern, state ceremony, cultural festival → **Reem Kufi 600–700**, at display sizes only (tooth ≥ 24 px).
   - Warm, informal, street voice, kids, greetings → **Aref Ruqaa 700**, ≤5 words.
   - Corporate finance or a tech brand that already uses IBM Plex → **IBM Plex Sans Arabic**. Raise the px by about 1.35× against Readex for the same apparent size.
   - Multilingual coverage (Persian/Urdu letters, many scripts) or the most neutral signage voice → **Noto Kufi Arabic**.
3. **Is it ≤4 words, ceremonial or emblematic, and does it carry the identity?** → **Lettering** (DP-2), not a font.
4. **Licence check.** OFL → OK for video titling, embedding in renders and commercial delivery [E2 OFL FAQ]. Commercial → confirm in writing that the licence covers video/broadcast (29LT sells a "Broadcasting Server" licence separately from Desktop [E2]).
5. **Renderer check.** Run Recipe 0 with the exact font files and the renderer. A failure on marks, punctuation or joins sends you back to step 1 with the next family. Do not "fix" it.

Output: `brand.json` type tokens with one house family, ≤1 mood face, ≤3 weights each, and the tooth-height px per role.

### 3.2 The vetted list (verified 2026-12; licence and weights from Google Fonts METADATA/Fontsource API [E2·V3]; quality from local tests [T])
| # | Family | Role / mood | Licence | Weights (axes) | Latin companion | Marks/punct [T] | Tooth em [T] | Why it earns its place |
|---|---|---|---|---|---|---|---|---|
| 1 | **Readex Pro** (Jockin, Chahine, Shaver-Troup, Orozco, Gómez) | **HOUSE**: captions, explainer, lower-thirds, data, most titles | OFL-1.1 | 160–700 variable `wght`; `HEXP` 0–100 | Lexend-derived, built in | Full harakat, shadda+vowel correct, ، ؛ ؟ ٪ ٫ ٬ ـ present | 0.395 | Big readable body. Wide, open forms (0.458 em per char). The width axis lengthens the joins with no breaks. Legibility-driven brief. Variable, so weight emphasis animates smoothly |
| 2 | **Alexandria** (Mohamed Gaber, Julieta Ulanovsky) | Display punch: thumbnails, hero words, sport, launch | OFL-1.1 | 100–900 variable | Geometric Latin, built in | Full | 0.485 (0.54 at 900) | The heaviest well-made OFL Arabic, and harmonised. Used for headings in the UAE federal design system [E2]. Bundled 400/800 |
| 3 | **Noto Naskh Arabic** (Google) | Contemporary Naskh: documentary quotes, drama subtitles on prestige pieces, vocalised text | OFL-1.1 | 400–700 variable | Latin subset included (style not assessed) | Full | 0.26 | A Naskh text face with correct mark stacking and wide coverage. Set it about 1.5× Readex px |
| 4 | **Amiri** (Khaled Hosny, Sebastian Kosch) | Classical/heritage, poetry, Quran-adjacent titles | OFL-1.1 | 400, 700 (static) | Latin subset, built in | Full; curs + rich ligatures | 0.20 | A faithful revival of the Bulaq Naskh, with deep OpenType mark handling. Display ≥2× Readex px. Prefer 400; its author called the bold less polished [E5 Hosny/TUGboat]. Bundled |
| 5 | **Reem Kufi** (Khaled Hosny, Santiago Orozco) | Geometric Kufi display: Ramadan-modern, cultural, emblem-like titles | OFL-1.1 | 400–700 variable | Latin subset included | Marks OK. **Missing ٪ ٫ ٬**. Dots crowd at small size | 0.40 | A clean geometric Kufi with correct shaping. Display only. Bundled 500/700 |
| 6 | **Aref Ruqaa** (Abdullah Aref, Khaled Hosny, Hermann Zapf) | Informal Ruq'ah: warm short phrases, greetings, kids | OFL-1.1 | 400, 700 | Latin subset included | Marks OK; `jalt`. **Missing ٫ ٬** | 0.29 | A real Ruq'ah with justification alternates. ≤5 words |
| 7 | **IBM Plex Sans Arabic** (Abbink, Bold Monday, Apelian, Morcos) | Corporate/tech brands on the Plex system | OFL-1.1 | 100–700 **static** | IBM Plex Sans, built in | Full | 0.29–0.33 | The most refined Arabic–Latin harmony on the list (D&AD Pencil 2020 [E4]). Small body: needs about 1.35× px. No 800/900 and no variable axis. Bundled 500/700 |
| 8 | **Noto Kufi Arabic** (Google) | Neutral Kufi-sans: signage voice, maps, data, multi-script | OFL-1.1 | 100–900 variable | Latin subset included (x-height 0.535 em [T]) | Full | 0.485 | Coverage and neutrality. The UAE federal design system's body face [E2]. Choose it when Readex's friendliness is wrong for the brief |
| C | **29LT Bukra / 29LT Zarid Sans** (Pascal Zoghbi; Latin by Swiss Typefaces / Jan Fromm) | Commercial upgrade for flagship identities | Commercial: Desktop, Web/App, Corporate, **Broadcasting Server** licences [E2] | Bukra: Hairline–Black × 5 widths, designed slanted styles, variable. Zarid Sans: Thin–Black | Designed together | Not tested here [K] | — | Width axes and designed slanted styles no OFL family offers. Buy the broadcast scope; run Recipe 0 on delivery files |

**Bundled in `tools/remotion-kit/public/fonts`:** Alexandria 400/800, Amiri 400/700, IBM Plex Sans Arabic 500/700, Reem Kufi 500/700, Inter (Latin only), JetBrains Mono (Latin code).
- Keep all of them.
- **Gap:** Readex Pro is not bundled. Add the variable file with both the Arabic and Latin subsets (§10).
- Inter is a Latin-only face. Use it for Latin-only pieces. Next to Readex, use Readex's own Latin.

### DP-2 Lettering vs display face vs text face set large
| If | Then | Why |
|---|---|---|
| ≤4 words, carries identity (show title, campaign line, emblem), will be reused for months | **Lettering**: a calligrapher's or letterer's vector, licensed with full rights. Show a Readex/Naskh transcription where it must be read | Composition (stacking, overlaps, sweeps) that fonts cannot set. Distinctive and protectable |
| 2–8 words, one-off title card, needs a register (heritage, ceremony, informality) | **Display face** from the vetted list at ≥ display size | Character without per-project lettering cost |
| A title that must read instantly (explainer chapter, news, data headline) | **Text face set large** (Readex 600–700) | The fastest read. Hierarchy from size and weight |
| A Thuluth or Diwani look is requested for any text read under time pressure | Refuse the font route. Offer lettering for ≤4 words + a readable face for the rest | Complexity slows reading [E1]; these are artwork styles |

### DP-3 Numerals (per project, decided once)
1. The client's brand guide specifies one → use it.
2. Data, prices, scores, dates in finance/tech/sport, Gulf social and UI-in-video → **European digits** (0–9). Netflix Arabic subtitles use them [E2]. Apple notes usage varies by region [E2]. *Gulf preference for European digits in commerce and social is [K]; confirm with the client.*
3. Formal, religious, heritage, poetry, or an Egypt/Levant editorial audience → **Arabic-Indic** (٠–٩), with ٫ and ٬ as separators and ٪ placed per alreq (left of the number) [E2].
4. Never both in one piece, except a deliberate quote of a document.

### DP-4 How many families and weights (proof that two is enough)
- Roles in a video: caption, lower-third (name/role), body/label, chapter title, hero/thumbnail, data figures.
- Readex alone covers caption 500–600, label 400, lower-third 600/400, chapter title 700 and figures 500 (tabular if needed).
- Only the hero/thumbnail role may need mass Readex lacks (max 700) → Alexandria 900.
- Total: two families and five instances. A third family appears only for a diegetic voice: a letter, a sign or a quoted document.

## 4. Rules

### 4.1 Family choice and style register (R-FAM, R-STY)

RULE R-FAM-01: Default every reading role to Readex Pro and set its size by tooth height, not by habit.
  Cue: A new project, or a brief that says "a nice Arabic font", or a frame where Arabic looks smaller than the Latin beside it.
  Action: Load Readex Pro variable (Arabic + Latin subsets). Captions 500–600; labels 400; titles 700. Size so that tooth height ≥ 1.8% of frame height in 16:9 and ≥ 1.25% of frame height in 9:16. For Readex that is 52 px at 1080p and 64 px at 1920-tall.
  Why: Apparent size is set by the central band. Readex's band (0.395 em) is about 1.35× Plex's (0.29) and 2× Amiri's (0.20). At phone scale the same px reads clearly larger [T phone-scale caption test].
  Boundary: The client owns a licensed brand family with complete Arabic that passes Recipe 0. Heritage/drama titles use a Naskh mood face (DP-1).
  Contrast: ✓ Readex 600 at 64 px with a 0.6 plate reads at 1/3 scale. ✗ Plex or Noto Naskh at the same 64 px reads visibly smaller and lighter at 1/3 scale (same test).
  Check: Is every reading role in the house family, and does the measured tooth height meet the % target?
  Source: [T·Pillow13+raqm·2026-12] tooth measurements across 22 fonts; caption downscale test. Designers and legibility brief: [E2 Google Fonts METADATA; E5 Google blog on Readex].

RULE R-FAM-02: Verify any font before use: joins, mark stacking, Arabic punctuation, digits, Latin subset, licence.
  Cue: A font not on the vetted list, a new version, a new renderer, or a client-supplied file.
  Action: Run Recipe 0 (the canary) in the actual renderer. Fail the font if any of these happens:
  - shadda + vowel on a final letter floats away from its base;
  - ، ؛ ؟ ٪ ٫ ٬ (whichever the project uses) render as tofu;
  - lam-alef does not ligate;
  - the Latin falls back to another face.
  Why: Mark positioning is font data (GPOS anchors). It fails silently. Three popular Google families failed shadda+fatha on final nun in this test [T].
  Boundary: None. Version upgrades re-trigger the check.
  Contrast: ✓ Readex, Alexandria, Plex, Noto, Amiri: the mark sits over نّ. ✗ Changa, El Messiri, Lemonada: the shadda+fatha floats after the letter, as if it were a separate glyph [T].
  Check: Is there a canary frame for this font × renderer in the project folder, and did it pass?
  Source: [T·Pillow13+raqm·fontsource-5.3.1 files]; mechanism [E2 Microsoft OpenType Arabic spec / alreq on mark attachment].

RULE R-FAM-03: Match the style's register to the job. Never use a calligraphic display style for text that must be read quickly.
  Cue: A Thuluth, Diwani, Nastaliq or ornamental Kufi font requested for captions, data, lower-thirds or more than 5 words.
  Action: Keep the style for ≤4–5 words of display or lettering. Set the readable content in the house family.
  Why: More complex word formation lowers legibility [E1 Chahine 2012]. Diwani's interlaced forms are harder to read [E5 Smashing/Elmansy; Middle East Eye].
  Boundary: A diegetic or ceremonial artwork that is looked at rather than read (an emblem, an invitation prop).
  Contrast: ✓ A Ramadan title in Reem Kufi or lettering, with the explainer in Readex. ✗ A Diwani font for every caption of a heritage documentary.
  Check: Does every block of more than 5 words use a text-class face (Readex, Noto Naskh, Noto Kufi, Plex)?
  Source: [E4] E1 complexity finding + two practitioner sources; contradiction noted in §10 (Smashing calls Thuluth readable).

RULE R-STY-01: Choose the voice by the style's connotation, then confirm against the audience.
  Cue: The tone words in a brief (authoritative, warm, modern, heritage, playful).
  Action:
  - Authority/state/tech → Kufi-sans (Noto Kufi, Alexandria heavy).
  - Editorial/serious/documentary → Naskh (Noto Naskh, Amiri).
  - Warm/informal → Ruq'ah (Aref Ruqaa).
  - Friendly-neutral reading → Readex.
  - Ceremonial → Thuluth/Diwani lettering only.
  Why: Each hand carries its use. Naskh is the book and text hand. Kufi is geometric, architectural and titular. Ruq'ah is everyday handwriting. Diwani and Thuluth are chancery and monumental ornament [E4: Smashing/Elmansy; Arabic calligraphy curricula (Mustansiriyah lecture notes); Google Design article].
  Boundary: A strong brand system overrides connotation.
  Contrast: ✓ A courtroom documentary title in Noto Naskh 700. ✗ The same in Aref Ruqaa (reads as a jotted note).
  Check: Can you name the register the face signals, and does it match the brief's tone word?
  Source: [E4] (≥3 sources agree on the use of each hand); the mood mapping itself [E5].

RULE R-FAM-04: Exclude pirated, renamed or unlicensed Arabic fonts, however good they look.
  Cue: Font files from "free Arabic fonts" sites. GE SS, Hacen or other commercial names with no invoice.
  Action: Replace with the vetted list, or buy the licence (GE SS is a Boutros commercial family).
  Why: Arabic font piracy is documented and widespread [E2 Boutros "Fighting piracy"]. Delivery to a broadcaster or brand exposes the client.
  Boundary: None.
  Contrast: ✓ GE SS Two bought from Boutros with the needed scope. ✗ GE SS Two from a download site.
  Check: Does every font file in the project have an OFL file or an invoice with the right scope?
  Source: [E2 Boutros Fonts product + piracy pages].

RULE R-FAM-05: Pay for a commercial family only when it buys something the OFL list cannot, and buy the video/broadcast scope.
  Cue: A flagship identity, long-running show or campaign. Width variation or designed slanted styles needed. Exclusivity wanted.
  Action: Shortlist 29LT Bukra or Zarid Sans (or the client's brand font). Get the Broadcasting/Corporate licence in writing. Run Recipe 0.
  Why: Desktop licences frequently exclude broadcast. 29LT sells it as a separate tier [E2 29LT product page].
  Boundary: One-off social pieces → OFL.
  Contrast: ✓ A 3-year show identity in Bukra with a broadcast licence. ✗ A desktop licence used for a TV spot.
  Check: Is the licence tier named on the invoice?
  Source: [E2·V3 29LT pages]; [K] the general claim that desktop excludes broadcast for other foundries.

### 4.2 Legibility, marks, kashida (R-LEG, R-MRK, R-KSH)

RULE R-LEG-01: Size every Arabic role from a target tooth height in px, and re-derive the px when you change family.
  Cue: A type scale copied from Latin, or a family swap late in production.
  Action: px = target tooth px ÷ font tooth em. Font tooth em values (from §3.2, [T]):

  | Font | Tooth (em) |
  |---|---|
  | Readex | 0.395 |
  | Alexandria 400 | 0.485 |
  | Alexandria 900 | 0.54 |
  | Plex | 0.30 |
  | Noto Kufi | 0.485 |
  | Noto Naskh | 0.26 |
  | Amiri | 0.20 |
  | Reem Kufi | 0.40 |
  | Aref Ruqaa | 0.29 |
  | Cairo | 0.50 |
  | Tajawal | 0.43 |
  | Almarai | 0.46 |

  Why: Professional fonts differ by up to 2.7× in central-band height at the same font-size [T]. A fixed "Arabic = Latin × 1.1–1.2" multiplier is wrong for half of them.
  Boundary: Display lettering is sized by eye on the frame.
  Contrast: ✓ Captions switched from Readex 52 px to Amiri 103 px keep the same apparent size. ✗ Amiri at 52 px becomes half-size captions.
  Check: Is there a tooth-px value per role in `brand.json`?
  Source: [T·Pillow13+raqm·2026-12]; mechanism [E2 Material "tall scripts look smaller at the same size"; Apple HIG "+~2 pt to balance Arabic with Latin caps"].

RULE R-LEG-02: For reading roles on compressed phone video, prefer low-contrast, open-counter, generously spaced forms. Keep high contrast for display.
  Cue: Thin hairlines or tight counters at caption size. Dots merging after compression.
  Action: Readex/Noto Kufi/Alexandria for reading roles. Naskh faces only ≥ display size. Weight ≥ 500 on video. Optionally open the spacing with Readex `HEXP` 10–20 at the smallest sizes.
  Why: Caption optical sizes reduce contrast, raise teeth and increase the spacing of dots and marks so letters do not merge [E2 Typotheque Harir]. Text styles with lower contrast and wider spacing serve small screens [E2 TypeTogether Portada].
  Boundary: Large display (tooth ≥ 40 px) can carry high contrast.
  Contrast: ✓ Readex 600 caption. ✗ Amiri 400 hairlines at 40 px over grain.
  Check: At 1/3 scale, are dots and counters still separate?
  Source: [E4] two foundry documents + the [T] phone-scale test.

RULE R-LEG-03: Set line-height from the font's ink extents for the actual text, not from a Latin default.
  Cue: Two-line Arabic titles at line-height ≤1.2, or vocalised text.
  Action: Minimum line-height = (max ink above baseline + max ink below) of the font for the strings used, plus 0.1 em.
  - Readex unvocalised: ink 0.875 + 0.475 → ≥1.45; use **1.5** for captions/body and **1.45** for two-line titles. 1.3 is allowed only for a single-line title, where nothing can collide.
  - Vocalised Readex: 1.11 + 0.475 → **≥1.7**.
  - Alexandria 900 vocalised: 1.42 + 0.60 → **≥2.0**.
  - Amiri unvocalised: 1.0 + 0.52 → **≥1.6**.
  Why: Arabic ascenders and descenders extend further than Latin [E2 alreq]. Material classes Arabic as a "tall" script that needs extra line height [E2].
  Boundary: Single-line elements have no inter-line collision, but their boxes still need R-RND-02 padding.
  Contrast: ✓ Two lines of vocalised Readex at 1.75. ✗ At 1.2, the kasra of line 1 touches the alef of line 2.
  Check: Does any mark or descender touch the line below or above?
  Source: [T ink extents]; [E2 alreq, Material language-support].

RULE R-MRK-01: Add harakat only where their absence changes or blurs meaning, or where the content is religious, poetic or for learners. Never strip existing harakat from scripture.
  Cue: A fully vocalised caption track. Or an ambiguous word (عُلِم / عَلَم / عِلْم) left bare.
  Action: Default unvocalised. Add the minimal mark that disambiguates: shadda, a damma on a passive verb, tanween al-fath on the letter before alef (Netflix practice). Full harakat for Quran/hadith/poetry/children, using a Naskh face and R-LEG-03 line-height.
  Why: Diacritics impose a processing cost in skilled readers (longer fixations) [E1 Hermena et al. 2021, PLoS ONE]. Vowels add a cost but reduce regressions [E1 Chahine 2012]. Netflix requires harakat only when their absence changes meaning [E2].
  Boundary: Scripture is never edited, and is verified against an authoritative text by a qualified reviewer.
  Contrast: ✓ "عُلِمَ" marked once in a news caption. ✗ Every word of a sports caption fully vocalised.
  Check: Is every mark in a non-religious caption there because the word is otherwise ambiguous?
  Source: [E4]: two E1 studies + one E2 guideline.

RULE R-KSH-01: Use kashida only for display emphasis or deliberate fitting: at most one per word, at the font's allowed joins, never in captions.
  Cue: A request to "stretch" a title to a width, or tatweel characters typed into body text.
  Action:
  - First choice: Readex `HEXP` (a uniform join extension) or a width/weight change.
  - Typed tatweel ـ: only after dual-joining letters, not before alef or inside lam-alef, one place per word, never at the line end; check that the join stays horizontal in that font.
  - Never use kashida in captions or subtitles (one exception: Netflix's "الـ15" convention for ordinals).
  Why: Placement is governed by style-specific rules ("you can't just elongate anywhere in a word") [E2 Aliftype/Hosny]. Excess or long kashidas cause uneven colour, and multiple kashidas in one word are dispreferred [E2 alreq].
  Boundary: Calligraphic lettering follows the calligrapher.
  Contrast: ✓ One stretched join in "مستقبـــل" on a hero card. ✗ Tatweel in every word of a justified paragraph.
  Check: Is there at most one elongation per word, none in captions?
  Source: [E4] alreq + Aliftype + the [T] HEXP render.

### 4.3 Pairing and systems (R-PAIR, R-SYS)

RULE R-PAIR-01: Pair Arabic with the Latin drawn for it. If you must pair separately, match structure (sans↔Kufi-sans/neo-Naskh sans; serif↔Naskh), then stroke, then central band.
  Cue: Inter, Montserrat or Poppins dropped next to an unrelated Arabic.
  Action: Use the built-in Latin of the house family (Readex→Lexend-style, Alexandria→its geometric Latin, Plex→Plex Sans). For independent pairs, render both and adjust per Recipe 0 step 6.
  Why: Matching proportions, height and colour produces even typographic colour across the two scripts [E2 Linotype Tanseek]. Traditional Arabic goes with Latin serif, modern Arabic with Latin sans [E2 Tanseek]. Designers aim to match the Latin without "Latinizing" the Arabic [E2 Google Design].
  Boundary: Code (monospace) and logos keep their own faces.
  Contrast: ✓ Readex Arabic + its own Latin in one lower-third. ✗ Amiri Arabic + Inter Latin: Naskh contrast next to a neutral grotesque.
  Check: Do the Arabic and Latin in a mixed line look like one weight and one size at arm's length?
  Source: [E4] Tanseek, Google Design, TypeTogether (three independent practitioner documents).

RULE R-PAIR-02: Balance a mixed line optically by measuring, not by a fixed multiplier.
  Cue: Arabic looks small next to Latin, especially Latin caps.
  Action:
  - Within a harmonised family, keep one size.
  - Across families, scale the Arabic until its tooth height is 0.75–0.95 × the Latin x-height. Most harmonised families tested fall in this range: Readex 0.75, Alexandria 0.92, Noto Kufi 0.91. The exception is IBM Plex at 0.56, whose Arabic reads deliberately small (and so needs the +35% px of R-LEG-01). Treat 0.75–0.95 as a default, not a law [E5].
  - Next to all-caps Latin, add about 10% to the Arabic.
  Why: Arabic has no capitals. Its central band sits low, so it reads small beside caps. Apple recommends about +2 pt for the RTL label [E2 Apple HIG].
  Boundary: Do not shrink the Latin below the caption minimum to match.
  Contrast: ✓ Mixed "تطبيق iPhone" where the Arabic band ≈ the Latin x-height. ✗ Arabic visibly a size smaller.
  Check: Does the tooth/x ratio fall in 0.75–0.95?
  Source: [T ratios]; [E2 Apple HIG]. The range is a derived default [E5].

RULE R-SYS-01: Cap an identity at two families and three weights each. Hierarchy comes from size steps ≥1.25×, weight and colour.
  Cue: A storyboard with 3+ Arabic families, or a new font per segment.
  Action: House + ≤1 mood face (DP-4). Weights per family ≤3 (e.g., Readex 400/600/700; Alexandria 900). Size ratio between adjacent levels ≥1.25 (video needs bigger jumps than print because exposure is short).
  Why: Each family is a new voice. Fewer families give consistent colour and faster recognition.
  Boundary: Diegetic text (signs, letters, screenshots) keeps its own fonts.
  Contrast: ✓ Readex + Alexandria for a 10-part series. ✗ Cairo titles, Tajawal captions, Almarai lower-thirds and Lalezar thumbnails.
  Check: Are there ≤2 families and ≤3 weights each?
  Source: [E5] (practitioner consensus in design-system docs: UAE DS uses two families [E2]). Mark it as a default.

RULE R-SYS-02: Load only weights the font ships. Never let the renderer synthesise bold or italic.
  Cue: `font-weight: 800/900` on IBM Plex (max 700), or `font-style: italic` anywhere on Arabic.
  Action: Map tokens to shipped instances. Set `font-synthesis: none` on Arabic containers. For more mass, switch to the mood face (Alexandria 900).
  Why: Chrome emboldens and slants synthetically. Strokes smear, counters close and the joins lean the wrong way [T·Chrome158].
  Boundary: None.
  Contrast: ✓ Plex 700 as the heaviest Plex. ✗ Plex at "900", which renders as smeared fake bold [T].
  Check: Does every weight in the CSS exist in the loaded files?
  Source: [T·Chrome158 render rows 5–6]; [E2 CSS Fonts `font-synthesis`].

RULE R-SYS-03: Emphasise Arabic with weight, colour, size, a plate, or a stretched join. Never with italic, all-caps substitutes, underline-as-style or tracking.
  Cue: An English style sheet ported with `em { font-style: italic }`, or "make it spaced out".
  Action: Use a weight jump (400→700), an accent colour on the whole word, a highlight plate behind the word, or HEXP 0→25 on the word.
  Why: Netflix bans italics in Arabic subtitles [E2]. CSS forbids inter-letter spacing that breaks cursive joins [E2]. alreq names stretching as the Arabic emphasis [E2].
  Boundary: Designed slanted Arabic styles exist (29LT Bukra Slanted [E2]). They may be used as a display voice by art-direction decision, never as automatic emphasis.
  Contrast: ✓ "الأهم" in accent colour inside a white line. ✗ A synthetic oblique Arabic word leaning in Latin direction.
  Check: Is any Arabic run italic, oblique or letter-spaced?
  Source: [E4]: three E2 documents.

### 4.4 Layout, numerals, bidi (R-LAY, R-NUM, R-BIDI)

RULE R-LAY-01: Start the RTL frame at top-right. Put the title and first-read element on the right, and flow information right→left, top→bottom.
  Cue: A mirrored English layout with the title on the left, or a left-to-right flowchart in an Arabic explainer.
  Action: Grid anchored to the right margin. Reading order: title (top-right) → key visual → supporting text. Step diagrams, timelines and progress run right→left. Arrows meaning "next" point left.
  Why: Forward progress follows reading direction. Ordered sequences and progress controls flip in RTL [E2 Apple HIG]. The page is laid right to left when Arabic is the main script [E2 alreq].
  Boundary: Elements that refer to a real direction (a map's east, a play-head, a clock) keep their real orientation.
  Contrast: ✓ A 3-step process numbered ١←٢←٣ from the right. ✗ Steps 1→2→3 left to right with Arabic labels.
  Check: Does the eye's first stop fall at top-right, and does every sequence run right→left?
  Source: [E4] Apple HIG + alreq + Material bidirectionality (via HIG cross-reference).

RULE R-LAY-02: Right-align Arabic text blocks of 3+ lines. Centre only short titles, captions and symmetric cards.
  Cue: Arabic paragraphs centred "for balance", or English paragraphs right-aligned inside an Arabic layout.
  Action: Paragraphs (≥3 lines) align to their own language: Arabic right, English left. Lists align consistently. Captions and subtitles centre (Netflix positioning). One- or two-line cards may centre.
  Why: Mis-aligned paragraphs hide line starts and are hard to read [E2 Apple HIG]. Arabic lines are normally right-aligned [E2 alreq]. Do not justify short text [E2 UAE DS].
  Boundary: Symmetric title cards and poster compositions.
  Contrast: ✓ A right-aligned 4-line explainer block. ✗ A centred ragged 5-line paragraph.
  Check: Is every Arabic block of ≥3 lines right-aligned and not justified?
  Source: [E4] Apple HIG + alreq + UAE DS.

RULE R-LAY-03: Mirror flow, never artefacts. Do not flip numbers, logos, photos, media-control glyphs or text.
  Cue: An LTR comp flipped with `scaleX(-1)`. A play icon pointing left. A logo reversed.
  Action: Rebuild the layout RTL. Flip only directional UI (back/next arrows, progress bars, sliders, ordered image sequences, icons showing forward motion). Keep the digit order inside a number.
  Why: Flipping images changes meaning. Flipped logos confuse and carry legal risk. The digits of a number never reverse [E2 Apple HIG].
  Boundary: None.
  Contrast: ✓ A progress bar filling from the right. ✗ A mirrored product photo with a reversed label.
  Check: Is any logo, photo, digit string or glyph mirrored?
  Source: [E2 Apple HIG].

RULE R-NUM-01: Choose one numeral system per piece by DP-3, and convert in the content layer.
  Cue: ٢٠٢٥ and 2025 in the same video. A font "feature" expected to convert digits.
  Action: Store numbers once and map them with code (`Intl.NumberFormat('ar-SA-u-nu-latn')` or `-u-nu-arab`). Use the matching separators: ٫ ٬ with Arabic-Indic, and . , with European. Check the font has ٪ ٫ ٬ (Tajawal, Reem Kufi and Aref Ruqaa lack some [T]).
  Why: Both systems are legitimate, and usage varies by region [E2 Apple HIG; alreq]. Mixing them reads as an error.
  Boundary: A quoted document keeps its digits.
  Contrast: ✓ All European digits in a Gulf fintech explainer. ✗ A chart with European digits and Arabic-Indic captions.
  Check: Is only one digit system used (outside quotes)?
  Source: [E2 alreq, Apple HIG]; [T glyph coverage]; regional default [K].

RULE R-NUM-02: Isolate numbers with units, signs or Latin from the surrounding Arabic, and verify the visual order in the target renderer.
  Cue: Percentages, ranges (5–10), phone numbers, currencies, version strings ("iPhone 16") or "Q3" inside Arabic.
  Action:
  - In HTML/Remotion, wrap the run in `<bdi>` or `<span dir="ltr">`; for injected strings use FSI…PDI (U+2068…U+2069).
  - Place ٪ per alreq when using Arabic-Indic digits (٪٢٠).
  - In ASS/libass, avoid mixed-direction events: split them, or render the text in Chromium.
  Why: Digits are LTR even in RTL text. Neutral characters next to numbers attach to them and can jump [E2 alreq]. Isolates are preferred over embeddings [E2 alreq].
  Boundary: A pure-Arabic line with only digits usually resolves correctly in Chrome [T].
  Contrast: ✓ "ارتفعت مبيعات iPhone 16 بنسبة 20% في 2025." renders correctly in Chrome [T]. ✗ The same line in an LTR-based subtitle renderer, with "20%" and the period on the wrong side.
  Check: In the rendered frame, do numbers, units and trailing punctuation sit where a reader expects?
  Source: [E2 alreq]; [T·Chrome158 rows 9–10].

RULE R-BIDI-01: Give every text element an explicit direction and language, and keep Latin brand names and code in isolated LTR runs.
  Cue: Arabic text without `dir="rtl"`. An Arabic sentence ending with a Latin word and a period.
  Action: Set `dir="rtl" lang="ar"` on Arabic containers. Wrap Latin names, URLs and code in `<bdi dir="ltr">`. Use Arabic punctuation ، ؛ ؟ in Arabic sentences.
  Why: Direction drives the base level of the bidi algorithm and the side on which trailing punctuation lands [E2 alreq].
  Boundary: None.
  Contrast: ✓ "جرّب تطبيق <bdi>Notion</bdi>." ✗ The period jumps to the right edge of the line.
  Check: Is every container's `dir`/`lang` set, and is every Latin run isolated?
  Source: [E2 alreq, Apple HIG].

### 4.5 Kinetic type (R-KIN)

RULE R-KIN-01: Never split connected Arabic into per-letter elements for animation, colour or opacity.
  Cue: A SplitText/per-character animator on Arabic, or a "typewriter" effect.
  Action: Animate by word (inline-block spans in an RTL container), by line, by clip/mask reveal of the fully shaped line, or as whole-block transforms. For a typewriter feel, reveal the shaped line with a right→left clip.
  Why: Each element is shaped alone, so letters fall into isolated forms. "المستقبل" becomes "ال م س ت ق ب ل" [T·Chrome158 row 3; T·Pillow]. In After Effects, per-character animators follow character order, and overlapping joins darken under per-character opacity [E5 Adobe community; E2 Adobe engineer, beta thread].
  Boundary: True per-glyph motion is possible only from outlines of the *already shaped* line (HarfBuzz output → SVG paths). That needs a specialist, and a canary for every string.
  Contrast: ✓ Words rise in sequence; letters stay joined. ✗ Letters drop in one by one as isolated forms.
  Check: Does any frame show an isolated or initial form where a joined medial form belongs?
  Source: [E4]: T renders + mechanism (contextual shaping, alreq) + Adobe sources.

RULE R-KIN-02: Never animate letter-spacing on Arabic. To "breathe" a word, animate Readex `HEXP` or weight on the whole word.
  Cue: A tracking-in/tracking-out title preset.
  Action: Replace tracking with `font-variation-settings: 'HEXP' 0→25` (joins lengthen, no breaks), or `wght` 400→700, over 8–15 frames.
  Why: User agents must not insert spacing that breaks cursive joins. Authors should avoid letter-spacing on cursive scripts [E2 CSS Text 3 §7.2.1]. Chrome silently drops the inter-letter part (only word gaps grow) [T]. Other engines differ. HEXP lengthens the connections and keeps them [T].
  Boundary: Latin runs in the same frame may track; apply tracking to the Latin span only.
  Contrast: ✓ HEXP 0→25 on "اليوم". ✗ letter-spacing 0→0.3em: in Chrome nothing happens to the letters, and elsewhere the joins break.
  Check: Is `letter-spacing` 0 on every Arabic run?
  Source: [E4]: E2 spec + T renders.

RULE R-KIN-03: Move in reading direction. Entries and stagger start from the right, and reveals wipe right→left.
  Cue: Words entering from the left, or a wipe revealing an Arabic line from its end.
  Action: Stagger in logical (DOM) order: the first word is the rightmost. Slide-in offset +0.3–0.5 em from the right or from below. Clip reveal `inset(0 0 0 100%) → inset(0 0 0 0)`. Exits go left (forward) or fade.
  Why: Motion in reading direction reads as forward [E2 Apple HIG on forward/backward icons and controls].
  Boundary: Physical motion in the scene (a car driving left to right) governs object animation, not text.
  Contrast: ✓ A line revealed from its first word (right). ✗ A reveal that exposes "اليوم" before "المستقبل".
  Check: In a frame-by-frame scrub, does the first-read word appear first?
  Source: [E2 Apple HIG] + mechanism. Exact offsets are defaults [E5].

RULE R-KIN-04: Hold Arabic text long enough to be read twice by an average adult. Budget by characters.
  Cue: Text cards that cut before the line can be read. Five-word lines on screen for under 1 s.
  Action:
  - Text-only cards (no VO saying the same words): hold ≥ max(1.2 s, characters ÷ 13) after the last word lands.
  - VO-synced captions: ≤17 cps for burned-in social, ≤20 cps ceiling (Netflix adult).
  - Minimum event 0.83 s (5/6 s); maximum 7 s.
  Why: Arabic maximum silent reading is about 171 ± 27 standard-length words per minute [E1, 2024 normative study]. Converting at 6 characters per standard word gives about 17 cps at the mean and about 14 cps at −1 SD (the conversion factor is a [K] assumption). Viewers must also look at the picture. Netflix sets 20 cps (adult) and a duration window of 0.83–7 s [E2]. Faster subtitles are still followed when synced to speech [E1 Szarkowska & Gerber-Morón 2018].
  Boundary: Kids' content: −15% (Netflix kids 17 cps). Emphasis words of 1–2 can hold 0.8–1.2 s [E5].
  Contrast: ✓ A 32-character card held 2.5 s. ✗ The same card held 1.2 s.
  Check: For each card, is the hold ≥ characters ÷ 13 s (no VO) or the cps ≤17 (VO)?
  Source: [E4]: two E1 + one E2. The ÷13 divisor is a derived default [E5].

RULE R-KIN-05: Emphasise one word inside a moving line with a whole-word property change that does not reflow the line.
  Cue: A karaoke caption or a highlight word.
  Action: Change colour, plate or weight on the whole word. If weight changes width, reserve the width (render the bold version invisibly for layout, or use `tabular`/fixed boxes) so neighbours do not jump.
  Why: Styling individual letters is possible without breaking joins [E2 alreq]. Per-word changes keep shaping simple and stable.
  Boundary: Weight jumps ≥300 units in static fonts reflow; use the variable font.
  Contrast: ✓ The active word turns accent colour. ✗ The active word bolds and pushes the rest of the line sideways every beat.
  Check: Does the line's word positions stay fixed while highlights move?
  Source: [E2 alreq]; reflow mechanism [T observation].

### 4.6 Captions (R-CAP)

RULE R-CAP-01: Arabic captions: ≤2 lines, ≤42 characters per line as the ceiling, one line when it fits. For 9:16 burned-in, ≤26 characters per line.
  Cue: Three-line captions. A full sentence in one 9:16 caption.
  Action:
  - 16:9: Readex 52 px (4.8% FH), ≤42 cpl (fits about 1000 px of the 1728 px graphics-safe width).
  - 9:16: Readex 600 at 64 px, ≤26 cpl (≈ 760 px of the 840 px safe width at 0.458 em/char).
  - Prefer bottom-heavy two-liners (shorter top line).
  Why: Netflix Arabic sets 42 cpl, 2 lines max, one line where possible, and recommends bottom-heavy pyramids [E2]. The 9:16 figure comes from the safe width ÷ the measured advance [T].
  Boundary: Song lyrics and titles have their own conventions [E2 Netflix].
  Contrast: ✓ "ثلاثة أخطاء يقع فيها / كل مصمم مبتدئ". ✗ One 60-character line running under the platform buttons.
  Check: Is every caption ≤2 lines and within the cpl limit for its format?
  Source: [E2·V2 Netflix Arabic TTSG]; [T advance widths].

RULE R-CAP-02: Break lines and caption events at syntactic boundaries. Never split the pairs Netflix lists.
  Cue: A line ending in في, و, an article-noun split, or a number separated from its noun.
  Action: Do not separate:
  - verb | subject;
  - verb | its attached letters;
  - adjective | noun;
  - an idafa (إضافة) construction;
  - preposition | object;
  - number | counted noun;
  - particle | its exception or vocative.
  Break after punctuation or before conjunctions. Avoid a one-word second line.
  Why: Non-syntactic segmentation raises cognitive load [E1 Gerber-Morón, Szarkowska & Woll 2018, JEMR]. Viewers prefer syntactically segmented lines [E1 Gerber-Morón & Szarkowska 2018]. Netflix lists the Arabic-specific forbidden splits [E2].
  Boundary: Reading-speed or space limits may override [E2 Netflix exceptions].
  Contrast: ✓ "أعلنت الشركة عن / نتائج الربع الثالث". ✗ "أعلنت الشركة عن نتائج / الربع الثالث" (splits the idafa).
  Check: Does any line end on a preposition, conjunction or the first half of an idafa?
  Source: [E4]: two E1 + one E2.

RULE R-CAP-03: Time captions to speech at ≤17 cps burned-in (≤20 cps ceiling), never shorter than 0.83 s, never longer than 7 s.
  Cue: Caption cps report above 20. Flicker captions under 20 frames.
  Action: Compute cps per event. Condense the text above 17 cps. Merge events shorter than 0.83 s.
  Why: [E2 Netflix Arabic + General]. Arabic reading ceiling about 17 cps [E1]. Viewers re-read slow captions and keep up with fast synced ones [E1 Szarkowska 2018]. So err towards sync over slowness.
  Boundary: Kids ≤17 cps ceiling, target 13.
  Contrast: ✓ 15 cps synced. ✗ 24 cps auto-captions.
  Check: Is the max cps ≤20, and are ≥90% of events ≤17?
  Source: [E4].

RULE R-CAP-04: Use a semi-opaque plate behind burned-in Arabic captions over moving or busy footage. Use a soft shadow only over controlled, calm backgrounds. Keep outlines thin or none.
  Cue: White text with a thick black stroke. Captions over confetti, crowds or text.
  Action:
  - Plate: rgba(0,0,0,0.6–0.75), padding 0.35 em top / 0.25 em bottom (marks) / 0.5 em sides, radius 0.2 em, one plate per line.
  - Shadow alternative on calm shots: 0 0.04 em 0.12 em rgba(0,0,0,0.6).
  - Outline, if the brand insists: ≤0.06 em, `paint-order: stroke fill`.
  Why: Text-stroke draws over every contour, so joins overlap and dots and hamza blob together [T·Chrome158 rows 7–8]. Practitioners judge plates more readable than outlines. A drop shadow improves overlaid-text legibility over plain text [E5 W3C texttracks discussion; E5 TU Delft overlay study].
  Boundary: The viewer's own subtitle settings (sidecar files) override. Brand plates may be coloured if contrast holds.
  Contrast: ✓ A plate behind Readex 600 at 1/3 scale reads cleanly [T]. ✗ An 8 px stroke merging the dots of يبدأ.
  Check: Over the busiest frame, is the caption readable at 1/3 scale, with no blobbed dots?
  Source: [E5] for plate > outline (no controlled Arabic study found); [T] for stroke damage.

RULE R-CAP-05: Place captions inside the union of the safe zones. Never under the 9:16 action buttons or bottom metadata.
  Cue: Captions at the bottom edge of a 9:16 frame.
  Action:
  - 9:16 (1080×1920): keep text inside x 48–888 px and y 288–1248 px (Google universal safe zone: top 288, bottom 672, left 48, right 192). This covers the common Meta Reels figures (14% top, 35% bottom).
  - 16:9: inside the 5% graphics-safe border (EBU R95: action safe 3.5%, graphics safe 5%). Caption baseline about 7–8% above the bottom.
  Why: [E2·V3 Google ad safe-zone PDF; E2 EBU R95]. Meta values only from third-party copies [E5].
  Boundary: Platform UI changes. Re-verify every 90 days (V3).
  Contrast: ✓ The caption block centred at y≈1100 on 9:16. ✗ The caption at y≈1750, hidden by description text.
  Check: Does the caption bounding box (with plate) sit inside the safe rectangle?
  Source: [E2·V3·2026-12] + [E2·V2].

### 4.7 Titles and thumbnails (R-TTL, R-THB)

RULE R-TTL-01: Explainer title cards are set; drama title cards are composed.
  Cue: A title-card request. Decide the genre first.
  Action:
  - **Explainer/news:** Readex 700 (or Alexandria 800), 96–120 px at 1080p, start-aligned (right) on the grid, with the chapter number in the same family. Animate by word (R-KIN). Hold by R-KIN-04.
  - **Drama/documentary:** Naskh mood face or lettering, 1–4 words, centred or composed in negative space, slower fades (≥12 frames). Minimal motion: a mask or a slow scale of ≤3%. Optional Latin title at 40–55% size in the paired Latin.
  Why: Explainer titles are read for navigation. Drama titles set a register (R-STY-01, DP-2).
  Boundary: A brand system may standardise both.
  Contrast: ✓ A documentary title in Amiri, 3 words, centred on black. ✗ The same title bouncing in word by word in Alexandria 900.
  Check: Does the title's face and motion match the genre row above?
  Source: [E5] practitioner default derived from R-STY-01 and DP-2.

RULE R-THB-01: An Arabic thumbnail carries ≤4 words (≈ ≤18 characters) at ≥15% of the thumbnail height in a heavy face, on 1–2 lines.
  Cue: The full video title pasted on the thumbnail.
  Action: Alexandria 900 (or Readex 700) at ≥108 px on 1280×720 (≥15% H). Tooth ≥ 8% H. One contrast field (solid colour or darkened area) behind the text. ≤2 colours. Keep text away from the bottom-right timestamp.
  Why: At small feed size (168 px wide) four words at 120 px stay legible. A nine-word title at 90 px is mush [T]. YouTube advises a simple design and an easy-to-read font [E2 YouTube Help]. Word limits of 3–5 recur across practitioner guides [E5].
  Boundary: Thumbnails built around a face or object may carry 0–2 words.
  Contrast: ✓ "سرّ لا يعرفه أحد" in Alexandria 900. ✗ "لماذا فشل المشروع الذي وعد بتغيير كل شيء؟".
  Check: At 168×94 px, can you read every word?
  Source: [T thumbnail downscale]; [E2 YouTube Help]; word count [E5].

### 4.8 Rendering (R-RND)

RULE R-RND-01: Load the Arabic font with its Latin and punctuation subsets, and declare an explicit fallback.
  Cue: Em dashes, Latin words or « » in a different face, or tofu boxes.
  Action: Load the Arabic and Latin subsets of the same family (Fontsource/Google split them). Set `font-family: 'Readex Pro', 'Noto Sans Arabic', sans-serif`. Wait for fonts (`document.fonts.ready` or `delayRender`) before frame 0.
  Why: The Arabic-only subset lacks the em dash and Latin. They fell back to a Times-like serif in Chrome [T] and to tofu in Pillow [T].
  Boundary: None.
  Contrast: ✓ "— Q3 —" in the family's own Latin. ✗ A serif em dash and "Q3" inside a sans Arabic line.
  Check: Does any glyph in the canary come from a different face?
  Source: [T·Chrome158; T·Pillow].

RULE R-RND-02: Pad every clip, mask and plate around Arabic by ≥0.35 em above and ≥0.25 em below the line box (vocalised or heavy display: 0.5 em / 0.35 em).
  Cue: `overflow:hidden` reveal masks, line-height ≤1.2 boxes, tight plates.
  Action: Add padding (not line-height) to the masked element, or size the mask from measured ink (Recipe 0).
  Why: At line-height 1.0 marks above and below are cut. At 1.1 the hamza under إ was clipped in Alexandria 900, which changes "الإمارات" to "الامارات" [T]. Ink reaches 1.42 em above the baseline in Alexandria 900 [T].
  Boundary: None.
  Contrast: ✓ A padded mask shows the full إِنَّ [T]. ✗ A tight mask shows إن.
  Check: In the first and last frames of every reveal, are all dots, hamzas and marks complete?
  Source: [T·Chrome158 clip test]; [E2 alreq on tall ascenders/descenders].

RULE R-RND-03: Render Arabic only through a HarfBuzz-shaping path, and test that path.
  Cue: Text from Lottie text layers, OpenCV putText, Pillow without raqm, ffmpeg `drawtext` with shaping off, or ASS for mixed-direction lines.
  Action:
  - Preferred: Chromium/Remotion DOM text.
  - ffmpeg drawtext with `text_shaping=1` and a TTF/OTF that contains Arabic.
  - Pillow with `layout_engine=RAQM`.
  - libass only for pure-Arabic events.
  - Lottie and other non-shaping formats: convert the text to outlines first.
  Why: Shaping engines apply contextual forms and mark positioning. Without them, letters render isolated and in reverse order. (The repo's earlier report, research/14 §10, recorded drawtext with `text_shaping=0` producing isolated letters in LTR order [T·ffmpeg6.1.1, not re-run in this pass]; this pass confirmed per-letter isolation in Pillow+raqm and Chrome.)
  Boundary: Pre-rendered PNG/ProRes 4444 text plates from Chromium are always safe.
  Contrast: ✓ A Remotion caption. ✗ A Lottie text layer with disconnected glyphs.
  Check: Is the renderer on the approved list, with a canary passed?
  Source: [T·Pillow raqm this pass]; [E2 alreq on contextual shaping]. Lottie claim [K].

RULE R-RND-04: Do not stroke Arabic with wide outlines. If an outline is mandatory, use ≤0.06 em with `paint-order: stroke fill`.
  Cue: `-webkit-text-stroke` ≥3 px on captions or thumbnails.
  Action: Replace with a plate or a shadow. If kept, use a thin stroke painted under the fill.
  Why: Strokes trace every overlapping contour at the joins and close the dots and counters [T].
  Boundary: Very heavy display (Alexandria 900 ≥150 px) tolerates 0.04 em.
  Contrast: ✓ A plate. ✗ A red 4 px stroke filling the counters [T row 7].
  Check: Are the counters and dot gaps of the stroked text open at 1/3 scale?
  Source: [T·Chrome158].

RULE R-RND-05: Never fake Arabic: no reversed strings, presentation-form hacks, AI-generated text in images, or screenshots of unshaped text.
  Cue: An image model asked to "write" Arabic. Text pasted from a PDF in presentation forms.
  Action: Composite all text in code (repo hard rule). Normalise input to logical-order Unicode (NFC). Reject presentation forms U+FB50–FEFF except where the font needs them for display.
  Why: Image models produce pseudo-Arabic. Presentation forms bypass shaping and mark positioning.
  Boundary: None.
  Contrast: ✓ A Remotion-composited sign. ✗ AI-rendered shop sign "عربي" glyph soup.
  Check: Is every Arabic string in the frame typeset from text?
  Source: [E2 AGENTS.md hard rule]; mechanism [E2 alreq].

## 5. Anti-patterns and the AI-tell catalogue

### 5.1 Amateur tells (symptom → cause → fix)
ANTI AP-01 Font zoo
  Symptom: Each segment has a different "pretty" Arabic font; 4+ families in one piece.
  Cause: Choosing fonts per frame by taste. Template packs.
  Fix: DP-4 — house + ≤1 mood face. Re-set every role in Readex.
  Check: Count the families. Is the count ≤2?

ANTI AP-02 Display style as body
  Symptom: Diwani, Thuluth or ornamental Kufi in captions or lower-thirds.
  Cause: "Make it look Arabic."
  Fix: R-FAM-03. Lettering for ≤4 words, Readex for reading.
  Check: Is any block of more than 5 words set in a display style?

ANTI AP-03 Latin-font fallback
  Symptom: Arabic in a mismatched system face (Arial/Tahoma/Times-like). Latin words or dashes in a different face.
  Cause: An Arabic-less Latin font is set first, or the Arabic subset loads without the Latin one.
  Fix: R-RND-01.
  Check: Does every glyph in the canary come from the declared families?

ANTI AP-04 Isolated letters
  Symptom: "ا ل م س ت ق ب ل" — letters standing apart, or reversed order.
  Cause: Per-letter split, a non-shaping renderer, or shaping turned off.
  Fix: R-KIN-01, R-RND-03.
  Check: Are all letters joined as in a text editor?

ANTI AP-05 Tracked Arabic
  Symptom: "Airy" spaced-out Arabic titles (in AE/Canva). Or in Chrome, mysteriously wide word gaps.
  Cause: A Latin tracking habit.
  Fix: R-KIN-02. Letter-spacing 0. Use HEXP or a size step instead.
  Check: Is `letter-spacing` 0 on every Arabic run?

ANTI AP-06 Clipped marks
  Symptom: Missing dots, hamza or shadda at the top or bottom of revealed lines. "الإمارات" shows as "الامارات".
  Cause: Masks or line boxes sized to font-size.
  Fix: R-RND-02.
  Check: Are the first and last frames of every reveal mark-complete?

ANTI AP-07 Fake italic and fake bold
  Symptom: Arabic leaning right like Latin italic. Smeared heavy strokes.
  Cause: `font-style: italic`. Requested weights the font lacks. Cairo's `slnt` axis used for "emphasis".
  Fix: R-SYS-02/03.
  Check: Is every Arabic run upright, in a shipped weight?

ANTI AP-08 Centred everything
  Symptom: Every Arabic block centred, including paragraphs and lists.
  Cause: Unsure about RTL alignment.
  Fix: R-LAY-02.
  Check: Is every Arabic block of ≥3 lines right-aligned?

ANTI AP-09 Harakat everywhere or nowhere
  Symptom: News captions fully vocalised; or an ambiguous passive verb left bare.
  Cause: Copy from a dictionary/TTS script; or no language QA.
  Fix: R-MRK-01.
  Check: Is every mark in a non-religious caption there to disambiguate?

ANTI AP-10 Huge text, no hierarchy
  Symptom: Every line is at the same heavy weight and size.
  Cause: "Make it bigger" applied to everything.
  Fix: R-SYS-01. ≤3 levels with ≥1.25× steps; one emphasis per frame.
  Check: Can you name the first, second and third read in the frame?

ANTI AP-11 Outline-and-shadow on every caption
  Symptom: A 6–10 px black stroke plus a drop shadow; the dots blob.
  Cause: Default caption-app style.
  Fix: R-CAP-04, R-RND-04.
  Check: Are the dot gaps open at 1/3 scale?

ANTI AP-12 Mirrored comp
  Symptom: Logo, photo, play icon or digits reversed.
  Cause: Flipping an LTR layout with `scaleX(-1)`.
  Fix: R-LAY-03.
  Check: Is any logo, photo, digit string or glyph mirrored?

ANTI AP-13 Mixed digit systems and bidi jumps
  Symptom: ٢٠٢٥ next to 2025. "20%" or the period on the wrong side.
  Cause: Content pasted from mixed sources. No isolation.
  Fix: R-NUM-01/02, R-BIDI-01.
  Check: Is there one digit system, with units and punctuation in place?

ANTI AP-14 Latin punctuation in Arabic
  Symptom: "," "?" ";" inside Arabic sentences.
  Cause: Keyboard or translation tools.
  Fix: Replace with ، ؟ ؛. Netflix bans "?!" combinations [E2].
  Check: Are all Arabic sentences punctuated with ، ؟ ؛?

ANTI AP-15 Mark-broken fonts
  Symptom: Shadda/fatha floating beside a final nun; tanween drifting.
  Cause: Fonts with incomplete mark anchors (Changa, El Messiri, Lemonada [T]).
  Fix: R-FAM-02; swap family.
  Check: Does the canary's إِنَّ pass?

### 5.2 AI-tell catalogue (generative or template defaults, and why they read as cheap)
1. **Pseudo-Arabic glyph soup** in generated images (signs, books, screens).
   - Why cheap: any Arabic reader sees nonsense at once, and it signals a machine.
   - Fix: composite all text (R-RND-05).
2. **"Arabic = Diwani gold on black"** for any cultural piece, often with a mosque silhouette and a crescent.
   - Why cheap: a tourist register that ignores the brief's actual tone.
   - Fix: R-STY-01 by tone word.
3. **Per-letter "magic" reveals** copied from Latin templates (letter bounce, typewriter).
   - Why cheap: they break the script (AP-04).
4. **Tracked wide Arabic titles** imitating luxury Latin caps.
   - Why cheap: impossible in correct Arabic typesetting (AP-05).
5. **Every caption the same viral style.** Heavy outline, emoji, random word colours, all centred, bouncing scale on every word.
   - Why cheap: no emphasis logic. Colour and motion on every word means none carries meaning.
   - Fix: R-KIN-05, one emphasis per caption.
6. **Five-plus fonts from a "best Arabic fonts" list** (Cairo + Tajawal + Lalezar + Lemonada + Changa).
   - Why cheap: font-zoo (AP-01), and two of these fail marks [T].
7. **Full vocalisation by a text model or TTS script.**
   - Why cheap: often wrong marks, slower to read [E1], and it looks like a children's book.
8. **Centred RTL everything with a left-aligned English template underneath.**
   - Why cheap: shows the Arabic was an afterthought (AP-08).
9. **Thick stroke + glow + gradient fill on Arabic thumbnails.**
   - Why cheap: the dots and counters close; it reads as a cheap promo (R-RND-04).
10. **Synthetic italic Arabic for quotes** (inherited `em`/`i` styles).
    - Why cheap: no Arabic typographic tradition of that slant (AP-07).
11. **Machine-translated Arabic with Latin punctuation and broken idafa line breaks.**
    - Why cheap: reads as unedited translation (AP-14, R-CAP-02).

### 5.3 Fonts to avoid (with reasons)
| Font / practice | Reason (letterforms, shaping, licence) | Use instead |
|---|---|---|
| **Changa, El Messiri, Lemonada** | Shadda+fatha on a final nun misplaced (floats after the letter) in the current Google builds [T]. Lemonada worst. Changa's digits are stylised into Latin-like shapes | Readex / Alexandria |
| **GE SS, Hacen and other commercial Arabic from download sites** | Unlicensed copies of commercial families (GE SS is Boutros, sold) [E2] | Vetted list, or buy |
| **System fonts as Arabic (Arial, Tahoma, Times New Roman, Simplified/Traditional Arabic, Arabic Typesetting)** | Render-machine dependent. Not redistributable. Latin and Arabic not designed as a video pair. "Simplified Arabic" descends from a mechanical character-set reduction for Linotype [E5 typography.guru] | Readex with its own Latin |
| **Diwani/Thuluth "fonts" for read text** | Interlaced and stacked forms are slower to read [E1 complexity; E5] | Lettering for ≤4 words + Readex |
| **Reem Kufi below display size** | Dots crowd and touch at small sizes. Lacks ٪ ٫ ٬ [T] | Readex; Reem Kufi only with tooth ≥24 px |
| **Cairo's `slnt` axis, or any synthetic oblique on Arabic** | Slants Arabic like Latin italic. No Arabic text tradition; Netflix bans italics [E2] | Weight/colour emphasis |
| **Tajawal / Aref Ruqaa for numeric data with Arabic-Indic separators** | Missing ٫ ٬ [T] | Readex, Noto |
| **Cairo, Tajawal, Almarai as house family** | Not broken (marks pass [T]), but overexposed in Arab UI and social. Not chosen because Readex beats them on reading-design brief + width axis. Allowed if the client's brand already uses them | Readex |
| **Amiri Bold at hero sizes** | The author describes the bold as less polished than the regular [E5 TUGboat] | Amiri 400 large, or Noto Naskh 700 |

## 6. Recipes

### Recipe 0 — Font and renderer canary (run before any production render)
Inputs: the font files (Arabic + Latin subsets) and the target renderer (Remotion/Chromium, ffmpeg, libass, Pillow).
Steps:
1. Render the canary string at 64 px and 200 px:
   `سَيُؤَدِّي إِنَّ الْقُرْآنَ — لا لله — ١٢٣ ٪٢٠ ٫٬ — بنتيجة ثلاثية — ارتفعت مبيعات iPhone 16 بنسبة 20% في 2025. «اقتباس» ؟ ، ؛ الإمارات`
2. Pass criteria:
   - all joins correct;
   - lam-alef ligated;
   - shadda + vowel stacked over نّ and دّ;
   - hamza below إ visible;
   - no tofu;
   - Latin, dash and « » in the family's own Latin;
   - digits and "20%" in reading order;
   - the period at the far left.
3. Render the vocalised line inside the project's real mask/plate box. All marks must be visible (R-RND-02).
4. Measure the ink extents (max above, max below baseline in em) and the tooth height (ink of "ـسـ"). Write them to `brand.json` (`ascInk`, `descInk`, `toothEm`).
5. Downscale the caption frame to 1/3 and the thumbnail to 168 px wide. Every word must be readable.
6. For pairs: render "تطبيق iPhone" and check that the Arabic tooth/x ratio is 0.75–0.95 (R-PAIR-02).
Expected: one PNG per font × renderer stored in `projects/<slug>/qc/canary/`.
Verify: QC answers rubric checks 1–4 from this PNG.
Tooling reference: Pillow `ImageFont.truetype(..., layout_engine=ImageFont.Layout.RAQM)` with `anchor='ls'` gives baseline-relative ink. Headless Chrome `--screenshot` for CSS behaviour [T].

### Recipe 1 — Choose the family (DP-1 applied to four briefs)
| Brief | House (reading) | Mood face (titles) | Parameters | Check |
|---|---|---|---|---|
| **Dramatic short title** (thriller short, 3-word title) | Readex 500 for any subtitles | Noto Naskh Arabic 700, or Amiri 400 for period/heritage. Lettering if the title is the identity | Title tooth ≈ 4–5% FH (Amiri ≈ 200–240 px at 1080p), centred, 1 line, fade in 18–24 frames, hold ≥3 s | Does the title read as one weighty voice with no motion gimmick? |
| **Tech explainer** | Readex 400/600/700 | none, or Alexandria 800 for chapter numbers | Body 44–52 px, titles 96–120 px, right-aligned grid, European digits | Are there ≤2 families, with digits consistent? |
| **News-style piece** | Readex 600 captions; Noto Kufi Arabic for tickers/data if a stricter voice is wanted | Noto Kufi Arabic 700 headlines | Lower-third: name 48 px / 700, role 34 px / 400; ticker 40 px | Can a breaking headline be read in ≤ chars÷13 s? |
| **Warm / cultural piece** | Readex 500 | Aref Ruqaa 700 (informal) or Reem Kufi 700 (Ramadan-modern) for ≤5-word titles | Mood face only on titles. Arabic-Indic digits if formal-cultural | Is the mood face absent from every reading role? |

### Recipe 2 — Arabic + Latin identity type system (two families max, with scale)
Inputs: brand colours and the house family Readex Pro (variable, `wght`, `HEXP`), plus the mood face Alexandria (900).

Tokens (px at 1920×1080; for 9:16 at 1080×1920 multiply by 1.23, then check the cpl limits):
| Role | Family / weight | Size px (% FH) | Line-height | Notes |
|---|---|---|---|---|
| hero / thumbnail word | Alexandria 900 | 160–200 (15–18%) | 1.65 unvocalised / 2.0 vocalised | ≤4 words |
| title | Readex 700 | 110 (10%) | 1.3 single line / 1.45 two lines | ≤2 lines |
| subtitle / chapter label | Readex 600 | 72 (6.7%) | 1.4 | — |
| body / explainer text | Readex 400–500 | 48 (4.4%) | 1.5 | ≤45 characters per line |
| caption | Readex 600 | 52 (4.8%) | 1.5 | plate R-CAP-04 |
| lower-third name / role | Readex 700 / 400 | 48 / 34 | 1.3 / 1.4 | the role's tooth ≥13 px |
| data figure | Readex 600, tabular if counting | 64–140 | 1.1 (digits have no marks) | one digit system |
| Latin | the same family's Latin, same size | — | — | tracking only on Latin |

Steps:
1. Run Recipe 0 on both families.
2. Write the tokens into `brand.json`.
3. Set `font-synthesis: none` and `letter-spacing: 0` on `:lang(ar)`.

Expected: every frame uses ≤5 instances. The scale steps are ≥1.25×.
Check: render the full specimen frame of all roles. Is the hierarchy readable at 1/3 scale?
Source of numbers: [T] tooth and advance measurements + R-CAP-01. The scale ratios are defaults [E5].

### Recipe 3 — Kinetic Arabic headline in Remotion terms
Inputs: a headline of ≤8 words, Readex 700, 30 fps.
Structure:
```tsx
<div dir="rtl" lang="ar" style={{fontFamily:'Readex Pro', fontWeight:700, fontSize:110,
  lineHeight:1.45, letterSpacing:0, fontSynthesis:'none', paddingTop:'0.35em', paddingBottom:'0.25em'}}>
  {words.map((w,i)=> <span key={i} style={{display:'inline-block', ...wordAnim(frame - i*STAGGER)}}>{w}</span>)
   .flatMap((el,i)=> i ? [' ', el] : [el])}
</div>
```
Parameters (defaults [E5]; mechanism-bound parts [E4]):
- STAGGER = 3 frames (100 ms) per word. The first word in DOM order is the rightmost.
- wordAnim: opacity 0→1 over 10 frames; translateY 0.25em→0 over 14 frames; easing `Easing.bezier(0.22, 1, 0.36, 1)`. Or, from the right: translateX(+0.4em)→0.
- Clip alternative: animate the whole line's `clipPath` from `inset(0 0 0 100%)` to `inset(0 0 0 0%)` over 18–24 frames. The container's 0.35/0.25 em padding keeps the marks inside the clip box, because `inset()` is measured from the padded border box. Do not rely on negative insets.
- Emphasis word: a colour change, or `fontVariationSettings: "'wght' 500→700"` / `"'HEXP' 0→25"` over 10 frames on that span only.
- Hold after the last word lands: ≥ max(1.2 s, chars ÷ 13 s). Exit: opacity to 0 over 8 frames, or a clip to the left.

Forbidden: per-char spans, letter-spacing, `font-style`, scaleX flips.
Verify:
- Scrub frames 0, the stagger end and the hold.
- No isolated forms, no clipped marks; the first word appears first.
- Canary PNG stored.

### Recipe 4 — Arabic caption style, 9:16 and 16:9
| Parameter | 9:16 (1080×1920) | 16:9 (1920×1080) | Why |
|---|---|---|---|
| Family/weight | Readex 600 | Readex 500–600 | R-FAM-01 |
| Size | 64 px (tooth 25 px, 1.3% FH) | 52 px (tooth 20.5 px, 1.9% FH) | R-LEG-01 [T] |
| Max chars/line | 26 | 42 (prefer ≤36) | R-CAP-01 |
| Lines | 1 preferred, 2 max | 2 max, bottom-heavy | [E2 Netflix] |
| Line-height | 1.5 | 1.5 | R-LEG-03 |
| Position | block inside y 288–1248, x 48–888; default centre y≈1100 | centred, last baseline ≈ 1000 px (≈7% above bottom) | R-CAP-05 |
| Treatment | plate rgba(0,0,0,0.65), pad 0.35/0.25/0.5 em, radius 0.2 em | same; or shadow on calm shots | R-CAP-04 |
| Emphasis | one word per caption in accent colour (karaoke by word) | colour only | R-KIN-05 |
| Timing | ≤17 cps, 0.83–7 s, cut at syntax | same | R-CAP-02/03 |
| Digits/punct | per DP-3; ، ؟ ؛ | same | R-NUM-01 |

Steps:
1. Segment the VO word timestamps into syntactic chunks (R-CAP-02).
2. Fit each chunk to the cpl limit.
3. Compute cps and condense if over 17.
4. Render with Remotion (not libass) if any line mixes directions.

Verify: run the cps report; check the safe-zone overlay; downscale the busiest frame to 1/3 and read every caption.

### Recipe 5 — Arabic thumbnail title
Inputs: the video's promise in ≤4 words; a 1280×720 canvas.
Steps:
1. Cut the title to ≤4 words / ≤18 characters (Intake D-01).
2. Alexandria 900 (or Readex 700), size ≥108 px (aim 120–160), 1–2 lines, line-height 1.65 (Alexandria 900 ink spans 0.97 + 0.60 em [T]); 2.0 if marked.
3. Place it right or centre-right (the first read is at the right). Keep it clear of the bottom-right timestamp (the corner 25% w × 15% h).
4. A solid contrast field or darkened area behind the text. ≤2 text colours. No stroke over 0.04 em. No glow.
5. Verify at 168×94 and 320×180. If any word fails, cut words or enlarge; never add a stroke.

Expected: readable at 168 px wide [T].
Check: R-THB-01.

### Recipe 6 — RTL explainer frame grid (16:9)
- Canvas 1920×1080. Graphics-safe inset 5% → live area x 96–1824, y 54–1026.
- 12 columns, gutters 24 px, columns counted from the right (col 1 = rightmost).
- Title zone: cols 1–8, top band y 96–260, right-aligned, Readex 700 110 px.
- Visual zone: cols 5–12 (left side) for diagrams and charts. Text zone: cols 1–5 (right side), body Readex 500 48 px, ≤45 chars per line, right-aligned, line-height 1.5.
- Reading order: title (top-right) → text (right) → visual (left). Sequences and arrows run right→left (R-LAY-01).
- Numbers: one system. In charts the categories start at the right. Real-world axes (maps, time on a recorded timeline) keep their natural orientation (R-LAY-03).
- Lower-third: anchored bottom-right at x ≤1824, baseline y ≈ 960.
- Code or URLs: an LTR isolated block, left-aligned inside its own box, in a monospace (JetBrains Mono), never mixed into an RTL line.

Verify: overlay the grid. Check that the eye's first stop is the title at top-right, no text sits outside the live area, and every Arabic block of ≥3 lines is right-aligned.

## 7. Transfer across contexts
| Context | What stays | What changes |
|---|---|---|
| **Video titles / lower-thirds** | House family, tooth-height sizing, reading-time budget | Graphics-safe 5%. Holds governed by the cut |
| **Motion graphics (Remotion, AE)** | Word/line/mask units only; letter-spacing 0 | AE: per-character animators iterate in character order, and per-character opacity darkens overlapping joins [E5/E2 Adobe]. Animate words or pre-render text from Chromium |
| **3D type (Blender)** | Shaping first | Blender's text object does not apply full Arabic shaping [K]. Import the shaped text as SVG/curves from Chromium/HarfBuzz output, then extrude. Never type Arabic into the 3D text object |
| **Captions / subtitles** | Syntax breaks, cps, plate | Sidecar subtitles (SRT/VTT) are styled by the player; burned-in captions follow Recipe 4 |
| **Thumbnails** | Heavy mood face, ≤4 words | Tested at 168 px wide; strokes forbidden |
| **Identity systems** | Two families, ≤3 weights | Commercial licence scope (R-FAM-05); lettering for marks |
| **Social 9:16** | Same family | 26 cpl, the safe union of y 288–1248, a larger size |
| **UI-in-video** | Right alignment, mirroring rules from Apple HIG | Use the app's real font if shown diegetically |
| **Print / stills** | Same pairing and harakat logic | Smaller sizes are possible. Naskh text faces become the default for long text (Noto Naskh/Amiri); justification may use kashida per alreq |
| **Arabic/RTL in a Latin-led piece** | Arabic gets its own block, `dir` and alignment | Size by tooth ratio (R-PAIR-02); never set Arabic in the Latin font |

## 8. Critique rubric (QC, ordered by impact)
1. Is every Arabic letter correctly joined, with no isolated forms or reversed order? (R-KIN-01, R-RND-03)
2. Are all marks, dots and hamzas complete at every reveal edge and plate edge? (R-RND-02)
3. Is every glyph from the declared families, with no tofu, fallback serif or Latin-subset gap? (R-RND-01)
4. Did the font pass the canary for marks and punctuation (shadda+vowel, ، ؟ ٪)? (R-FAM-02)
5. Is any Arabic letter-spaced, italic, obliqued or faux-bolded? (R-KIN-02, R-SYS-02/03)
6. Is any text inside a platform UI zone or outside graphics-safe? (R-CAP-05)
7. Are captions ≤2 lines within the cpl limit, broken at syntax, ≤17 cps (max 20), and 0.83–7 s long? (R-CAP-01..03)
8. Is every text card held ≥ characters ÷ 13 s when there is no VO? (R-KIN-04)
9. Are there ≤2 families and ≤3 weights each, with hierarchy readable as first/second/third read? (R-SYS-01)
10. Is the size defined by tooth height, with Arabic optically matched to the Latin (tooth/x 0.75–0.95)? (R-LEG-01, R-PAIR-02)
11. Does the reading order start at top-right, run sequences right→left, and leave logos, photos and digits unmirrored? (R-LAY-01/03)
12. Is only one digit system used, with numbers, units and punctuation in reading order? (R-NUM-01/02, R-BIDI-01)
13. Are paragraphs of ≥3 lines right-aligned and not justified? (R-LAY-02)
14. Is the caption treatment a plate or a thin shadow, with dot gaps open at 1/3 scale? (R-CAP-04, R-RND-04)
15. Is the thumbnail text ≤4 words and readable at 168×94? (R-THB-01)
16. Are harakat present only where needed (or complete for scripture/poetry/learners)? (R-MRK-01)
17. Does the face's register match the genre (Naskh voice for drama, house family for explainer)? (R-STY-01, R-TTL-01)
18. Is kashida absent from captions and used at most once per word in display? (R-KSH-01)

## 9. Intake diagnostics
| # | Signal in the request/brief/script | Rule broken | One sentence to the client | 3 alternatives to offer |
|---|---|---|---|---|
| D-01 | Thumbnail title over 4 words / 18 characters (e.g., the full video title) | R-THB-01 | "At feed size only about four Arabic words survive; the rest turns to texture." | (a) a 2–4-word hook + the full title in the YouTube title field; (b) one number + two words ("٣ أخطاء قاتلة"); (c) a face/object thumbnail with a single word |
| D-02 | "Use a calligraphy font (Diwani/Thuluth) for the captions/subtitles" | R-FAM-03 | "Calligraphic styles are made to be admired, not read at speaking pace; viewers would miss lines." | (a) lettering for the title only + Readex captions; (b) a Naskh text face (Noto Naskh) for a classical feel that still reads; (c) calligraphic ornament as a background motif at low contrast |
| D-03 | A script line mixing Arabic with numbers, %, brand names, URLs ("خصم 20% على iPhone 16 عبر apple.com") | R-NUM-02, R-BIDI-01 | "Mixed-direction lines are where Arabic graphics break; we'll fix the order now and render it safely." | (a) rewrite so the Latin/number ends the phrase; (b) split into two lines: Arabic claim / LTR detail; (c) put the URL in its own LTR end-card |
| D-04 | The brief asks for "spaced-out luxury Arabic letters" or a tracking animation | R-KIN-02 | "Arabic letters are joined, so spacing them apart breaks the words; we create the same airy effect by stretching the joins." | (a) HEXP stretch on the key word; (b) more space around a smaller line (negative space, not tracking); (c) a thin weight at a large size |
| D-05 | A request for letter-by-letter or typewriter animation of Arabic | R-KIN-01 | "Splitting Arabic into letters breaks its joined shapes; we reveal the finished word shapes instead." | (a) a right→left clip reveal of the shaped line; (b) a word-by-word rise; (c) a weight "write-on" (wght 160→700) on the whole line |
| D-06 | Five or more fonts named in the brief, or "a different font for each section" | R-SYS-01 | "Each font is a new voice; switching voices every section makes the piece look templated." | (a) one family with weight/colour changes per section; (b) house + one display face reserved for section titles; (c) a colour system per section instead of a font system |
| D-07 | A long on-screen quote (>2 lines) with no VO, timed under 3 s | R-KIN-04 | "Viewers need roughly one second per 13 Arabic characters; at this timing they'll read half." | (a) extend the hold to chars÷13 s; (b) cut the quote to its key clause; (c) have the VO read it and show only the key phrase |
| D-08 | Fully vocalised script for a non-religious explainer | R-MRK-01 | "Full harakat slow adult reading; we'll keep only the marks that change meaning." | (a) minimal disambiguating marks; (b) full marks only on the one quoted verse/poem; (c) rephrase ambiguous words |
| D-09 | Both ٢٠٢٥ and 2025, or "use Hindi numbers in the charts" without a reason | R-NUM-01 | "One numeral system per film keeps it looking edited; which does your audience use?" | (a) European digits throughout (Gulf commerce/data default [K]); (b) Arabic-Indic throughout (formal/heritage); (c) brand-guide digits |
| D-10 | A 9:16 deliverable with captions requested "at the bottom" | R-CAP-05 | "The bottom third of Reels/Shorts/TikTok is covered by buttons and text." | (a) the caption block at 55–65% height; (b) top-third captions for talking heads; (c) an on-picture keyword instead of full captions |
| D-11 | A brief requesting AI-generated images "with the Arabic slogan on the sign" | R-RND-05 | "Image models can't write Arabic; we'll add the slogan as real type." | (a) generate a blank sign, composite the type; (b) the slogan as a title card; (c) a lettering asset tracked onto the plate |
| D-12 | A client-supplied font file of unknown origin (e.g., "GE SS from a forum") | R-FAM-04 | "We can only deliver with fonts you're licensed to broadcast." | (a) buy the licence (Boutros/29LT); (b) the nearest vetted OFL family; (c) lettering for the logo only |
| D-13 | An English paragraph template to be "translated" with the same box sizes | R-LEG-01/03 | "Arabic needs taller lines and often a different size for the same look; boxes must grow." | (a) re-flow boxes from Arabic ink metrics; (b) shorten the Arabic copy; (c) split into two cards |
| D-14 | "Make the Arabic italic for the quote" | R-SYS-03 | "Arabic doesn't use italic; a quote is marked with colour, a rule or a plate." | (a) a colour + «» guillemets; (b) a lighter weight + a vertical rule on the right; (c) a Naskh voice for quotes |

## 10. Open questions and contradictions
**Contradictions and the decision taken**
1. **Thuluth/Ruq'ah readability.**
   - Smashing (Elmansy) calls Thuluth readable for long texts and Ruq'ah fit for paragraphs. Chahine (E1) finds complexity harms legibility; Middle East Eye calls Diwani hard; video practice keeps Ruq'ah for short informal lines.
   - **Decision:** calligraphic styles for display only. Ruq'ah ≤5 words. The higher-evidence E1 finding governs reading jobs.
2. **Slanted Arabic.**
   - Netflix bans italics; CSS synthetic oblique is ugly [T]. But 29LT ships *designed* slanted Arabic styles [E2].
   - **Decision:** synthetic slant is never allowed. A designed slanted style is allowed only as a deliberate display voice.
3. **Letter-spacing.**
   - Dubai DS describes heading tracking generically. UAE DS and CSS forbid Arabic letter spacing.
   - **Decision:** 0 for Arabic (E2 spec + T). Track Latin only.
4. **Fixed size multipliers.**
   - The earlier research report used Arabic = Latin × 1.1–1.2. Measured tooth/x ratios inside harmonised families range 0.56–1.0, and tooth heights vary 2.7× [T].
   - **Decision:** measure per font (R-LEG-01, R-PAIR-02). The fixed multiplier is retired.
5. **Reading speed.**
   - Netflix allows 20 cps. Szarkowska (E1) finds 12 cps unnecessarily slow for subtitles. The Arabic maximum silent reading ≈ 17 cps (E1).
   - **Decision:** ≤17 cps target, 20 cps ceiling for VO-synced captions. For text-only cards, use ÷13, because nothing else carries the meaning.
6. **House family.**
   - IBM Plex Sans Arabic is the most refined harmony and is already bundled. The UAE federal design system uses Noto Kufi (body) + Alexandria (headings).
   - **Decision:** Readex Pro, on measured reading performance at phone scale (band 0.395 vs Plex 0.30) and the width axis. Plex is kept as a brand-driven alternative; Alexandria as the display partner (also UAE DS-proven).
   - Risk: Readex's personality is friendly-neutral. For prestige drama the mood face carries the voice.

**Phase E red-team log (2026-12-10)**
- **MUST-grade (E4+ or E2 + T):** R-FAM-02, R-FAM-03, R-FAM-04, R-LEG-03, R-MRK-01, R-KSH-01, R-PAIR-01, R-SYS-02, R-SYS-03, R-LAY-01..03, R-NUM-02, R-BIDI-01, R-KIN-01, R-KIN-02, R-CAP-01..03, R-CAP-05, R-RND-01..05.
- **Defaults only ([E5] or derived):** R-STY-01's mood mapping, R-PAIR-02's 0.75–0.95 range, R-SYS-01's 2-family cap, R-KIN-03's offsets, R-KIN-04's ÷13 divisor, R-CAP-04 (plate over outline), R-TTL-01, the R-THB-01 word count, and all Recipe 3 timing values.
- **Fixed in this pass:**
  - Two-line title and thumbnail line-heights were below the measured ink span (1.3/1.35 against 1.45/1.57 required) and are raised to 1.45/1.65.
  - The Recipe 3 clip no longer relies on negative `inset()` values.
  - The R-PAIR-02 range now names the Plex outlier.
  - Latin-companion descriptions not verified by eye were reduced to "Latin subset included".
  - The ffmpeg claim is attributed to the earlier repo test, not this pass.
- **Platitude sweep:** generic lines ("use contrast", "keep it simple") were not kept. Every rule carries a measurable Check.
- **Decisiveness check:**
  - One house family (Readex Pro) and one default mood face (Alexandria 900).
  - Each other vetted face is gated to a named job.
  - The avoid list gives a shaping or licence reason for every entry.

**Gaps (honest)**
- **Canon books not consulted.** AbiFarès *Arabic Typography*, Nemeth, Bringhurst, Lupton and Müller-Brockmann were not opened in this pass. No rule cites them. A follow-up should check R-PAIR-01, R-SYS-01 and the Recipe 6 grid against them.
- **Primary text not read for some studies.** Hermena 2021, the vowelised-reading study (PMC9723150), the Arabic MNREAD 2024 norms and the Gerber-Morón/Szarkowska/Woll segmentation paper were taken from abstracts or search summaries. The BBC subtitle guidelines were unreachable (blocked). The BBC 160–180 wpm figure appears only via a third-party copy, so it is not used.
- **The search budget ran out.** The shared search limit was hit before planned queries on kinetic-type readability research and Gulf numeral preference. Both remain [K]/[E5].
- **No controlled study on plates vs outlines** for Arabic captions. R-CAP-04 is [E5] + [T].
- **Mark failures tested only on Fontsource 5.3.1 builds** (Changa, El Messiri, Lemonada). Re-test on upstream releases before a permanent ban. Upstream fixes may exist.
- **Not tested here:**
  - 29LT, Thmanyah font (free with an email gate; commercial use allowed per its FAQ [E2]; weights and Latin unverified, so not listed);
  - Blender text-object shaping [K];
  - Lottie [K];
  - After Effects current build;
  - Remotion's own render (only headless Chrome; same engine family).
- **Platform safe zones are V3.** Google's figures were verified from its PDF. The Meta and TikTok numbers come only from third-party copies [E5]. Re-verify every 90 days.
- **Timing defaults are [E5].** The stagger, ease and hold divisor (÷13) are derived defaults, not measured on Arabic viewers.

## Appendix: search log
**Method.** Three query families (practitioner / failure / mechanism), in English and Arabic for Arabic subjects. About 31 web searches and 34 page fetches. Then local tests (T) where the web was thin. The search budget was exhausted before saturation on two questions (kinetic readability research; Gulf numeral preference).

**Queries (representative).**
- Practitioner: "Google Fonts Knowledge Arabic letter spacing kashida"; "Arabic Latin type pairing harmonization x-height tooth"; "IBM Plex Sans Arabic design"; "Readex Pro designers"; "29LT Zarid Sans weights"; "TPTQ Arabic Latin harmonization optical size"; "Thmanyah font licence".
- Failure: "Arabic type designer critique overused fonts GE SS Hacen"; "أخطاء شائعة في استخدام الخط العربي…"; "Arabic kinetic typography After Effects per-character breaks"; "subtitle legibility box vs outline".
- Mechanism: "Arabic reading eye-tracking diacritics"; "Arabic typeface legibility Naskh vs simplified"; "Arabic reading speed wpm"; "Gerber-Morón segmentation"; "Material tall scripts".
- Standards: W3C alreq; CSS Text 3; Apple HIG RTL; Netflix TTSG; EBU R95; Google/Meta/TikTok safe zones; YouTube thumbnail help; OFL FAQ.

**Kept — S2 practice / official (E2 unless noted).**
1. W3C *Arabic & Persian Layout Requirements* (alreq). Justification mechanisms, kashida colour, numerals, bidi, alignment.
2. W3C *CSS Text 3* §7.2–7.2.1. Cursive letter-spacing prohibition; ligatures disabled with spacing.
3. Apple HIG *Right to left*. Alignment, numerals, mirroring, +2 pt balance.
4. Netflix *Arabic Timed Text Style Guide*. 42 cpl, 20/17 cps, forbidden splits, no italics, harakat policy.
5. Netflix *General Requirements*. 0.83–7 s, 2 lines, positioning.
6. UAE federal *Design System — Typography*. Noto Kufi + Alexandria; no Arabic letter spacing; no justification.
7. Dubai Design System typography. Minor; a generic tracking note (contradiction 3).
8. Google Design, "Modernizing Arabic typography" (Hosny, Gaber). Do not Latinise; common font defects [E4 component].
9. Typotheque, "Harir — reducing noise". Caption optical-size principles.
10. TypeTogether, Portada Arabic process. Contrast and spacing for screens.
11. Linotype Tanseek (MyFonts page). Central band ↔ x-height; serif↔traditional pairing [E5 vendor, triangulated].
12. Aliftype, "Raqim kashida". Kashida placement rules.
13. Adobe beta forum thread (Adobe engineer) on text animators and bidi [E2·V3, forum-hosted].
14. Adobe community thread on the Arabic keyboard effect and opacity overlaps [E5].
15. Google *Universal Video Ad Safe Zones* PDF (288/672/48/192 px read from the figure) [E2·V3].
16. EBU R95 (action safe 3.5%, graphics safe 5%).
17. YouTube Help, thumbnail tips.
18. 29LT Bukra product page and 29LT Zarid Sans blog (licence tiers, styles) [E2·V3].
19. Boutros Fonts GE SS Two listing and "Fighting piracy".
20. SIL OFL FAQ (video titling permitted).
21. Thmanyah font FAQ (commercial use allowed; weights not verified).
22. Google Fonts METADATA.pb (designers) and the Fontsource API (licence, weights, axes) [E2·V3 mirror].
23. Print/D&AD report on Plex Arabic (designers, award) [E4 component].

**Kept — S3 science (E1).**
24. Chahine 2012, *Reading Arabic: legibility studies* (Leiden; abstract). Complexity cost; vowels: cost + fewer regressions.
25. Hermena et al. 2021, *PLoS ONE*. Diacritised words draw longer fixations (via summary).
26. Szarkowska & Gerber-Morón 2018, *PLoS ONE*. 12/16/20 cps; slow subtitles re-read.
27. Gerber-Morón & Szarkowska 2018, *JEMR*. Viewers prefer syntactic line breaks (PDF read).
28. Gerber-Morón, Szarkowska & Woll 2018, *JEMR*. Non-syntactic segmentation raises cognitive load (abstract).
29. Arabic normative reading-speed study 2024 (*Clin Exp Optom*). 171 ± 27 standard-length wpm (abstract via search).
30. Vowelised vs non-vowelised reading and visual attention (PMC9723150; abstract via search).

**Kept — S4 critique / practitioner (E5).**
31. Smashing Magazine, Elmansy on calligraphic styles. Use with caution (contradiction 1).
32. typography.guru thread on the origin of Simplified Arabic.
33. W3C texttracks list (2012) on outlines vs backgrounds.
34. TU Delft overlaid-text legibility study (drop shadow; summary).

**Local tests (T, this container, 2026-12-10).**
- T1: Font audit of 22 Arabic fonts (coverage, GSUB/GPOS features, metrics, tooth/alef/vocalised ink, advance per character).
- T2: Mark-stacking test (shadda+fatha on final nun).
- T3: Contact-sheet canary.
- T4: Readex HEXP axis.
- T5: Chrome CSS failure modes (letter-spacing, per-letter spans, italic, fake bold, stroke, bidi, digits, opacity).
- T6: Mask clipping at line-height 1.0/1.1/1.2.
- T7: Caption phone-scale legibility, 5 fonts.
- T8: Thumbnail legibility at 168×94.
- Scripts and images are in the session scratchpad (not committed).

**Rejected (reason).**
- zoviz.com, khamsat.com, e3arabi.com: content farms / generic listicles.
- blitzcutai.com: unverifiable attributions to WCAG/BBC.
- vidIQ, Backlinko, Snappa, Buffer and Descript thumbnail posts: SEO listicles. Used only to note a 3–5-word convention.
- Safe-zone tool blogs (adkit, manypixels, emplifi, reap, syllaby, kapwing): conflicting, derivative. Used only as E5 triangulation of the Meta 14/35/6 figures.
- open-design.ai and overseeros (on-screen duration): unattributed blogs.
- Fiverr, 99designs, logodesign.net, Vistaprint, Namecheap: marketing.
- khattaatt.com, bayut.com, arabic-calligraphy.com: vendor or real-estate blogs.
- Wikipedia "Arabic typography": a "dubious" tag on the letter-spacing claim.
- clevercast BBC copy: a third-party copy (bbc.co.uk was blocked).
- The Material blog on Readex: page not served.
- EBU and other PDFs whose text was unreadable were parsed locally instead.

**Saturation.**
- Reached on: letter-spacing/kashida (alreq + CSS + Aliftype + UAE DS agree); caption line rules (Netflix + 2 JEMR papers + PLoS); mirroring (Apple + alreq).
- Not reached on: caption treatment (no controlled study), kinetic-type readability, Gulf numeral preference, canon-book cross-check.
