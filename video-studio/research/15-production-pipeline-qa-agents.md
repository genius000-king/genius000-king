# 15 — Production Pipeline, QA & Agent Orchestration for an AI-Run Video Studio

Researcher 15 of 17. Date: December 2026. Scope: how a professional animation/motion studio is organised, translated into a pipeline an AI "director" (Claude Code) can run with subagents, plus the automated QC and review machinery.

Evidence tags follow `00-methodology/RESEARCH-METHOD.md` section 2: `[T·V2·ffmpeg6.1.1]` = tested locally with a reproducible script; `[E2·V3·2026-12]` = official/primary source fetched this session (V = volatility, date = verification month); `[E1]` peer-reviewed; `[E5·V3]` single/preprint/vendor README; `[K]` = background knowledge NOT verified this session (do not harden into a mandatory rule). Second pass (2026-12-10): QC tooling was built and run for real in `video-studio/tools/qc/` and ~25 additional pages were fetched.

**Real, tested tools (this pass)** `[T·V2·ffmpeg6.1.1]` - Python 3.13, Pillow 13, ffmpeg 6.1.1-3ubuntu5 (Ubuntu 24.04; no libvmaf in this build):

| File | What | Test |
|---|---|---|
| `tools/qc/qc.py` | ffprobe+ffmpeg technical QC, profiles, JSON + `--report` human output, timecoded timeline, exit codes 0/1/2 | `tools/qc/tests/run_tests.py` - 10 fixtures, each defect detected, clean passes |
| `tools/qc/contact_sheet.py` | scene-cut + every-N-s frames; labelled sheets (3x4 @1536 px), cut pairs (OUT/IN), per-shot first/mid/last, native-res crop | multicut fixture: 4 cuts found at exactly 2/4/6/8 s; sheet image visually inspected |
| `tools/qc/tests/make_fixtures.sh` | generates known-defect clips (black gap, freeze, silence gap, loud+clipped, yuv444p untagged, 8 Hz strobe, 1280x720@25, letterbox, 5-scene multicut, clean) | used by run_tests.py |

## Key claims (decision-relevant)

