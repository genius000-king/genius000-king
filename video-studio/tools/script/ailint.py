#!/usr/bin/env python3
"""Usage: ailint.py script.yaml|beats.txt [en|ar] [wpm]  (wpm default: en 155, ar 100 = measured Piper ar_JO; calibrate with tools/audio/vo_check.py)
     -> prints (beat, rule, detail) + word count / est. seconds @155 WPM"""
import re, sys, statistics
BAN = [r"\bdelve\w*", r"\btapestry\b", r"\btestament\b", r"\bin today'?s (fast[- ]paced|digital) world\b",
 r"\blet'?s (dive|unpack)\b", r"\bit'?s (important|worth) to note\b", r"\bin conclusion\b", r"\bat the end of the day\b",
 r"\b(game[- ]changer|seamless(ly)?|robust|leverage[ds]?|harness(es|ed|ing)?|unlock(s|ed|ing)?)\b",
 r"\bnot (just|only|merely)\b.{0,60}\bbut\b", r"\bhave you ever wondered\b", r"\bimagine a world\b",
 r"\b(ever-evolving|rapidly evolving) landscape\b", r"\bjourney\b", r"\brealm\b", r"\bpivotal\b", r"\bmeticulous(ly)?\b"]
BAN_AR = [r"في عالم اليوم", r"لا شك أن", r"من الجدير بالذكر", r"في الختام", r"هل تعلم أن", r"رحلة"]
def words(t): return re.findall(r"[\w']+", t, flags=re.U)
def lint(beats, lang="en", wpm=155):
    out=[]; allv=" ".join(beats)
    for i,b in enumerate(beats,1):
        for pat in (BAN if lang=="en" else BAN_AR):
            for m in re.finditer(pat,b,flags=re.I|re.U): out.append((i,"BAN",m.group(0)))
        for s in [s for s in re.split(r"[.!?؟]+",b) if s.strip()]:
            if len(words(s))>25: out.append((i,"LONG_SENTENCE",len(words(s))))
        if len(words(b))>45: out.append((i,"BEAT_TOO_LONG",len(words(b))))
    n=len(words(allv)); em=allv.count("—")
    if n and em/n*150>1: out.append((0,"EM_DASH_DENSITY",round(em/n*150,2)))
    sl=[len(words(s)) for s in re.split(r"[.!?؟]+",allv) if s.strip()]
    if len(sl)>5 and statistics.pstdev(sl)<4: out.append((0,"UNIFORM_RHYTHM",round(statistics.pstdev(sl),2)))
    tri=len(re.findall(r"\w+, \w+,? and \w+",allv))
    if n and tri/n*200>1: out.append((0,"TRICOLON_DENSITY",tri))
    return out, n, round(n/wpm*60,1)
if __name__=="__main__":
    f=sys.argv[1]; lang=sys.argv[2] if len(sys.argv)>2 else "en"
    if f.endswith((".yaml",".yml")):
        import yaml; d=yaml.safe_load(open(f,encoding="utf-8")); beats=[b["vo"] for b in d["beats"]]
    else: beats=[l.strip() for l in open(f,encoding="utf-8") if l.strip()]
    wpm=float(sys.argv[3]) if len(sys.argv)>3 else (100 if lang=="ar" else 155)
    issues,n,sec=lint(beats,lang,wpm)
    for i in issues: print(i)
    print(f"words={n} est_seconds@{wpm:g}wpm={sec}")
