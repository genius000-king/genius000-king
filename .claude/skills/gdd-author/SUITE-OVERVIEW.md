# Game Design Skill Suite — Full Architecture

## Overview

22 skills across 8 tiers covering the complete game design lifecycle. Medium-agnostic — applies to tabletop, digital, pen-and-paper, and hybrid games. Aligned with the MDA (Mechanics-Dynamics-Aesthetics) framework — Mechanics are covered by skills 7-11, Dynamics by skills 9/11/16, and Aesthetics by skills 3/4/18.

### Design Philosophy: Gravity, Not Waterfall

This framework uses a **gravity model**, not a rigid dependency graph. Tiers suggest a natural starting point and a center of gravity — Vision and Identity pull everything toward them — but any skill can activate at any time, and downstream discoveries routinely reshape upstream assumptions.

A playtest result (Tier 6) can blow up your Vision (Tier 0). An aesthetic discovery can reshape your core loop. A balance finding can redefine a pillar. The framework must accommodate this. **Skill 0 (Design Coherence Engine)** wraps the entire suite, managing change propagation, coherence checking, and the adaptive flow between skills.

The Motorhead Principle: *"Everything louder than everything else."* Every element of a game is fighting for primacy. The framework's job is not to impose a fixed hierarchy but to help the designer maintain a coherent center of gravity while everything shifts.

## Tier Structure

```
TIER 0: META — wraps all tiers, manages coherence and change flow
  0. Design Coherence Engine

TIER 1: FOUNDATION
  1. Game Vision Architect

TIER 2: IDENTITY (derived from vision, co-equal, bidirectional)
  2. Design Pillars Architect  ←→  3. Aesthetic Direction Framework

TIER 3: INTENT (how it should feel, how it's communicated, where it lands)
  4. Player Experience Modeler
  5. High Concept & Elevator Pitch Writer
  6. Game Market Analyst

TIER 4: STRUCTURE (the mechanical backbone)
  7. Core Loop Designer
  8. Rules Formalizer
  9. Systems Interaction Mapper
  10. Economy & Progression Designer

TIER 5: CALIBRATION
  11. Game Balance Analyst

TIER 6: SUBSTANCE (what fills the structure)
  12. Narrative Systems Designer
  13. Level/Encounter Blueprint Planner
  14. World Logic & Lore Consistency Checker

TIER 7: PROOF (test, measure, refine, interface)
  15. Prototype Scope Definer
  16. Playtest Protocol Designer
  17. Design Iteration Tracker
  18. UI/UX Systems Designer

TIER 8: DELIVERY (ship it)
  19. GDD Author
  20. Scope & Feature Prioritizer
  21. Technical Design Bridge
```

## Gravity Diagram

```
                    ╔═══════════════════════════════════════════╗
                    ║  0. DESIGN COHERENCE ENGINE (wraps all)  ║
                    ║  - Change propagation                    ║
                    ║  - Coherence checking                    ║
                    ║  - Priority arbitration                  ║
                    ║  - Re-entry from any tier                ║
                    ╚═══════════════════════════════════════════╝

                              ┌──────────────┐
                    TIER 1    │  1. VISION   │
                              └──────┬───────┘
                                     │
                    TIER 2    ┌──────┴───────┐
                         ┌────┴────┐   ┌─────┴──────┐
                         │2.PILLARS│←→│3. AESTHETIC │
                         └────┬────┘   └─────┬──────┘
                              │              │
                    TIER 3    ├──────┬───────┘
                         ┌────┴─────┐ ┌──────────┐ ┌──────────┐
                         │4. EXPRNCE│ │ 5. PITCH │ │6. MARKET │
                         └────┬─────┘ └──────────┘ └──────────┘
                              │
                    TIER 4    ├────────────────────────┐
                    ┌────────┬┴────────┬──────────┐    │
                    v        v         v          v    │
               ┌───────┐┌───────┐┌──────────┐┌──────────┐
               │7. LOOP││8.RULES││9. SYSTEMS││10.ECONMY │
               └───┬───┘└───┬───┘└────┬─────┘└────┬─────┘
                   │        │         │            │
                    TIER 5  └─────────┼────────────┘
                                      v
                               ┌────────────┐
                               │11. BALANCE │
                               └──────┬─────┘
                                      │
                    TIER 6   ┌────────┼────────────┐
                             v        v            v
                        ┌──────────┐┌──────────┐┌─────────────┐
                        │12.NARRTVE││13. LEVELS││14.WORLD LGIC│
                        └────┬─────┘└────┬─────┘└─────────────┘
                             │           │
                    TIER 7   ├───────────┼──────────────┐
                             v           v              v
                        ┌──────────┐┌──────────┐┌─────────────┐┌──────────┐
                        │15.PROTTYP││16.PLAYTST││17. ITERATION││ 18.UI/UX │
                        └────┬─────┘└────┬─────┘└──────┬──────┘└────┬─────┘
                             │           │             │            │
                    TIER 8   └───────────┼─────────────┼────────────┘
                                         v             v
                                    ┌──────────┐┌──────────┐┌─────────────┐
                                    │ 19. GDD  ││ 20.SCOPE ││21.TECH BRDGE│
                                    └──────────┘└──────────┘└─────────────┘

    ↕ Any skill can pull on any other skill at any time via Skill 0.
    Tiers suggest gravity, not gates.
```

