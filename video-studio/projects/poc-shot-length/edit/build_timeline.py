#!/usr/bin/env python3
"""G6 timeline for poc-shot-length: VO durations -> scene lengths -> Remotion spec + VO track + SFX cues.

Run from the framework root:
  python3 -I projects/poc-shot-length/edit/build_timeline.py
Writes edit/spec.json (Remotion --props), audio/vo/vo_track.wav, audio/sfx/cues.json, edit/timeline.json.
Captions use the SCRIPT words (correct spelling) on WHISPER word timings when counts match,
else proportional timing inside Whisper's speech span.
"""
import json, re, subprocess, unicodedata, wave
from pathlib import Path

P = Path(__file__).resolve().parents[1]
FPS, TR = 30, 12                    # transition = 12 frames (0.4 s), spring-timed in the kit
LEAD0, LEAD, TAIL, END_HOLD = 0.45, 0.15, 0.30, 1.6

script = (P / "script/script.yaml").read_text(encoding="utf-8")
beats = re.findall(r'- id: (B\d+).*?vo: "(.*?)"', script, re.S)
asr = {json.loads(l)["file"].split("_")[0]: json.loads(l) for l in (P / "audio/vo/asr_words.jsonl").open(encoding="utf-8")}

def dur(f):
    with wave.open(str(f)) as w: return w.getnframes() / w.getframerate()

def plain(s):  # captions: drop harakat for social readability (14§5.11)
    return "".join(c for c in s if unicodedata.category(c) != "Mn")

SCENES = {
    "B01": dict(type="title", transitionOut="zoomThrough", kicker="حقيقة في المونتاج",
                title="كل 4 ثوانٍ… قَطع", subtitle="ولم تلاحظ"),
    "B02": dict(type="parallax", transitionOut="pushBlur", kicker="Cutting et al. · 2011",
                title="160 فيلمًا من هوليوود · 75 عامًا"),
    "B03": dict(type="counter", transitionOut="zoomThrough", kicker="الثلاثينيات ← بعد 2000",
                counter={"from": 10, "to": 4, "label": "ثوانٍ لكل لقطة", "suffix": ""}),
    "B04": dict(type="parallax", transitionOut="pushBlur", kicker="Cutting et al. · 2010",
                title="إيقاع القطع يشبه تقلّب انتباهك"),
    "B05": dict(type="title", transitionOut="cut", kicker="الجزء الثاني قريبًا",
                title="مصمَّم على مقاس تركيزك",
                subtitle="Cutting et al. 2010 · 2011"),
}

t_scene, scenes, captions, vo_starts, sfx = 0.0, [], [], [], []
n = len(beats)
for i, (bid, vo) in enumerate(beats):
    d = dur(P / f"audio/vo/{bid}.wav")
    has_in = i > 0
    has_out = i < n - 1 and SCENES[bid]["transitionOut"] != "cut"
    vo_start = t_scene + (TR / FPS + LEAD if has_in else LEAD0)
    sec = (vo_start - t_scene) + d + TAIL + (TR / FPS if has_out else END_HOLD)
    sec = round(sec * FPS) / FPS
    scenes.append({"id": bid, "seconds": sec, **SCENES[bid]})
    vo_starts.append(round(vo_start, 3))
    # captions
    words = vo.split()
    a = asr[bid]
    if len(a["words"]) == len(words):
        spans = [(w[1], w[2]) for w in a["words"]]
        mode = "asr"
    else:
        s0, s1 = a["speech"]; tot = sum(len(w) for w in words); t = s0; spans = []
        for w in words:
            dd = (s1 - s0) * len(w) / tot; spans.append((t, t + dd)); t += dd
        mode = f"proportional (asr {len(a['words'])} vs script {len(words)} words)"
    print(f"{bid}: vo {d:.2f}s @ {vo_start:.2f}s, scene {sec:.2f}s, captions {mode}")
    for k, (w, (s, e)) in enumerate(zip(words, spans)):
        st, en = (vo_start + s) * 1000, (vo_start + e) * 1000
        captions.append({"text": ("" if k == 0 else " ") + plain(w), "startMs": round(st), "endMs": round(en),
                         "timestampMs": round((st + en) / 2), "confidence": 1})
    if has_out:  # whoosh peaks at the middle of the transition
        t_cut = t_scene + sec - TR / FPS
        sfx.append({"file": str(P / "audio/sfx/whoosh.wav"), "time_s": round(t_cut + TR / FPS / 2, 3),
                    "anchor": "peak", "peak_ms": 260, "gain_db": -14})
    t_scene += sec - (TR / FPS if has_out else 0)

total = t_scene
spec = {"spec": {"rtl": True, "transitionFrames": TR, "scenes": scenes, "captions": captions}}
(P / "edit/spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")

# VO track on the final timeline (48 kHz mono)
inputs, filt = [], []
for i, (bid, _) in enumerate(beats):
    inputs += ["-i", str(P / f"audio/vo/{bid}.wav")]
    filt.append(f"[{i}:a]aresample=48000,adelay={int(vo_starts[i]*1000)}:all=1[a{i}]")
filt.append("".join(f"[a{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0,apad,atrim=0:{total:.3f}[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[out]",
                "-ac", "1", "-c:a", "pcm_s24le", str(P / "audio/vo/vo_track.wav")], check=True)

# SFX: the opening hit lands with the first title word
sfx.insert(0, {"file": str(P / "audio/sfx/hit.wav"), "time_s": 0.30, "anchor": "onset", "gain_db": -12})
(P / "audio/sfx").mkdir(exist_ok=True)
(P / "audio/sfx/cues.json").write_text(json.dumps({"fps": FPS, "cues": sfx}, indent=1), encoding="utf-8")
(P / "edit/timeline.json").write_text(json.dumps({"total_s": round(total, 3), "vo_starts": vo_starts,
    "scenes": [{"id": s["id"], "seconds": s["seconds"]} for s in scenes]}, indent=1), encoding="utf-8")
print(f"total {total:.2f}s · {len(captions)} caption words · {len(sfx)} sfx cues")
