"""خلفيات صوتية للأماكن (تُولَّد كلياً هنا بـ numpy، بلا عينات خارجية): حلقات 24 ثانية بلا قفزة عند التكرار.
تشغيل: python3 tools/audio/make_amb.py  → game/assets/sfx/amb_*.wav
"""
import os
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

SR = 22050
DUR = 24.0
XF = 2.0
OUT = os.path.join(os.path.dirname(__file__), "../../game/assets/sfx")
rng = np.random.default_rng(7)


def t_axis(d):
    return np.arange(int(d * SR)) / SR


def bp(x, lo, hi, order=2):
    b, a = butter(order, [lo / (SR / 2), hi / (SR / 2)], btype="band")
    return lfilter(b, a, x)


def lp(x, f, order=2):
    b, a = butter(order, f / (SR / 2), btype="low")
    return lfilter(b, a, x)


def hp(x, f, order=2):
    b, a = butter(order, f / (SR / 2), btype="high")
    return lfilter(b, a, x)


def lfo(n, rate, depth, phase=0.0):
    t = np.arange(n) / SR
    return 1.0 - depth * 0.5 * (1 + np.sin(2 * np.pi * rate * t + phase))


def smooth_noise(n, rate):
    """ضوضاء بطيئة ناعمة (لتغيير الشدة)"""
    k = max(2, int(n / SR * rate) + 2)
    pts = rng.uniform(0, 1, k)
    return np.interp(np.linspace(0, k - 1, n), np.arange(k), pts)


def echo(x, delays=((0.18, 0.4), (0.34, 0.22), (0.61, 0.12))):
    y = x.copy()
    for d, g in delays:
        s = int(d * SR)
        y[s:] += x[:-s] * g
    return y


def place(buf, ev, at):
    s = int(at * SR)
    e = min(len(buf), s + len(ev))
    buf[s:e] += ev[: e - s]


def finish(x, name, peak=0.5):
    n = int(DUR * SR)
    xf = int(XF * SR)
    body = x[:n].copy()
    tail = x[n : n + xf]
    ramp = np.linspace(0, 1, xf)
    body[:xf] = body[:xf] * ramp + tail * (1 - ramp)  # الذيل يذوب في البداية: حلقة بلا قفزة
    body = body / (np.max(np.abs(body)) + 1e-9) * peak
    wavfile.write(os.path.join(OUT, name + ".wav"), SR, (body * 32767).astype(np.int16))
    print(name, "%.1f KB" % (len(body) * 2 / 1024))


N = int((DUR + XF) * SR)


def drip(pitch):
    t = t_axis(0.25)
    f = pitch * (1 + 0.8 * np.exp(-t * 60))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 28)


def cave():
    room = lp(rng.standard_normal(N), 180) * 0.5 * (0.6 + 0.4 * smooth_noise(N, 0.2))
    rumble = lp(rng.standard_normal(N), 60, 3) * 1.2
    d = np.zeros(N)
    at = 0.5
    while at < DUR + XF - 1:
        place(d, drip(rng.uniform(700, 1400)) * rng.uniform(0.25, 0.6), at)
        at += rng.uniform(1.2, 3.8)
    return room + rumble + echo(d, ((0.21, 0.45), (0.43, 0.25), (0.77, 0.14), (1.1, 0.07)))


def temple():
    x = cave() * 0.7
    t = np.arange(N) / SR
    drone = (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 82.5 * t)) * 0.05 * (0.7 + 0.3 * smooth_noise(N, 0.1))
    wind = bp(rng.standard_normal(N), 250, 700) * 0.25 * smooth_noise(N, 0.15)
    return x + drone + wind


def market():
    x = np.zeros(N)
    for v in range(14):  # أصوات بعيدة: ضوضاء بنطاق الكلام مقطّعة لمقاطع
        syl = smooth_noise(N, rng.uniform(4, 7)) ** 2
        on = (smooth_noise(N, 0.25) > rng.uniform(0.35, 0.6)).astype(float)
        on = lp(on, 3)
        lo = rng.uniform(250, 450)
        x += bp(rng.standard_normal(N), lo, lo * rng.uniform(2.2, 3.2)) * syl * on * rng.uniform(0.4, 1.0)
    x = lp(x, 1800)
    at = 0.8
    while at < DUR:  # رنّة نحاس/فخار بعيدة
        t = t_axis(0.5)
        f0 = rng.uniform(1800, 3200)
        cl = sum(np.sin(2 * np.pi * f0 * r * t) / (i + 1) for i, r in enumerate([1, 2.76, 5.4])) * np.exp(-t * 14)
        place(x, cl * rng.uniform(0.05, 0.12), at)
        at += rng.uniform(1.5, 4.5)
    wind = lp(rng.standard_normal(N), 300) * 0.3
    return x + wind


def night():
    t = np.arange(N) / SR
    x = lp(rng.standard_normal(N), 400) * 0.35 * (0.5 + 0.5 * smooth_noise(N, 0.12))
    for c in range(5):  # صراصير ليل: نبضات سريعة على نغمة عالية بمجموعات
        f = rng.uniform(3800, 5200)
        rate = rng.uniform(22, 34)
        group = rng.uniform(0.6, 1.4)
        pulses = (np.sin(2 * np.pi * rate * t) > 0.3).astype(float)
        gate = (np.sin(2 * np.pi * t / group + rng.uniform(0, 6)) > 0.2).astype(float)
        env = lp(pulses * gate, 120)
        x += np.sin(2 * np.pi * f * t) * env * rng.uniform(0.04, 0.09) * (0.6 + 0.4 * smooth_noise(N, 0.1))
    return x


def river():
    base = lp(rng.standard_normal(N), 500) * (0.5 + 0.5 * smooth_noise(N, 0.6))
    hi = bp(rng.standard_normal(N), 900, 2600) * 0.25 * smooth_noise(N, 3) ** 3
    x = base + hi
    at = 0.3
    while at < DUR:  # لطمة موجة صغيرة على الضفة
        n = int(rng.uniform(0.6, 1.2) * SR)
        env = np.sin(np.linspace(0, np.pi, n)) ** 2
        place(x, lp(rng.standard_normal(n), 900) * env * rng.uniform(0.4, 0.8), at)
        at += rng.uniform(1.5, 3.5)
    return x


def desert():
    t = np.arange(N) / SR
    g = smooth_noise(N, 0.18) ** 1.5
    wind = bp(rng.standard_normal(N), 150, 900) * (0.3 + 0.9 * g)
    cf = 600 + 500 * smooth_noise(N, 0.08)  # صفير خفيف يتغيّر
    whistle = np.zeros(N)
    for lo in (500, 800, 1100):
        whistle += bp(rng.standard_normal(N), lo, lo * 1.08, 2) * np.clip((cf - lo + 200) / 400, 0, 1)
    x = wind + whistle * 0.6 * g
    at = 3.0
    while at < DUR - 1:  # طير بعيد
        d = t_axis(0.35)
        f = 2600 + 900 * np.sin(np.linspace(0, np.pi, len(d)))
        ch = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.linspace(0, np.pi, len(d))) ** 2
        place(x, ch * 0.08, at)
        place(x, ch * 0.06, at + 0.45)
        at += rng.uniform(5, 9)
    return x


for name, fn in [("amb_cave", cave), ("amb_temple", temple), ("amb_market", market), ("amb_night", night), ("amb_river", river), ("amb_desert", desert)]:
    finish(fn(), name)
