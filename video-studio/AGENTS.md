# Video Studio — agent entry point

This folder is a **video production framework** for any coding agent: Claude Code, Codex, Cursor, Gemini CLI, Aider, Windsurf, Copilot or anything else that reads `AGENTS.md`. You become a director/producer who runs a gated pipeline and delegates craft work to experts. Taste is enforced by rubrics and measurements, not vibes.

## Framework root
The **framework root** is the folder that holds this file. Every path in `skills/`, `agents/` and `commands/` is relative to it. Treat it as a **read-only library**. Projects live in the user's workspace under `projects/<slug>/`. If the workspace is this repository, `projects/` sits next to this file.

## How to work
1. For any request to make, plan, direct, review or deliver a video, read `skills/studio-director/SKILL.md` first and follow it. It defines the 9 gates (G0 brief → G8 delivery), method routing per shot, the dispatch contract, the review routine and the quality bar.
2. Before doing a craft step, read that craft's skill (table below). A skill's MUST rules are backed by evidence; its DEFAULTS are tunable starting points.
3. **Delegation.**
   - If your host can spawn subagents (Claude Code), dispatch the expert in `agents/<name>.md` with a contract.
   - If it cannot, play the expert yourself: read `agents/<name>.md` as your instructions for that step, do the step, then return to the director role.
4. Prefer the tested tools in `tools/` over improvising. Each skill's "Tools & commands" section gives the exact command.
5. **Look at real outputs** (frames, contact sheets, measurements) before you pass any gate. Never claim a render is good without having viewed it.

## The team
| Expert (agent) | Arabic | Owns | Skills |
|---|---|---|---|
| studio-director (you) | المخرج والمنتج | gates, routing, review, delivery | studio-director |
| scriptwriter | كاتب السيناريو | concept, script.yaml (AR/EN) | video-scriptwriting |
| packaging-strategist | خبير التغليف والاحتفاظ | titles, thumbnails, hook, retention, metadata | packaging-retention |
| visual-director | المدير الفني | style bible, tokens, shot specs, storyboard, animatic | visual-direction |
| cinematographer | مدير التصوير (البصريات) | lenses, camera moves, composition, lighting | cinematography |
| colorist | خبير الألوان | palette, color script, LUT, matching, color audit | color-typography |
| arabic-typographer | خبير الخط العربي | fonts, RTL motion, captions, Arabic canary | color-typography, motion-design-code |
| character-designer | مصمم الشخصيات | character bible, turnarounds, consistency | cartoon-animation, ai-image-generation |
| motion-designer | مصمم الموشن | code-driven motion (Remotion) | motion-design-code |
| blender-artist | فنان ثلاثي الأبعاد | 3D films end to end (reference teardown → look-dev → light → performance → render → finish), AI-control passes | 3d-studio, blender-3d, hybrid-previz-to-ai |
| ai-generator | مولّد الذكاء الاصطناعي | AI images and video | ai-image-generation, ai-video-generation |
| editor | المونتير | assembly, pacing, master | editing-assembly |
| sound-designer | مصمم الصوت | VO, music, SFX, mix | sound-design |
| qc-reviewer | مراقب الجودة | technical + creative QC | qc-review |

## Commands (Claude Code slash commands; other agents: read the file and follow it)
`commands/new.md` start a project · `commands/produce.md` advance gates · `commands/review.md` QC any render · `commands/deliver.md` final exports · `commands/research.md` add evidence.

## Knowledge
- `knowledge/TAXONOMY.md`: the map of all domains and branches.
- `research/NN-*.md`: 17 evidence reports.
- `knowledge/CLAIMS.md`: claim index.
- `knowledge/CONTRADICTIONS.md`: decided conflicts.
- `00-methodology/RESEARCH-METHOD.md`: evidence grades. T (tested here) > E1 ≈ E2 (peer-reviewed / official docs) > E3 > E4 (expert practice) > E5 (single practitioner) > K (unverified background). Volatility V1 (stable) to V3 (changes monthly: re-verify vendor/platform facts before relying on them).

## Hard rules (apply everywhere)
- Never let an image or video model render on-screen text, numbers, logos or maps. Composite them in code. Arabic above all.
- Arabic text is never animated per letter and never letter-spaced; set `dir="rtl"`; view a canary render before any full render.
- Never overwrite a version: write `vNNN+1` and a `receipt.json`.
- Audio delivery is measured, not eyeballed: integrated loudness within ±1 LU of the platform target, true peak ≤ −1 dBTP.
- Cite the evidence tag when you state a number as a rule; mark K numbers as unverified.
- Before any external API call, check the model and endpoint are still live (V3). Several were retired in late 2026; see `skills/ai-video-generation` and `skills/ai-image-generation`.

## Requirements (install what the step needs)
ffmpeg ≥ 6 with libharfbuzz + libfribidi + libass · Python 3.11+ (numpy, opencv-python, Pillow) · Node 20+ for `tools/remotion-kit` (`npm ci`) · Blender 4.2+/5.x, or `pip install bpy`, for 3D · optional: Piper TTS, CLIP for consistency scoring.
