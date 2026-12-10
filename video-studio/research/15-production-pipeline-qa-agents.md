# 15 — Production Pipeline, QA & Agent Orchestration for an AI-Run Video Studio

Researcher 15 of 17. Date: December 2026. Scope: how a professional animation/motion studio is organised, translated into a pipeline an AI "director" (Claude Code) can run with subagents, plus the automated QC and review machinery.

Confidence legend used throughout: **[V]** verified against a fetched/searched source this session; **[K]** established industry practice from my own knowledge (not re-fetched today); **[?]** needs confirmation before it is hard-coded.

---

## 1. TL;DR — Operating Rules

1. **Gate early, gate cheap.** Cost of change rises roughly 10x per stage (brief -> script -> boards -> animatic -> animation/gen -> render -> sound -> delivery). Every expensive stage (AI video generation, Blender render, final Remotion render) is preceded by a *cheap* approved proxy (text, still, animatic). Never generate video for a shot whose still/board has not been approved.
2. **One source of truth: `manifest.json` (shot database).** Agents never pass state in prose; they read/write the manifest and files on disk. Every artifact is a *version* (`v001`) attached to a *task* attached to a *shot*. Status changes are made only by the orchestrator (or QC scripts), never by workers.
3. **Orchestrator–worker, with explicit contracts.** The director (main Claude Code session) plans, delegates, judges and decides. Subagents get an objective, input paths, output path/format, tool limits, and a stop condition (Anthropic's own multi-agent research lessons [V]: vague delegation -> duplicated/misinterpreted work). Subagents return a *short* structured receipt, not their working.
4. **Context hygiene.** Heavy artifacts (frames, logs, videos) live on disk; subagents return paths + 5-line summaries. Use contact sheets (one image per N shots) instead of dozens of frames. Multi-agent runs cost ~15x the tokens of chat [V, Anthropic]; spend them only where value is high (parallel shots, independent review), not on trivia.
5. **Deterministic QC first, LLM QC second.** ffprobe/ffmpeg filters catch spec violations for free and objectively. Vision-LLM review is for creative defects (composition, legibility, on-model, text errors, AI artifacts). Never let the LLM judge overrule a failed hard technical gate.
6. **Evaluator-optimizer with budget.** Each generated asset: generate -> deterministic checks -> vision rubric (separate subagent, fresh context, never the generator) -> pass (>= threshold and no critical flag) / fix-route / regenerate. Max 3 iterations per shot per stage, then escalate to a human or the director for a rewrite of the *brief*, not a re-roll.
7. **Cache every AI generation** keyed by hash(model, version, prompt, negative, seed, params, input-asset hashes). Re-running a pipeline must cost $0 for unchanged shots. Log cost per call in a ledger.
8. **Frame-accurate notes only.** Review notes are `timecode | shot | category | severity | note | suggested fix | owner`. Notes become tasks; tasks become new versions; nothing is "fixed" without a new version number.
9. **Mezzanine master first, deliverables derived.** Render once to a high-quality master (ProRes 422 HQ / or lossless-ish H.264 high bitrate for code motion), run the full QC on the master, then transcode to platform presets and QC the outputs again (cheap checks).
10. **Loudness and safety are gates, not polish.** Integrated loudness, true peak, black/freeze/silence, and photosensitivity (flash) checks are blocking.
11. **Human taste gates** (do not automate away): brief approval, style-frame approval, animatic approval, final approval. Everything between can be agent-gated.
12. **Prefer cheap models for mechanical workers** (frame extraction, manifest bookkeeping, QC log parsing, caption formatting) and reserve the top model for director, writer, and creative judge. Claude Code subagents support a per-agent `model:` frontmatter field [V].

---

## 2. Pipeline Stages & Gates

### 2.1 Professional reference pipelines (what we are copying)

- **Feature/series animation (Pixar, Blender Studio, Netflix Animation) [K]:** development -> story (treatment, script, storyboards, story reels/animatic) -> art (look dev, design boards, color scripts) -> layout (camera, staging) -> animation -> lighting/FX -> comp -> sound -> color -> delivery. Production tracking in ShotGrid/Flow Production Tracking, ftrack or open-source Kitsu/CGWire: entities are Project -> Episode/Sequence -> Shot -> Task (per department) -> Version (published, reviewable) -> Status. Dailies/reviews are frame-accurate with notes pinned to frames. Blender Studio's open pipeline (Pipeline & scripts docs) uses the same shape with `v001` files and a published/"asset" layer.
- **Motion-design agency [K]:** brief -> (pitch) treatment/mood deck -> style frames (2–4 hero frames) -> design boards (every key beat in final style) -> storyboard -> animatic (boards timed to scratch VO/music) -> animation -> sound design & mix -> color/finish -> delivery. Client approval at: brief, treatment, style frames, boards, animatic, rough animation, final. Revisions are budgeted ("two rounds") at the *animatic* and *rough* stages precisely because later changes are expensive.
- **Netflix animation/post specs [V partial]:** deliveries have explicit audio loudness rules (dialogue-gated -27 LKFS +/-2 LU for near-field mixes per sound-mix spec v1.5; true peak -2 dBTP in that doc, while another print-master page said -1 dBTP: **[?] confirm current spec per title**). Netflix also publishes QC error glossaries for branded content. We adopt these as a *strict* internal bar even for non-Netflix output.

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

### 3.4 Manifest ops: concurrency-safe helper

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

### 3.5 Generation cache (prompt + seed + model hashed) and cost ledger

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

Claude Code hooks (PreToolUse, PostToolUse, SubagentStop, Stop etc.) run shell commands deterministically [V: docs exist at code.claude.com; exact event names should be re-checked against the live hooks reference]. Useful ones:

```json
{
  "hooks": {
    "PreToolUse": [
      {"matcher": "Write|Edit",
       "hooks": [{"type": "command", "command": "python3 tools/guard_manifest.py"}]}
    ],
    "PostToolUse": [
      {"matcher": "Bash",
       "hooks": [{"type": "command", "command": "python3 tools/post_bash_budget_check.py"}]}
    ],
    "SubagentStop": [
      {"hooks": [{"type": "command", "command": "python3 tools/ingest_pending_receipts.py"}]}
    ]
  }
}
```

- `guard_manifest.py`: reads the hook JSON on stdin; if the target path is `manifest.json` and the caller is not the orchestrator, exit code 2 with a message (blocks the call; stderr is fed back to the model).
- `post_bash_budget_check.py`: tails `ledger.jsonl`; if `spent > 0.8*cap`, emits a warning; if `> cap`, exits 2.
- `SubagentStop`: merges `receipt.json` files into the manifest under lock.

---

## 4. Multi-Agent Orchestration

### 4.1 Evidence base: what research and projects say

| Source | Pattern | What worked | What failed / caveat |
|---|---|---|---|
| Anthropic multi-agent research system [V] | Orchestrator-worker, lead Opus + Sonnet subagents, parallel | +90.2% over single agent on internal eval; subagents need objective, output format, tool guidance, boundaries | ~15x tokens; early failures: 50 subagents for simple queries, endless searching, agents distracting each other; poor fit when all agents need shared context or have heavy dependencies |
| FilmAgent (arXiv 2501.12909) [V] | Director/screenwriter/actor/cinematographer agents; Critique-Correct-Verify (script), Debate-Judge (camera) | multi-agent GPT-4o scored 3.98/5 human eval, beat single-agent o1 | work in progress; 3D virtual space (Unity), not generative video; scores are human-subjective |
| ViMax (arXiv 2606.07649, HKUDS/ViMax) [V search] | screenwriting, shot planning, character styling, video gen, VLM-based QC with best-of-k selection; graph of cross-shot dependencies | best-of-k + VLM selection; explicit dependency graph for cross-shot continuity | k-sampling multiplies cost; relies on VLM judge reliability |
| MovieAgent (arXiv 2503.07314) [V search] | director, screenwriter, storyboard artist, location manager; multi-agent CoT planning | hierarchical plan: script -> scenes -> shots | consistency limited by underlying video model |
| MAViS (arXiv 2508.08487) [V search] | long-sequence storytelling, multi-agent | staged generation with review | not verified in depth |
| Anim-Director, AesopAgent, DreamFactory | planning / long-video agents | [?] only seen in citations; not fetched | treat as unverified |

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
DONE WHEN: receipt written and `python tools/qc.py <clip> --profile shot` exits 0.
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

- **Subagents** are Markdown files with YAML frontmatter in `.claude/agents/` (project) or `~/.claude/agents/` (user). The docs list fields including `description`, `tools`, `disallowedTools`, `model`, `permissionMode`, `mcpServers`, `hooks`, `maxTurns`, `skills`, `memory`, `effort`, `background`, `isolation` [V via search of code.claude.com/docs/en/sub-agents; confirm exact current set]. `model` accepts aliases (`haiku`, `sonnet`, `opus`) or `inherit` [V, third-party summary; **[?]** default and precedence with `CLAUDE_CODE_SUBAGENT_MODEL` changed across versions — set `model:` explicitly on every agent].
- Each subagent runs in its own context window; only its final message returns to the parent. This is the primary context-bloat defense.
- **Skills** (`.claude/skills/<name>/SKILL.md`) hold reusable procedures (e.g., `qc-technical`, `vision-review`) loaded on demand; keep descriptions specific so they trigger correctly. Put rubrics and scripts in the skill directory.
- **Hooks** enforce rules deterministically (see 3.6) instead of hoping the model remembers.
- Parallelism: issue multiple subagent calls in one director message to run them concurrently (e.g., 8 shots). Cap fan-out at ~6–10 concurrent to respect API rate limits and keep review tractable.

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
3. Verify with `python tools/qc.py <clip> --profile shot`. If it fails on a technical gate, fix by re-encode/trim (ffmpeg) when possible; do not re-generate more than once.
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
| Integrated loudness | `ebur128` / `loudnorm` print_format=json | profile: web -14 +/-1 LUFS; broadcast EBU R128 -23 +/-0.5 LU; Netflix near-field dialogue-gated -27 +/-2 (see §2.1 [?]) | yes |
| True peak | ebur128 `peak=true` | <= -1.0 dBTP (web), <= -2.0 (conservative Netflix) | yes |
| Loudness range | ebur128 | LRA <= 15–20 LU (informational) | warn |
| Black frames | `blackdetect` | any black > 0.1 s not in spec (start/end fade allowed by shot list) | yes |
| Frozen frames | `freezedetect` | freeze > 0.5 s outside animatic/hold shots | warn/yes |
| Silence gaps | `silencedetect` | gap > 1.0 s at -50 dB inside program | warn |
| Audio clipping | `astats` (Peak_level, Flat_factor) | peak 0 dBFS or flat_factor > 0 | yes |
| Letterbox/pillarbox | `cropdetect` | detected crop equals full frame (or intended) | yes |
| Flicker (temporal luma jitter) | `signalstats` YAVG diff, or tmix variance | frame-to-frame |YAVG delta| spikes | warn |
| Photosensitivity/flash | custom luma-flash analyzer (5.4); proper Harding/Ofcom tool for compliance | <=3 flashes/s heuristic; ITU-R BT.1702 [V standard exists; numeric thresholds **[?]**] | yes |
| Scene cuts | `select='gt(scene,0.4)'` | cut list vs `cuts.json` | warn |
| Reference quality | VMAF/SSIM/PSNR vs master | VMAF >= 93 vs mezzanine for delivery encodes | warn |
| Safe areas/text | vision review | see §6 | yes |
| Captions | file lint | SRT/VTT parse, no overlaps, <=42 chars/line, <=2 lines, CPS <= 20 | yes |

### 5.2 Raw ffmpeg/ffprobe commands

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

### 5.3 `qc.py` — design and code

Design: one CLI, profile-driven JSON in/out, exit code 0 = pass, 1 = hard fail, 2 = tool error; writes `qc.json` next to the file; every check returns `{name, status: pass|warn|fail, value, expected, detail}`; optional `--timeline` list of timecoded events to feed the vision reviewer and the notes system.

```python
#!/usr/bin/env python3
"""tools/qc.py — deterministic technical QC wrapping ffprobe/ffmpeg.
Usage: python tools/qc.py clip.mp4 --profile master|shot|web_16x9|web_9x16 [--manifest manifest.json] [--out qc.json]
Exit: 0 pass, 1 hard fail, 2 internal error.
"""
import argparse, json, re, subprocess, sys, shutil, math
from pathlib import Path

PROFILES = {
  "shot":   {"w":1920,"h":1080,"fps":30,"dur_tol_s":1/30,"audio":False,
             "black_max_s":0.1,"freeze_max_s":0.5,"pix_fmt":None,"colour":"bt709"},
  "master": {"w":1920,"h":1080,"fps":30,"dur_tol_s":0.1,"audio":True,"channels":2,"sr":48000,
             "lufs":(-14,1.0),"tp_max":-1.0,"black_max_s":0.1,"freeze_max_s":0.5,"silence_max_s":1.0,
             "colour":"bt709","pix_fmt":None},
  "web_16x9": {"w":1920,"h":1080,"fps":30,"dur_tol_s":0.1,"audio":True,"channels":2,"sr":48000,
             "lufs":(-14,1.5),"tp_max":-1.0,"vcodec":"h264","acodec":"aac","pix_fmt":"yuv420p",
             "black_max_s":0.1,"freeze_max_s":0.5,"silence_max_s":1.0,"colour":"bt709"},
  "web_9x16": {"w":1080,"h":1920,"fps":30,"dur_tol_s":0.1,"audio":True,"channels":2,"sr":48000,
             "lufs":(-14,1.5),"tp_max":-1.0,"vcodec":"h264","acodec":"aac","pix_fmt":"yuv420p",
             "black_max_s":0.1,"freeze_max_s":0.5,"silence_max_s":1.0,"colour":"bt709"},
}

def run(cmd, timeout=900):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr

def probe(path):
    rc, out, err = run(["ffprobe","-v","error","-show_format","-show_streams","-of","json",path])
    if rc: raise RuntimeError(err)
    return json.loads(out)

def frac(s):
    n, d = s.split("/"); return float(n)/float(d) if float(d) else 0.0

def chk(name, ok, value, expected, level="fail", detail=""):
    return {"name":name,"status":"pass" if ok else level,"value":value,"expected":expected,"detail":detail}

def parse_filters(stderr):
    ev = {"black":[], "freeze":[], "silence":[]}
    for m in re.finditer(r"black_start:([\d.]+)\s+black_end:([\d.]+)\s+black_duration:([\d.]+)", stderr):
        ev["black"].append({"start":float(m[1]),"end":float(m[2]),"dur":float(m[3])})
    starts = [float(x) for x in re.findall(r"freeze_start:\s*([\d.]+)", stderr)]
    durs   = [float(x) for x in re.findall(r"freeze_duration:\s*([\d.]+)", stderr)]
    for s,d in zip(starts, durs): ev["freeze"].append({"start":s,"dur":d})
    s = [float(x) for x in re.findall(r"silence_start:\s*(-?[\d.]+)", stderr)]
    e = re.findall(r"silence_end:\s*([\d.]+)\s*\|\s*silence_duration:\s*([\d.]+)", stderr)
    for i, st in enumerate(s):
        ev["silence"].append({"start":st,"dur":float(e[i][1]) if i < len(e) else None})
    return ev

def ebur128(path):
    rc, out, err = run(["ffmpeg","-hide_banner","-nostats","-i",path,"-af","ebur128=peak=true","-f","null","-"])
    tail = err[err.rfind("Summary:"):] if "Summary:" in err else err[-1500:]
    g = lambda pat: (float(re.search(pat, tail)[1]) if re.search(pat, tail) else None)
    return {"I": g(r"I:\s+(-?[\d.]+) LUFS"), "LRA": g(r"LRA:\s+([\d.]+) LU"), "TP": g(r"Peak:\s+(-?[\d.]+) dBFS")}

def cropdetect(path):
    rc, out, err = run(["ffmpeg","-hide_banner","-i",path,"-vf","select='not(mod(n,25))',cropdetect=limit=24:round=2:reset=0","-f","null","-"])
    m = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", err)
    return tuple(map(int, m[-1])) if m else None

def luma_series(path):
    rc, out, err = run(["ffprobe","-v","error","-f","lavfi","-i",f"movie={path},signalstats",
                        "-show_entries","frame=pts_time:frame_tags=lavfi.signalstats.YAVG","-of","csv=p=0"])
    ys = []
    for line in out.splitlines():
        parts = line.split(",")
        if len(parts) >= 2:
            try: ys.append((float(parts[0]), float(parts[1])))
            except ValueError: pass
    return ys

def flash_events(ys, fps, delta=20.0/255*100):
    """Heuristic only. ys=(t, YAVG 0-255). Counts opposite-direction luma swings >= ~10% of range."""
    thr = 0.10*255
    swings, last_dir, base = [], 0, ys[0][1] if ys else 0
    for t, y in ys[1:]:
        d = y - base
        if abs(d) >= thr:
            direction = 1 if d > 0 else -1
            if direction != last_dir: swings.append(t); last_dir = direction
            base = y
        elif (y - base) * (last_dir or 1) < 0: base = y
    worst, j = 0, 0
    for i in range(len(swings)):
        while swings[i] - swings[j] > 1.0: j += 1
        worst = max(worst, (i - j + 1)//2)   # flash = pair of opposite swings
    return worst, swings

def run_qc(path, profile, spec_duration_s=None):
    P = PROFILES[profile]; R = []; timeline = []
    pr = probe(path); v = next((s for s in pr["streams"] if s["codec_type"]=="video"), None)
    a = next((s for s in pr["streams"] if s["codec_type"]=="audio"), None)
    if not v: return [chk("video_stream", False, None, "present")], []
    fps = frac(v["r_frame_rate"]); avg = frac(v["avg_frame_rate"])
    dur = float(pr["format"].get("duration", 0))
    R += [chk("resolution", (v["width"], v["height"]) == (P["w"], P["h"]), f'{v["width"]}x{v["height"]}', f'{P["w"]}x{P["h"]}'),
          chk("fps", abs(fps-P["fps"]) < 0.01, fps, P["fps"]),
          chk("cfr", abs(fps-avg) < 0.05, f"r={fps} avg={avg}", "constant frame rate"),
          chk("sar", v.get("sample_aspect_ratio","1:1") in ("1:1","0:1"), v.get("sample_aspect_ratio"), "1:1")]
    if P.get("vcodec"): R.append(chk("vcodec", v["codec_name"]==P["vcodec"], v["codec_name"], P["vcodec"]))
    if P.get("pix_fmt"): R.append(chk("pix_fmt", v.get("pix_fmt")==P["pix_fmt"], v.get("pix_fmt"), P["pix_fmt"]))
    cs = (v.get("color_space"), v.get("color_primaries"), v.get("color_transfer"))
    R.append(chk("color_tags", all(x == P["colour"] for x in cs), cs, "bt709 x3", "warn", "untagged => players guess; tag at encode"))
    if spec_duration_s is not None:
        R.append(chk("duration", abs(dur-spec_duration_s) <= P["dur_tol_s"], round(dur,3), spec_duration_s))
    if P.get("audio"):
        if not a: R.append(chk("audio_stream", False, None, "present"))
        else:
            R += [chk("channels", a["channels"]==P["channels"], a["channels"], P["channels"]),
                  chk("sample_rate", int(a["sample_rate"])==P["sr"], a["sample_rate"], P["sr"])]
            if P.get("acodec"): R.append(chk("acodec", a["codec_name"]==P["acodec"], a["codec_name"], P["acodec"]))
            L = ebur128(path); tgt, tol = P["lufs"]
            R += [chk("integrated_lufs", L["I"] is not None and abs(L["I"]-tgt) <= tol, L["I"], f"{tgt}±{tol}"),
                  chk("true_peak", L["TP"] is not None and L["TP"] <= P["tp_max"], L["TP"], f"<= {P['tp_max']} dBTP"),
                  chk("lra", L["LRA"] is not None and L["LRA"] <= 20, L["LRA"], "<= 20 LU", "warn")]
    vf = "blackdetect=d=0.05:pix_th=0.10,freezedetect=n=-60dB:d=0.5"
    cmd = ["ffmpeg","-hide_banner","-nostats","-i",path,"-vf",vf]
    if a: cmd += ["-af","silencedetect=n=-50dB:d=1.0"]
    rc, out, err = run(cmd + ["-f","null","-"])
    ev = parse_filters(err)
    bl = [b for b in ev["black"] if b["dur"] > P["black_max_s"]]
    R.append(chk("black_frames", not bl, bl[:5], f"none > {P['black_max_s']}s", "fail"))
    fz = [f for f in ev["freeze"] if f["dur"] > P["freeze_max_s"]]
    R.append(chk("frozen_frames", not fz, fz[:5], f"none > {P['freeze_max_s']}s", "warn"))
    if a and P.get("silence_max_s"):
        sl = [s for s in ev["silence"] if (s["dur"] or 0) > P["silence_max_s"]]
        R.append(chk("silence_gaps", not sl, sl[:5], f"none > {P['silence_max_s']}s", "warn"))
    timeline += [{"t":b["start"],"type":"black","dur":b["dur"]} for b in bl]
    timeline += [{"t":f["start"],"type":"freeze","dur":f["dur"]} for f in fz]
    cd = cropdetect(path)
    if cd: R.append(chk("letterbox", (cd[0], cd[1]) == (v["width"], v["height"]), cd, "full frame", "warn", "w:h:x:y"))
    ys = luma_series(path)
    if len(ys) > 3:
        worst, sw = flash_events(ys, fps)
        R.append(chk("flash_heuristic", worst <= 3, worst, "<=3 flashes/s (heuristic; run Harding tool for compliance)", "fail"))
        diffs = [abs(ys[i][1]-ys[i-1][1]) for i in range(1,len(ys))]
        mean = sum(diffs)/len(diffs); sd = (sum((d-mean)**2 for d in diffs)/len(diffs))**0.5
        spikes = [ys[i][0] for i,d in enumerate(diffs, start=1) if d > mean + 6*sd and d > 12]
        R.append(chk("luma_spikes", len(spikes) <= 2, spikes[:8], "isolated spikes only", "warn", "possible flicker/glitch frames"))
        timeline += [{"t":t,"type":"luma_spike"} for t in spikes[:20]]
    return R, sorted(timeline, key=lambda e: e["t"])

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("file"); ap.add_argument("--profile", default="shot")
    ap.add_argument("--spec-duration", type=float); ap.add_argument("--out")
    a = ap.parse_args()
    if not shutil.which("ffmpeg"): print("ffmpeg missing", file=sys.stderr); sys.exit(2)
    try: R, tl = run_qc(a.file, a.profile, a.spec_duration)
    except Exception as e: print(f"QC error: {e}", file=sys.stderr); sys.exit(2)
    fails = [r["name"] for r in R if r["status"]=="fail"]; warns = [r["name"] for r in R if r["status"]=="warn"]
    rep = {"file":a.file,"profile":a.profile,"pass":not fails,"fails":fails,"warns":warns,"checks":R,"timeline":tl}
    out = Path(a.out or (Path(a.file).parent/"qc.json")); out.write_text(json.dumps(rep, indent=2))
    print(json.dumps({k: rep[k] for k in ("pass","fails","warns")}))
    sys.exit(0 if not fails else 1)

if __name__ == "__main__": main()
```

Implementation notes / known limits: (a) `signalstats` over a `movie=` lavfi source needs path escaping for odd characters; keep filenames simple (our naming rules do). (b) `freezedetect` log format differs slightly across ffmpeg versions (`lavfi.freezedetect.freeze_start` in metadata vs. log lines) — pin ffmpeg and test the regexes in CI with a synthetic clip (below). (c) The flash heuristic is a screen-average luma approximation; **it is not a Harding-compliant analyzer**. For anything with strobing, rapid cuts between white and black, saturated red flashes, or regular high-contrast patterns, run a licensed/validated tool (Harding FPA or an Ofcom-accepted equivalent) as an external gate. ITU-R BT.1702 [V] is the guidance document; take numeric thresholds from the live text.

### 5.4 Self-test fixtures (prove the QC works before trusting it)

```bash
# Known-bad clip: 1s color, 1s black, 2s freeze, 2s silence, loud tone
ffmpeg -f lavfi -i "testsrc2=s=1920x1080:r=30:d=1" -f lavfi -i "color=black:s=1920x1080:r=30:d=1" \
  -f lavfi -i "color=gray:s=1920x1080:r=30:d=2" -filter_complex "[0][1][2]concat=n=3:v=1:a=0[v]" -map "[v]" \
  -f lavfi -i "sine=f=1000:d=1,apad=pad_dur=3" -shortest -c:v libx264 -pix_fmt yuv420p -c:a aac bad.mp4
python3 tools/qc.py bad.mp4 --profile web_16x9   # expect fail: black_frames; warn: frozen_frames, silence_gaps
```

Keep a `tests/fixtures/` of one known-good and several known-bad clips (black gap, clipped audio, 25 fps, letterboxed, flashing 8 Hz strobe) and run `pytest` in CI whenever `qc.py` or ffmpeg changes.

### 5.5 AI-artifact detection (deterministic proxies)

True AI-artifact detection is a *vision* task (section 6), but deterministic signals help triage which timecodes to look at:

- **Temporal flicker/shimmer:** high-frequency frame-to-frame difference not explained by motion. Compute mean abs diff of consecutive frames (`tblend=all_mode=difference,signalstats`) and flag windows where the metric oscillates (sign changes of the second difference).
- **Morphing/identity drift:** CLIP/face-embedding similarity between frame at t and t+1s of the same shot (open-source models; optional dependency). Flag when similarity drops below a threshold inside a shot without a cut.
- **Text corruption:** OCR (Tesseract/EasyOCR) of frames where `on_screen_text` is expected; compare with exact strings by normalized edit distance (<= 0.1). Any OCR text present where none is expected = "unwanted text".
- **Duplicate/loop frames:** `mpdecimate` or hash of consecutive frames; repeated long runs indicate a stuck generation.
- **Over-smooth/low-detail:** variance of Laplacian per frame (OpenCV) vs. shot median.
- **Aspect/edge artifacts:** `cropdetect` finds baked-in black bars/gradients from generators.

```python
# tools/frames.py — frame extraction used by vision review and artifact triage
import subprocess, json, re
from pathlib import Path

def cut_times(path, thr=0.35):
    err = subprocess.run(["ffmpeg","-hide_banner","-i",path,"-vf",f"select='gt(scene,{thr})',showinfo","-an","-f","null","-"],
                         capture_output=True, text=True).stderr
    return [float(x) for x in re.findall(r"pts_time:([\d.]+)", err)]

def extract(path, outdir, times):
    Path(outdir).mkdir(parents=True, exist_ok=True); out = []
    for t in times:
        f = f"{outdir}/t{t:08.3f}.jpg"
        subprocess.run(["ffmpeg","-y","-v","error","-ss",f"{t:.3f}","-i",path,"-frames:v","1","-q:v","3","-vf","scale=-2:720",f], check=True)
        out.append((t, f))
    return out

def sample_times(duration, every=1.0, cuts=(), pad=0.04):
    ts = {round(i*every,3) for i in range(int(duration/every)+1)}
    for c in cuts: ts |= {round(max(0,c-pad),3), round(c+pad,3)}   # frame before + after each cut
    return sorted(t for t in ts if t < duration)
```

---

## 6. Creative / Vision QC

### 6.1 Principles

- The reviewer is a **separate agent with a fresh context**, given the *spec* (what was supposed to be there), the *style guide*, reference images and the *frames*. It judges deviations from intent, not taste in the abstract.
- Output is **structured JSON with integer scores, critical flags, timecoded findings and a fix route** so the orchestrator can act without reading prose.
- LLM judges are biased toward leniency and sometimes miss fine text/hand errors in downscaled images; mitigate with (a) a skeptical system prompt, (b) zoomed crops of suspect regions at native resolution, (c) deterministic OCR cross-check for text, (d) calibration set: a handful of known-bad frames the judge must catch (run weekly; if recall < 80% the rubric needs tuning), (e) pairwise comparison when choosing best-of-k (ask "A or B?" rather than absolute scores).

### 6.2 Frame selection, contact sheets, filmstrips

- Extract **frame before and after every cut** (±1–2 frames) to check transitions and continuity, plus **every N seconds** (N=1 for shots < 10 s, 2 for longer cuts), plus **first and last frame of each shot** (hold frames, text legibility, end-state), plus any timecode flagged by `qc.json.timeline`.
- Build a **contact sheet** (tile) with burned-in timecodes; one sheet per shot for shot review, one per ~12 shots (or per 30 s) for cut review.

```bash
# Contact sheet: one frame every 1s, 4 columns, timecode burned in, 2048 px wide
ffmpeg -y -i clip.mp4 -vf "fps=1,scale=512:-1,drawtext=text='%{pts\:hms}':x=6:y=6:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.6,tile=4x4" \
  -frames:v 1 -q:v 3 sheet.jpg

# Filmstrip of cut frames only (scene>0.35), 1 row
ffmpeg -y -i cut.mp4 -vf "select='gt(scene,0.35)',scale=384:-1,tile=8x1" -frames:v 1 -vsync vfr strip.jpg

# Full-resolution crop to zoom on a suspect region at t=2.1s (x=800,y=300,w=640,h=360)
ffmpeg -y -ss 2.1 -i clip.mp4 -frames:v 1 -vf "crop=640:360:800:300,scale=1280:-1" zoom.png
```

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

### 6.4 Python glue: build the review call and route fixes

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

### 6B.3 Notes -> tasks -> versions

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

### 7.2 Platform presets (starting points; verify against each platform's current docs before shipping **[?]**)

| Target | Container/codec | Res / fps | Bitrate guidance | Audio | Notes |
|---|---|---|---|---|---|
| YouTube 16:9 | MP4, H.264 High, yuv420p, `+faststart` | native (1080p/4K), same fps as source | 1080p ~8–12 Mbps SDR (YouTube recommends higher for HQ upload) | AAC-LC 48 kHz stereo 192–384 kbps | YouTube normalizes loudness (~-14 LUFS); do not boost above |
| Instagram/TikTok/Shorts 9:16 | MP4 H.264 | 1080x1920, 30 fps | ~6–10 Mbps | AAC 48 kHz, 128–256 kbps | keep text within center safe zone (platform UI overlays top ~12%, bottom ~20%); loudness ~-14 LUFS |
| LinkedIn/X 1:1 or 16:9 | MP4 H.264 | 1080x1080 / 1920x1080 | 5–8 Mbps | AAC | check max file size/length |
| Broadcast (EBU) | MXF/ProRes per spec | 1080i/p25 etc. | per spec | -23 LUFS ±0.5, TP <= -1 dBTP (EBU R128) | follow broadcaster spec |
| Netflix-style archival | ProRes 422 HQ / IMF per title spec | per title | n/a | per sound-mix spec (-27 LKFS dialogue-gated ±2 [V]; TP per doc [?]) | require QC error-glossary compliance |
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

### 7.3 Captions (SRT/VTT), thumbnails, metadata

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
- **Metadata (`10_delivery/metadata.json`):** title, description, tags, language, caption files, rights/licence statements for AI-generated and stock assets, AI-disclosure flag (some platforms require labelling synthetic media **[?]**), music licence, credits, version, checksum, QC report path.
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

**Caution:** AI video pricing changes monthly; the figures below are planning ranges as of late 2026 from my knowledge, not verified quotes **[?]**. Put actual rates in `tools/rates.json` and compute estimates from the manifest.

### 8.1 Cost per finished minute by approach (production cost, excluding human time)

| Approach | What it is | Typical cost / finished min | Wall-clock / min (agent-driven) | Strengths | Risks |
|---|---|---|---|---|---|
| **Code motion graphics (Remotion/React, After-Effects-like)** | typography, shapes, charts, UI mockups, SVG | ~$1–10 (LLM tokens + rendering CPU); render ~0.3–2x real time on a 8-core box | 20–60 min incl. review | deterministic, exact text, 100% reproducible, cheap iteration | limited "cinematic" realism |
| **Stills + Ken Burns/parallax (AI images)** | image gen + 2.5D moves | ~$5–30 | 30–90 min | cheap, consistent via refs | static feel |
| **AI video clips (text/image-to-video)** | gen 5–10 s clips, stitch | ~$30–300+ per finished minute at ~$0.05–0.50/s per attempt x 2–5 attempts x selected-to-used ratio 2–4x | 1–4 h (queue latency dominates) | cinematic, fast to concept | artifacts, text, consistency, non-determinism; iteration cost |
| **Blender (headless)** | modeled/animated 3D, Cycles/EEVEE | ~$5–60 compute (GPU hours) + asset time; EEVEE ~real-time-ish, Cycles 1–30 min/frame at 1080p | 2–10 h | full control, consistent, reproducible | modeling/rigging effort, setup complexity |
| **Hybrid** (AI for BG plates, code for text/UI, 3D for hero objects) | | $20–100 | 1–4 h | best quality/cost | integration/color matching |

Add: TTS VO ($0.1–1 per minute depending on provider), music generation/licensing ($0–10), SFX library ($0–5), LLM tokens for the studio itself (a multi-agent run often burns **~15x** a single chat [V]; budget $5–40 per finished minute in tokens for a 20–40 shot piece with reviews).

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
7. Every media version passes `tools/qc.py` BEFORE any vision review. Vision review is performed by qa-reviewer in a fresh context using the rubric. A critical flag or failed technical gate = not approved.
8. Max 3 attempts per shot-task. After that, change the approach or the spec, or ask the human. Do not re-roll text errors: remove text from generation and set it in Remotion.
9. Never view raw frames in the main context. Use contact sheets (tools/frames.py, vision_review.build_sheet). Zoom only on flagged timecodes.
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

Fetched/searched this session (title -> URL). Items marked (S) were seen only as search results/snippets, not fully fetched.

1. Anthropic Engineering, "How we built our multi-agent research system" (S) — https://www.anthropic.com/engineering/multi-agent-research-system
2. ByteByteGo summary of the Anthropic system (secondary, S) — https://blog.bytebytego.com/p/how-anthropic-built-a-multi-agent
3. Claude Code docs, Subagents (S) — https://code.claude.com/docs/en/sub-agents
4. Claude Code docs, Subagents (alt index) (S) — https://code.claude.com/docs/en/subagents
5. Third-party Claude Code subagent configuration guide (S) — https://stevekinney.com/courses/agentic-engineering-playbook/subagent-configuration
6. FilmAgent, arXiv 2501.12909 (S) — https://arxiv.org/abs/2501.12909 ; project: https://filmagent.github.io ; code: https://github.com/HITsz-TMG/FilmAgent
7. ViMax: Agentic Video Generation, arXiv 2606.07649 (S) — https://arxiv.org/abs/2606.07649 ; code: https://github.com/HKUDS/ViMax
8. MovieAgent, Automated Movie Generation via Multi-Agent CoT Planning, arXiv 2503.07314 (S) — https://arxiv.org/abs/2503.07314
9. MAViS: Multi-Agent Framework for Long-Sequence Video Storytelling, arXiv 2508.08487 (S) — https://arxiv.org/abs/2508.08487
10. Netflix Sound Mix Specifications & Best Practices v1.5 (S) — https://backlothelp.netflix.com/hc/en-us/articles/360001794307-Netflix-Sound-Mix-Specifications-Best-Practices-v1-5
11. Netflix, Loudness and True Peaks: How to Measure and When to Flag (S) — https://backlothelp.netflix.com/hc/en-us/articles/360050414014-Loudness-and-True-Peaks-How-to-Measure-and-When-to-Flag
12. Netflix, Branded Content QC Error Code Glossary (S) — https://backlothelp.netflix.com/hc/en-us/articles/360050414074-Netflix-Branded-Content-QC-Error-Code-Glossary
13. Netflix, Near Field 2.0 Stereo Delivery Specifications (S) — https://backlothelp.netflix.com/hc/en-us/articles/23506749090323-Near-Field-2-0-Stereo-Delivery-Specifications-and-Guidelines-for-Titles-Mixed-Natively-in-2-0
14. ITU-R BT.1702-3 (2023), Guidance for the reduction of photosensitive epileptic seizures caused by television (S) — https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1702-3-202311-I!!PDF-E.pdf
15. Harding test overview (S) — https://en.wikipedia.org/wiki/Harding_test

From prior knowledge, not re-fetched (verify before relying) **[K]**:
16. FFmpeg filter docs: blackdetect, freezedetect, silencedetect, ebur128, loudnorm, signalstats, cropdetect, libvmaf, select/scene — https://ffmpeg.org/ffmpeg-filters.html
17. EBU R128 / Tech 3341 / Tech 3342 loudness — https://tech.ebu.ch/loudness
18. Netflix libvmaf/VMAF — https://github.com/Netflix/vmaf
19. Blender Studio pipeline / dev docs — https://studio.blender.org ; Blender CLI — https://docs.blender.org/manual/en/latest/advanced/command_line/
20. CGWire Kitsu (open-source production tracker) — https://www.cg-wire.com/kitsu
21. Autodesk Flow Production Tracking (ShotGrid) — https://help.autodesk.com/view/SGSUB/ENU/
22. ftrack — https://www.ftrack.com
23. Remotion docs (rendering, concurrency) — https://www.remotion.dev/docs
24. Anthropic, "Building effective agents" (orchestrator-worker, evaluator-optimizer patterns) — https://www.anthropic.com/engineering/building-effective-agents
25. Claude Code hooks reference — https://code.claude.com/docs/en/hooks
26. YouTube recommended upload encoding settings — https://support.google.com/youtube/answer/1722171
27. Pixar in a Box (pipeline/story stages) — https://www.khanacademy.org/computing/pixar
28. Community: r/editors, r/vfx, r/ClaudeAI, r/LocalLLaMA — NOT searched this session (web search tool returned no Reddit results; no claim in this document depends on them).

**Verification gaps (do before hard-coding):** exact Netflix true-peak figure for the target title; Harding/Ofcom numeric limits and a validated analyzer; current Claude Code subagent frontmatter defaults and hook event names; current platform encoding recommendations and AI-disclosure rules; real per-second prices of chosen AI video APIs; ffmpeg log-format regexes against the pinned ffmpeg build.