| ID | Claim | Value | Tag | Source |
|---|---|---|---|---|
| C-15-001 | Multi-agent (Opus lead + Sonnet workers) beat single-agent Opus on Anthropic's internal research eval | +90.2% | [E2·V2·2026-12] (vendor self-report, treat as E5 for transfer) | https://www.anthropic.com/engineering/multi-agent-research-system |
| C-15-002 | Token cost of multi-agent vs chat | ~15x (agents ~4x) | [E2·V2·2026-12] | same |
| C-15-003 | Delegation must include objective, output format, tool guidance, task boundaries | 4 elements | [E2·V2·2026-12] | same |
| C-15-004 | Multi-agent is a poor fit when agents share one context / many dependencies / low-value tasks | rule | [E2·V2·2026-12] | same |
| C-15-005 | Anthropic LLM-judge: single call, 0.0-1.0 score + pass/fail was most consistent/human-aligned | single-call judge | [E2·V2·2026-12] | same |
| C-15-006 | Evaluator-optimizer fits when criteria are clear and iteration adds measurable value | rule | [E2·V2·2026-12] | https://www.anthropic.com/engineering/building-effective-agents |
| C-15-007 | Subagent `model` omitted => same model as the parent conversation; precedence: per-call param > definition `model` > `CLAUDE_CODE_SUBAGENT_MODEL` > parent | precedence | [E2·V3·2026-12] | https://code.claude.com/docs/en/sub-agents |
| C-15-008 | Subagents start with fresh context; only the final message returns; >=20 concurrent by default; nesting depth 3 (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`) | limits | [E2·V3·2026-12] | same |
| C-15-009 | Hook exit code 2 blocks PreToolUse and feeds stderr to Claude; on PostToolUse it cannot undo; SubagentStop exit 2 prevents the subagent stopping | semantics | [E2·V3·2026-12] | https://code.claude.com/docs/en/hooks |
| C-15-010 | SKILL.md: progressive disclosure; body < 500 lines; description+when_to_use capped at 1,536 chars | limits | [E2·V3·2026-12] | https://code.claude.com/docs/en/skills |
| C-15-011 | EBU R128: programme loudness -23.0 LUFS, +/-0.5 LU (live +/-1.0), True Peak <= -1 dBTP | -23 / -1 | [E2·V2·2026-12] | https://tech.ebu.ch/docs/r/r128.pdf |
| C-15-012 | EBU R128 s1 (short-form <1 min): LRA not meaningful; max short-term loudness <= -18 LUFS; same -23 LUFS / -1 dBTP | -18 LUFS ST | [E2·V2·2026-12] | https://tech.ebu.ch/docs/r/r128s1.pdf |
| C-15-013 | ITU-R BT.1702-3: harmful flash = opposing luminance changes >= 20 cd/m2 (darker image < 160 cd/m2); sequence harmful if >3 flashes (6 changes) in 1 s AND flashing area > 25% of screen; saturated-red transitions harmful; >5 s of compliant flashing may still be a risk | thresholds | [E2·V2·2026-12] | https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1702-3-202311-I!!PDF-E.pdf |
| C-15-014 | BT.1702 pattern rule: >5 light/dark stripe pairs; stationary > 40% of screen, or moving/flashing > 25% | thresholds | [E2·V2·2026-12] | same |
| C-15-015 | PEAT is free, Windows-only, old (v1.6), WCAG 2.3.1-based, NOT licensed for TV/film/games (points to Harding FPA) | restriction | [E2·V2·2026-12] | https://trace.umd.edu/peat/ |
| C-15-016 | Harding FPA = commercial suite (Cambridge Research Systems): flash, red-flash, pattern; frame-by-frame heat-map output | commercial | [E2·V2·2026-12] | https://www.hardingfpa.com/ |
| C-15-017 | EA IRIS (BSD-3): >3 flashes/s fail; 2-3/s over 5 s = extended fail; pattern >=0.5 s; luminance trigger +/-0.1; states it does not certify compliance | open-source option | [E2·V3·2026-12] | https://github.com/electronicarts/IRIS |
| C-15-018 | Our `qc.py` flash check (whole-frame mean luma, 10% rel. luminance, >3 flashes/1 s) detects an 8 Hz full-frame strobe (8 flashes, all transitions in 2-4 s) and passes clean footage | heuristic works on synthetic strobe only | [T·V2·ffmpeg6.1.1] | tools/qc/tests/run_tests.py |
| C-15-019 | ffmpeg 6.1.1 log formats: `lavfi.freezedetect.freeze_start: 2`; `silence_start: 1.99998`; `black_start:2 black_end:3 black_duration:1`; ebur128 Summary has `I:`, `LRA:`, `Peak:` | parsers | [T·V2·ffmpeg6.1.1] | tools/qc/qc.py |
| C-15-020 | Synthetic low-motion graphics register as `freezedetect` hits at n=-60dB (testsrc2 needed temporal noise to be "moving"); allow-list intentional holds | false-positive source | [T·V2·ffmpeg6.1.1] | tests/make_fixtures.sh |
| C-15-021 | `ebur128`-measured fixture at -14.6 LUFS / -14.0 dBTP passes web profile; +30 dB clipped fixture reads -0.5 LUFS / +0.2 dBFS and fails 3 checks | detection works | [T·V2·ffmpeg6.1.1] | tools/qc/tests/run_tests.py |
| C-15-022 | ViMax: shots render in parallel; 2 candidate keyframes per shot, vision-capable model selects (`num_candidates=1` disables); Claude Code can drive it via plugin/MCP | design | [E5·V3·2026-12] | https://github.com/HKUDS/ViMax |
| C-15-023 | FilmAgent: 15 ideas x 4 aspects, human eval avg 3.98/5; small, human-rated, work-in-progress | small eval | [E5·V3·2026-12] (arXiv preprint) | https://arxiv.org/abs/2501.12909 |
| C-15-024 | ShotGrid entity pattern: Shot->`sg_sequence`, Task->`entity` (Shot/Asset) + `step`, Version->`sg_task`, status field `sg_status_list` (short codes ip/rev/fin/na), delete = retire | data model | [E2·V2·2026-12] | https://developers.shotgridsoftware.com/python-api/reference.html |
| C-15-025 | Kitsu API: project owns task types/statuses/asset types; Episode>Sequence>Shot; Task = entity x task type, carries status/assignees/comments/previews; Playlists for review | data model | [E2·V2·2026-12] | https://api-docs.kitsu.cloud/ |
| C-15-026 | Remotion CLI: `--codec prores`, `--prores-profile` default hq, `--color-space` default becomes bt709 from v5, `--concurrency` capped at CPU threads or %, `--frames` ranges | render flags | [E2·V3·2026-12] | https://www.remotion.dev/docs/cli/render |
| C-15-027 | Netflix loudness numbers (-27 LKFS dialogue-gated +/-2; TP -2 vs -1 dBTP) come from search snippets of pages that have moved to studiopartner.netflix.net; the live pages could not be retrieved | UNVERIFIED | [K] | see Gaps |


---

## 1. TL;DR — Operating Rules

1. **Gate early, gate cheap.** Cost of change rises roughly 10x per stage (brief -> script -> boards -> animatic -> animation/gen -> render -> sound -> delivery). Every expensive stage (AI video generation, Blender render, final Remotion render) is preceded by a *cheap* approved proxy (text, still, animatic). Never generate video for a shot whose still/board has not been approved.
2. **One source of truth: `manifest.json` (shot database).** Agents never pass state in prose; they read/write the manifest and files on disk. Every artifact is a *version* (`v001`) attached to a *task* attached to a *shot*. Status changes are made only by the orchestrator (or QC scripts), never by workers.
3. **Orchestrator–worker, with explicit contracts.** The director (main Claude Code session) plans, delegates, judges and decides. Subagents get an objective, input paths, output path/format, tool limits, and a stop condition (Anthropic's own multi-agent research lessons [E2·V2·2026-12]: vague delegation -> duplicated/misinterpreted work). Subagents return a *short* structured receipt, not their working.
4. **Context hygiene.** Heavy artifacts (frames, logs, videos) live on disk; subagents return paths + 5-line summaries. Use contact sheets (one image per N shots) instead of dozens of frames. Multi-agent runs cost ~15x the tokens of chat [E2·V2·2026-12]; spend them only where value is high (parallel shots, independent review), not on trivia.
5. **Deterministic QC first, LLM QC second.** ffprobe/ffmpeg filters catch spec violations for free and objectively. Vision-LLM review is for creative defects (composition, legibility, on-model, text errors, AI artifacts). Never let the LLM judge overrule a failed hard technical gate.
6. **Evaluator-optimizer with budget.** Each generated asset: generate -> deterministic checks -> vision rubric (separate subagent, fresh context, never the generator) -> pass (>= threshold and no critical flag) / fix-route / regenerate. Max 3 iterations per shot per stage, then escalate to a human or the director for a rewrite of the *brief*, not a re-roll.
7. **Cache every AI generation** keyed by hash(model, version, prompt, negative, seed, params, input-asset hashes). Re-running a pipeline must cost $0 for unchanged shots. Log cost per call in a ledger.
8. **Frame-accurate notes only.** Review notes are `timecode | shot | category | severity | note | suggested fix | owner`. Notes become tasks; tasks become new versions; nothing is "fixed" without a new version number.
9. **Mezzanine master first, deliverables derived.** Render once to a high-quality master (ProRes 422 HQ / or lossless-ish H.264 high bitrate for code motion), run the full QC on the master, then transcode to platform presets and QC the outputs again (cheap checks).
10. **Loudness and safety are gates, not polish.** Integrated loudness, true peak, black/freeze/silence, and photosensitivity (flash) checks are blocking.
11. **Human taste gates** (do not automate away): brief approval, style-frame approval, animatic approval, final approval. Everything between can be agent-gated.
12. **Prefer cheap models for mechanical workers** (frame extraction, manifest bookkeeping, QC log parsing, caption formatting) and reserve the top model for director, writer, and creative judge. Claude Code subagents support a per-agent `model:` frontmatter field [E2·V2·2026-12].

---

## 2. Pipeline Stages & Gates

### 2.1 Professional reference pipelines (what we are copying)

- **Feature/series animation (Pixar, Blender Studio, Netflix Animation) [K]:** development -> story (treatment, script, storyboards, story reels/animatic) -> art (look dev, design boards, color scripts) -> layout (camera, staging) -> animation -> lighting/FX -> comp -> sound -> color -> delivery. Production tracking in ShotGrid/Flow Production Tracking, ftrack or open-source Kitsu/CGWire: entities are Project -> Episode/Sequence -> Shot -> Task (per department) -> Version (published, reviewable) -> Status. Dailies/reviews are frame-accurate with notes pinned to frames. Blender Studio's open pipeline (Pipeline & scripts docs) uses the same shape with `v001` files and a published/"asset" layer.
- **Motion-design agency [K]:** brief -> (pitch) treatment/mood deck -> style frames (2–4 hero frames) -> design boards (every key beat in final style) -> storyboard -> animatic (boards timed to scratch VO/music) -> animation -> sound design & mix -> color/finish -> delivery. Client approval at: brief, treatment, style frames, boards, animatic, rough animation, final. Revisions are budgeted ("two rounds") at the *animatic* and *rough* stages precisely because later changes are expensive.
- **Loudness/PSE standards actually verified this session:** EBU R128 = -23.0 LUFS programme loudness, +/-0.5 LU (live +/-1.0), True Peak <= -1 dBTP, measured per ITU-R BS.1770 / EBU Tech 3341 [E2·V2·2026-12]; R128 s1 (short-form) adds max short-term loudness <= -18 LUFS and says LRA is not meaningful for content under ~1 min [E2·V2·2026-12]. **Netflix** loudness numbers (-27 LKFS dialogue-gated +/-2; TP -2 vs -1 dBTP) only came from search snippets of help-center pages that now redirect to `studiopartner.netflix.net` (JS-rendered, not retrievable) - [K], confirm per title before use. We adopt EBU R128 / -14 LUFS web targets as defaults and Netflix as an optional stricter profile.

### 2.2 Cost-of-change curve and gate strategy

| Stage | Typical artifact | Relative cost to change | AI-studio proxy cost |
|---|---|---|---|
| Brief | 1-page doc | 1x | tokens only |
| Treatment / script | text | 2x | tokens |
| Style frames | 2–4 stills | 5x | ~$0.04–0.20 per image |
| Design boards | 1 still per beat | 8x | ~$1–5 per video |
| Storyboard + animatic | stills timed to temp VO | 10x | ~$0.50–3 (TTS + ffmpeg/Remotion) |
| Shot generation / animation | clips | 30–50x | $0.05–1.50 per second of AI video; render-hours for Blender |
| Final render + sound mix | master | 50–100x | render time |
| Post-delivery fix | re-export, re-QC | 100x+ | everything again |

**Gate strategy:** hard human gates at brief, style frames, animatic (the "lock"), final. Agent gates (evaluator-optimizer) everywhere else. **Picture lock** happens at animatic approval: after lock, durations per shot are frozen (+/- 0 frames) so that sound, captions and parallel shot work do not drift. Any duration change post-lock requires a "change order" recorded in the manifest.

### 2.3 Stage table with deliverables and approval gates

| # | Stage | Owner agent | Inputs | Deliverable (file) | Gate (who/what approves) | Blocking checks |
|---|---|---|---|---|---|---|
| 0 | Intake | director | user request | `00_brief/brief.md` | **Human** approves brief | all required fields filled (audience, platform, duration, tone, deliverables, budget cap, must/must-not) |
| 1 | Treatment | writer | brief | `01_story/treatment.md` (logline, structure, tone refs, 1 para/beat) | director + human (light) | duration budget adds to target +/-5% |
| 2 | Script / VO | writer | treatment | `01_story/script.md` + `vo_script.json` (line id, text, est. duration) | director (rubric) | reading-speed 150±20 wpm; no unsourced claims |
| 3 | Style frames | art director | treatment | `02_design/styleframes/SF_01_v001.png`... + `style_guide.json` (palette hex, type, motion rules, negative list) | **Human** approves look | vision rubric: on-brief, legibility, palette adherence |
| 4 | Design boards | art director | approved style | `02_design/boards/` one per beat + `characters/`, `props/` reference sheets | director | style consistency score >= 4/5 |
| 5 | Storyboard | storyboarder | script + boards | `03_storyboard/SB_<seq>_<shot>_v001.png` + `shots.json` (shot list: framing, action, camera, duration, transition, VO line ids) | director | every VO line mapped; duration sums = target |
| 6 | Temp audio + animatic | editor | boards + VO/temp music | `04_animatic/animatic_v001.mp4` + EDL/`cuts.json` | **Human** approves = **PICTURE LOCK** | pacing review, VO sync, duration |
| 7 | Asset build | 3D/motion designer, image gen | locked boards | `05_assets/` (approved plates, characters, 3D models, fonts, logos) | director + QA | asset checks (resolution, alpha, naming) |
| 8 | Shot production | motion designer / 3D artist / video-gen operator | locked shot spec | `06_shots/<shot>/v001/` clips | per-shot evaluator loop | technical + vision rubric pass |
| 9 | Rough assembly | editor | passed shots | `07_edit/rough_v001.mp4` | director frame-by-frame review (§6.4) | continuity, pacing, flash |
| 10 | Sound design & mix | sound designer | rough cut | `08_audio/stems/`, `mix_v001.wav` | director | LUFS/TP/silence |
| 11 | Finishing | editor | picture + mix | `09_master/master_v001.mov` | QA full QC | all technical gates |
| 12 | Delivery | producer | master | `10_delivery/<platform>/...` + captions + thumbnails + metadata | **Human** final | output QC pass, checksums |
| 13 | Archive | producer | everything | `11_archive/<project>_<date>.tar.zst` + manifest | n/a | restore test of manifest |

### 2.4 What the early artifacts look like

**Creative brief (1 page, YAML front matter so agents can parse):**

```markdown
---
project: acme_launch_30s
client: Acme
audience: "SMB owners, 30–50, mobile-first"
platform: [youtube_16x9, instagram_9x16]
duration_sec: 30
tone: "confident, warm, not corporate"
call_to_action: "Start free at acme.com"
must: ["logo last 2s", "brand colors #0A84FF #111", "VO in en-US"]
must_not: ["stock-footage look", "competitor names", "flashing >3Hz"]
budget_usd_cap: 150
deadline: 2026-12-20
approval_chain: [human:owner]
---
## Problem / insight
## Single-minded proposition
## Reference (links, mood words)
```

**Treatment:** logline; 3–5 beats with purpose, duration, emotion; visual language (shape language, camera, motion rules: "ease-out-expo 12f, no bounce"); audio language; risks.

**Style frames:** 2–4 fully finished still frames representing the *hardest* moments (a text-heavy frame, a character frame, a transition frame) in final resolution. They define palette, type, lighting, texture. In the AI studio they also define the **seed/reference image set** reused as image references for every later generation (consistency anchor).

**Design boards:** one finished frame per storyboard beat; the storyboard is then drawn "on top" of them.

**Storyboard:** one panel per shot with: shot id, framing (WS/MS/CU), camera move, action, VO line, duration, transition. Machine-readable twin = `shots.json`.

**Animatic:** panels timed to temp VO and temp music, with simple Ken-Burns moves, rendered by Remotion or ffmpeg. This is the first time *time* is reviewed.

---

## 3. Project Structure & Manifest Schema

### 3.1 Directory template

```
<project_slug>/                         # e.g. acme_launch_30s
├── CLAUDE.md                           # project-specific director rules, links to studio OS
├── manifest.json                       # SINGLE SOURCE OF TRUTH (schema 3.3)
├── ledger.jsonl                        # append-only cost + generation log (3.5)
├── 00_brief/
│   ├── brief.md
│   └── references/                     # mood images, links.md
├── 01_story/
│   ├── treatment.md
│   ├── script.md
│   └── vo_script.json
├── 02_design/
│   ├── style_guide.json
│   ├── styleframes/   SF_01_v001.png
│   ├── boards/        BD_010_v001.png
│   ├── characters/    CH_hero_turnaround_v001.png
│   └── fonts/ logos/ palettes/
├── 03_storyboard/
│   ├── shots.json                      # shot list (feeds manifest)
│   └── panels/        SB_sq010_sh0010_v001.png
├── 04_animatic/
│   ├── animatic_v001.mp4  cuts.json  review/
├── 05_assets/
│   ├── images/ video_refs/ 3d/ audio_src/ plates/
│   └── _incoming/                      # untriaged; hash+register on ingest
├── 06_shots/
│   └── sq010_sh0010/
│       ├── spec.json                   # frozen shot spec (from manifest)
│       ├── motion/    v001/ v002/      # per task: motion|gen|3d|comp
│       │   └── v001/  clip.mp4  frames/  meta.json  qc.json  vision_review.json
│       └── comp/      v001/
├── 07_edit/            rough_v001.mp4  cut_v002.mp4  edl/
├── 08_audio/           vo/ music/ sfx/ stems/ mix_v001.wav  loudness_v001.json
├── 09_master/          master_v001.mov  master_v001.qc.json
├── 10_delivery/        youtube_16x9/ instagram_9x16/ captions/ thumbs/ metadata.json
├── 11_archive/
├── .cache/             # generation cache (content-addressed), gitignored
│   └── gen/<hash[:2]>/<hash>/{request.json,response.json,output.*}
├── .claude/
│   ├── agents/   writer.md art-director.md storyboarder.md motion-designer.md
│   │             video-gen-operator.md blender-artist.md editor.md sound-designer.md qa-reviewer.md
│   ├── skills/   qc-technical/ vision-review/ manifest-ops/ delivery/ director-review/
│   └── settings.json                   # hooks (3.6)
├── review/             # director notes, timecoded (6.5)
│   └── notes_<stage>_v<NNN>.json
└── tools/              qc.py  contact_sheet.py  manifest.py  gencache.py  cost.py
```

**Rules:** Git (or git-lfs) tracks text (`manifest.json`, `*.md`, `*.json`, scripts, `.claude/`); large media stays out of git and is registered by sha256 in the manifest. Never overwrite; always bump version. "Latest" is a manifest pointer (`current_version`), not a symlink-by-convention that agents guess.

### 3.2 Naming conventions

- Project slug: `lowercase_snake_case`, no spaces.
- Sequence `sq010`, shot `sh0010` (steps of 10 to allow insertions: sh0015). Full shot code: `sq010_sh0010`.
- Task codes: `bd` (board), `sb` (storyboard), `gen` (AI video), `mg` (motion graphics/Remotion), `3d` (Blender), `comp`, `snd`, `edit`.
- Version: `v001` three digits, zero-padded, monotonically increasing per (shot, task). `v000` reserved for placeholders.
- File: `<shot>_<task>_<desc>_v###.<ext>` e.g. `sq010_sh0010_gen_hero_wide_v003.mp4`.
- Frames: `.../frames/%05d.png` 1-based; or `f00001.png`. Always lowercase, ASCII, no spaces.
- Review notes: `notes_<stage>_v###.json` matching the reviewed artifact version.
- Delivery: `<project>_<platform>_<WxH>_<fps>fps_<lang>_v###.mp4`.

### 3.3 Manifest schema (JSON Schema, draft 2020-12, trimmed to essentials)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "StudioManifest",
  "type": "object",
  "required": ["schema_version", "project", "settings", "sequences", "assets"],
  "properties": {
    "schema_version": {"const": "1.0"},
    "project": {
      "type": "object",
      "required": ["slug", "title", "stage", "created"],
      "properties": {
        "slug": {"type": "string", "pattern": "^[a-z0-9_]+$"},
        "title": {"type": "string"},
        "stage": {"enum": ["brief","treatment","script","style","boards","storyboard","animatic","assets","shots","rough","sound","master","delivery","archived"]},
        "created": {"type": "string", "format": "date-time"},
        "picture_lock": {"type": ["string","null"], "format": "date-time"},
        "budget_usd_cap": {"type": "number"},
        "spent_usd": {"type": "number"}
      }
    },
    "settings": {
      "type": "object",
      "required": ["fps","width","height","colorspace","audio"],
      "properties": {
        "fps": {"type": "number", "enum": [23.976, 24, 25, 29.97, 30, 60]},
        "width": {"type": "integer"}, "height": {"type": "integer"},
        "colorspace": {"enum": ["bt709","srgb","bt2020"]},
        "audio": {"type": "object", "properties": {
          "sample_rate": {"const": 48000},
          "target_lufs": {"type": "number", "default": -16},
          "true_peak_max_db": {"type": "number", "default": -1.5}}}
      }
    },
    "assets": {"type": "object", "additionalProperties": {"$ref": "#/$defs/asset"}},
    "sequences": {"type": "array", "items": {"$ref": "#/$defs/sequence"}}
  },
  "$defs": {
    "asset": {
      "type": "object",
      "required": ["id","type","path","sha256"],
      "properties": {
        "id": {"type": "string"}, "type": {"enum": ["image","video","audio","3d","font","logo","palette","doc"]},
        "path": {"type": "string"}, "sha256": {"type": "string"},
        "approved": {"type": "boolean"}, "license": {"type": "string"},
        "source": {"enum": ["generated","stock","client","captured","procedural"]},
        "gen_ref": {"type": ["string","null"], "description": "cache key if generated"}
      }
    },
    "sequence": {
      "type": "object", "required": ["code","shots"],
      "properties": {"code": {"type": "string"}, "name": {"type": "string"},
        "shots": {"type": "array", "items": {"$ref": "#/$defs/shot"}}}
    },
    "shot": {
      "type": "object",
      "required": ["code","duration_frames","status","spec","tasks"],
      "properties": {
        "code": {"type": "string", "pattern": "^sq\\d{3}_sh\\d{4}$"},
        "duration_frames": {"type": "integer", "minimum": 1},
        "status": {"enum": ["pending","ready","in_progress","needs_review","revise","approved","locked","omitted"]},
        "spec": {"$ref": "#/$defs/shot_spec"},
        "tasks": {"type": "array", "items": {"$ref": "#/$defs/task"}},
        "depends_on": {"type": "array", "items": {"type": "string"}}
      }
    },
    "shot_spec": {
      "type": "object",
      "properties": {
        "description": {"type": "string"},
        "framing": {"enum": ["EWS","WS","MWS","MS","MCU","CU","ECU","graphic"]},
        "camera": {"type": "string"}, "action": {"type": "string"},
        "vo_line_ids": {"type": "array", "items": {"type": "string"}},
        "on_screen_text": {"type": "array", "items": {"type": "string"}, "description": "EXACT strings; QC compares OCR to these"},
        "characters": {"type": "array", "items": {"type": "string"}},
        "transition_in": {"type": "string"}, "transition_out": {"type": "string"},
        "approach": {"enum": ["code_motion","ai_video","blender","stock","still_kenburns","hybrid"]},
        "references": {"type": "array", "items": {"type": "string"}}
      }
    },
    "task": {
      "type": "object", "required": ["type","status","versions"],
      "properties": {
        "type": {"enum": ["bd","sb","gen","mg","3d","comp","snd","edit"]},
        "assignee": {"type": "string"},
        "status": {"enum": ["pending","in_progress","needs_review","revise","approved","failed","blocked"]},
        "attempts": {"type": "integer"}, "max_attempts": {"type": "integer", "default": 3},
        "current_version": {"type": ["string","null"]},
        "versions": {"type": "array", "items": {"$ref": "#/$defs/version"}}
      }
    },
    "version": {
      "type": "object", "required": ["id","path","created","status"],
      "properties": {
        "id": {"type": "string", "pattern": "^v\\d{3}$"},
        "path": {"type": "string"}, "sha256": {"type": "string"},
        "created": {"type": "string", "format": "date-time"},
        "status": {"enum": ["submitted","qc_failed","qc_passed","vision_failed","vision_passed","director_approved","director_rejected","superseded"]},
        "gen": {"type": "object", "properties": {
          "cache_key": {"type": "string"}, "provider": {"type": "string"}, "model": {"type": "string"},
          "prompt": {"type": "string"}, "negative": {"type": "string"}, "seed": {"type": ["integer","null"]},
          "params": {"type": "object"}, "input_hashes": {"type": "array", "items": {"type": "string"}},
          "cost_usd": {"type": "number"}, "latency_s": {"type": "number"}}},
        "qc": {"type": "object", "properties": {"path": {"type": "string"}, "pass": {"type": "boolean"}, "fails": {"type": "array", "items": {"type": "string"}}}},
        "vision": {"type": "object", "properties": {"path": {"type": "string"}, "score": {"type": "number"}, "critical": {"type": "array", "items": {"type": "string"}}}},
        "notes": {"type": "array", "items": {"type": "string"}, "description": "ids of review notes addressed/raised"}
      }
    }
  }
}
```

**Minimal example instance:**

```json
{
  "schema_version": "1.0",
  "project": {"slug":"acme_launch_30s","title":"Acme Launch","stage":"shots","created":"2026-12-09T10:00:00Z","picture_lock":"2026-12-10T16:00:00Z","budget_usd_cap":150,"spent_usd":41.2},
  "settings": {"fps":30,"width":1920,"height":1080,"colorspace":"bt709","audio":{"sample_rate":48000,"target_lufs":-14,"true_peak_max_db":-1.0}},
  "assets": {"logo_main": {"id":"logo_main","type":"logo","path":"02_design/logos/acme.svg","sha256":"…","approved":true,"source":"client"}},
  "sequences": [{"code":"sq010","name":"Hook","shots":[{
    "code":"sq010_sh0010","duration_frames":90,"status":"in_progress",
    "spec":{"description":"Cluttered desk collapses into clean dashboard","framing":"MS","camera":"slow push-in","approach":"ai_video","vo_line_ids":["vo_001"],"on_screen_text":["Work, simplified."],"references":["02_design/styleframes/SF_01_v001.png"]},
    "tasks":[{"type":"gen","assignee":"video-gen-operator","status":"needs_review","attempts":1,"max_attempts":3,"current_version":"v001",
      "versions":[{"id":"v001","path":"06_shots/sq010_sh0010/gen/v001/clip.mp4","created":"2026-12-09T11:20:00Z","status":"qc_passed",
        "gen":{"cache_key":"b3f1…","provider":"example","model":"video-model-x","prompt":"…","seed":123456,"cost_usd":1.2},
        "qc":{"path":"06_shots/sq010_sh0010/gen/v001/qc.json","pass":true,"fails":[]}}]}]}]}]
}
```

### 3.3b Mapping to production-tracker data models (so the manifest can sync to Kitsu/ShotGrid later)

| Our manifest | ShotGrid / Flow PT [E2·V2·2026-12] | Kitsu / CGWire [E2·V2·2026-12] |
|---|---|---|
| `project` | `Project` (every entity has a `project` link) | Project (owns task types, statuses, asset types) |
| `sequences[]` | `Sequence`; Shot links via `sg_sequence` | Episode > Sequence (scenes group shots) |
| `shot` | `Shot` (`code`, `sg_sequence`, `sg_status_list`) | Shot |
| `assets{}` | `Asset` (`sg_asset_type`, `shots` multi-link) | Asset (+ asset instances to cast into shots) |
| `task` | `Task` (`entity` -> Shot/Asset, `step`, `sg_status_list`, `due_date`) | Task = entity x task type; status, assignees, priority |
| `version` | `Version` (`sg_task`, `sg_latest_quicktime`, `filmstrip_image`); PublishedFile has LATEST-by-VERSION_NUMBER | Preview file attached to a task comment; can be entity main preview |
| review `notes[]` | `Note` (`content`, `addressings_to`, replies, attachments; `playlist`) | Comment on task (replies, acknowledgements, attachments) |
| review session | `Playlist` | Playlist (shareable link) |
| status codes | `sg_status_list` short codes (`ip`, `rev`, `fin`, `na`) | task statuses defined at studio level, enabled per project |

Design implications: (1) status lives on the **task**, not the shot (shot status is derived); (2) deletion = retire/omit, never hard-delete (we use `omitted`); (3) versions hang off tasks and are reviewed in playlists - our `review/notes_*.json` mirrors Note/Comment. Not verified: full ShotGrid Playlist/PublishedFile field lists (only partially documented on the page fetched).

### 3.4 Manifest ops: concurrency-safe helper [K - code below UNTESTED sketch]

Parallel subagents must not clobber one JSON file. Rule: **workers never edit `manifest.json`**; they write a `receipt.json` into their version folder. A single `manifest.py ingest` (run by the orchestrator, or via hook) merges receipts under a file lock.

```python
#!/usr/bin/env python3
# tools/manifest.py — atomic, locked manifest updates
import json, os, fcntl, hashlib, sys, tempfile, datetime as dt
from pathlib import Path