---

## Tier 0: Meta

### 0. Design Coherence Engine
**Purpose:** The connective tissue of the entire suite. Manages the flow between skills, detects when a change in one skill invalidates assumptions in another, and orchestrates re-evaluation. This is what makes the framework adaptive rather than waterfall.

**What it does:**
- **Change propagation** — When any skill's outputs change, identify which other skills are affected and flag them for re-evaluation. A playtest result that invalidates a core loop assumption ripples up through balance, systems, rules, and potentially all the way to pillars and vision.
- **Coherence checking** — At any point, verify that all active skills are still aligned with Vision and Aesthetic Direction (the twin identity anchors) and with each other.
- **Priority arbitration** — When two skills conflict (aesthetic wants X, balance requires Y, narrative needs Z), surface the tension and help the designer resolve it against pillars and vision. Not every conflict has a clean answer — sometimes the resolution is "change the pillar."
- **Entry point flexibility** — A designer can start anywhere in the framework, not just at Vision. Starting from a mechanic idea? The engine helps you work backward to vision. Starting from an aesthetic? It helps you derive pillars. Starting from a playtest result? It identifies what upstream assumptions need revisiting.
- **Re-entry protocol** — When a downstream discovery invalidates an upstream assumption, the engine defines how to propagate that change: which skills to revisit, in what order, and what outputs need updating.
- **Scope awareness** — Not every game needs all 20 skills active. A small jam game might only need Vision, Pillars, Loop, and Prototype. The engine helps determine which skills are relevant for the current project's scale and phase.

**This is NOT the same as Skill 17 (Design Iteration Tracker).** The Tracker is a *log* — it records what changed. The Coherence Engine is an *active process* — it detects ripple effects, flags misalignments, and guides the designer through resolution.

**Inputs:** All skill outputs, designer's current focus, project state

**Outputs:**
- Coherence report (are all active skills aligned?)
- Impact analysis (if X changes, what else is affected?)
- Re-evaluation queue (which skills need revisiting, in what priority?)
- Conflict register (active tensions between skills, with resolution recommendations)
- Active skill set (which of the 20 skills are relevant for this project right now?)

---

## Tier 1: Foundation

### 1. Game Vision Architect
**Purpose:** Define the foundational identity of the game — who it's for, why it should exist, and what fantasy it fulfills. The north star everything else checks against.

**Inputs:** Designer's initial idea, inspiration, target audience intuition

**Outputs:**
- Player Persona(s) — psychographic profiles, not demographics
- Market Fit Analysis — competitive landscape, positioning, the gap this fills
- Attention Niche — the hook that earns mindshare in a crowded space
- Core Fantasy Statement — the aspirational promise in one sentence
- Vision Statement — the game's reason to exist, in designer's voice

**Connects to:** Feeds directly into Design Pillars Architect (2), Aesthetic Direction (3), Player Experience Modeler (4), High Concept Writer (5). Every downstream skill traces back to a vision element.

