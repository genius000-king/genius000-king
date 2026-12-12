"""أصوات المغارة مولّدة بالمعادلات (بلا مكتبات صوت ولا ملفات خارجية): python3 make_sfx.py OUT_DIR"""
import sys, wave, numpy as np
OUT = sys.argv[1]; SR = 22050
rng = np.random.default_rng(7)

def save(name, x, vol=0.8):
    x = np.asarray(x, dtype=np.float64)
    x = x / (np.max(np.abs(x)) + 1e-9) * vol
    with wave.open(f"{OUT}/{name}.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())

def t(sec): return np.arange(int(SR * sec)) / SR
def env(n, a=0.005, d=None):
    e = np.ones(n); ai = max(1, int(SR * a)); e[:ai] = np.linspace(0, 1, ai)
    if d: e *= np.exp(-np.arange(n) / (SR * d))
    return e
def lowpass(x, k):  # متوسط متحرك بسيط
    return np.convolve(x, np.ones(k) / k, mode="same")
def brown(n):
    b = np.cumsum(rng.standard_normal(n)); b -= lowpass(b, 400); return b

# أصوات الحروف: غانم أعمق وأخشن، صخر أعلى وأنعم
tt = t(0.05)
save("blip_ghanim", (np.sign(np.sin(2 * np.pi * 140 * tt)) * 0.6 + np.sin(2 * np.pi * 280 * tt)) * env(len(tt), 0.003, 0.018), 0.35)
tt = t(0.045)
save("blip_sakhr", (np.abs((tt * 340 % 1) - 0.5) * 4 - 1) * env(len(tt), 0.002, 0.016), 0.35)
# خطوة على رمل فوق حجر
n = int(SR * 0.08); s = lowpass(rng.standard_normal(n), 6) * env(n, 0.002, 0.018)
save("step", s + 0.4 * np.sin(2 * np.pi * 70 * t(0.08)) * env(n, 0.001, 0.02), 0.45)
# طقة البلاطة: ارتطام حجر + انخفاض
tt = t(0.3); n = len(tt)
save("plate", np.sin(2 * np.pi * (95 - 40 * tt) * tt) * env(n, 0.001, 0.07) + 0.5 * lowpass(rng.standard_normal(n), 3) * env(n, 0.001, 0.01), 0.8)
# صرير باب حجري ثقيل
tt = t(1.1); n = len(tt)
g = brown(n) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 23 * tt))) + 0.3 * lowpass(rng.standard_normal(n), 12)
save("door", g * np.minimum(1, tt * 8) * np.minimum(1, (1.1 - tt) * 4), 0.7)
# هدير الانهيار
tt = t(2.6); n = len(tt)
save("rumble", brown(n) * (0.7 + 0.3 * np.sin(2 * np.pi * 5 * tt)) * np.minimum(1, tt * 3) * np.minimum(1, (2.6 - tt) * 2), 0.9)
# تكسّر بلاطة
tt = t(0.4); n = len(tt)
save("crack", lowpass(rng.standard_normal(n), 2) * env(n, 0.001, 0.03) + np.sin(2 * np.pi * 60 * tt) * env(n, 0.001, 0.12), 0.8)
# صوت الرافعة/المرآة: حجر يدور
tt = t(0.35); n = len(tt)
save("turn", lowpass(rng.standard_normal(n), 20) * np.sin(np.pi * tt / 0.35) + 0.3 * np.sin(2 * np.pi * 180 * tt) * env(n, 0.001, 0.05), 0.6)
# جو المغارة: طنين منخفض + قطرات، يتكرر بلا فاصل
L = 8.0; tt = t(L); n = len(tt)
dr = lowpass(brown(n), 30) * 0.6 + 0.25 * np.sin(2 * np.pi * 55 * tt) * (0.6 + 0.4 * np.sin(2 * np.pi * tt / L))
for k in range(5):
    p = int(rng.uniform(0.3, L - 0.5) * SR); d = t(0.25)
    dr[p:p + len(d)] += 0.5 * np.sin(2 * np.pi * (1300 - 600 * d) * d) * np.exp(-d * 30)
fade = int(SR * 0.5); dr[:fade] = dr[:fade] * np.linspace(0, 1, fade) + dr[-fade:] * np.linspace(1, 0, fade)
save("ambience", dr[:-fade], 0.5)
# طقطقة نار المجمرة
L = 3.0; n = int(SR * L); f = 0.15 * lowpass(rng.standard_normal(n), 40)
for k in range(40):
    p = int(rng.uniform(0, L - 0.02) * SR); f[p:p + 60] += rng.uniform(0.3, 1) * rng.standard_normal(60) * np.exp(-np.arange(60) / 12)
save("fire", f, 0.4)
print("ok")