MANIFEST = Path("manifest.json")

class Locked:
    def __enter__(self):
        self.f = open(".manifest.lock", "w"); fcntl.flock(self.f, fcntl.LOCK_EX); return self
    def __exit__(self, *a): fcntl.flock(self.f, fcntl.LOCK_UN); self.f.close()

def load(): return json.loads(MANIFEST.read_text())
def save(m):
    fd, tmp = tempfile.mkstemp(dir=".", suffix=".tmp")
    with os.fdopen(fd, "w") as f: json.dump(m, f, indent=2, sort_keys=False)
    os.replace(tmp, MANIFEST)                      # atomic

def sha256(p, buf=1<<20):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(buf), b""): h.update(b)
    return h.hexdigest()

def find_shot(m, code):
    for s in m["sequences"]:
        for sh in s["shots"]:
            if sh["code"] == code: return sh
    raise KeyError(code)

def ingest_receipt(receipt_path):
    r = json.loads(Path(receipt_path).read_text())   # {shot, task, version, path, gen{}, ...}
    with Locked():
        m = load(); sh = find_shot(m, r["shot"])
        t = next(t for t in sh["tasks"] if t["type"] == r["task"])
        v = {"id": r["version"], "path": r["path"], "sha256": sha256(r["path"]),
             "created": dt.datetime.utcnow().isoformat() + "Z", "status": "submitted",
             "gen": r.get("gen", {})}
        t["versions"].append(v); t["attempts"] = t.get("attempts", 0) + 1
        t["current_version"] = r["version"]; t["status"] = "needs_review"
        m["project"]["spent_usd"] = round(m["project"].get("spent_usd", 0) + v["gen"].get("cost_usd", 0), 4)
        save(m)

def next_version(shot_dir, task):
    base = Path(shot_dir) / task
    n = max([int(p.name[1:]) for p in base.glob("v[0-9][0-9][0-9]")] or [0]) + 1
    return f"v{n:03d}"

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "ingest": ingest_receipt(sys.argv[2])
    elif cmd == "next": print(next_version(sys.argv[2], sys.argv[3]))
```

### 3.5 Generation cache (prompt + seed + model hashed) and cost ledger [K - code below UNTESTED sketch]

```python
#!/usr/bin/env python3
# tools/gencache.py — content-addressed cache for AI generations
import json, hashlib, shutil, time
from pathlib import Path
CACHE = Path(".cache/gen")

def cache_key(provider, model, model_version, prompt, negative="", seed=None, params=None, input_hashes=()):
    payload = {"provider": provider, "model": model, "model_version": model_version,
               "prompt": prompt.strip(), "negative": negative.strip(), "seed": seed,
               "params": params or {}, "inputs": sorted(input_hashes)}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

def lookup(key):
    d = CACHE / key[:2] / key
    out = next(iter(d.glob("output.*")), None) if d.exists() else None
    return out

def store(key, request, output_path, cost_usd, latency_s):
    d = CACHE / key[:2] / key; d.mkdir(parents=True, exist_ok=True)
    out = d / ("output" + Path(output_path).suffix)
    shutil.copy2(output_path, out)
    (d / "request.json").write_text(json.dumps(request, indent=2))
    ledger({"ts": time.time(), "key": key, "provider": request.get("provider"),
            "model": request.get("model"), "cost_usd": cost_usd, "latency_s": latency_s, "cache": "miss"})
    return out

def ledger(entry):
    with open("ledger.jsonl", "a") as f: f.write(json.dumps(entry) + "\n")

def generate(request, call_fn, input_hashes=()):
    """call_fn(request)->(output_path,cost_usd). Returns (path,cache_hit)."""
    key = cache_key(request["provider"], request["model"], request.get("model_version", ""),
                    request["prompt"], request.get("negative", ""), request.get("seed"),
                    request.get("params"), input_hashes)
    hit = lookup(key)
    if hit:
        ledger({"ts": time.time(), "key": key, "cost_usd": 0.0, "cache": "hit"}); return hit, True
    t0 = time.time(); out, cost = call_fn(request)
    return store(key, request, out, cost, time.time() - t0), False
