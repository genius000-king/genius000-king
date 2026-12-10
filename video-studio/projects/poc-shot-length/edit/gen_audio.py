#!/usr/bin/env python3
"""Original, synthesized music bed + SFX for poc-shot-length (no licensing questions).
Usage: python -I gen_audio.py <total_seconds>   (needs numpy, soundfile)
Writes audio/music/bed.wav (48 kHz stereo), audio/sfx/whoosh.wav, audio/sfx/hit.wav.
Bed: Am–F–C–G at 96 BPM; soft detuned-saw pad, sub pulse on beats, ticks from bar 3 (energy rises
after the hook), filter opens over the piece (progressive contrast, Block).
"""
import sys
from pathlib import Path
import numpy as np, soundfile as sf

P = Path(__file__).resolve().parents[1]
SR = 48000
T = float(sys.argv[1]) + 2.5
rng = np.random.default_rng(7)
t = np.arange(int(T * SR)) / SR

def onepole_lp(x, a):  # a: per-sample coefficient array or scalar (0..1, higher = brighter)
    y = np.empty_like(x); acc = 0.0
    a = np.broadcast_to(a, x.shape)
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc); y[i] = acc
    return y

def saw(f, ph=0.0):
    return 2 * ((t * f + ph) % 1.0) - 1

BPM = 96; beat = 60 / BPM; bar = 4 * beat
chords = [(57, 60, 64), (53, 57, 60), (48, 55, 64), (55, 59, 62)]  # Am F C G (MIDI)
mtof = lambda m: 440 * 2 ** ((m - 69) / 12)

pad = np.zeros_like(t)
for k in range(int(T / (2 * bar)) + 1):
    t0 = k * 2 * bar; ch = chords[k % 4]
    env = np.clip((t - t0) / 0.6, 0, 1) * np.clip((t0 + 2 * bar + 0.5 - t) / 0.8, 0, 1)
    if not env.any(): continue
    for m in ch:
        for det in (-0.08, 0.0, 0.07):
            pad += env * saw(mtof(m - 12) * 2 ** (det / 12), rng.random()) / 9
cut = np.interp(t, [0, T * 0.35, T], [0.035, 0.06, 0.10])          # filter opens over time
pad = onepole_lp(onepole_lp(pad, cut), cut)

sub = np.zeros_like(t)
for b in np.arange(0, T, beat):
    m = (t >= b) & (t < b + 0.35); tt = t[m] - b
    sub[m] += np.sin(2 * np.pi * (48 + 40 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9)
ticks = np.zeros_like(t)
for b in np.arange(2 * bar, T, beat / 2):
    m = (t >= b) & (t < b + 0.05); tt = t[m] - b
    ticks[m] += rng.standard_normal(m.sum()) * np.exp(-tt * 90)
ticks = ticks - onepole_lp(ticks, 0.3)                                   # crude high-pass

mono = 0.55 * pad + 0.35 * sub + 0.06 * ticks
fade = np.clip(t / 0.8, 0, 1) * np.clip((T - t) / 2.0, 0, 1)
L = mono * fade; R = np.roll(mono, int(0.011 * SR)) * fade               # Haas widening on a copy
st = np.stack([L, R], 1); st /= np.abs(st).max() / 0.5
(P / "audio/music").mkdir(parents=True, exist_ok=True); (P / "audio/sfx").mkdir(parents=True, exist_ok=True)
sf.write(P / "audio/music/bed.wav", st, SR, subtype="PCM_24")

# whoosh: band-limited noise, filter sweep up then down, peak at 260 ms
n = int(0.62 * SR); tw = np.arange(n) / SR
env = np.exp(-((tw - 0.26) / 0.11) ** 2)
sweep = np.interp(tw, [0, 0.26, 0.62], [0.02, 0.35, 0.03])
w = onepole_lp(rng.standard_normal(n), sweep); w = w - onepole_lp(w, 0.01)
w = w * env; w /= np.abs(w).max() / 0.8
sf.write(P / "audio/sfx/whoosh.wav", np.stack([w, np.roll(w, 300)], 1), SR, subtype="PCM_24")

# hit: sub boom + short noise transient
n = int(1.4 * SR); th = np.arange(n) / SR
boom = np.sin(2 * np.pi * (42 + 70 * np.exp(-th * 25)) * th) * np.exp(-th * 3.2)
trans = onepole_lp(rng.standard_normal(n), 0.5) * np.exp(-th * 60) * 0.5
h = boom + trans; h /= np.abs(h).max() / 0.85
sf.write(P / "audio/sfx/hit.wav", np.stack([h, h], 1), SR, subtype="PCM_24")
print("bed", round(T, 2), "s · whoosh · hit")
