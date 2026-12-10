#!/usr/bin/env python3
"""Sound design for «ما تبقّى»: every sound synthesised here (no samples, no licences).

Usage: python3 -I design.py OUT_DIR
Writes stems (ambience, wind, foley, fire, score) and premix.wav, 48 kHz stereo float.
Event times come from the picture (frame f -> (f-1)/24 s), see blender/library_anim.py.

Sound arc (mirrors the picture): near-silence + clock (calm) -> wind rises with the page -> rattle + rumble
(threat) -> whoosh and a flock of wings (release) -> the wind DROPS for the ignition (contrast before the hit)
-> fire roar, crackle, the boom -> hard cut to silence -> the clock again, one low note under the title.
"""
import sys
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
OUT.mkdir(parents=True, exist_ok=True)
SR = 48000
DUR = 32.0
N = int(DUR * SR)
t = np.arange(N) / SR
rng = np.random.default_rng(2026)
F = lambda frame: (frame - 1) / 24.0          # picture frame -> seconds


def env(points):
    """Piecewise-linear envelope from [(time_s, gain), ...]."""
    ts, gs = zip(*points)
    return np.interp(t, ts, gs)


def bp(x, lo, hi, order=2):
    return signal.sosfilt(signal.butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def lp(x, fc, order=2):
    return signal.sosfilt(signal.butter(order, fc, "lowpass", fs=SR, output="sos"), x)


def hp(x, fc, order=2):
    return signal.sosfilt(signal.butter(order, fc, "highpass", fs=SR, output="sos"), x)


def noise(n=N):
    return rng.standard_normal(n)


def brown(n=N):
    b = np.cumsum(rng.standard_normal(n))
    b = hp(b, 20)
    return b / (np.abs(b).max() + 1e-9)


def stereo(m, pan=0.0):
    """Equal-power pan, pan in -1..1 (scalar or per-sample array)."""
    a = (np.asarray(pan) + 1) * np.pi / 4
    return np.stack([m * np.cos(a), m * np.sin(a)], 1)


def place(buf, sig, start_s, pan=0.0, gain=1.0):
    i = int(start_s * SR)
    if i >= len(buf):
        return
    s = sig[: len(buf) - i] * gain
    a = (pan + 1) * np.pi / 4
    buf[i:i + len(s), 0] += s * np.cos(a)
    buf[i:i + len(s), 1] += s * np.sin(a)


def db(x):
    return 10 ** (x / 20)


# ---------------------------------------------------------------- ambience: room tone + clock
amb = np.zeros((N, 2))
room = lp(noise(), 400) * 0.6 + lp(brown(), 120) * 0.8
room_env = env([(0, 1), (17.8, 1), (18.2, 0.4), (23.9, 0.4), (24.0, 0.0), (24.6, 0.0), (26.0, 0.8), (32, 0.6)])
amb += stereo(room * room_env * db(-36))        # audible: a silent opening reads as broken audio
amb[:, 1] = np.roll(amb[:, 1], 240)                  # decorrelate L/R a little: a room, not a mono hiss

def tick(level_db, bright=3200):
    n = int(0.06 * SR)
    k = np.exp(-np.arange(n) / (0.006 * SR)) * rng.standard_normal(n)
    body = np.sin(2 * np.pi * 1850 * np.arange(n) / SR) * np.exp(-np.arange(n) / (0.012 * SR))
    return bp(k, 900, bright) * 0.6 + body * 0.4

for k in range(0, 10):                                 # S1-S3: steady 1 s tick, then drowned by the storm
    place(amb, tick(0) * db(-21 - (2 * max(0, k - 6))), 0.35 + k * 1.0, pan=-0.35)
for k in range(0, 7):                                  # S7: the clock comes back
    place(amb, tick(0) * db(-22), 25.05 + k * 1.0, pan=-0.35)

# ---------------------------------------------------------------- wind: outside, then inside the room
wind_src = bp(noise(), 250, 1400) * 0.5 + bp(noise(), 90, 400) * 0.7
wob = 0.6 + 0.4 * np.sin(2 * np.pi * 0.23 * t + 1.0) * np.sin(2 * np.pi * 0.071 * t)
wind_env = env([(0, 0.3), (4.0, 0.3), (4.6, 0.45), (6.2, 0.35), (7.0, 0.4), (10.0, 0.75), (10.3, 1.0),
                (14.6, 1.0), (15.0, 0.12), (16.1, 0.05), (16.3, 0.2), (18, 0.25), (24.0, 0.0), (32, 0)])
wind = np.zeros((N, 2))
wind += stereo(wind_src * wob * wind_env * db(-20), pan=0.4 * np.sin(2 * np.pi * 0.09 * t))
# whistle through the window frame: narrow band, only while the wind is high
whistle = bp(noise(), 1150, 1240, order=4) * 6.0 * env([(0, 0), (9.5, 0), (11, 0.5), (14.5, 0.6), (15.0, 0), (32, 0)])
wind += stereo(whistle * db(-30), pan=0.2)

# ---------------------------------------------------------------- foley
fol = np.zeros((N, 2))

def rustle(dur, level_db, bright=6000):
    n = int(dur * SR)
    x = noise(n)
    grain = (rng.random(n) < 0.004) * rng.standard_normal(n) * 4     # paper crinkle clicks
    e = np.sin(np.pi * np.arange(n) / n) ** 0.7
    return hp(bp(x * 0.5 + grain, 1500, bright), 900) * e * db(level_db)

place(fol, rustle(1.7, -18), F(110), pan=0.15)        # S2: the page turns
place(fol, rustle(0.35, -24), F(146), pan=0.1)        # it settles

def knock(f0, decay, level_db):
    n = int(decay * 6 * SR)
    tt = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f0 * tt) + 0.5 * np.sin(2 * np.pi * f0 * 2.7 * tt)) * np.exp(-tt / decay)
    s += bp(rng.standard_normal(n), 400, 3000) * np.exp(-tt / (decay * 0.3)) * 0.5
    return s * db(level_db)

