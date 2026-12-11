"""HIJAZ — Arabic epic in maqam Hijaz on D: ney taqsim -> darbuka groove -> unison strings -> hybrid explosion."""
from engine import Song, render, n
from theory import tri, rootn
import sys

BPM = 100
S = Song(BPM, seed=33)
ney   = S.inst('ney', 77, pan=58, vol=120, rev=70)    # shakuhachi ~ breathy ney
oud   = S.inst('oud', 24, pan=40, vol=112, rev=40)
qan   = S.inst('qan', 107, pan=84, vol=100, rev=50)   # koto ~ qanun
strs  = S.inst('strs', 48, pan=66, vol=105)
vln   = S.inst('vln', 40, pan=36, vol=96)
bass  = S.inst('bass', 43, pan=80, vol=112)
drone = S.inst('drone', 49, pan=64, vol=90)
choir = S.inst('choir', 52, pan=64, vol=108)
hrn   = S.inst('hrn', 60, pan=52, vol=112)
tbn   = S.inst('tbn', 57, pan=78, vol=110)
taiko = S.inst('taiko', 116, pan=64, vol=127, rev=30)
timp  = S.inst('timp', 47, pan=60, vol=118)
rcym  = S.inst('rcym', 119, pan=64, vol=110)
kit   = S.inst('kit', 0, drums=True, vol=118, rev=45)
DUM, TAK, KA, RIQ, BD = 64, 63, 62, 54, 35

def ney_note(b, d, p, v=95, scoop=True):
    if scoop and d >= .5:
        S.bend(ney, b - .01, -0.6); S.bend(ney, b + .12, 0)
    S.note(ney, b, d, p, v, human=False)
    if d >= 1.5: S.ramp(ney, b + d * .4, b + d, 0, 70, ctrl=1, steps=6); S.cc(ney, b + d, 1, 0)

def maqsum(b0, vel=100, fill=False, riq=True):
    for b, k, v in [(0, DUM, 1), (.5, TAK, .8), (1.5, TAK, .85), (2, DUM, 1), (3, TAK, .9)]:
        S.note(kit, b0 + b, .2, k, vel * v)
        if k == DUM: S.note(kit, b0 + b, .2, BD, vel * .6)
    for b in (1, 2.5, 3.5, 3.75): S.note(kit, b0 + b, .1, KA, vel * .55)
    if riq:
        for e in range(8): S.note(kit, b0 + e * .5, .1, RIQ, vel * (.55 if e % 2 else .7))
    if fill:
        for e in range(8): S.note(kit, b0 + 2 + e * .25, .1, TAK if e % 2 else KA, vel * (.6 + e * .05))

RIFF = [('D3', .5), ('D3', .25), ('Eb3', .25), ('F#3', .5), ('G3', .5), ('A3', .5), ('G3', .25), ('F#3', .25), ('Eb3', .5), ('D3', .5)]
def oud_bar(b0, v=88, k=0):
    t = b0
    for p, d in RIFF:
        if d >= .5:   # risha tremolo on the longer notes
            S.note(oud, t, .24, n(p) + k, v); S.note(oud, t + .25, .24, n(p) + k, v - 18)
        else: S.note(oud, t, d * .95, n(p) + k, v - 6)
        t += d

def qanun_run(b0, start='D5', length=8, up=True):
    sc = [p for p in range(n('D4'), n('D7')) if (p - 2) % 12 in (0, 1, 4, 5, 7, 8, 10)]
    i = sc.index(n(start)); seq = sc[i:i + length] if up else sc[i - length + 1:i + 1][::-1]
    for k, p in enumerate(seq): S.note(qan, b0 + k * .125, .2, p, 70 + k * 3)

# ---------------- TAQSIM (free ney solo over a drone)
S.note(drone, 0, 40, 'D3', 70); S.note(drone, 0, 40, 'A3', 60); S.note(bass, 0, 40, 'D2', 60)
S.ramp(drone, 0, 8, 30, 100); S.ramp(bass, 0, 8, 30, 90)
t = 2
for phrase in [[('A4',2),('Bb4',.5),('A4',.5),('G4',.5),('F#4',.5),('G4',1),('A4',3)],
               [('D5',1.5),('Eb5',.5),('D5',.5),('C5',.5),('Bb4',1),('A4',.5),('G4',.5),('F#4',1),('Eb4',.5),('D4',3)],
               [('A5',1),('Bb5',.5),('C6',.5),('D6',3),('C6',.5),('Bb5',.5),('A5',1),('G5',.5),('F#5',.5),('Eb5',1),('D5',4)]]:
    for p, d in phrase: ney_note(t, d * .97, p, 92 + (8 if d >= 2 else 0)); t += d
    t += 1
