#!/usr/bin/env python3
"""Local/free TTS fallback (CPU) using Piper (piper-tts >= 1.9).

Usage:
  tts_local.py --voice /path/ar_JO-kareem-medium.onnx --text "..." --out out.wav [--tashkeel] [--length-scale 1.0]
  tts_local.py --voice en.onnx --text-file script.txt --out out.wav --words-json words.json

--tashkeel : (Arabic voices) enable Piper's built-in diacritizer if the voice supports it.
--strip-diacritics : remove harakat before synthesis (A/B test).
Prints: duration, wall time, real-time factor (RTF). Optional word timing JSON is *estimated*
from phoneme alignments when available, else proportional by characters.
Voices are untrusted downloads: pass paths, run with `python -I`.
"""
import argparse, json, re, time, wave, sys, unicodedata

def strip_harakat(s):
    return "".join(c for c in s if unicodedata.category(c) != "Mn" or c in "ٕٔ" and False)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", required=True)
    ap.add_argument("--text"); ap.add_argument("--text-file")
    ap.add_argument("--out", required=True)
    ap.add_argument("--tashkeel", action="store_true")
    ap.add_argument("--strip-diacritics", action="store_true")
    ap.add_argument("--length-scale", type=float, default=1.0, help=">1 slower")
    ap.add_argument("--noise-scale", type=float, default=0.667)
    ap.add_argument("--noise-w", type=float, default=0.8)
    ap.add_argument("--words-json")
    a = ap.parse_args()
    text = a.text or open(a.text_file, encoding="utf-8").read()
    if a.strip_diacritics: text = strip_harakat(text)
    import warnings; warnings.filterwarnings("ignore")
    from piper import PiperVoice
    from piper.config import SynthesisConfig
    v = PiperVoice.load(a.voice)
    cfg = SynthesisConfig(length_scale=a.length_scale, noise_scale=a.noise_scale, noise_w_scale=a.noise_w)
    t0 = time.time()
    if a.tashkeel:
        try: v.use_tashkeel = True
        except Exception as e: print("tashkeel unsupported:", e, file=sys.stderr)
    sr = v.config.sample_rate
    import numpy as np
    chunks = []
    for ch in v.synthesize(text, syn_config=cfg):
        chunks.append(np.frombuffer(ch.audio_int16_bytes, dtype=np.int16))
    audio = np.concatenate(chunks) if chunks else np.zeros(1, dtype=np.int16)
    with wave.open(a.out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(audio.tobytes())
    dur = len(audio) / sr; wall = time.time() - t0
    print(json.dumps({"out": a.out, "sr": sr, "duration_s": round(dur, 2), "wall_s": round(wall, 2), "rtf": round(wall / dur, 3)}))
    if a.words_json:  # proportional estimate (Piper has no word timestamps)
        words = text.split(); tot = sum(len(w) for w in words) or 1; t = 0.0; out = []
        for w in words:
            d = dur * len(w) / tot; out.append({"w": w, "start": round(t, 3), "end": round(t + d, 3)}); t += d
        json.dump(out, open(a.words_json, "w", ensure_ascii=False), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
