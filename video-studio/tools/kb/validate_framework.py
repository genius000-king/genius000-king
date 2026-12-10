#!/usr/bin/env python3
"""Validate the Video Studio framework structure (stdlib only).

Checks
  skills/*/SKILL.md   frontmatter name == folder, description present and <= 1024 chars,
                      required sections, line budget, path note, tool/research paths exist
  agents/*.md         frontmatter name == file stem, description, tools, model;
                      every skill named in "Load and follow these skills" exists
  commands/*.md       frontmatter description
  AGENTS.md           every agent and skill exists in the team table and vice versa
  .claude-plugin/plugin.json  parses, name matches

Usage: python3 tools/kb/validate_framework.py [--root FRAMEWORK_ROOT] [--max-lines 220]
Exit code 0 = PASS, 1 = errors found.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED_SKILL_SECTIONS = ["Scope", "Rules (MUST)", "Quality gate", "References"]
PATH_RE = re.compile(r"(?:^|(?<=[\s`(\"']))((?:tools|research|templates|knowledge|00-methodology)/[^\s`)\"'|,]+)", re.M)


def frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    if end < 0:
        return {}
    out = {}
    for line in text[4:end].splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def check_paths(root: Path, rel: str, text: str, errors: list[str]) -> None:
    for m in PATH_RE.finditer(text):
        p = m.group(1).rstrip(".,;:)")
        if any(ch in p for ch in "<>*{}$"):
            continue  # placeholder or glob
        if p.startswith("research/") and re.fullmatch(r"research/\d\d", p):
            if not list(root.glob(p + "-*.md")):
                errors.append(f"{rel}: missing {p}-*.md")
            continue
        target = root / p
        if not target.exists():
            # allow research/NN-name without .md and section suffixes like research/14§5
            stem = re.split(r"[§#]", p)[0]
            if not (root / stem).exists() and not list(root.glob(stem + "*")):
                errors.append(f"{rel}: path not found: {p}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    ap.add_argument("--max-lines", type=int, default=220)
    a = ap.parse_args()
    root = Path(a.root).resolve()
    errors: list[str] = []
    warns: list[str] = []

    skills = {}
    for sk in sorted((root / "skills").glob("*/SKILL.md")):
        rel = str(sk.relative_to(root))
        t = sk.read_text(encoding="utf-8")
        fm = frontmatter(t)
        name = sk.parent.name
        skills[name] = sk
        if fm.get("name") != name:
            errors.append(f"{rel}: frontmatter name {fm.get('name')!r} != folder {name!r}")
        d = fm.get("description", "")
        if not d:
            errors.append(f"{rel}: missing description")
        elif len(d) > 1024:
            errors.append(f"{rel}: description {len(d)} chars > 1024")
        for sec in REQUIRED_SKILL_SECTIONS:
            if f"## {sec}" not in t:
                errors.append(f"{rel}: missing section '## {sec}'")
        n = t.count("\n") + 1
        if n > a.max_lines:
            warns.append(f"{rel}: {n} lines > {a.max_lines}")
        if "**Paths:**" not in t:
            errors.append(f"{rel}: missing framework path note")
        if ".claude/skills" in t or ".claude/agents" in t or "video-studio/" in t:
            errors.append(f"{rel}: hard-coded install path (.claude/ or video-studio/)")
        check_paths(root, rel, t, errors)

    agents = {}
    for ag in sorted((root / "agents").glob("*.md")):
        rel = str(ag.relative_to(root))
        t = ag.read_text(encoding="utf-8")
        fm = frontmatter(t)
        agents[ag.stem] = ag
        if fm.get("name") != ag.stem:
            errors.append(f"{rel}: frontmatter name {fm.get('name')!r} != file {ag.stem!r}")
        for k in ("description", "tools", "model"):
            if not fm.get(k):
                errors.append(f"{rel}: missing frontmatter '{k}'")
        m = re.search(r"Load and follow these skills:(.*)", t)
        if not m:
            errors.append(f"{rel}: no 'Load and follow these skills' line")
        else:
            for s in re.findall(r"`([a-z0-9-]+)`", m.group(1)):
                if s not in skills and s != "studio-director":
                    errors.append(f"{rel}: references unknown skill `{s}`")
        check_paths(root, rel, t, errors)

    for c in sorted((root / "commands").glob("*.md")):
        rel = str(c.relative_to(root))
        t = c.read_text(encoding="utf-8")
        if not frontmatter(t).get("description"):
            errors.append(f"{rel}: missing frontmatter description")
        check_paths(root, rel, t, errors)

    am = root / "AGENTS.md"
    if not am.exists():
        errors.append("AGENTS.md missing")
    else:
        t = am.read_text(encoding="utf-8")
        rows = re.findall(r"^\| ([a-z-]+)(?: \(you\))? \|", t, re.M)
        for ag in agents:
            if ag not in rows:
                errors.append(f"AGENTS.md: team table lacks agent {ag}")
        for r in rows:
            if r not in agents and r != "studio-director":
                errors.append(f"AGENTS.md: team row {r} has no agents/{r}.md")
        for s in skills:
            if not re.search(r"(?<![a-z-])" + re.escape(s) + r"(?![a-z-])", t):
                errors.append(f"AGENTS.md: skill {s} not mentioned")
        check_paths(root, "AGENTS.md", t, errors)

    pj = root / ".claude-plugin" / "plugin.json"
    try:
        meta = json.loads(pj.read_text(encoding="utf-8"))
        if meta.get("name") != "video-studio":
            warns.append(f"plugin.json name is {meta.get('name')!r}")
    except Exception as e:  # noqa: BLE001
        errors.append(f"plugin.json: {e}")

    print(f"skills {len(skills)} · agents {len(agents)} · commands {len(list((root/'commands').glob('*.md')))}")
    for w in warns:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print("PASS" if not errors else f"FAIL ({len(errors)} errors)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