qanun_run(13, 'D5', 10); qanun_run(25.5, 'A4', 10)
S.tempo(10, 92); S.tempo(20, 104); S.tempo(30, 96)
for p in (drone, bass): S.ramp(p, 38, 42, 100, 0)

# ---------------- GROOVE (bars 0-7): darbuka + oud riff
G0 = 42; S.tempo(G0, BPM)
def B(bar): return G0 + bar * 4
S.cc(drone, G0, 11, 90); S.cc(bass, G0, 11, 110)
for i in range(8):
    b0 = B(i); maqsum(b0, 92 + i * 2, fill=(i % 4 == 3), riq=i >= 2)
    if i >= 2: oud_bar(b0, 84 + i * 2)
    S.note(bass, b0, .5, 'D2', 95); S.note(bass, b0 + 2, .5, 'D2', 85); S.note(bass, b0 + 3, .5, 'A1', 80)
    if i >= 4: S.note(drone, b0, 4, 'D3', 60)
for k in range(4): qanun_run(B(7) + 2 + k * .5, ['D5', 'F#5', 'A5', 'D6'][k], 4)

# ---------------- MAIN THEME (bars 8-15): unison strings + ney
PROG = ['D', 'Gm', 'Cm', 'D', 'Eb', 'Cm', 'Eb', 'D']
THEME = [[('D5',1),('Eb5',.5),('F#5',.5),('G5',1),('A5',1)], [('Bb5',1.5),('A5',.5),('G5',2)],
         [('G5',.5),('A5',.5),('Bb5',1),('C6',1.5),('Bb5',.5)], [('A5',2),('F#5',1),('A5',1)],
         [('G5',1),('F#5',.5),('G5',.5),('Bb5',1),('G5',1)], [('C6',1),('Bb5',.5),('A5',.5),('G5',2)],
         [('Bb5',1),('G5',.5),('F#5',.5),('Eb5',2)], [('Eb5',.25),('D5',3.75)]]
def play_theme(bar0, parts, k=0, vel=100):
    for i, mel in enumerate(THEME):
        t = B(bar0 + i)
        for p, d in mel:
            for part, o, dv in parts:
                if part == ney: ney_note(t, d * .95, n(p) + o + k, vel + dv, scoop=d >= 1)
                else: S.note(part, t, d * .95, n(p) + o + k, vel + dv)
            t += d
for i in range(8):
    b0 = B(8 + i); maqsum(b0, 100, fill=(i % 4 == 3)); oud_bar(b0, 92)
    r = rootn(PROG[i], 2); S.note(bass, b0, .5, r, 100); S.note(bass, b0 + 2, .5, r, 90)
    S.chord(drone, b0, 4, tri(PROG[i], 3), 62)
    if i % 2 == 1: qanun_run(b0 + 3, 'A5', 8)
play_theme(8, [(strs, -12, 0), (vln, 0, -4), (ney, 0, 0)], vel=96)
S.cc(strs, B(8), 11, 115); S.cc(vln, B(8), 11, 110)

# ---------------- BREAK: everything stops, darbuka solo, then the hit
K0 = B(16)
for p in (strs, vln, drone, bass, oud): S.cc(p, K0, 11, 0)
for e in range(16):
    S.note(kit, K0 + e * .25, .1, [DUM, KA, TAK, KA][e % 4] if e < 12 else TAK, 70 + e * 3.5)
lead = 1.16 * BPM / 60; S.note(rcym, K0 + 4 - lead, lead, 'C5', 120, human=False)