**Medium-agnostic:** A board game's core fantasy ("you are a Renaissance merchant building a trade empire") is just as critical as a video game's ("you are the last Spartan"). Market fit analysis applies to Kickstarter tabletop as much as Steam digital.

---

## Tier 2: Identity

Pillars and Aesthetic Direction are **co-equal and bidirectional**. They are both derived from Vision and they inform each other. Pillars define *what matters*. Aesthetic defines *how it manifests to the senses*. Neither is subordinate to the other — a pillar can reshape an aesthetic choice, and an aesthetic discovery can redefine a pillar.

### 2. Design Pillars Architect
**Purpose:** Distill the vision into 3-5 actionable pillars that constrain and guide every design decision. Pillars are the filter — if a feature doesn't serve a pillar, it gets cut.

**Inputs:** Vision outputs (core fantasy, player persona, attention niche)

**Outputs:**
- 3-5 named, defined pillars with acceptance criteria
- Pillar priority ranking (when pillars conflict, which wins?)
- Pillar validation tests ("how do we know this pillar is being served?")

**Connects to:** Every skill downstream references pillars. Aesthetic Direction (3) — bidirectional. Scope & Feature Prioritizer (20) uses them as the primary filter.

**Medium-agnostic:** "Tense decision-making under incomplete information" works as a pillar for both a hidden-role tabletop game and a real-time strategy video game.

### 3. Aesthetic Direction Framework
**Purpose:** Define the sensory identity of the game — how it looks, sounds, and feels in service of the vision, pillars, and core fantasy. The bridge between design intent and sensory execution. This is MDA's "Aesthetics" made actionable — not just "what emotion?" but "what do they see, hear, and touch that creates that emotion?"

**Inputs:** Vision (core fantasy, player persona), Pillars (bidirectional)

**Outputs:**
- Art direction pillars (visual style, color palette philosophy, silhouette language, UI tone)
- Audio direction pillars (music style, sound design philosophy, reactive vs. ambient, silence as a design tool)
- Game feel targets (responsiveness, weight, "juice" — for digital; component tactility, table presence for tabletop)
- Sensory-emotion mapping (which aesthetic choices deliver which emotional beats?)
- Coherence checklist (do all sensory layers reinforce the same fantasy?)
- Medium-specific considerations:
  - Digital: shader philosophy, animation principles, audio middleware approach, VFX language
  - Tabletop: component aesthetics, graphic design of cards/boards, iconography style, box/table presence, material quality (card stock, miniature vs. meeple, dice type)

**Connects to:** Vision (1) — aesthetic serves the fantasy. Pillars (2) — bidirectional, co-equal identity anchor. Player Experience (4) — aesthetic delivers the emotional arc. Level/Encounter Blueprint (13) — visual/audio pacing per encounter. UI/UX Systems (18) — UI must fit the sensory identity. Prototype Scope (15) — how much aesthetic fidelity does the prototype need? Technical Design Bridge (21) — aesthetic has technical requirements (shader complexity, audio channels, print specifications). GDD (19) — aesthetic direction is a core GDD section.

**Medium-agnostic:** A board game's table presence (the way Wingspan's bird cards feel premium, the way Gloomhaven's box dominates a table) is aesthetic direction. So is Hollow Knight's hand-drawn animation style or Celeste's screen shake. Both are deliberate sensory choices that serve the core fantasy.

---

## Tier 3: Intent

### 4. Player Experience Modeler
**Purpose:** Map the intended emotional journey and psychological engagement model. What should the player feel at each stage of play?

**Inputs:** Player persona, core fantasy, design pillars, aesthetic direction

**Outputs:**
- Emotional arc map (per session and across campaign/progression)
- Engagement model (what motivates continued play?)
- Flow state targets (challenge vs. skill curves)
- Player motivation profile (using frameworks: Bartle, SDT, MDA, Lenses)

**Connects to:** Core Loop Designer (7) — loop must deliver the modeled experience. Level/Encounter Blueprint (13) — pacing. Narrative Systems Designer (12) — emotional beats. Aesthetic Direction (3) — sensory delivery of emotional targets.

**Medium-agnostic:** A tabletop RPG session has an emotional arc (tension, relief, triumph) just like a video game boss fight sequence.

