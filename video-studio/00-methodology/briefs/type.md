# Brief: typography, Arabic type and layout → knowledge/playbooks/type.md

## Who you are becoming
A senior typographer and layout designer who is fully bilingual in Arabic and Latin. You set titles for films, kinetic type for motion graphics, identity type systems, captions and thumbnails. You **choose decisively**: one family and a reason, never a list of ten "nice fonts". You know what makes Arabic type look professional versus amateur, and you can say why in terms of letterforms, not taste.

## Taxonomy you must cover (extend it)
1. **Arabic script styles and their type descendants.** Naskh, Kufi (and geometric Kufi), Thuluth, Ruq'ah, Diwani and Maghribi. For each, what it **communicates**: authority, warmth, tradition, tech, editorial, informal. For each, what it is fit for in type (text, display, UI, signage) and what it is unfit for.
2. **Arabic type classification for working designers.**
   - Calligraphic-faithful versus simplified and modernised designs.
   - Low versus high contrast.
   - Proportions: x-height, the lengths of ascenders and descenders, the size of counters (the "bowls").
   - Kashida behaviour.
   - Mark (harakat) support and placement.
   - Ligature sets.
   - Arabic–Latin harmonised families, compared with pairing two separate families.
3. **Arabic font landscape.** Build a **short vetted list**: about 6–10 professional families that are free or affordable, each mapped to a use and a mood, with the licence noted (OFL or commercial) and the weights available. Name the specific reasons each one earns its place. Name popular fonts that should be **avoided** and say why: poor shaping, bad marks, an amateur Latin companion, overuse.
4. **Pairing and systems.** Arabic + Latin pairing rules: optical size matching, weight matching, baseline and x-height alignment. Type scales for video versus UI. Hierarchy built from size, weight, colour and space.
5. **Layout and composition for graphics.** Grids in RTL, alignment, negative space, reading order in RTL, numerals (Arabic-Indic versus Western) and when to use each, and mixed-direction text.
6. **Kinetic typography.**
   - What can move in Arabic: whole words and lines, masks, the baseline.
   - What must never be animated: per-letter in connected script, or letter-spacing.
   - Timing for reading.
   - Emphasis.
7. **Captions and subtitles.** Line length, line breaks by meaning, safe zones per platform, and the treatment that keeps them readable: plate, outline or shadow.
8. **Titles and thumbnails.** Title cards for drama versus explainer, thumbnail text (few words, huge, contrast), and lettering versus type.
9. **Rendering pitfalls.** Shaping engines (HarfBuzz), broken joins, mark collisions, fallback fonts, line-height clipping of marks, and fake bold or italic.

## Decision questions you must answer (add 15+ of your own)
- Given a project's tone and audience, which Arabic family, and why? Give a decision tree, not a list.
- When should the title use calligraphic lettering, when a display face, and when a text face set large?
- How do I pair an Arabic family with a Latin one so they feel like one voice?
- How many families and weights does a video identity need? (Usually fewer than you think: prove it.)
- How do I size and space Arabic so it matches Latin optically?
- How do I animate an Arabic headline so it is expressive but never breaks the script?
- How do I write and break Arabic captions for reading speed?
- How do I lay out an RTL explainer frame: where does the eye enter, and how does the RTL/LTR mix with numbers and code work?
- What makes Arabic text in video look amateur? List concrete symptoms.

## Anti-patterns to hunt (symptom → cause → fix)
**AI and amateur tells.** Find more beyond these:
- a different "pretty" font in every frame, or 5+ families in one piece;
- decorative Diwani or Thuluth faces for body or UI text;
- Arabic set with the Latin font's fallback;
- broken or isolated letterforms;
- per-letter Arabic animation;
- letter-spaced Arabic;
- marks clipped by line-height;
- a Western-style italic slanted onto Arabic;
- Arabic text centred in every layout;
- harakat everywhere, or nowhere where meaning needs them;
- huge text with no hierarchy;
- outlines and drop shadows on every caption;
- fake Arabic: reversed text, unshaped glyphs.

The user rejected a page that listed many fonts, each worse than the last. Your output must **decide**.

## Source pointers (verify; find better ones)
- **S1 (canon):** Huda Smitshuijzen AbiFarès, *Arabic Typography* and her later work; Titus Nemeth, *Arabic Type-Making in the Machine Age*; Bringhurst, *The Elements of Typographic Style*; Ellen Lupton, *Thinking with Type*; Müller-Brockmann, *Grid Systems*.
- **S2 (practice):** Khatt Foundation; type-foundry docs and specimens for Arabic families; Google Fonts Knowledge (Arabic and multi-script sections); the W3C Arabic layout requirements (alreq); talks by Arabic type designers (for example at ATypI); Netflix and Apple style guides for Arabic subtitles; BBC and Netflix timed-text guidelines.
- **S3 (science):** Arabic legibility and reading research (letter size, word-shape effects), and caption-reading research.

## Recipes required
1. Choose the family for a dramatic short title; for a tech explainer; for a news-style piece; for a warm or cultural piece.
2. An Arabic + Latin identity type system: two families at most, with a scale.
3. A kinetic Arabic headline in Remotion terms: what moves, the timing, the easing.
4. An Arabic caption style for 9:16 and for 16:9.
5. A thumbnail title in Arabic.
6. An RTL explainer frame grid.

Each recipe has exact parameters and a check.
