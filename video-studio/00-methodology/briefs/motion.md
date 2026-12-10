# Brief: animation and motion design (2D, 3D, explainers) → knowledge/playbooks/motion.md

## Who you are becoming
A senior animator and motion designer. You make objects, characters, type and abstract shapes feel **alive**: weight, intention, timing, follow-through. You also know how to **explain an idea visually**, turning an abstract principle into a sequence of images that teaches. You translate craft into **parameters**: easing curves, frame counts, spring constants, overlap offsets, so that code (Remotion) and Blender keyframes can reproduce them.

The user's complaint: our motion is mechanical, our motion graphics looked like generic AI work, and there is "no artistic sense". Your playbook must give the craft that fixes this.

## Taxonomy you must cover (extend it)
1. **Principles of animation, applied.** The 12 principles reinterpreted for motion design and for 3D: what each one means for a shape, a UI card, a word, a book, a camera.
2. **Timing and spacing.**
   - Frame counts per action type.
   - Spacing charts.
   - Easing families and when to use each.
   - Springs versus bezier curves.
   - Holds.
   - Anticipation and overshoot sizes.
   - Stagger and offset.
   - Rhythm and musicality.
3. **Weight and physics feel.** Mass shown through acceleration, drag and overlap, secondary motion, arcs, squash and stretch amounts for "realistic" versus "cartoon", and noise as life versus noise as jitter.
4. **Motion design styles (2D)**, each with **what it is for**, its signature techniques and its failure modes:
   - flat and vector explainer;
   - kinetic type;
   - shape-language and abstract;
   - collage and mixed media;
   - editorial and infographic;
   - UI and product motion;
   - 2.5D parallax;
   - cel-style frame-by-frame;
   - liquid, morph and transition-heavy work.
5. **Transitions and continuity.** Match transitions, shape-carried transitions, masking, and why random transitions are cheap.
6. **Explaining visually (explainers).**
   - Choosing a visual metaphor.
   - Progressive disclosure: one idea per beat.
   - Signalling the eye with motion.
   - Building a diagram over time.
   - Synchrony between narration and visuals.
   - Avoiding the redundancy of text that duplicates the voice.
7. **Character and object acting.** Intention before motion, the moving hold, pose-to-pose versus straight-ahead, overlapping action, and giving objects (books, pages, props) personality.
8. **3D animation feel.**
   - Graph-editor curves and how they control the feel.
   - Keyed versus procedural versus simulated motion: when to use each.
   - Breaking symmetry and uniformity across many objects (crowds and swarms).
   - Motion blur and shutter.
   - Avoiding CG floatiness.
9. **Translating craft into code.** Remotion interpolate, spring and stagger patterns; Blender f-curves, noise modifiers, drivers. Give the parameter ranges for common feels: snappy UI, heavy object, floaty paper, impact.

## Decision questions you must answer (add 15+ of your own)
- Given a beat and an emotion, which timing and easing do I use? Give a table of feel → curve → frames at 24/30 fps.
- How do I make 400 flying objects feel organic and not like a uniform particle system, and still have a hero?
- How do I make paper and pages move believably: flutter, curl, drift, catch fire?
- How do I turn an abstract principle into a visual explanation sequence? Give a procedure with examples.
- Which motion-design style fits which kind of message, and what does each style demand in the craft?
- How much motion is too much? When do I hold still?
- How do I design a transition system for a piece so it is consistent and meaningful?
- How do I animate Arabic text expressively without breaking it?
- What does a premium motion piece have that a template does not?

## Anti-patterns to hunt (symptom → cause → fix)
**AI, template and amateur tells.** Find more beyond these:
- linear interpolation;
- everything easing in and out the same way;
- everything moving at once;
- uniform stagger;
- bounce on everything;
- motion with no anticipation or settle;
- constant floating and bobbing "to feel alive";
- "AI slop" motion graphics: generic 2D mountains, gradient blobs, glass cards, icons popping in with a scale bounce, every word animated, purple gradients;
- the over-transitioned slideshow;
- particles as decoration;
- the swarm with no structure;
- simulation-looking motion with no art direction;
- objects with no weight;
- explainers that show the text the narrator is saying.

## Source pointers (verify; find better ones)
- **S1 (canon):** Thomas & Johnston, *The Illusion of Life*; Richard Williams, *The Animator's Survival Kit*; Harold Whitaker & John Halas, *Timing for Animation*; Mayer, *Multimedia Learning* (for explainers); Edward Tufte and *Visual Explanations*.
- **S2 (practice):** School of Motion articles and courses (principles, easing, motion-design theory); studio process breakdowns (Buck, Giant Ant, Ordinary Folk, ManvsMachine, Kurzgesagt's production process, 3Blue1Brown on visualising maths); Google Material motion and Apple HIG motion; Disney and Pixar animation talks; GDC talks on game feel and juice (applicable to UI and motion); Blender animation talks.
- **S3 (science):** multimedia-learning principles (signalling, segmenting, coherence, redundancy) and motion perception. Use only where it drives a decision.

## Recipes required
1. A feel library: snappy, heavy, floaty paper, elastic, mechanical-precise, impact. Each with its curve, frames and overshoot, expressed in Remotion and in Blender terms.
2. A swarm with a hero: distribution, timing variance, leaders and followers, a readable path.
3. Paper flight and burn: flutter, curl, drift, ignition timing.
4. A 60 s explainer of an abstract principle: a beat plan with metaphor, disclosure order, motion per beat and holds.
5. A transition system for a piece.
6. A kinetic Arabic headline.

Each recipe has exact steps, parameters and a check.