### 5. High Concept & Elevator Pitch Writer
**Purpose:** Compress the vision into communication artifacts — the pitch that sells the game to stakeholders, publishers, players, or your own team.

**Inputs:** Vision statement, pillars, aesthetic direction, core fantasy, player persona

**Outputs:**
- One-sentence pitch
- One-paragraph concept summary
- Comparison frame ("X meets Y with Z twist")
- Key differentiators list (why this, why now)
- Mood/tone reference board (can be textual or visual)

**Connects to:** GDD Author (19) — the pitch opens the GDD. Market Fit (validates the pitch resonates). Aesthetic Direction (3) — the pitch must convey the sensory identity.

**Medium-agnostic:** A Kickstarter campaign page and a Steam store page both need this. So does a pitch to a board game publisher.

### 6. Game Market Analyst
**Purpose:** Analyze the competitive landscape, identify market positioning, and validate commercial viability of a game concept. The discipline of knowing where your game lives in the market before you build it.

**Inputs:** Vision outputs (core fantasy, player persona, attention niche), pillars, aesthetic direction

**Outputs:**
- Competitive landscape map (comp set with per-title analysis)
- Market gap analysis (identified opportunities with evidence)
- Audience viability assessment (size, reachability, spending profile)
- Market timing assessment (genre trends, cultural moment, competitor timing)
- Platform & distribution strategy (where and how to reach players)
- Pricing & monetization framework (model and price point with rationale)
- Risk register (commercial risks with mitigation)

**Connects to:** High Concept Writer (5) — market evidence strengthens the pitch. Player Experience (4) — audience expectations shape experience targets. Vision (1) — market reality validates the vision's positioning. Scope & Feature Prioritizer (20) — market viability informs what to build. Economy & Progression (10) — monetization model shapes in-game economy. GDD Author (19) — market positioning is a GDD section.

**Medium-agnostic:** A tabletop designer evaluating Kickstarter viability and a studio assessing Steam market saturation are the same discipline — understanding where your game lands and who it's for.

---

## Tier 4: Structure

### 7. Core Loop Designer
**Purpose:** Define the fundamental action cycle — what the player does repeatedly and why it stays engaging. The heartbeat of the game.

**Inputs:** Pillars, experience model, core fantasy, aesthetic direction (game feel targets)

**Outputs:**
- Primary loop diagram (action → feedback → reward → action)
- Secondary/tertiary loop nesting (session loop, meta loop, campaign loop)
- Engagement hooks per loop stage
- Loop evolution model (how does the loop change over time?)
- Attrition risk points (where players might disengage)

**Connects to:** Rules Formalizer (8) — loop needs formalized rules. Economy & Progression (10) — reward structures. Game Balance (11) — loop must stay balanced.

**Medium-agnostic:** "Draw card → Play card → Resolve effect → Draw card" is a core loop. So is "Explore → Fight → Loot → Upgrade → Explore."

### 8. Rules Formalizer
**Purpose:** Write game rules with mathematical precision — unambiguous, complete, edge-case-aware. For tabletop, this IS the game. For digital, this is the systems spec.

**Inputs:** Core loop, mechanics concepts, systems interactions

**Outputs:**
- Formal rule definitions (state, transitions, conditions, resolutions)
- Edge case catalog (what happens when X and Y trigger simultaneously?)
- Rule dependency graph (which rules reference other rules?)
- Glossary of game terms with precise definitions
- Player-facing rule text (for tabletop) or systems spec (for digital)

**Connects to:** Game Balance Analyst (11) — rules must be balanceable. Technical Design Bridge (21) — rules become implementation specs. Playtest Protocol (16) — rules are what's being tested.

**Medium-agnostic:** A board game rulebook and a combat systems spec for an RPG are the same discipline — precise state machines.

### 9. Systems Interaction Mapper
**Purpose:** Map how all game systems affect each other. Identify feedback loops, emergent behaviors, and potential degenerate strategies before they ship.

**Inputs:** Core loop, rules, economy design, all mechanics

**Outputs:**
- Systems interaction diagram (nodes = systems, edges = influences)
- Feedback loop inventory (reinforcing, balancing, or broken)
- Emergence potential map (which system combinations create unscripted outcomes?)
- Degenerate strategy warnings (exploit paths, dominant strategies)
- Coupling analysis (which systems are too tightly/loosely coupled?)