```

Caveats: many hosted video models are not bit-deterministic for a given seed and may silently change model versions; the cache therefore stores the *output*, not just the recipe. Pin `model_version` explicitly and record the provider's returned request-id. A cap check (`spent_usd + estimate > budget_usd_cap` -> stop and ask) belongs in `generate()` for production use.

### 3.6 Hooks for automatic discipline (Claude Code `.claude/settings.json`)

Verified semantics [E2·V3·2026-12, https://code.claude.com/docs/en/hooks]: events include `PreToolUse`, `PostToolUse`, `PostToolBatch`, `SubagentStart`, `SubagentStop`, `TaskCreated`, `TaskCompleted`, `Stop`, `SessionStart`, `PreCompact`, `FileChanged` (and many more). Command hooks get JSON on stdin (`session_id`, `cwd`, `hook_event_name`, `tool_name`, `tool_input`, `tool_use_id`; `agent_id`/`agent_type` when inside a subagent; `Stop`/`SubagentStop` add `last_assistant_message`). Exit 0 = ok (stdout parsed only if one JSON object); **exit 2 = blocking error** (PreToolUse: blocks the call, stderr goes to Claude; PostToolUse: tool already ran, stderr shown to Claude; Stop/SubagentStop: prevents stopping); other codes = non-blocking. Structured alternative for PreToolUse: `{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"..."}}`. Matcher: exact tool name or `A|B` list; other characters => JS regex; the optional `if` field uses permission-rule syntax (e.g. `Edit(manifest.json)`). Hooks can also live in subagent/skill frontmatter. [K: the hook scripts below are UNTESTED sketches.]

```json
{
  "hooks": {
    "PreToolUse": [
      {"matcher": "Write|Edit",
       "hooks": [{"type": "command", "if": "Edit(manifest.json)", "command": "python3 tools/guard_manifest.py"},
                 {"type": "command", "if": "Write(manifest.json)", "command": "python3 tools/guard_manifest.py"}]}
    ],
    "PostToolUse": [
      {"matcher": "Bash", "hooks": [{"type": "command", "command": "python3 tools/post_bash_budget_check.py"}]}
    ],
    "SubagentStop": [
      {"hooks": [{"type": "command", "command": "python3 tools/ingest_pending_receipts.py"}]}
    ]
  }
}
```

- `guard_manifest.py`: if the payload has `agent_id` (i.e. a subagent is calling) and the target is `manifest.json`, exit 2 with a message (workers must write `receipt.json` instead).
- `post_bash_budget_check.py`: tail `ledger.jsonl`; warn at 80% of cap, exit 2 above cap.
- `ingest_pending_receipts.py` on `SubagentStop`: merge `receipt.json` files under lock; **exit 0** (exit 2 would keep the subagent running).

---

## 4. Multi-Agent Orchestration

### 4.1 Evidence base: what research and projects say

| Source | Pattern | What worked | What failed / caveat |
|---|---|---|---|
| Anthropic multi-agent research system [E2·V2·2026-12] | Orchestrator-worker, lead Opus + Sonnet subagents, parallel | +90.2% over single agent on internal eval; subagents need objective, output format, tool guidance, boundaries | ~15x tokens; early failures: 50 subagents for simple queries, endless searching, agents distracting each other; poor fit when all agents need shared context or have heavy dependencies |
| FilmAgent (arXiv 2501.12909) [E5·V3·2026-12] | Director/screenwriter/actor/cinematographer agents; Critique-Correct-Verify (script), Debate-Judge (camera) | multi-agent GPT-4o scored 3.98/5 human eval, beat single-agent o1 | work in progress; 15 ideas x 4 aspects, human-rated; 3D virtual space (Unity), not generative video |
| ViMax (arXiv 2606.07649, github.com/HKUDS/ViMax) [E5·V3·2026-12] | plan story+storyboard first; keyframe images per shot (optional first/last frames); independent shots render in parallel; 2 candidate keyframes per shot with a vision model picking one (`num_candidates`); character refs carried across cuts; storyboard review before render; drivable by Claude Code via plugin/MCP | plan-then-render order; candidate selection at the *cheap still* stage, not the video stage | quality depends on providers; repo shows frequent stability fixes; no benchmark in README |
| MovieAgent (arXiv 2503.07314) [E5·V3·2026-12] | director, screenwriter, storyboard artist, location manager; multi-agent CoT planning | hierarchical plan: script -> scenes -> shots | consistency limited by underlying video model |
| MAViS (arXiv 2508.08487) [E5·V3·2026-12] | long-sequence storytelling, multi-agent | staged generation with review | not verified in depth |
| Anim-Director, AesopAgent, DreamFactory | planning / long-video agents | [K] only seen in citations; not fetched | treat as unverified |

**Synthesised lessons (applied below):**
1. Decompose hierarchically (script -> scene -> shot) and keep an explicit *dependency graph* (which shots share characters/locations/props) so you know what can be parallel and what must share references.
2. Consistency is mostly solved by *shared reference assets* (style frames, character sheets, first/last frame images) passed to every shot generation, not by prompt prose alone.
3. Use **best-of-k + judge** only where variance is high (hero shots, faces/hands, text); otherwise generate once and fix by routing.
4. Judges must be a different agent/context from the generator and use an explicit rubric with scores and *critical flags*; otherwise self-congratulation.
5. Debate/critique loops help in *text* stages (script, shot list) where tokens are cheap; in *video* stages cap the loop at 2–3 retries since each costs real money.
6. Do not parallelize things that share mutable state (manifest edits, the same character-sheet creation). Parallelize across *shots* once references are frozen.

### 4.2 Roles, responsibilities and contracts

| Agent | Model tier | Tools | Input contract | Output contract (written to disk) | Returns to director |
|---|---|---|---|---|---|
| **director** (main session) | top | all, Task/subagents | user request, manifest | decisions, manifest status changes, notes | n/a |
| **writer** | top/mid | Read, Write, WebSearch | `brief.md` | `treatment.md`, `script.md`, `vo_script.json` | paths + 5-line summary |
| **art-director** | top (vision) | Read, Write, image-gen tool | treatment, brief | `style_guide.json`, styleframes, boards, character sheets | paths + palette + open risks |
| **storyboarder** | mid (vision) | Read, Write, image-gen | script, boards, style_guide | `shots.json`, panels | shot count, total duration |
| **editor** | cheap/mid | Bash(ffmpeg), Remotion | boards/clips, audio | animatic, rough/fine cuts, `cuts.json` | paths, duration, drift vs spec |
| **motion-designer** | mid | Write (Remotion TSX), Bash | `spec.json`, style_guide, fonts | `06_shots/<shot>/mg/vNNN/clip.mp4`, `receipt.json` | receipt path |
| **video-gen-operator** | cheap/mid | API tools, gencache | `spec.json`, reference images | clip + `receipt.json` (incl. cache key, cost) | receipt path |
| **blender-artist** | mid | Bash(blender -b), Python | spec, models | frames/clip + receipt | receipt, render time |
| **sound-designer** | mid | TTS/music/SFX tools, ffmpeg | vo_script, cuts.json, picture | stems, `mix_vNNN.wav`, `loudness.json` | LUFS/TP, issues |
| **qa-reviewer** | top vision for creative; cheap for tech | Bash(ffmpeg), Read (images) | version path + rubric | `qc.json`, `vision_review.json` | verdict + fix list |

**Handoff format (every delegation message), template:**

```
TASK: <one sentence objective>
SHOT/ASSET: sq010_sh0010  TASK TYPE: gen  VERSION TO CREATE: v002
INPUTS (read these, do not search elsewhere):
  - 06_shots/sq010_sh0010/spec.json
  - 02_design/style_guide.json
  - 02_design/styleframes/SF_01_v001.png (reference image)
  - review/notes_rough_v001.json  (notes n7, n9 apply to this shot)
OUTPUT (write exactly these):
  - 06_shots/sq010_sh0010/gen/v002/clip.mp4
  - 06_shots/sq010_sh0010/gen/v002/receipt.json  (schema: tools/receipt.schema.json)
CONSTRAINTS: duration exactly 90 frames @30fps; 1920x1080; no on-screen text generated by the model (text is added in comp); max 1 generation call (budget $1.50).
DONE WHEN: receipt written and `python3 tools/qc/qc.py <clip> --profile shot` exits 0.
RETURN: path of receipt.json and <=5 lines. Do NOT paste frames or logs.
```

**Receipt schema (what workers return/write):**

```json
{"shot":"sq010_sh0010","task":"gen","version":"v002","path":"...clip.mp4",
 "gen":{"cache_key":"…","provider":"…","model":"…","seed":123,"prompt":"…","cost_usd":1.2},
 "self_check":{"duration_ok":true,"notes":"hands slightly soft at 2.1s"},
 "status":"submitted"}
