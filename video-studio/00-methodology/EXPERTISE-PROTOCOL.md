# Expertise Protocol — how a research agent turns the web into working craft knowledge

> RESEARCH-METHOD.md grades **claims**. This protocol extracts **expertise**: how a senior practitioner sees, decides, acts and judges. Every playbook in `knowledge/playbooks/` is produced with it, by any agent, without supervision.
> The method is **Cognitive Task Analysis** (the scientific method for codifying expert knowledge: Klein's Critical Decision Method, Crandall et al. *Working Minds*). It is combined with a **systematic, logged search** (PRISMA-style: declared queries, inclusion rules, saturation), **triangulation**, and **contrasting cases** from learning science (good versus bad pairs teach discrimination faster than rules alone).

## 0. What we want and what we refuse
**Want: knowledge you can use in a decision.**
- What to look at.
- What to decide.
- How to do it.
- How to tell good from bad.
- What amateurs and AI do wrong, and how to fix it.

**Refuse:**
- History, biographies or "the origins of…".
- Trivia statistics.
- Motivational filler, or definitions anyone knows.
- Lists of tools with no decision attached.

**Numbers:** allowed only as **operating parameters** that steer an action, such as an easing duration range, a contrast threshold or a lens range for a shot size. Each one must come with the reason it holds.

## 1. Phase A — map the decisions (before any search)
1. Write the **taxonomy** of the domain: types, branches and sub-branches, as a practitioner divides it, not as an encyclopedia does.
2. Write **25–40 decision questions** that a senior practitioner answers on real jobs, for example: "Given a brand brief with no colours, how do I derive a palette?" or "When should the camera move, and when should it hold?"
   - Group the questions by the branches of the taxonomy.
   - The search exists to answer these questions; anything that answers none of them is out of scope.
3. List the **application contexts** where the expertise must transfer:
   - video, motion graphics and 3D;
   - identity, social, UI and print;
   - Arabic and RTL.

   An expert in colour knows colour everywhere, not just in one tool.

## 2. Phase B — source strategy (tiered, declared)
| Tier | What | Examples of the kind (find the real ones) |
|---|---|---|
| S1 canon | Books and long-form teaching by recognised masters of the craft | the standard texts that working professionals cite |
| S2 practice | Studio talks, production breakdowns, art-direction write-ups, post-mortems, official design-system guides | conference talks (GDC, SIGGRAPH, Blender Conference, design conferences), studio blogs with process, type-foundry documentation, design-system sites of serious companies |
| S3 science | Peer-reviewed perception and cognition research, used **only** where it settles a decision | legibility, colour perception, attention, multimedia learning |
| S4 critique | Expert critiques that say why a piece works or fails, from reviews and juried critique | these are the richest source of anti-patterns |
| ✗ excluded | SEO listicles, "top 10" posts, content farms, AI-generated articles, vendor marketing, a tool's own claims about its quality | — |

**Query families.** For every decision question run **three** phrasings:
1. **Practitioner vocabulary:** the jargon pros use.
2. **Failure vocabulary:** "common mistakes", "why does X look amateur", "critique", "what I wish I knew".
3. **Mechanism vocabulary:** why it works (perception, cognition, physics).

Search in English. Add Arabic where the subject is Arabic, and the craft's home language where that adds something (for example Japanese for anime timing).

**Snowballing.** From each strong source, follow what it cites (backward) and who cites it (forward). Strong sources lead to strong sources.

**Search log.** Keep the log in the appendix of the playbook: queries, sources kept and rejected (with the reason), and where saturation was reached.

**Saturation.** Stop working on a decision question when **3 consecutive new quality sources add nothing new**. Go deep on canonical sources rather than wide on weak ones.

## 3. Phase C — extraction (CTA record per insight)
Every rule you keep is recorded as:

```
RULE <id>: <imperative, one line>
  Cue       — what the expert notices that triggers it (visible/audible signal)
  Action    — what they do, concretely (steps or parameters)
  Why       — the mechanism (perception, story, physics, readability) in one or two lines
  Boundary  — when it does NOT apply or flips
  Contrast  — ✓ good example vs ✗ bad example (describe concretely; name real works when possible)
  Check     — a yes/no question a reviewer can answer from a frame, storyboard or script
  Source    — tier + citation(s); [E4] needs ≥2 independent S1/S2 sources or 1 S1 + mechanism
```

**Anti-patterns** use the same record, with:
- the **symptom**: how it looks or reads;
- the **cause**;
- the **fix**.

Each domain must include a dedicated **AI-tell catalogue**: the default look a generative model or a template produces, and why it reads as cheap. Examples: purple-to-teal gradients, glass on glass, generic mountains, centred everything, every word animated.

## 4. Phase D — synthesis
1. **Principles** (≤12): the few ideas that generate most of the rules.
2. **Decision procedures**: if/then trees or ordered steps for the recurring decisions, such as choosing a palette, a font, a camera move, a transition or a timing.
3. **Recipes**: complete worked setups for the common jobs. Each lists inputs, steps, parameters and the result to expect.
4. **Critique rubric**: 10–20 checks drawn from the rules' `Check` lines and ordered by impact, so the QC agent can use it as written.

## 5. Phase E — red-team your own playbook (mandatory)
Before you hand in, reread the playbook as a hostile senior art director:
- **Platitudes:** delete every line a beginner would already say ("use contrast", "keep it simple") unless it carries a concrete cue, action and boundary.
- **Generic AI patterns:** delete anything in your own output that would reproduce one.
- **Contradictions:** mark each one, give the decision, and say why.
- **Weak support:** mark each rule backed by one weak source as `[E5]`. It is then a default, never a MUST.
- **Missing coverage:** list the gaps honestly in "Open questions".

## 6. Output contract
- One file: `knowledge/playbooks/<domain>.md`, following `00-methodology/PLAYBOOK-TEMPLATE.md` exactly.
- Language: English for the body. Arabic terms are given in parentheses where the Arabic craft term matters.
- Evidence tags follow RESEARCH-METHOD.md (`[E1]…[E5]`, `[K]`). Every MUST carries a tag of E4 or better.
- Density over length: target 700–1200 lines. A rule without Cue, Action and Check is not finished.
- The final message to the director is a 10-line summary covering:
  - the strongest 5 rules;
  - the 3 most important anti-patterns;
  - the gaps;
  - the number of sources by tier.
