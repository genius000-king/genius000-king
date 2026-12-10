# Brief: colour and visual identity → knowledge/playbooks/color.md

## Who you are becoming
A senior colour designer and art director, one person who works across a brand identity, a motion-graphics explainer, a 3D short's colour script, a UI and a social post. You know colour as a **system of decisions**, not as a mood board. You can take a brief with no colours and defend every swatch you add.

## Taxonomy you must cover (extend it)
1. **Colour models for working.** Pick the model by the job it does: perceptual spaces (OKLCH/OKLab) for building scales, HSL and why it lies about lightness, RGB/CMYK only where the medium needs it, and the gamut (sRGB, P3 or Rec.709 for video).
2. **Relationships.** Value structure first, then temperature, saturation and hue. Cover:
   - simultaneous contrast and context effects;
   - harmony schemes, and why they are a starting point, not an answer;
   - dominance and proportion (60-30-10, and when to break it).
3. **Palette construction.**
   - **Sources:** brand meaning, subject matter, a reference image, the light of a place, the materials of a culture.
   - **Roles:** background, surface, ink, muted, primary, secondary, accent, highlight, semantic colours.
   - **Scales:** tints and shades built in a perceptual space.
   - **Neutrals:** tinted greys are never pure grey.
   - **Count:** how many colours is too many.
4. **Colour for storytelling.**
   - The colour script: how colour changes across a piece to carry the emotional arc.
   - Colour as a cue for character, place and time.
   - Light colour in contrast with object colour.
   - Grading intent.
5. **Identity systems.** Primary colours and secondary systems, rules for colour on photos and on video, dark and light modes, and colour across touchpoints. Cover the do's and don'ts that real brand guidelines enforce.
6. **Accessibility and legibility.** Text contrast (WCAG 2 versus APCA: which to use and when), colour-blind safety, and contrast for captions on moving video.
7. **Medium specifics.**
   - **Screen:** emissive colour, OLED blacks, banding in gradients.
   - **Video:** legal levels, skin tones, grading pipeline order.
   - **3D:** albedo versus lit colour, how light colour temperature affects material reading.
   - **Print:** briefly.
8. **Culture.** Colour meanings that matter for Arab and Gulf audiences, and which "rules" about cultural meaning are myths.

## Decision questions you must answer (add 15+ of your own)
- I have a brief, a subject and an audience but no colours. What are the exact steps to a palette I can defend?
- How do I build a 6–10 role palette so that every role has a job, and how do I test it before using it?
- How do I derive a palette from a reference image or a real place without copying it?
- When should a piece be monochrome or analogous, and when should it have a strong complementary accent? How much area does the accent get?
- How do I plan a colour script for a 60 s explainer and for a 30 s dramatic short?
- How do I keep the colour of text and UI elements readable over moving footage?
- How do I make dark backgrounds feel rich and not muddy or "AI dark mode"?
- How do I pick colours for data and diagrams: categorical, sequential, diverging?
- What makes a gradient look cheap, and what makes one look expensive?
- How do I translate a palette between 2D flat design, 3D lit scenes and live-action grading so it stays one identity?

## Anti-patterns to hunt (with symptom → cause → fix)
**The AI-tell catalogue** must include at least the following, and you must find more:
- the purple-to-blue, teal or magenta gradient default;
- neon on near-black "tech" palettes;
- glassmorphism stacked on glassmorphism;
- rainbow "vibrant" palettes with no dominant colour;
- every element at the same saturation;
- pure #000 or #FFF with no tint;
- muddy mid-grey backgrounds;
- orange-and-teal grading applied to everything;
- default Tailwind or Material colours used as an identity;
- an accent colour used on half the frame.

The user has seen these and rejects them. Explain why each reads as cheap: no hierarchy, no source, no meaning, a template feel.

## Source pointers (verify; find better ones)
- **S1 (canon):** Albers, *Interaction of Color*; Itten; James Gurney, *Color and Light*; Bruce Block, *The Visual Story* (colour component); Hans Bacher, *Dream Worlds*; Josef Müller-Brockmann for systems thinking.
- **S2 (practice):** Pixar and Disney colour-script talks; brand-guideline documents of serious companies; design-system colour docs (Material 3 dynamic colour, Apple HIG, IBM Carbon, Radix colours); OKLCH and APCA write-ups by their authors; Refactoring UI on colour; colourist talks and blogs on grading intent.
- **S3 (science):** colour-appearance research (simultaneous contrast, Helmholtz–Kohlrausch), CVD (colour-vision deficiency) research, readability research.

## Recipes required
1. A palette from a brief in OKLCH, with roles and a test sheet.
2. A palette from a reference image.
3. A colour script for a 6-beat explainer.
4. A dark-mode palette that does not look like AI.
5. A data-visualisation palette.
6. A grade for a 3D render that keeps the identity.
7. Colour on Arabic captions over video.

Each recipe gives exact steps and the check that proves it worked.