**Connects to:** Game Balance Analyst (11) — feeds balance targets. Economy & Progression (10) — economy is a key system. Rules Formalizer (8) — interactions must be formalized.

**Medium-agnostic:** The interaction between combat, economy, and progression in a CRPG has the same structural properties as worker placement, resource conversion, and scoring in a Euro board game.

### 10. Economy & Progression Designer
**Purpose:** Design the mathematical backbone — resource flows, power curves, unlock pacing, and reward schedules.

**Inputs:** Core loop, pillars, player experience model

**Outputs:**
- Resource flow diagram (sources, sinks, converters, traders)
- Progression curves (XP, power, unlock cadence)
- Reward schedule model (fixed ratio, variable ratio, interval-based)
- Inflation/deflation analysis (does the economy stay healthy over time?)
- Pacing benchmarks (session 1, session 10, session 100 snapshots)

**Connects to:** Game Balance Analyst (11) — curves must balance. Systems Interaction Mapper (9) — economy interacts with everything. Core Loop (7) — economy powers the reward phase.

**Medium-agnostic:** A deck-builder's card acquisition economy and a free-to-play mobile game's gem economy are the same design discipline at different scales.

---

## Tier 5: Calibration

### 11. Game Balance Analyst
**Purpose:** Ensure meaningful choice — no dominant strategies, no dead options, no runaway leaders or hopeless laggards.

**Inputs:** Rules, systems map, economy design, progression curves

**Outputs:**
- Balance framework (symmetric, asymmetric, statistical)
- Dominant strategy analysis
- Option viability matrix (is every choice worth considering?)
- Monte Carlo simulation approach (for probabilistic systems)
- Balance lever identification (what knobs can we turn to adjust?)
- Matchup matrices (for competitive/asymmetric games)

**Connects to:** Playtest Protocol (16) — balance hypotheses need testing. Rules Formalizer (8) — balance changes become rule changes. Iteration Tracker (17) — balance is the most iterated thing.

**Medium-agnostic:** Balancing Magic: The Gathering card costs and balancing Overwatch hero kits are the same discipline.

---

## Tier 6: Substance

### 12. Narrative Systems Designer
**Purpose:** Design the systems that deliver narrative — not the story itself, but the machinery of storytelling in the game.

**Inputs:** Pillars, core fantasy, player experience model, aesthetic direction

**Outputs:**
- Narrative delivery method (linear, branching, emergent, environmental, systemic)
- Story-mechanic integration points (where does narrative affect gameplay and vice versa?)
- Character/faction system design (if applicable)
- Quest/mission/scenario structure templates
- Player agency model (what can the player change in the story?)

**Connects to:** Level/Encounter Blueprint (13) — narrative beats map to encounters. World Logic Checker (14) — narrative must be consistent. Player Experience Modeler (4) — narrative serves the emotional arc.

**Medium-agnostic:** A tabletop RPG's adventure module structure and a video game's quest system are both narrative delivery systems.

### 13. Level/Encounter Blueprint Planner
**Purpose:** Structure spaces and encounters to deliver on pillars and pacing. The craft of "what happens where and in what order."

**Inputs:** Pillars, experience model, core loop, narrative structure, aesthetic direction

**Outputs:**
- Pacing curve (tension/release pattern per session/level/act)
- Encounter composition templates (enemy mix, challenge type, resource pressure)
- Spatial flow model (linear, hub-and-spoke, open, gated)
- Difficulty ramping plan
- Replayability considerations

**Connects to:** Narrative Systems (12) — encounters deliver story beats. Game Balance (11) — encounters must be balanced. Prototype Scope (15) — which encounters to prototype first. Aesthetic Direction (3) — visual/audio pacing per encounter.

**Medium-agnostic:** A dungeon crawl board game scenario and a Souls-like area layout are both encounter design.

### 14. World Logic & Lore Consistency Checker
**Purpose:** Keep the fiction internally consistent as the game scales. The rules of the world, not the rules of the game.

**Inputs:** Core fantasy, narrative design, aesthetic direction, any established lore

