#!/usr/bin/env python3
"""Build the knowledge-base synthesis layer from research/*.md.

Outputs:
  knowledge/CLAIMS.md          — every "Key claims" row (C-NN-xxx) across all reports, grouped by domain
  knowledge/EVIDENCE-PROFILE.md — per-report evidence profile: how many claims/tags are T, E1..E5, K;
                                  V3 (fast-decaying) share; word count; source count. The "health" of the KB.

Usage: python3 build_claims.py [--root video-studio]
Re-run after any research update. Pure stdlib.
"""
import glob
import os
import re
import sys
from collections import Counter

ROOT = sys.argv[sys.argv.index("--root") + 1] if "--root" in sys.argv else os.path.join(os.path.dirname(__file__), "..", "..")
RES = os.path.join(ROOT, "research")
OUT = os.path.join(ROOT, "knowledge")

TAG_RE = re.compile(r"\[(T|E[1-5]|K)(?:[/·][^\]]*)?\]")
VOL_RE = re.compile(r"·(V[123])")
ROW_RE = re.compile(r"^\|\s*(C-\d{2}-\d{3})\s*\|(.*)\|\s*$")
URL_RE = re.compile(r"https?://[^\s)>\]|]+")

DOMAIN = {
    "01": "Scriptwriting", "02": "Directing & cinematography", "03": "Editing & montage",
    "04": "2D motion styles", "05": "Animation principles & motion math", "06": "Sound, music, VO",
    "07": "AI video generation", "08": "AI image generation", "09": "Code-driven video",
    "10": "Blender pipeline", "11": "Hybrid 3D→AI", "12": "2D cartoon consistency",
    "13": "Attention, retention, platforms", "14": "Color, typography, Arabic", "15": "Pipeline, QA, agents",
    "16": "Genres & formats", "17": "3D/CGI styles",
}


def level_of(tag_cell):
    m = TAG_RE.search(tag_cell)
    return m.group(1) if m else "untagged"


def main():
    os.makedirs(OUT, exist_ok=True)
    claims, profile = [], []
    for path in sorted(glob.glob(os.path.join(RES, "[0-9][0-9]-*.md"))):
        nn = os.path.basename(path)[:2]
        text = open(path, encoding="utf-8").read()
        rows = []
        for line in text.splitlines():
            m = ROW_RE.match(line)
            if m:
                cells = [c.strip() for c in m.group(2).split("|")]
                # expected: claim | value | tag | source  (be tolerant of extra/missing cells)
                claim = cells[0] if cells else ""
                value = cells[1] if len(cells) > 1 else ""
                tag = next((c for c in cells if TAG_RE.search(c)), cells[2] if len(cells) > 2 else "")
                src = " ".join(URL_RE.findall(" ".join(cells[2:]))) or (cells[-1] if cells else "")
                rows.append((m.group(1), claim, value, tag, src))
        claims.append((nn, rows))
        all_tags = [t.group(1) for t in TAG_RE.finditer(text)]
        vols = VOL_RE.findall(text)
        c = Counter(all_tags)
        cl = Counter(level_of(r[3]) for r in rows)
        profile.append({
            "nn": nn, "words": len(text.split()), "claims": len(rows),
            "tags": len(all_tags), "c": c, "cl": cl,
            "v3": (vols.count("V3") / len(vols)) if vols else 0.0,
            "urls": len(set(URL_RE.findall(text))),
            "has_gaps": bool(re.search(r"^#+ .*(Gaps|unverified)", text, re.M | re.I)),
        })

    # ---- CLAIMS.md
    out = ["# سجل الادعاءات — Claims Registry", "",
           "> مولَّد آلياً بواسطة `tools/kb/build_claims.py` من جداول \"Key claims\" في `research/`. لا تحرره يدوياً — حرّر التقرير وأعد التوليد.",
           "> الوسوم حسب `00-methodology/RESEARCH-METHOD.md`: T مختبر · E1 بحث محكم · E2 مصدر رسمي · E3 بيانات واسعة · E4 إجماع خبراء · E5 رأي مفرد · K غير متحقق. V3 = يُعاد التحقق كل 90 يوماً.", ""]
    total = sum(len(r) for _, r in claims)
    out.append(f"**إجمالي الادعاءات المسجلة: {total}**\n")
    for nn, rows in claims:
        out.append(f"## {nn} — {DOMAIN.get(nn, '')} ({len(rows)})\n")
        if not rows:
            out.append("_لا يوجد جدول Key claims بعد في هذا التقرير._\n")
            continue
        out.append("| ID | Claim | Value | Evidence | Source |")
        out.append("|---|---|---|---|---|")
        for cid, claim, value, tag, src in rows:
            esc = lambda s: s.replace("|", "\\|")[:400]
            out.append(f"| {cid} | {esc(claim)} | {esc(value)} | {esc(tag)} | {esc(src)} |")
        out.append("")
    open(os.path.join(OUT, "CLAIMS.md"), "w", encoding="utf-8").write("\n".join(out))

    # ---- EVIDENCE-PROFILE.md
    lv = ["T", "E1", "E2", "E3", "E4", "E5", "K"]
    out = ["# الملف الصحي لقاعدة المعرفة — Evidence Profile", "",
           "> مولَّد آلياً. يقيس **قوة الأدلة** في كل مجال: كم من الوسوم مُختبَر محلياً (T) أو من مصدر رسمي/بحث (E1–E2)، وكم رأي مفرد (E5) أو غير متحقق (K).",
           "> **قاعدة القراءة:** مجال نسبة (T+E1+E2) فيه منخفضة ونسبة K عالية = مجال يُعامَل كفرضيات ويحتاج دورة تحقق قبل الاعتماد عليه في قرارات مكلفة.", "",
           "| # | المجال | كلمات | ادعاءات مفتاحية | وسوم | " + " | ".join(lv) + " | قوة (T+E1+E2)% | K% | V3% | روابط | قسم فجوات |",
           "|---|---|---|---|---|" + "---|" * len(lv) + "---|---|---|---|---|"]
    tot = Counter()
    for p in profile:
        n = max(1, p["tags"])
        strong = sum(p["c"][x] for x in ("T", "E1", "E2")) / n * 100
        kk = p["c"]["K"] / n * 100
        tot.update(p["c"])
        out.append(f"| {p['nn']} | {DOMAIN.get(p['nn'], '')} | {p['words']:,} | {p['claims']} | {p['tags']} | "
                   + " | ".join(str(p["c"][x]) for x in lv)
                   + f" | {strong:.0f}% | {kk:.0f}% | {p['v3']*100:.0f}% | {p['urls']} | {'✓' if p['has_gaps'] else '✗'} |")
    n = max(1, sum(tot.values()))
    out += ["", f"**المجموع:** {sum(p['words'] for p in profile):,} كلمة · {sum(p['claims'] for p in profile)} ادعاء مفتاحي · "
            f"{sum(tot.values())} وسماً · قوة {sum(tot[x] for x in ('T','E1','E2'))/n*100:.0f}% · K {tot['K']/n*100:.0f}%", ""]
    open(os.path.join(OUT, "EVIDENCE-PROFILE.md"), "w", encoding="utf-8").write("\n".join(out))
    print(f"claims={total} files={len(profile)} -> {OUT}")


if __name__ == "__main__":
    main()