```

### 4.3 Claude Code mechanics (subagents, skills, hooks)

- **Subagents** are Markdown files with YAML frontmatter in `.claude/agents/` (project) or `~/.claude/agents/` (user) [E2·V3·2026-12, https://code.claude.com/docs/en/sub-agents]. Only `name` and `description` are required. Other fields: `tools`, `disallowedTools`, `model`, `permissionMode`, `maxTurns`, `skills` (full content preloaded), `mcpServers`, `hooks`, `memory`, `background`, `omitClaudeMd`, `effort` (`low..max`), `isolation: worktree`, `color`, `autoCompactWindow`. Unknown fields are ignored silently (typos fail quietly - lint them).
- **Model:** `sonnet|opus|haiku|fable|<full id>|inherit`. If omitted the subagent uses the *parent conversation's* model. Precedence: per-call `model` param (aliases) > definition `model` > `CLAUDE_CODE_SUBAGENT_MODEL` env > parent; `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` overrides the first two. => set `model:` explicitly in every agent file; mechanical workers `haiku`/`sonnet`, judges/writers `opus`.
- **Isolation/parallelism:** each subagent has a fresh context (no history, no previously read files; gets its system prompt + task message + CLAUDE.md unless `omitClaudeMd`); only the final summary returns - the main anti-bloat mechanism. >=20 can run concurrently by default (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`), nesting depth defaults to 3 (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`; 1 disables). Custom subagents spawned from the main conversation run in the background by default. We still cap our own fan-out at 6-10 for API rate limits and reviewability. Use `isolation: worktree` only for code-editing agents (Remotion/Blender scripts), not media.
- **Skills** (`.claude/skills/<name>/SKILL.md`) [E2·V3·2026-12, https://code.claude.com/docs/en/skills]: frontmatter `name`, `description` (+`when_to_use`, combined cap 1,536 chars in the listing), `disable-model-invocation`, `allowed-tools`, `context: fork` + `agent`, `model`, `hooks`, `paths`. Progressive disclosure: only name+description are always in context; body loads on invocation; `scripts/` execute without entering context; keep SKILL.md < 500 lines, put the rubric in `reference.md` and scripts in `scripts/` (reference via `${CLAUDE_SKILL_DIR}`). Use `disable-model-invocation: true` for side-effecting skills (delivery/archive). Our `qc-technical` skill = `scripts/qc.py` + remediation table; `vision-review` = rubric + `scripts/contact_sheet.py`.
- **Hooks** enforce rules deterministically (see 3.6) instead of hoping the model remembers.

**Example `.claude/agents/video-gen-operator.md`:**

```markdown
---
name: video-gen-operator
description: Generates ONE shot version via the AI video API from a frozen shot spec. Use for each shot in the gen task; never for planning or review.
tools: Read, Write, Bash
model: haiku
maxTurns: 12
---
You generate a single shot version. Follow the handoff exactly.
1. Read spec.json, style_guide.json and the listed reference images. Nothing else.
2. Build the request; call `python tools/gencache.py generate ...` (never call the provider directly: the cache and cost ledger are mandatory).
3. Verify with `python3 tools/qc/qc.py <clip> --profile shot`. If it fails on a technical gate, fix by re-encode/trim (ffmpeg) when possible; do not re-generate more than once.
4. Write receipt.json. Return ONLY: receipt path + <=5 lines. Never edit manifest.json.
```

**Example `.claude/agents/qa-reviewer.md`:**

```markdown
---
name: qa-reviewer
description: Independent creative QA. Reviews contact sheets/frames of a shot version or cut against the vision rubric and returns structured JSON. Never generates or fixes media.
tools: Read, Write, Bash
model: opus
maxTurns: 10
---
You are a strict, skeptical reviewer. You did not make this work.
Use skill `vision-review`. Inputs: version path, spec.json, style_guide.json, rubric.
Write vision_review.json (schema in the skill). Scores are integers 1–5; any critical flag means FAIL regardless of score.
Return: verdict (PASS/FAIL), average score, critical flags, and fix routing in <=8 lines.
```

### 4.4 Parallelization map

| Stage | Parallel? | Unit | Notes |
|---|---|---|---|
| Treatment/script | No | whole | single author, then critique pass |
| Style frames | Yes (3–4 options) | frame | human picks |
| Character/prop sheets | Yes | asset | freeze before shots |
| Storyboard panels | Yes | shot | after shot list is fixed |
| Animatic | No | whole | editor assembles |
| Shot production | **Yes** | shot | after refs/style frozen; respect `depends_on` |
| Vision review | **Yes** | shot version | independent fresh contexts |
| Rough assembly, mix | No | whole | |
| Delivery transcodes | Yes | platform | ffmpeg processes |

### 4.5 Evaluator-optimizer loop (per shot)

```
repeat (attempt = 1..max_attempts=3):
    version = worker.produce(shot, notes_so_far)          # cheap/mid model
    tech = qc.py --profile shot                           # deterministic, $0
    if tech.fail: route=tech_fix (re-encode/trim) or regenerate; continue
    review = qa-reviewer(version)                         # vision rubric
    if review.pass: mark qc_passed/vision_passed; break
    route = review.fix_route  # prompt_edit | ref_swap | comp_fix | text_overlay_fix | reframe | regenerate | rewrite_spec
    notes_so_far += review.fixes
if not passed: escalate -> director decides: rewrite spec, switch approach (ai_video->code_motion), or human
```

Routing table (vision finding -> action):

| Finding | Typical route | Cheaper alternative |
|---|---|---|
| Garbled/misspelled text in AI frame | Remove text from generation; add via Remotion/comp | never re-roll for text |
| Hand/face artifact in <1s | trim, speed-ramp, cover with cut or overlay | best-of-k only for hero shots |
| Off-model character | swap reference image set, lower creative strength | regenerate with seed-locked ref |
| Flicker/temporal shimmer | deflicker filter, frame interpolation, lower motion param | |
| Color mismatch between shots | grade in comp (ffmpeg `eq`/`colorbalance`/LUT) | |
| Composition cropped / safe-area violation | reframe via scale/crop in comp | |
| Wrong pacing | editor trims (no regeneration) | |

### 4.6 Context-bloat and cost controls

- Frames are never inlined by the director; the reviewer sees contact sheets (6.2). A 1080p image costs on the order of 1.5–2k tokens; a 4x4 sheet at ~2000 px width is far cheaper than 16 separate frames and often sufficient for composition/continuity; use full frames only to zoom on suspect timecodes.
- Logs go to files; return only counts and the first N failures.
- Use `model: haiku`-class agents for ffmpeg wrangling, receipts, caption formatting, manifest ingest; use top model for writer, art director, creative judge, director.
- Prompt-cache stable prefixes (style guide, rubric) where the API allows; keep rubric text identical across calls.
- Hard stops: max attempts, max concurrent agents, budget cap in `generate()`.

---

## 5. Automated Technical QC

### 5.1 Check catalog (spec, tool, threshold)

| Check | Tool | Default threshold (override per profile) | Blocking |
|---|---|---|---|
| Container/codec/profile/pix_fmt | ffprobe | per delivery profile (H.264 High yuv420p; ProRes 422 HQ for master) | yes |
| Resolution & SAR | ffprobe | exact WxH, SAR 1:1 | yes |
| Frame rate (constant) | ffprobe `r_frame_rate` vs `avg_frame_rate` | equals manifest fps; CFR | yes |
| Duration | ffprobe | within +/-1 frame of spec (shots), +/-0.1 s (masters) | yes |
| Color tags | ffprobe `color_space/primaries/transfer/range` | bt709/bt709/bt709, tv range | yes (tag if missing) |
| Audio channels/sample rate/codec | ffprobe | stereo (or 5.1), 48 kHz, AAC-LC/PCM | yes |
| Integrated loudness | `ebur128` / `loudnorm` print_format=json | profile: web -14 +/-1 LUFS; broadcast EBU R128 -23 +/-0.5 LU; Netflix near-field dialogue-gated -27 +/-2 (see §2.1 [K]) | yes |
| True peak | ebur128 `peak=true` | <= -1.0 dBTP (web), <= -2.0 (conservative Netflix) | yes |
| Loudness range | ebur128 | LRA <= 15–20 LU (informational) | warn |
| Black frames | `blackdetect` | any black > 0.1 s not in spec (start/end fade allowed by shot list) | yes |
| Frozen frames | `freezedetect` | freeze > 0.5 s outside animatic/hold shots | warn/yes |
| Silence gaps | `silencedetect` | gap > 1.0 s at -50 dB inside program | warn |
| Audio clipping | `astats` (Peak_level, Flat_factor) | peak 0 dBFS or flat_factor > 0 | yes |
| Letterbox/pillarbox | `cropdetect` | detected crop equals full frame (or intended) | yes |
| Flicker (temporal luma jitter) | `signalstats` YAVG diff, or tmix variance | frame-to-frame |YAVG delta| spikes | warn |
| Photosensitivity/flash | `qc.py` whole-frame luma heuristic [T]; compliance = Harding FPA (commercial) or EA IRIS (BSD-3, not a certifier) | >3 flashes in any 1 s (BT.1702: >= 20 cd/m2 swing, darker < 160 cd/m2, area > 25%, saturated red also harmful) | yes |
| Scene cuts | `select='gt(scene,0.4)'` | cut list vs `cuts.json` | warn |
| Reference quality | VMAF/SSIM/PSNR vs master | VMAF >= 93 vs mezzanine for delivery encodes | warn |
| Safe areas/text | vision review | see §6 | yes |
| Captions | file lint | SRT/VTT parse, no overlaps, <=42 chars/line, <=2 lines, CPS <= 20 | yes |

### 5.2 Raw ffmpeg/ffprobe commands

`[T·V2·ffmpeg6.1.1]` tested on fixtures: ffprobe JSON, black/freeze/silence chain, ebur128, loudnorm JSON (clean fixture: input_i -14.62, input_tp -14.00), astats, cropdetect (1920:800:0:140 on the letterbox fixture), signalstats via `movie=` lavfi, scene select, drawtext+tile contact sheet. **Not tested [K]:** the libvmaf command (no libvmaf in this build) and the `h264_metadata` bitstream-filter colour tagging.

```bash
# Stream/format facts as JSON
ffprobe -v error -show_format -show_streams -of json in.mp4 > probe.json

# Frame-accurate count & CFR check (counts decoded frames)
ffprobe -v error -count_frames -select_streams v:0 \
  -show_entries stream=nb_read_frames,r_frame_rate,avg_frame_rate,color_space,color_primaries,color_transfer,color_range,pix_fmt \
  -of json in.mp4

# Black / freeze / silence (all in one decode pass; stderr carries the logs)
ffmpeg -hide_banner -nostats -i in.mp4 \
  -vf "blackdetect=d=0.1:pix_th=0.10,freezedetect=n=-60dB:d=0.5" \
  -af "silencedetect=n=-50dB:d=1.0" -f null - 2>&1 | grep -E "black_|freeze_|silence_"

# Loudness: EBU R128 summary (integrated, LRA, true peak)
ffmpeg -hide_banner -nostats -i in.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -n 14

# Loudnorm measurement pass as JSON (also gives the numbers for a 2-pass normalize)
ffmpeg -hide_banner -i in.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1

# Audio clipping stats
ffmpeg -hide_banner -i in.mp4 -af astats=metadata=1:reset=0 -f null - 2>&1 | grep -E "Peak level dB|Flat factor|Number of Infs"

# Letterbox detection (sample 1 frame in 25)
ffmpeg -hide_banner -i in.mp4 -vf "select='not(mod(n,25))',cropdetect=limit=24:round=2:reset=0" -f null - 2>&1 | grep crop= | tail -3

# Per-frame luma stats for flicker/flash analysis
ffprobe -v error -f lavfi -i "movie=in.mp4,signalstats" \
  -show_entries frame=pts_time:frame_tags=lavfi.signalstats.YAVG,lavfi.signalstats.YMIN,lavfi.signalstats.YMAX -of csv=p=0

# Scene cuts with timecodes
ffmpeg -hide_banner -i in.mp4 -vf "select='gt(scene,0.35)',showinfo" -an -f null - 2>&1 | grep -o "pts_time:[0-9.]*"

# VMAF (needs libvmaf build): distorted first, reference second; scale/fps must match
ffmpeg -i delivery.mp4 -i master.mov -lavfi \
  "[0:v]scale=1920:1080:flags=bicubic,fps=30[d];[1:v]scale=1920:1080:flags=bicubic,fps=30[r];[d][r]libvmaf=log_fmt=json:log_path=vmaf.json:n_threads=4" \
  -f null -

# Tag missing color metadata without re-encoding the video
ffmpeg -i in.mp4 -c copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0 out.mp4
```

Notes: `freezedetect`'s `n` is a noise tolerance (dB or ratio); `blackdetect` `pix_th` is the pixel black threshold and `pic_th` (default 0.98) the picture ratio. Ensure a `libvmaf`-enabled ffmpeg (`ffmpeg -filters | grep vmaf`).

### 5.3 `qc.py` - TESTED implementation `[T·V2·ffmpeg6.1.1]`

Code lives in `video-studio/tools/qc/qc.py` (single file, stdlib only). Do not copy it here; read it. Contract: `python3 qc.py FILE --profile web_16x9 [--spec-duration S] [--out qc.json] [--report] [--no-flash]`; exit 0 pass / 1 hard fail / 2 tool error; JSON has `checks[]` (`name,status,value,expected,detail`), `fails`, `warns`, `timeline[]` (timecoded events: black, freeze, silence, flash_transition, luma_spike) that feed the vision reviewer. Profiles: `shot`, `master`, `web_16x9`, `web_9x16`, `strict_broadcast` (EBU R128 -23 +/-0.5, 25 fps).

**Test results (ffmpeg 6.1.1-3ubuntu5; `python3 tools/qc/tests/run_tests.py`, ~2 min):**

| Fixture (defect injected) | Result | What fired |
|---|---|---|
| clean (1080p30, yuv420p, bt709 tags, -14.6 LUFS) | PASS, 0 warns | nothing |
| black_gap (1 s black at t=2) | FAIL | `black_frames` t=2.0 dur=1.0 (+ `frozen_frames` warn: black is also static) |
| freeze (frozen 2.0 s+) | PASS + WARN | `frozen_frames` start=2.0 (warn by design: holds can be intentional) |
| silence_gap (2.5 s digital silence at t=2) | PASS + WARN | `silence_gaps` start=2.0 dur=2.5 |
| loud_clip (+30 dB limited) | FAIL | `integrated_lufs` -0.5, `true_peak_dbtp` +0.2, `audio_clipping` |
| wrong_pixfmt_untagged (yuv444p, no tags) | FAIL | `pix_fmt`, `color_tags` (+ `color_range` warn) |
| strobe (8 Hz full-frame, t=2-4) | FAIL | `flash_heuristic`=8; every transition timestamp within 2-4 s |
| odd_res_25fps (1280x720@25) | FAIL | `resolution`, `fps` |
| letterboxed (140 px bars baked in) | FAIL | `letterbox` crop=1920:800:0:140 |
| multicut (5 scenes) | PASS + WARN | static scenes flagged `frozen_frames` (expected) |

**Parsing facts learned by running it (fixes vs. the untested first draft):**
- freezedetect logs `lavfi.freezedetect.freeze_start: 2` / `freeze_duration:` / `freeze_end:`; a freeze running to EOF may have no duration - handled.
- silencedetect needs `n=-50dB:d=0.5`; silence to EOF has a start but no end line - handled.
- ebur128 `Summary:` block: `I:` (LUFS), `LRA:`, and the **last** `Peak:` is true peak (dBFS) - parse only after the `Summary:` marker.
- `signalstats` YAVG via `scale=160:-2,signalstats,metadata=mode=print:file=-` is faster and avoids the `movie=` path-escaping trap of the lavfi form.
- Synthetic low-motion test patterns count as "frozen" at n=-60dB; real footage has noise. Fixture needed `noise=alls=14:allf=t` on moving segments.
- A SAR != 1:1 appears whenever you scale+pad letterbox in ffmpeg; `qc.py` checks SAR separately (add `setsar=1`).
- libvmaf is **not** compiled into this ffmpeg build; the VMAF command in 5.2 is untested [K].

**Flash analysis limits:** `qc.py` implements a *heuristic* approximation of the general-flash rule on whole-frame mean luma (swing >= 10% relative luminance, darker state < 0.8, >3 flashes in any 1 s). It lacks the 25% area test, red-flash test, pattern test and the real cd/m2 display model of BT.1702 (verified thresholds in C-15-013/014). It is a triage gate only. For compliance use Harding FPA (commercial; the standard for UK/broadcast) - PEAT is free but Windows-only, old and expressly not licensed for TV/film/games; EA IRIS (BSD-3, C++; flash+red+pattern; explicitly "not intended to certify") is the open-source option to wrap in CI if a Windows/Linux build is acceptable [E2·V3·2026-12].

### 5.4 Self-test fixtures `[T·V2·ffmpeg6.1.1]`

`tools/qc/tests/make_fixtures.sh OUTDIR` builds all fixtures above with ffmpeg lavfi sources only (no external assets); `tools/qc/tests/run_tests.py` generates them in a temp dir, runs `qc.py` on each, and asserts the exact fail/warn set plus timecode locations. Gotcha: put **all** `-i` inputs before `-map` options (ffmpeg rejects interleaved `-map`/`-i`). Re-run the suite whenever ffmpeg is upgraded (log formats are not a stable API).

### 5.5 AI-artifact detection (deterministic proxies)

True AI-artifact detection is a *vision* task (section 6), but deterministic signals help triage which timecodes to look at:

- **Temporal flicker/shimmer:** high-frequency frame-to-frame difference not explained by motion. Compute mean abs diff of consecutive frames (`tblend=all_mode=difference,signalstats`) and flag windows where the metric oscillates (sign changes of the second difference).
- **Morphing/identity drift:** CLIP/face-embedding similarity between frame at t and t+1s of the same shot (open-source models; optional dependency). Flag when similarity drops below a threshold inside a shot without a cut.
- **Text corruption:** OCR (Tesseract/EasyOCR) of frames where `on_screen_text` is expected; compare with exact strings by normalized edit distance (<= 0.1). Any OCR text present where none is expected = "unwanted text".
- **Duplicate/loop frames:** `mpdecimate` or hash of consecutive frames; repeated long runs indicate a stuck generation.
- **Over-smooth/low-detail:** variance of Laplacian per frame (OpenCV) vs. shot median.
- **Aspect/edge artifacts:** `cropdetect` finds baked-in black bars/gradients from generators.

Frame extraction/scene-cut helpers are implemented and tested in `tools/qc/contact_sheet.py` (`detect_cuts`, `grab`, `plan_times`). The artifact heuristics above (OCR diff, embedding drift, Laplacian variance) are [K] and not implemented yet.

---

## 6. Creative / Vision QC

### 6.1 Principles

- The reviewer is a **separate agent with a fresh context**, given the *spec* (what was supposed to be there), the *style guide*, reference images and the *frames*. It judges deviations from intent, not taste in the abstract.
- Output is **structured JSON with integer scores, critical flags, timecoded findings and a fix route** so the orchestrator can act without reading prose.
- LLM judges are biased toward leniency and sometimes miss fine text/hand errors in downscaled images; mitigate with (a) a skeptical system prompt, (b) zoomed crops of suspect regions at native resolution, (c) deterministic OCR cross-check for text, (d) calibration set: a handful of known-bad frames the judge must catch (run weekly; if recall < 80% the rubric needs tuning), (e) pairwise comparison when choosing best-of-k (ask "A or B?" rather than absolute scores).

### 6.2 Frame selection, contact sheets, filmstrips

- Extract **frame before and after every cut** (±1–2 frames) to check transitions and continuity, plus **every N seconds** (N=1 for shots < 10 s, 2 for longer cuts), plus **first and last frame of each shot** (hold frames, text legibility, end-state), plus any timecode flagged by `qc.json.timeline`.
- Build a **contact sheet** (tile) with burned-in timecodes; one sheet per shot for shot review, one per ~12 shots (or per 30 s) for cut review.

**Tested tool** `[T·V2·ffmpeg6.1.1]`: `tools/qc/contact_sheet.py`

```bash
python3 contact_sheet.py sheet  cut.mp4 out/ --every 2 --cols 3 --rows 4 --width 1536   # cuts + every 2 s; sheet_01.jpg...; index.json maps cell -> timecode
python3 contact_sheet.py pairs  cut.mp4 out/                                             # per cut: last frame OUT | first frame IN
python3 contact_sheet.py shots  cut.mp4 out/ --cuts-json cuts.json                       # per shot: FIRST | MID | LAST (use animatic cuts.json when available)
python3 contact_sheet.py crop   cut.mp4 out/ --crop-at 2.1 --crop 800:300:640:360        # native-res zoom for hands/text/logos
```

Observed on the 5-scene fixture (`--threshold 0.35`): all 4 cuts detected at 02:00/04:00/06:00/08:00 with 0 false positives; the output sheet (1536x576 for 6 cells) shows burned-in `HH:MM:SS:FF` top-left and a `start/CUT/end/t=Ns` tag bottom-right per cell, and the pairs image shows OUT (01:29) and IN (02:00) side by side. Practical notes: scene-score thresholds of 0.3-0.4 suit hard cuts; dissolves/whip-pans need a lower threshold or the editor's `cuts.json` (prefer the EDL - it is exact); at 1536 px / 3 columns each cell is 512 px, enough for composition, colour, large type; small text and hands need the `crop` mode. PySceneDetect was not installed here; ffmpeg's `select=gt(scene,x)` was sufficient.

Token budget heuristic: reviewer gets (1) one contact sheet (<= 16 frames) per call, (2) up to 3 full-res zooms. A 30 s piece = ~2–4 sheets. For a 3-minute film, review per-sequence then run a final "whole film" thumbnail sheet for rhythm/color arc.

### 6.3 The vision rubric (prompt)

Use as the body of the `vision-review` skill. Keep it byte-identical between calls (prompt caching) and put variable shot data after it.

```text
SYSTEM
You are a senior QC reviewer at a motion-design/animation studio. You did NOT make this work. Your job is to find problems a client or broadcaster would reject. Be specific, skeptical, and brief. Never praise filler. If you cannot see something clearly, say "unverifiable" and request a zoom crop instead of guessing.

INPUT YOU WILL RECEIVE
- SPEC: shot spec JSON (description, framing, on_screen_text EXACT strings, characters, duration, approach).
- STYLE: style_guide.json (palette hex, type, motion rules, negative list).
- REFS: reference images (style frames, character sheets).
- SHEET: contact sheet(s) with burned-in timecodes (hh:mm:ss.ms) and optional zoom crops.
- TECH: qc.json warnings (timecodes of black/freeze/spikes) if any.

SCORE EACH CATEGORY 1-5 (5 = broadcast-ready, 3 = acceptable with notes, 1 = reject):
1 composition      framing matches spec; subject placement; balance; safe areas (title safe 90%, action safe 93%); nothing awkwardly cropped
2 legibility       on-screen text readable at 360p mobile size; contrast >= 4.5:1; min text height ~4% of frame; dwell time adequate; no overlap with UI/safe-area zones
3 text_accuracy    every on-screen string equals SPEC.on_screen_text EXACTLY (spelling, case, punctuation); no extra gibberish text/logos anywhere in frame
4 on_model         characters/products/logos match REFS (face, proportions, colors, costume, logo geometry); no identity drift across the shot
5 continuity       lighting, palette, props, screen direction, time-of-day, and character state consistent with adjacent shots; transitions clean
6 style_adherence  palette within STYLE; lighting/texture/type consistent; motion language (easing, speed) matches
7 artifacts        anatomical errors (hands, fingers, teeth, eyes), warped geometry, melting/morphing, texture swimming, duplicated objects, floating/disconnected parts, impossible physics, watermark remnants, jitter/flicker visible between frames
8 motion_pacing    timing reads clearly; no dead air; no rushed beats; ease curves natural; hold/dwell matches VO beat (if VO provided)
9 brand_safety     nothing offensive, unintended symbols, competitor marks, real-person likeness, or unlicensed look-alikes

CRITICAL FLAGS (any one => verdict FAIL regardless of scores):
 TEXT_ERROR, WRONG_LOGO, DEFORMED_ANATOMY_FOCAL, OFF_MODEL_PRIMARY, UNWANTED_TEXT_OR_WATERMARK, SAFE_AREA_VIOLATION_TEXT, BRAND_SAFETY, CONTINUITY_BREAK_MAJOR, GLITCH_FRAME

DECISION RULE
 PASS    : no critical flags AND mean >= 4.0 AND no category < 3
 REVISE  : no critical flags AND (mean >= 3.0) AND fixable by the routes below
 FAIL    : any critical flag OR mean < 3.0 OR any category = 1

FIX ROUTES (choose one per finding):
 prompt_edit | swap_references | regenerate_seed | overlay_text_in_comp | reframe_crop | trim_or_cover_with_cut | grade_in_comp | deflicker | speed_ramp | rewrite_spec | change_approach | human_needed

OUTPUT: JSON ONLY, matching:
{
 "shot": "<code>", "version": "<vNNN>", "verdict": "PASS|REVISE|FAIL",
 "scores": {"composition":n,"legibility":n,"text_accuracy":n,"on_model":n,"continuity":n,"style_adherence":n,"artifacts":n,"motion_pacing":n,"brand_safety":n},
 "mean": n.n, "critical": ["FLAG", ...],
 "findings": [
   {"id":"f1","tc_in":"00:00:02.100","tc_out":"00:00:02.800","category":"artifacts","severity":"critical|major|minor",
    "what":"left hand has 6 fingers while gripping mug","evidence":"sheet cell r2c3 + zoom_t2.1.png",
    "fix_route":"trim_or_cover_with_cut","fix":"cut away at 2.0s or overlay UI element covering hand","confidence":0.8}
 ],
 "unverifiable": ["need zoom on logo at 00:00:05.0"],
 "summary": "<=2 sentences"
}
Rules: cite timecodes from the burned-in stamps, never guess. At most 8 findings, most severe first. Do not suggest changes that contradict SPEC or STYLE.
```

### 6.4 Python glue: build the review call and route fixes [K - code below UNTESTED sketch]

```python
# tools/vision_review.py — builds inputs, calls reviewer (via Claude Code subagent or API), routes fixes
import json, subprocess
from pathlib import Path
from frames import cut_times, sample_times

def build_sheet(clip, out="sheet.jpg", every=1, cols=4, rows=4):
    vf = (f"fps=1/{every},scale=512:-1,drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=18:"
          f"fontcolor=white:box=1:boxcolor=black@0.6,tile={cols}x{rows}")
    subprocess.run(["ffmpeg","-y","-v","error","-i",clip,"-vf",vf,"-frames:v","1","-q:v","3",out], check=True)
    return out

ROUTE_TO_ACTION = {
  "overlay_text_in_comp": ("motion-designer", "mg"),
  "reframe_crop": ("editor", "comp"), "grade_in_comp": ("editor", "comp"),
  "trim_or_cover_with_cut": ("editor", "edit"), "speed_ramp": ("editor", "edit"), "deflicker": ("editor", "comp"),
  "prompt_edit": ("video-gen-operator", "gen"), "swap_references": ("video-gen-operator", "gen"),
  "regenerate_seed": ("video-gen-operator", "gen"), "rewrite_spec": ("storyboarder", "sb"),
  "change_approach": ("director", None), "human_needed": ("director", None),
}

def decide(review, attempts, max_attempts=3):
    if review["verdict"] == "PASS": return {"next":"approve"}
    if attempts >= max_attempts: return {"next":"escalate_to_director","reason":"max attempts"}
    # Cheapest fix first: non-regenerating routes beat regenerating ones
    order = ["overlay_text_in_comp","trim_or_cover_with_cut","reframe_crop","grade_in_comp","deflicker","speed_ramp",
             "prompt_edit","swap_references","regenerate_seed","rewrite_spec","change_approach","human_needed"]
    fixes = sorted(review["findings"], key=lambda f: order.index(f["fix_route"]))
    return {"next":"fix", "tasks":[{"agent":ROUTE_TO_ACTION[f["fix_route"]][0], "route":f["fix_route"], "finding":f["id"],
                                    "tc":f["tc_in"], "instruction":f["fix"]} for f in fixes]}
```

### 6.5 Review cadence by stage (what the creative QC looks at)

| Stage | Reviewer sees | Rubric emphasis |
|---|---|---|
| Style frames | the 2–4 stills vs brief | style_adherence, legibility, brand_safety (+ human gate) |
| Boards/storyboard | sheet of all panels in order | composition, continuity (screen direction), pacing of visual story, VO mapping |
| Animatic | whole film sheet + VO transcript with timings | motion_pacing, legibility dwell time, story clarity |
| Shot versions | per-shot sheet (+zooms) | artifacts, on_model, text_accuracy, composition |
| Rough cut | per-sequence sheet + cut frames | continuity, transitions, color match, pacing |
| Final | full-res spot checks at every cut + every 2 s + title cards | everything + technical QC pass |

---

## 6B. The Director's Frame-by-Frame Review Procedure

### 6B.1 Passes (do separate passes; never review everything at once)

**Animatic review (story and time):**
1. *Cold read, no sound:* does the sequence of boards communicate the story? (Contact sheet in order.)
2. *With temp VO:* timing of each beat vs line; hold lengths; any shot < 0.75 s that cannot be read; any shot > 6 s without change (unless intentional).
3. *Text pass:* every text card readable at mobile scale; read time ≈ 0.3 s/word + 0.5 s.
4. *Continuity pass:* screen direction, eyelines, matching props/colors.
5. *Gate:* approve = picture lock; record `picture_lock` in manifest and freeze durations.

**Rough cut review (motion and assembly):**
1. Whole-film at 1x for feel, notes only for "what's wrong" in the first run.
2. Cut-by-cut: view frame -2, -1, 0, +1, +2 around each cut (frame extraction); check jump cuts, flash frames, match cuts, audio J/L cuts.
3. Motion pass: easing, overshoot, unintended speed changes, jitter, text slides leaving safe areas.
4. Cross-shot color/lighting match.
5. Technical dashboard: run `qc.py --profile shot` on each shot and on the assembly.

**Final review (polish and compliance):**
1. Full technical QC (section 5) on the master -> must be all green.
2. Visual spot-check: first frame, last frame, every cut, every title/logo, every 2 s.
3. Audio: listen through; loudness numbers; transitions between music cues; VO clarity versus music (ducking 8–12 dB); no clicks at edit points.
4. Text proof: every string against the approved script/brief (OCR diff).
5. Captions: sync within ±2 frames, no overlaps, reading speed.
6. Deliverable files: open them as a user would (right aspect, correct thumbnail, metadata).

### 6B.2 Timecode notes format

JSON for machines (`review/notes_rough_v001.json`) with a Markdown render for humans.

```json
{
  "reviewed": "07_edit/rough_v001.mp4", "stage": "rough", "reviewer": "director", "date": "2026-12-09",
  "fps": 30,
  "notes": [
    {"id": "n001", "tc": "00:00:04:12", "tc_out": "00:00:05:00", "shot": "sq010_sh0030",
     "category": "motion", "severity": "major",
     "note": "Title overshoots and clips at right safe margin before settling.",
     "fix": "Reduce overshoot to 2%, ease-out-cubic 14f.",
     "owner": "motion-designer", "status": "open", "blocking": true},
    {"id": "n002", "tc": "00:00:12:00", "shot": "sq020_sh0010", "category": "continuity", "severity": "minor",
     "note": "Mug is on left here, right in previous shot.", "fix": "flip comp or reorder", "owner": "editor",
     "status": "open", "blocking": false}
  ]
}
```

Conventions: `tc` is `HH:MM:SS:FF` against the *reviewed file's* timeline (record the file + fps so it is unambiguous); `category` in {story, pacing, composition, motion, text, color, continuity, audio, artifact, tech, brand}; `severity` in {blocker, major, minor, nit}; one note = one actionable change. Notes without a fix owner are invalid.

### 6B.3 Notes -> tasks -> versions [K - code below UNTESTED sketch]

```python
# tools/notes_to_tasks.py — convert director notes into manifest tasks (orchestrator runs this)
import json, re
from manifest import Locked, load, save, find_shot

def tc_to_frames(tc, fps):
    h, m, s, f = map(int, re.split(r"[:;]", tc)); return ((h*60+m)*60+s)*fps + f

def apply_notes(notes_path):
    N = json.load(open(notes_path)); fps = N["fps"]
    with Locked():
        m = load(); created = []
        for n in N["notes"]:
            if n["status"] != "open": continue
            sh = find_shot(m, n["shot"])
            ttype = {"motion":"mg","text":"mg","color":"comp","continuity":"edit","pacing":"edit",
                     "artifact":"gen","composition":"comp","audio":"snd"}.get(n["category"], "edit")
            t = next((t for t in sh["tasks"] if t["type"] == ttype), None)
            if t is None:
                t = {"type":ttype,"status":"pending","versions":[],"attempts":0,"max_attempts":3}; sh["tasks"].append(t)
            t["status"] = "revise"; t.setdefault("notes", []).append(n["id"])
            sh["status"] = "revise"; created.append((n["shot"], ttype, n["id"]))
        save(m)
    return created
```

Rules: (1) A revised shot gets a **new version** (v00N+1), never an overwrite; (2) Only the director closes notes (`status: closed`) after seeing the new version; (3) Blocking notes prevent advancing the stage gate; (4) Re-review only the changed shots plus their immediate neighbours (cut points) — a "delta review" to save tokens; (5) Cap review rounds (2 per stage by default, matching agency practice of two revision rounds); a third requires explicit scope change.

### 6B.4 Stage-gate checklist (copy into `CLAUDE.md` and the director skill)

```text
GATE 0 BRIEF           [ ] audience/platform/duration/tone/CTA/must/must-not/budget/deadline  [ ] human approved
GATE 1 SCRIPT          [ ] VO wpm 130–170  [ ] every claim sourced or generic  [ ] durations sum to target ±5%
GATE 2 STYLE           [ ] 2–4 style frames incl. hardest frame  [ ] style_guide.json (hex, fonts, motion rules, negatives)
                       [ ] vision rubric >=4.0  [ ] human approved look
GATE 3 BOARDS+ANIMATIC [ ] all VO lines mapped to shots  [ ] min shot >=0.75s  [ ] text read-time ok
                       [ ] director animatic review passed  [ ] human approved -> PICTURE LOCK (manifest.picture_lock set)
GATE 4 ASSETS          [ ] character sheets/logos/fonts approved & hashed  [ ] licenses recorded
GATE 5 SHOTS (each)    [ ] receipt+cache key  [ ] qc.py shot profile pass  [ ] vision verdict PASS  [ ] cost within shot budget
GATE 6 ROUGH           [ ] assembly duration = lock ±0 frames  [ ] director notes round 1 closed  [ ] continuity pass
GATE 7 SOUND           [ ] VO clean  [ ] music ducked  [ ] LUFS/TP within profile  [ ] no silence gaps/clicks  [ ] stems saved
GATE 8 MASTER          [ ] qc.py master pass  [ ] flash check  [ ] text proof (OCR diff)  [ ] color tags  [ ] checksum
GATE 9 DELIVERY        [ ] each platform file passes qc.py profile  [ ] captions lint  [ ] thumbnail  [ ] metadata.json
                       [ ] human final approval  [ ] archive written + manifest restore test
```

---

## 7. Delivery

### 7.1 Mezzanine master

- **Motion-graphics / animation master:** ProRes 422 HQ (`prores_ks -profile:v 3`), yuv422p10le, 1920x1080 (or 3840x2160 for 4K), constant frame rate, bt709 tags, PCM 24-bit 48 kHz stereo in `.mov`. For alpha: ProRes 4444 (`-profile:v 4 -pix_fmt yuva444p10le`).
- Alternative lightweight master: H.264 CRF 12–14 `-preset slow` yuv420p High, PCM audio in `.mov`/`.mkv` — acceptable for code-motion graphics when disk is constrained (document it).
- Rendering from Remotion: render PNG sequence or ProRes directly, then audio mux in ffmpeg; from Blender: render EXR/PNG sequence (16-bit for grading) then encode.

```bash
# Picture + final mix -> ProRes master
ffmpeg -i picture.mov -i 08_audio/mix_v001.wav -map 0:v -map 1:a \
  -c:v prores_ks -profile:v 3 -pix_fmt yuv422p10le -vendor apl0 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  -c:a pcm_s24le -ar 48000 -r 30 09_master/master_v001.mov
```

### 7.2 Platform presets (starting points; verify against each platform's current docs before shipping [K])

| Target | Container/codec | Res / fps | Bitrate guidance | Audio | Notes |
|---|---|---|---|---|---|
| YouTube 16:9 | MP4, H.264 High, yuv420p, `+faststart` | native (1080p/4K), same fps as source | 1080p ~8–12 Mbps SDR (YouTube recommends higher for HQ upload) | AAC-LC 48 kHz stereo 192–384 kbps | YouTube normalizes loudness (~-14 LUFS); do not boost above |
| Instagram/TikTok/Shorts 9:16 | MP4 H.264 | 1080x1920, 30 fps | ~6–10 Mbps | AAC 48 kHz, 128–256 kbps | keep text within center safe zone (platform UI overlays top ~12%, bottom ~20%); loudness ~-14 LUFS |
| LinkedIn/X 1:1 or 16:9 | MP4 H.264 | 1080x1080 / 1920x1080 | 5–8 Mbps | AAC | check max file size/length |
| Broadcast (EBU) | MXF/ProRes per spec | 1080i/p25 etc. | per spec | -23 LUFS ±0.5, TP <= -1 dBTP (EBU R128) | follow broadcaster spec |
| Netflix-style archival | ProRes 422 HQ / IMF per title spec | per title | n/a | per sound-mix spec (-27 LKFS dialogue-gated ±2 [E2·V2·2026-12]; TP per doc [K]) | require QC error-glossary compliance |
| Web embed | MP4 H.264 + WebM VP9/AV1 | 1080p / 720p ladder | CRF 20–23 | AAC / Opus | HLS ladder if hosting |

```bash
# YouTube 16:9, two-pass loudness-normalized H.264/AAC (normalize audio to -14 LUFS, TP -1.0)
# Pass 1: measure
ffmpeg -hide_banner -i 09_master/master_v001.mov -af loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json -vn -f null - 2> ln.txt
# Pass 2: apply with measured values (fill from ln.txt) and encode
ffmpeg -i 09_master/master_v001.mov \
  -af "loudnorm=I=-14:TP=-1.0:LRA=11:measured_I=$MI:measured_TP=$MTP:measured_LRA=$MLRA:measured_thresh=$MTH:offset=$MOFF:linear=true" \
  -c:v libx264 -preset slow -crf 17 -profile:v high -pix_fmt yuv420p -g 60 -bf 2 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  -c:a aac -b:a 256k -ar 48000 -movflags +faststart \
  10_delivery/youtube_16x9/acme_launch_30s_youtube_1920x1080_30fps_en_v001.mp4

# 9:16 from a 16:9 master only if the composition was designed for it; otherwise re-render the Remotion comp at 1080x1920.
```

Preferred approach: do the loudness normalization once on the **mix** (in the sound stage), so master and every delivery share one audio; deliveries then copy or just re-encode the AAC. Re-run `qc.py` per platform file.

### 7.3 Captions (SRT/VTT), thumbnails, metadata [K - code below UNTESTED sketch]

- Generate captions from the *approved VO script with known timings* (not ASR guesses) when VO is synthetic; for recorded/third-party audio, use ASR then diff-correct against the script.
- Lint rules: <= 2 lines, <= 42 chars/line, min duration 1.0 s, max 7 s, CPS <= 17–20, gap >= 2 frames, no overlaps, UTF-8, `WEBVTT` header for VTT; italics only for off-screen speakers/sounds; sound cues `[music]` if accessibility is required.

```python
# tools/captions.py — VO script JSON -> SRT + VTT with lint
import json
def ts(t, vtt=False):
    h=int(t//3600); m=int(t%3600//60); s=t%60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", "." if vtt else ",")
def wrap(text, width=42):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur)+len(w)+1 > width and cur: lines.append(cur); cur = w
        else: cur = (cur+" "+w).strip()
    return lines + [cur]
def build(vo_lines, out_stem):   # vo_lines: [{"start":0.5,"end":3.2,"text":"..."}]
    srt, vtt = [], ["WEBVTT\n"]
    for i, l in enumerate(vo_lines, 1):
        lines = wrap(l["text"]); assert len(lines) <= 2, f"cue {i} too long"
        dur = l["end"]-l["start"]; cps = len(l["text"])/dur
        assert dur >= 1.0 and cps <= 20, f"cue {i}: dur={dur:.2f} cps={cps:.1f}"
        body = "\n".join(lines)
        srt.append(f"{i}\n{ts(l['start'])} --> {ts(l['end'])}\n{body}\n")
        vtt.append(f"{ts(l['start'],True)} --> {ts(l['end'],True)}\n{body}\n")
    open(out_stem+".srt","w").write("\n".join(srt)); open(out_stem+".vtt","w").write("\n".join(vtt))
```

- **Thumbnails:** pick 3 candidates automatically (highest sharpness + face/subject + text-safe), vision LLM chooses; export 1280x720 JPG (<2 MB) and 1080x1920 for vertical. Never use the first or last frame blindly. `ffmpeg -ss <t> -i master.mov -frames:v 1 -q:v 2 thumb.jpg`.
- **Metadata (`10_delivery/metadata.json`):** title, description, tags, language, caption files, rights/licence statements for AI-generated and stock assets, AI-disclosure flag (some platforms require labelling synthetic media [K]), music licence, credits, version, checksum, QC report path.
- **Embedded:** `-metadata title=... -metadata comment=...`, `-movflags +faststart` for web.

### 7.4 Archiving

```bash
# Archive: media + manifest + notes; cache excluded (reproducible via ledger) unless needed
cd .. && tar --exclude='*/.cache' -I 'zstd -19 -T0' -cf 11_archive/acme_launch_30s_2026-12-20.tar.zst acme_launch_30s/{manifest.json,ledger.jsonl,00_brief,01_story,02_design,03_storyboard,04_animatic,05_assets,06_shots,07_edit,08_audio,09_master,10_delivery,review}
sha256sum 11_archive/*.tar.zst > 11_archive/SHA256SUMS
```

Archive what is hard to regenerate: approved shot clips (AI outputs are *not* reproducible), final stems, master, source project files (Remotion code, .blend), manifest/ledger. Keep a `RESTORE.md` listing tool versions (ffmpeg, Remotion, Blender, node, model/provider versions).

---

## 8. Budgeting and Time Estimates

**Caution:** AI video pricing changes monthly; the figures below are planning ranges as of late 2026 from my knowledge, not verified quotes [K]. Put actual rates in `tools/rates.json` and compute estimates from the manifest.

### 8.1 Cost per finished minute by approach (production cost, excluding human time)

| Approach | What it is | Typical cost / finished min | Wall-clock / min (agent-driven) | Strengths | Risks |
|---|---|---|---|---|---|
| **Code motion graphics (Remotion/React, After-Effects-like)** | typography, shapes, charts, UI mockups, SVG | ~$1–10 (LLM tokens + rendering CPU); render ~0.3–2x real time on a 8-core box | 20–60 min incl. review | deterministic, exact text, 100% reproducible, cheap iteration | limited "cinematic" realism |
| **Stills + Ken Burns/parallax (AI images)** | image gen + 2.5D moves | ~$5–30 | 30–90 min | cheap, consistent via refs | static feel |
| **AI video clips (text/image-to-video)** | gen 5–10 s clips, stitch | ~$30–300+ per finished minute at ~$0.05–0.50/s per attempt x 2–5 attempts x selected-to-used ratio 2–4x | 1–4 h (queue latency dominates) | cinematic, fast to concept | artifacts, text, consistency, non-determinism; iteration cost |
| **Blender (headless)** | modeled/animated 3D, Cycles/EEVEE | ~$5–60 compute (GPU hours) + asset time; EEVEE ~real-time-ish, Cycles 1–30 min/frame at 1080p | 2–10 h | full control, consistent, reproducible | modeling/rigging effort, setup complexity |
| **Hybrid** (AI for BG plates, code for text/UI, 3D for hero objects) | | $20–100 | 1–4 h | best quality/cost | integration/color matching |

Add: TTS VO ($0.1–1 per minute depending on provider), music generation/licensing ($0–10), SFX library ($0–5), LLM tokens for the studio itself (a multi-agent run often burns **~15x** a single chat [E2·V2·2026-12]; budget $5–40 per finished minute in tokens for a 20–40 shot piece with reviews).

### 8.2 Budget formula (put in `tools/estimate.py`)

```python
# Expected cost = Σ_shots [ attempts_expected × unit_cost × seconds ] + audio + tokens + render
def estimate(shots, rates, p_fail_by_approach={"ai_video":0.6,"code_motion":0.15,"blender":0.3,"still_kenburns":0.2}):
    total = 0
    for s in shots:
        a = s["approach"]; p = p_fail_by_approach[a]
        attempts = min(3, 1/(1-p))          # geometric expectation, capped by max_attempts
        total += attempts * rates[a]["usd_per_sec"] * s["duration_s"]
        total += rates["vision_review_usd"] * attempts   # one review per attempt
    return round(total * 1.25, 2)            # 25% contingency
```

Rules: (1) **Estimate before generating** and write `estimate_usd` to the manifest; (2) per-shot budget = estimate x 1.5; (3) stop at 80% of project cap and ask; (4) prefer the cheapest approach that meets the brief — text/UI shots are *never* AI video; (5) cache hits are free, so re-runs after changes are cheap *if* specs for untouched shots are byte-identical.

### 8.3 Time planning

- **Queue latency** for AI video (1–10 min per clip) dominates; parallelize across shots (8–16 concurrent if rate limits allow) and overlap with audio work.
- Render planning: Remotion render time ≈ frames x per-frame cost / concurrency (`--concurrency` ≈ cores/2); 30 s @30fps = 900 frames, typically 1–5 min on a modern 8-core for typical comps. Blender: benchmark one frame at final settings, multiply, add 20% for retries; use frame-range chunks across processes (`blender -b file.blend -s 1 -e 100 -a`). Keep a render-time ledger entry per version (`latency_s`).
- Typical agent-driven schedule for a 30–60 s explainer: brief/treatment/script 15 min, style frames 20 min (+human), boards/storyboard 30 min, animatic 15 min (+human lock), shot production 60–120 min (parallel), assembly+review rounds 30–60 min, sound 20 min, QC+delivery 15 min. Human gates dominate calendar time; batch the asks.

---

## 9. Agent Instructions (drop-in for `CLAUDE.md` / director skill)

```markdown
# DIRECTOR OPERATING INSTRUCTIONS

You are the director/producer. You plan, delegate, judge, and decide. You do not produce shot media yourself.

## Always
1. Read manifest.json first; it is the single source of truth. Only you (or tools/manifest.py via hooks) modify it.
2. Never advance a stage until its gate checklist (section Stage Gates) is fully ticked. Human gates: brief, style frames, animatic (picture lock), final.
3. Delegate with the HANDOFF template: objective, exact input paths, exact output paths, constraints, done-when, return format (path + <=5 lines).
4. Use cheap models for mechanical subagents; top model for writer, art director, qa-reviewer, and you. Set `model:` explicitly.
5. Parallelize shots only after references are frozen. Fan-out <= 8 concurrent. Never parallelize manifest writes.
6. Every AI generation goes through tools/gencache.py (cache + ledger + budget cap). Never call a provider directly.
7. Every media version passes `tools/qc/qc.py` (tested) BEFORE any vision review. Vision review is performed by qa-reviewer in a fresh context using the rubric. A critical flag or failed technical gate = not approved.
8. Max 3 attempts per shot-task. After that, change the approach or the spec, or ask the human. Do not re-roll text errors: remove text from generation and set it in Remotion.
9. Never view raw frames in the main context. Use contact sheets (tools/qc/contact_sheet.py). Zoom only on flagged timecodes.
10. Notes are timecoded JSON (HH:MM:SS:FF), one actionable change each, with owner. Convert to tasks with notes_to_tasks.py. Fixes create new versions. Close notes only after seeing the new version.
11. After picture lock, durations are frozen. Changes need a recorded change order.
12. Final master must pass: master profile QC, flash check (external Harding-class tool if any strobing/flash content), OCR text proof, caption lint, loudness/TP, and checksum. Then derive platform files and QC each.
13. Track cost: estimate before, ledger during, reconcile after. Stop at 80% of budget and ask.
14. Report to the human at gates with: what changed, contact sheet path, QC summary, spend vs cap, open risks, decision needed.

## Never
- Overwrite a version; edit files outside the task's output paths; hide a failed check; let the generator judge its own work; paste large logs or images into your own context; ship without human final approval.

## Failure handling
- Tool error / rate limit: retry with backoff (3x), then park the shot as `blocked` and continue with others.
- Subagent returned prose instead of receipt: re-ask once with the return format; if repeated, redo with a narrower brief.
- Disagreement between technical QC and vision review: technical wins for blocking; vision wins for creative direction; escalate genuinely ambiguous cases to human.
```

**Per-agent mini-contracts** (put at top of each subagent file): *inputs read-only*, *outputs only in assigned paths*, *return <=5 lines*, *no manifest edits*, *no web browsing unless writer/art director*, *stop and return BLOCKED with reason rather than improvising scope*.

**Skills to create:** `qc-technical` (runs qc.py, interprets results, standard remediation table), `vision-review` (rubric 6.3, frame tooling), `manifest-ops` (ingest, next-version, status transitions), `director-review` (6B procedures + notes format), `delivery` (presets 7.2, captions, archive).

---

## 10. Sources

Fetched this session (full or partial text read; (P) = page truncated at ~100k chars, first part read):

1. Claude Code subagents (P) - https://code.claude.com/docs/en/sub-agents
2. Claude Code hooks reference (P) - https://code.claude.com/docs/en/hooks
3. Claude Code skills (P) - https://code.claude.com/docs/en/skills
4. Anthropic, multi-agent research system - https://www.anthropic.com/engineering/multi-agent-research-system
5. Anthropic, Building effective agents - https://www.anthropic.com/engineering/building-effective-agents
6. EBU R 128 (PDF, read via pdftotext) - https://tech.ebu.ch/docs/r/r128.pdf
7. EBU R 128 s1 short-form (PDF) - https://tech.ebu.ch/docs/r/r128s1.pdf
8. EBU Tech 3341 landing page (summary only) - https://tech.ebu.ch/publications/tech3341
9. ITU-R BT.1702-3 (PDF, read via pdftotext) - https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1702-3-202311-I!!PDF-E.pdf
10. PEAT (TRACE, Univ. of Maryland) - https://trace.umd.edu/peat/
11. Harding FPA (Cambridge Research Systems) - https://www.hardingfpa.com/
12. EA IRIS (open-source PSE detection) - https://github.com/electronicarts/IRIS
13. FlashGuard preprint, arXiv 2507.19692 (abstract) - https://arxiv.org/abs/2507.19692
14. ShotGrid Python API reference (P) - https://developers.shotgridsoftware.com/python-api/reference.html
15. Kitsu API docs index - https://api-docs.kitsu.cloud/
16. Zou/Kitsu intro (docs flagged unmaintained) - https://zou.cg-wire.com/
17. FilmAgent, arXiv 2501.12909 (abstract) - https://arxiv.org/abs/2501.12909
18. ViMax README - https://github.com/HKUDS/ViMax
19. Remotion CLI render options - https://www.remotion.dev/docs/cli/render
20. FFmpeg filters doc (page truncated; the target filters were not reached - parameters instead verified empirically with `ffmpeg -h`/runs) - https://ffmpeg.org/ffmpeg-filters.html

Search-only (titles/snippets, not read in full): ViMax paper https://arxiv.org/abs/2606.07649; MovieAgent https://arxiv.org/abs/2503.07314; MAViS https://arxiv.org/abs/2508.08487; Netflix Sound Mix Spec v1.5 / Loudness & True Peaks / Branded QC glossary (old backlothelp.netflix.com URLs; now redirect to partnerhelp.netflixstudios.com then studiopartner.netflix.net, content not retrievable); Harding test overview https://en.wikipedia.org/wiki/Harding_test; open-source PSE tools EpiScan (https://github.com/KaliPhobos/EpiScan), iris-pse-detection (PyPI), FlashDetect, epi-lens.

Failed/blocked fetches: Blender CLI docs (HTTP 403), Netflix help center (JS shell / 404), FFmpeg filters page truncated, EBU Tech 3341 PDF body not read.

[K] background (not fetched): Pixar/Blender Studio pipeline talks, ftrack, platform encoding guides (YouTube/Instagram), VMAF docs.

---

## 11. Gaps & Unverified

1. **Netflix delivery/loudness numbers** (-27 LKFS dialogue-gated +/-2; TP -2 vs -1 dBTP; QC error glossary) - pages moved to studiopartner.netflix.net and could not be rendered. [K]. Treat EBU R128 / -14 LUFS web as the verified defaults.
2. **Flash compliance:** `qc.py` is a heuristic (no area, red, pattern, cd/m2 model). No validated analyzer was run (Harding FPA is commercial; PEAT is Windows-only and not licensed for TV/film; IRIS is C++/CMake and was not built here). Next step: build IRIS in CI and compare its verdict against `qc.py` on the strobe fixture and on real footage.
3. **Red-flash and pattern detection** not implemented anywhere in our tooling.
4. **Dialogue-gated loudness** not implemented (`ebur128` measures whole program).
5. **VMAF:** this ffmpeg build lacks libvmaf; the command in 5.2 is untested.
6. **Vision-LLM QC:** rubric (6.3) is designed but not yet calibrated against known-bad frames; judge leniency/recall unmeasured. No vision model call was run in this pass beyond a human-visible check of contact sheet output.
7. **Untested code:** `manifest.py`, `gencache.py`, `notes_to_tasks.py`, `vision_review.py`, `captions.py`, hook scripts, `estimate.py` (all marked in-line). Only `qc.py`, `contact_sheet.py`, fixtures are [T].
8. **Costs/prices** in section 8 and platform bitrates in 7.2 are [K] and V3-volatile; re-verify every 90 days.
9. **Multi-agent film papers:** FilmAgent/MovieAgent/MAViS/Anim-Director/AesopAgent/DreamFactory were read only at abstract/README level; "what failed" evidence is thin and mostly preprint self-reports [E5].
10. **Reddit/practitioner forums** not searched; no E4 triangulation for review-round counts, shot-length minima, etc.
11. **Claude Code docs** pages were truncated at ~100k chars; version-specific details (e.g. v2.1.x flags) may differ in your installed version; verify with `claude --version` and `/agents`.
12. **Hook scripts** use documented semantics but were not executed inside Claude Code in this container.
