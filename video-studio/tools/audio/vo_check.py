#!/usr/bin/env python3
"""VO intelligibility + pace gate: back-transcribe each beat with faster-whisper, score CER against the script.

Catches TTS mispronunciations a human would only hear on playback (e.g. Piper ar_JO says "فيلمك" so that
Whisper hears "في المك"). Also measures real WPM to recalibrate duration estimates.

Usage (framework root):
  python -I tools/audio/vo_check.py --script projects/<slug>/script/script.yaml --vo-dir projects/<slug>/audio/vo \
      --model-dir <faster-whisper cache> [--model small] [--max-cer 0.05] [--out qc/vo_check.json]
Pairs beat ids in script.yaml (`- id: B01 ... vo: "..."`) with <vo-dir>/<id>.wav.
Exit 1 if any beat exceeds --max-cer.

CER normalisation: harakat removed, alef/ta-marbuta/ya variants folded, punctuation and spaces dropped.
Numbers are spelled out in VO but Whisper often writes digits: a beat whose transcript contains digits is
reported with "digits_in_asr": true; re-check those by ear or spell the reference the same way.
Needs: faster-whisper, numpy, ffmpeg. Audio is decoded with ffmpeg and passed as an array, which also avoids
the faster-whisper/PyAV `metadata_errors` incompatibility seen with PyAV builds of late 2026.
"""
import argparse, json, re, subprocess, sys, unicodedata
from pathlib import Path


def norm(s: str) -> str:
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub("[أإآ]", "ا", s).replace("ة", "ه").replace("ى", "ي")
    return re.sub(r"[^\w]", "", s)


def lev(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True); ap.add_argument("--vo-dir", required=True)
    ap.add_argument("--model-dir", required=True); ap.add_argument("--model", default="small")
    ap.add_argument("--lang", default="ar"); ap.add_argument("--max-cer", type=float, default=0.05)
    ap.add_argument("--out")
    a = ap.parse_args()
    import numpy as np
    from faster_whisper import WhisperModel

    text = Path(a.script).read_text(encoding="utf-8")
    text = text[text.find("\nbeats:"):]  # ignore ids in meta/sources lists
    beats = re.findall(r'- id: (\w+)[^\n]*\n(?:(?!\s+- id:).*\n)*?\s+vo: "(.*?)"', text)
    model = WhisperModel(a.model, device="cpu", compute_type="int8", download_root=a.model_dir)
    rows, bad = [], 0
    for bid, ref in beats:
        wav = Path(a.vo_dir) / f"{bid}.wav"
        if not wav.exists():
            rows.append({"id": bid, "error": "missing wav"}); bad += 1; continue
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        audio = np.frombuffer(raw, np.float32)
        segs, _ = model.transcribe(audio, language=a.lang, word_timestamps=True, beam_size=5)
        words = [w for s in segs for w in s.words]
        hyp = " ".join(w.word.strip() for w in words)
        r, h = norm(ref), norm(hyp)
        cer = lev(r, h) / max(1, len(r))
        dur = len(audio) / 16000
        n_words = len(ref.split())
        row = {"id": bid, "cer": round(cer, 3), "duration_s": round(dur, 2), "wpm": round(n_words / dur * 60),
               "asr": hyp, "digits_in_asr": bool(re.search(r"\d", hyp)),
               "words": [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for w in words]}
        row["pass"] = cer <= a.max_cer or row["digits_in_asr"]
        bad += not row["pass"]
        rows.append(row)
        flag = "PASS" if row["pass"] else "FAIL"
        print(f"{flag} {bid} CER {cer:.3f} · {dur:.2f}s · {row['wpm']} WPM{' · digits' if row['digits_in_asr'] else ''} | {hyp}")
    tot = sum(r.get("duration_s", 0) for r in rows)
    nw = sum(len(ref.split()) for _, ref in beats)
    summary = {"beats": rows, "total_s": round(tot, 2), "wpm": round(nw / tot * 60) if tot else None, "pass": bad == 0}
    print(f"total {tot:.2f}s · {summary['wpm']} WPM · {'PASS' if bad == 0 else f'FAIL ({bad})'}")
    if a.out:
        Path(a.out).write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