# S3: rattle of books in wooden shelves, density and level rising
t0, t1 = F(185), 10.0
for i in range(420):
    u = rng.random() ** 0.6
    ts = t0 + u * (t1 - t0)
    place(fol, knock(rng.uniform(180, 520), rng.uniform(0.01, 0.03), -38 + 11 * u), ts, pan=rng.uniform(-0.9, -0.2))
# the slide-out: a short wood-on-wood scrape
n = int(0.4 * SR)
scr = bp(noise(n), 300, 2500) * (0.5 + 0.5 * np.sin(2 * np.pi * 37 * np.arange(n) / SR)) * np.hanning(n)
place(fol, scr * db(-24), F(200), pan=-0.5)
# rumble under the rattle
rum = lp(brown(), 70) * env([(0, 0), (7.4, 0), (10.0, 1.0), (10.4, 0.5), (15.0, 0.2), (16, 0), (32, 0)])
fol += stereo(rum * db(-14))

# S4: the burst — a whoosh, then a flock of wings (each book: flaps at 3-5 Hz, its own pan and life)
n = int(1.6 * SR)
sweep = np.exp(-((np.arange(n) / SR - 0.35) ** 2) / 0.05)
wh = bp(noise(n), 200, 3000) * sweep
place(fol, wh * db(-10), F(244) - 0.3, pan=0.0)
for i in range(70):
    start = F(246) + rng.random() ** 1.4 * 3.4
    length = rng.uniform(1.5, 4.5)
    n = int(length * SR)
    tt = np.arange(n) / SR
    rate = rng.uniform(2.8, 4.8)
    flap = np.maximum(0, np.sin(2 * np.pi * rate * tt + rng.uniform(0, 6))) ** 3
    s = bp(rng.standard_normal(n), 300, 2200) * flap * np.hanning(n)
    place(fol, s * db(-30), start, pan=rng.uniform(-1, 1))
# candles snuffed: soft puffs
for k in range(6):
    n = int(0.25 * SR)
    puff = lp(rng.standard_normal(n), 900) * np.exp(-np.arange(n) / (0.05 * SR))
    place(fol, puff * db(-30), F(250 + 2 * k), pan=-0.7 if k < 3 else 0.7)

# ---------------------------------------------------------------- fire
fire = np.zeros((N, 2))
# S5 ignition: the page whoomphs into flame by the lamp
n = int(1.2 * SR)
tt = np.arange(n) / SR
whoomph = lp(rng.standard_normal(n), 600) * np.minimum(1, tt / 0.08) * np.exp(-tt / 0.35)
place(fire, whoomph * db(-12), F(388), pan=0.25)
# the burning page alone (S5): small crackle
roar_env = env([(0, 0), (16.1, 0), (16.4, 0.15), (18.0, 0.25), (19.5, 0.8), (22.4, 1.0), (22.6, 1.2), (23.5, 0.8),
                (23.95, 0.5), (24.0, 0.0), (32, 0)])