# ---------------- EPIC (bars 17-32): taiko, choir, brass carry the Hijaz theme
E0 = 17
for p in (strs, vln, drone, bass, oud): S.cc(p, B(E0), 11, 120)
S.note(kit, B(E0), 3, 49, 127); S.note(kit, B(E0), 3, 57, 120); S.chord(taiko, B(E0), 2, ['C2', 'C3'], 127)
for rep in range(2):
    for i in range(8):
        bar = E0 + rep * 8 + i; b0 = B(bar); sym = PROG[i]
        maqsum(b0, 112, fill=(i % 4 == 3))
        for b, p, a in [(0, 'C3', 1), (.75, 'G3', .6), (1.5, 'G3', .7), (2, 'C3', 1), (3, 'C3', .85), (3.5, 'G3', .7)]:
            S.note(taiko, b0 + b, .5, p, 120 * a)
        S.note(timp, b0, .8, 'D2' if sym in ('D', 'Gm') else rootn(sym, 2), 118)
        S.chord(choir, b0, 4, tri(sym, 4) + [tri(sym, 4)[0] + 12], 108)
        tb = tri(sym, 3); S.chord(tbn, b0, 1.4, tb, 108); S.chord(tbn, b0 + 1.5, .4, tb, 96); S.chord(tbn, b0 + 2, 1.9, tb, 104)
        r = rootn(sym, 2)
        for e in range(8): S.note(bass, b0 + e * .5, .4, r, 105 + (10 if e % 2 == 0 else 0))
        # Hijaz string ostinato in 16ths
        sc = [r + 12, r + 13 if sym == 'D' else r + 14, r + 16 if sym == 'D' else r + 15, r + 19]
        for e in range(16): S.note(strs, b0 + e * .25, .2, sc[[0, 1, 2, 1, 0, 3, 2, 1][e % 8]] + 12, 88 + (15 if e % 4 == 0 else 0))
        oud_bar(b0, 96)
        if i == 7: S.note(kit, b0, 2, 49, 115)
    play_theme(E0 + rep * 8, [(hrn, -12, 6), (vln, 0 + rep * 12, 0), (ney, 0, 0)] + ([(tbn, -24, -4)] if rep else []), vel=108)
for p in (hrn, choir, tbn): S.cc(p, B(E0), 11, 127)

# ---------------- FINALE: Eb -> D (the Hijaz cadence), stamped out
F0 = B(E0 + 16)
for k, b in enumerate([0, .75, 1.5, 2, 2.75, 3.5]):
    sym = 'Eb' if k < 3 else 'Eb'
    S.chord(tbn, F0 + b, .35, ['Eb2', 'Bb2', 'Eb3', 'G3'], 122); S.chord(choir, F0 + b, .35, ['Eb4', 'G4', 'Bb4'], 120)
    S.chord(taiko, F0 + b, .4, ['C2', 'C3'], 127); S.note(kit, F0 + b, .2, DUM, 120); S.note(kit, F0 + b, .2, BD, 110)
    S.chord(strs, F0 + b, .3, ['Eb3', 'Bb3', 'Eb4', 'G4'], 118); S.note(bass, F0 + b, .3, 'Eb2', 120)
for e in range(16): S.note(kit, F0 + 4 + e * .125, .1, TAK, 80 + e * 2.5, human=False)
for e in range(16): S.note(timp, F0 + 4 + e * .125, .1, 'A2', 80 + e * 3, human=False)
qanun_run(F0 + 4, 'D5', 16)
D0 = F0 + 6
ch = ['D2', 'A2', 'D3', 'F#3', 'A3', 'D4']
S.chord(strs, D0, 7, ch + ['F#4', 'A4', 'D5'], 125); S.chord(tbn, D0, 7, ['D2', 'A2', 'D3', 'F#3'], 125)
S.chord(hrn, D0, 7, ['D4', 'F#4', 'A4'], 125); S.chord(choir, D0, 7, ['D3', 'A3', 'D4', 'F#4', 'A4', 'D5'], 125)
S.chord(bass, D0, 7, ['D1', 'D2'], 125); S.chord(vln, D0, 7, ['D5', 'A5', 'D6'], 115)
S.chord(taiko, D0, 2, ['C2', 'C3'], 127); S.note(kit, D0, 5, 49, 127); S.note(kit, D0, 5, 57, 120); S.note(kit, D0, .3, DUM, 127)
ney_note(D0, 7, 'D6', 115)
for k in range(32): S.note(timp, D0 + .25 + k * .125, .1, 'D2', 112 - k * 2, human=False)
for p in (strs, tbn, hrn, choir, bass, vln, ney): S.ramp(p, D0 + 3, D0 + 7, 127, 40)
S.tempo(F0, 92); S.tempo(D0, 80)

if __name__ == '__main__':
    mp3, secs = render(S, '04_HIJAZ_Arabic_Epic', sys.argv[1], wet=0.28, rt60=2.6, bass_boost=0.3, gain=0.4)
    print(mp3, round(secs, 1), 's')
