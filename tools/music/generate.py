#!/usr/bin/env python3
"""Deterministic music generator. Usage: python3 tools/music/generate.py [cue ...]
Writes OGG Vorbis (44.1 kHz stereo, libvorbis q3) to game/assets/music/."""
import os, sys, subprocess, tempfile
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import synth as S
import cues

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'game', 'assets', 'music')


def build(name):
    fn, loop, lufs = cues.CUES[name]
    sc, rt60 = fn()
    x = sc.render(rt60=rt60)
    x, l, tp = S.finalize(x, lufs)
    os.makedirs(OUT, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        wav = os.path.join(td, name + '.wav')
        sf.write(wav, x.T.astype(np.float32), S.SR, subtype='FLOAT')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-c:a', 'libvorbis', '-q:a', '3',
                        os.path.join(OUT, name + '.ogg')], check=True)
    print(f'{name:20s} {x.shape[1]/S.SR:6.1f}s  {l:6.1f} LUFS  tp {tp:5.1f} dB  loop={loop}', flush=True)


if __name__ == '__main__':
    for n in (sys.argv[1:] or list(cues.CUES)):
        build(n)