roar = lp(brown(), 300) * 0.9 + bp(noise(), 150, 900) * 0.35
roar *= 0.75 + 0.25 * lp(np.abs(noise()), 6) * 4                  # breathing of the fire
fire += stereo(roar * roar_env * db(-11), pan=0.3 * np.sin(2 * np.pi * 0.05 * t))
crackle_rate = env([(0, 0), (16.1, 0), (16.3, 25), (18, 40), (20, 160), (22.5, 260), (23.9, 120), (24.0, 0), (32, 0)])
cn = rng.random(N) < crackle_rate / SR
idx = np.nonzero(cn)[0]
for i in idx:
    n = int(rng.uniform(0.004, 0.02) * SR)
    c = rng.standard_normal(n) * np.exp(-np.arange(n) / (0.002 * SR))
    c = hp(c, 1500) if rng.random() < 0.7 else bp(c, 400, 2500)
    place(fire, c * db(rng.uniform(-36, -24)), i / SR, pan=rng.uniform(-0.9, 0.9))
# the boom at the peak (frame 540): sub drop + air
n = int(3.0 * SR)
tt = np.arange(n) / SR
# v001 lesson: a -6 dB pure sub set the whole mix's peak, so the master limiter crushed it by 11 dB.
# Now: quieter sub + saturated body (harmonics a phone speaker can play) carry the weight, not raw peak.
sub = np.sin(2 * np.pi * (55 * np.exp(-tt / 0.6) + 28) * tt) * np.exp(-tt / 0.9)
body = np.tanh(4 * sub) * np.exp(-tt / 0.5)
air = lp(rng.standard_normal(n), 400) * np.exp(-tt / 0.25)
boom = sub * 0.55 + body * 0.35 + air * 0.4
place(fire, boom * db(-13), F(540) - 0.02)
# S7: ash hiss, very soft, dying
ash = hp(noise(), 5000) * env([(0, 0), (24.0, 0), (24.3, 1), (30, 0.3), (32, 0)])
fire += stereo(ash * db(-52))

# ---------------------------------------------------------------- score: one tension drone, one note
score = np.zeros((N, 2))
def tone(f, det=0.0):
    ph = 2 * np.pi * f * (1 + det) * t
    return sum(np.sin(ph * h) / h ** 1.6 for h in range(1, 8))
drone = (tone(55.0) + tone(55.0, 0.004) + 0.5 * tone(82.4, -0.003))
drone = lp(drone, 900)
drone_env = env([(0, 0), (7.0, 0), (10.0, 0.35), (15.0, 0.45), (15.9, 0.0), (18.0, 0.0), (19.5, 0.4), (22.4, 0.9),
                 (22.5, 0.0), (32, 0)])
score += stereo(drone * drone_env * db(-26))
# the last note: low D with a slow bow-like attack, under ash and title
note = tone(73.42) * 0.8 + tone(110.0) * 0.35 + tone(146.83) * 0.15
note = lp(note, 1400)
note_env = env([(0, 0), (24.6, 0), (26.5, 1.0), (30.0, 0.8), (31.9, 0.0), (32, 0)])
vib = 1 + 0.003 * np.sin(2 * np.pi * 4.8 * t)
score += stereo(note * note_env * vib * db(-24), pan=0.0)

# ---------------------------------------------------------------- write stems + premix
stems = {"ambience": amb, "wind": wind, "foley": fol, "fire": fire, "score": score}
for k, v in stems.items():
    wavfile.write(OUT / f"stem_{k}.wav", SR, v.astype(np.float32))
mix = sum(stems.values())
fade = np.ones(N)
fade[-int(0.08 * SR):] = np.linspace(1, 0, int(0.08 * SR))
mix *= fade[:, None]
peak = np.abs(mix).max()
mix = mix / peak * db(-3)                    # headroom; loudness is set by the master pass (ffmpeg loudnorm)
wavfile.write(OUT / "premix.wav", SR, mix.astype(np.float32))
print("premix peak normalised from", round(20 * np.log10(peak), 1), "dBFS; seconds", DUR)