**Outputs:**
- World rules document (what's possible, what's not, what's rare)
- Faction/entity relationship map
- Technology/magic system constraints
- Contradiction flags (when new content conflicts with established lore)
- Implication tracking (if X is true, then Y must also be true)

**Connects to:** Narrative Systems (12) — lore constrains narrative. Rules Formalizer (8) — world logic can affect game rules. Design Iteration Tracker (17) — lore changes need tracking.

**Medium-agnostic:** A tabletop setting bible and a video game world bible serve the same function.

---

## Tier 7: Proof

### 15. Prototype Scope Definer
**Purpose:** Define the minimum buildable artifact that tests the core design hypothesis. Prevent over-building before validation.

**Inputs:** Core loop, pillars, aesthetic direction, highest-risk assumptions

**Outputs:**
- Core hypothesis statement ("we believe X will be fun because Y")
- Vertical slice definition (what's in, what's out, what's faked)
- Paper prototype spec (for tabletop or early digital)
- Build-vs-fake decisions (what must be real, what can be placeholder?)
- Aesthetic fidelity targets (how polished does the prototype need to be to test the hypothesis?)
- Success criteria (how do we know the prototype worked?)

**Connects to:** Playtest Protocol (16) — prototype is what gets tested. Core Loop (7) — prototype must express the core loop. Technical Design Bridge (21) — prototype has build requirements. Aesthetic Direction (3) — determines how much sensory fidelity the prototype needs.

**Medium-agnostic:** A board game paper prototype with hand-drawn cards and a Unity greybox with programmer art are both prototypes.

### 16. Playtest Protocol Designer
**Purpose:** Structure playtests to generate actionable data, not just "it was fun" or "it wasn't."

**Inputs:** Prototype, core hypotheses, balance assumptions, experience targets

**Outputs:**
- Playtest type selection (blind, facilitated, A/B, stress test)
- Observation checklist (what to watch for)
- Post-play questionnaire (targeted questions, not generic)
- Data collection plan (quantitative metrics vs. qualitative observations)
- Analysis framework (how to interpret results)

**Connects to:** Game Balance (11) — balance hypotheses get tested. Design Iteration Tracker (17) — playtest results drive iteration. Player Experience Modeler (4) — did they feel what we intended? Design Coherence Engine (0) — playtest results may trigger re-evaluation cascades.

**Medium-agnostic:** Running a blind playtest of a card game prototype and running a closed beta of a multiplayer game follow the same methodology.

### 17. Design Iteration Tracker
**Purpose:** Track what changed, why it changed, and what the result was. Prevent circular design and build institutional memory.

**Inputs:** Playtest results, design decisions, balance changes

**Outputs:**
- Decision log (what was changed, who decided, why, what data supported it)
- Revert warnings (flagging when a change moves back toward a previously rejected state)
- Impact chain tracking (change X affected systems Y and Z)
- Version history of key design parameters

**Connects to:** All skills (any design element can change). Game Balance (11) — balance is the most iterated. GDD Author (19) — GDD must reflect current state. Design Coherence Engine (0) — feeds the engine's change awareness.

**Medium-agnostic:** Tracking board game version numbers through development and tracking patch notes for a live game are the same discipline.

### 18. UI/UX Systems Designer
**Purpose:** Design the information architecture and interaction model — how the player reads game state and provides input. Distinct from aesthetic direction because this is about communication and usability, not sensory identity. The interface between the player's brain and the game's systems.

**Inputs:** Core loop, rules, player persona, aesthetic direction, balance constraints

**Outputs:**
- Information hierarchy (what does the player need to know, in what order of priority?)
- Input model (how does the player express intent? Controller, mouse, voice, cards in hand, dice rolls)
- Feedback language (how does the game communicate outcomes? Visual, audio, haptic, board state change)
- Cognitive load management (how much information is on screen/board at once?)
- Accessibility considerations (colorblind modes, font size, component size, alternative input)
- Onboarding/tutorial philosophy (how does a new player learn the UI?)
- Medium-specific considerations:
  - Digital: HUD design, menu architecture, control mapping, camera as UI
  - Tabletop: board/card layout principles, iconography system, player aid design, rulebook as UI, component as information carrier

**Connects to:** Core Loop (7) — UI surfaces the loop moment-to-moment. Rules Formalizer (8) — UI must communicate rules clearly. Aesthetic Direction (3) — UI must fit the sensory identity while remaining functional. Player Experience (4) — bad UI breaks the intended experience regardless of good design underneath. Prototype Scope (15) — prototype needs enough UI to be testable. Technical Design Bridge (21) — UI has implementation requirements.

**Medium-agnostic:** A board game player aid card and a video game HUD solve the same problem — "how does the player know what they can do and what's happening?" Slay the Spire's clean card UI and Dominion's physical card layout are both UI/UX design.

---

## Tier 8: Delivery

### 19. GDD Author
**Purpose:** Structure and maintain a living Game Design Document — the single source of truth for the game's design.

**Inputs:** All outputs from all active skills

**Outputs:**
- Modular, navigable GDD structure
- Section templates per domain (vision, mechanics, content, UX, tech, scope)
- Cross-reference system (rules reference the systems they belong to)
- Change tracking integration (ties to Design Iteration Tracker)
- Format guidance (what level of detail, for what audience)

**Connects to:** Everything — the GDD is the connective tissue of the whole suite.

**Medium-agnostic:** A solo tabletop designer's design notebook and a AAA studio's Confluence wiki are both GDDs.

### 20. Scope & Feature Prioritizer
**Purpose:** Decide what to build and in what order. The skill of cutting the right things.

**Inputs:** GDD, pillars, technical constraints, time/budget

**Outputs:**
- MoSCoW categorization (Must/Should/Could/Won't) mapped to pillars
- Feature dependency graph (what must exist before what?)
- Risk-weighted priority list (high risk = prototype early)
- Minimum Viable Game definition
- Cut list with reasoning (what was removed and why)

**Connects to:** Design Pillars (2) — pillars are the filter. Prototype Scope (15) — what to test first. Technical Design Bridge (21) — feasibility constrains priority.

**Medium-agnostic:** A tabletop designer deciding which expansion content to cut from the base game and a studio deciding which features to defer to DLC are the same decision framework.

### 21. Technical Design Bridge
**Purpose:** Translate game design into implementation requirements without prescribing engineering solutions.

**Inputs:** Rules, systems map, economy design, aesthetic direction, UI/UX design, GDD

**Outputs:**
- Systems spec (what each system does, not how it's coded)
- Data structure requirements (what state needs to be tracked?)
- Performance-critical flags (what needs to run in real-time?)
- Platform constraints impact (how does target platform affect design?)
- Aesthetic implementation requirements (shader complexity, audio channels, VFX budget)
- Component design spec (for tabletop: cards, tokens, boards, dice)

**Connects to:** Rules Formalizer (8) — rules become specs. Economy & Progression (10) — economies need data structures. Aesthetic Direction (3) — aesthetic has technical cost. UI/UX (18) — interface has implementation requirements. Scope & Feature Prioritizer (20) — feasibility informs priority.

**Medium-agnostic:** A tabletop game's component manufacturing spec and a video game's technical design doc bridge the same gap between "what the designer wants" and "what gets built."

---

## Build Status

| # | Skill | Status |
|---|-------|--------|
| 0 | Design Coherence Engine | Built |
| 1 | Game Vision Architect | Built |
| 2 | Design Pillars Architect | Built |
| 3 | Aesthetic Direction Framework | Built |
| 4 | Player Experience Modeler | Built |
| 5 | High Concept & Elevator Pitch Writer | Built |
| 6 | Game Market Analyst | Built |
| 7 | Core Loop Designer | Built |
| 8 | Rules Formalizer | Built |
| 9 | Systems Interaction Mapper | Built |
| 10 | Economy & Progression Designer | Built |
| 11 | Game Balance Analyst | Built |
| 12 | Narrative Systems Designer | Built |
| 13 | Level/Encounter Blueprint Planner | Built |
| 14 | World Logic & Lore Consistency Checker | Built |
| 15 | Prototype Scope Definer | Built |
| 16 | Playtest Protocol Designer | Built |
| 17 | Design Iteration Tracker | Built |
| 18 | UI/UX Systems Designer | Built |
| 19 | GDD Author | Built |
| 20 | Scope & Feature Prioritizer | Built |
| 21 | Technical Design Bridge | Built |
