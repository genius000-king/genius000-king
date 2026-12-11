"""TITAN — epic hybrid-orchestral trailer cue. D minor -> E minor. Strings ostinato, brass, choir, taiko."""
from engine import Song, render, n
from theory import tri, rootn, sh
import sys

BPM = 124
S = Song(BPM, seed=11)
piano = S.inst('piano', 0, pan=60, vol=92, rev=70)
ost   = S.inst('ost', 48, pan=38, vol=100)      # string ensemble ostinato
vln   = S.inst('vln', 44, pan=30, vol=88)       # tremolo strings
cel   = S.inst('cel', 42, pan=88, vol=105)
cb    = S.inst('cb', 43, pan=96, vol=110)
hrn   = S.inst('hrn', 60, pan=50, vol=110)
tpt   = S.inst('tpt', 56, pan=74, vol=98)
tbn   = S.inst('tbn', 57, pan=82, vol=105)
tuba  = S.inst('tuba', 58, pan=70, vol=110)
choir = S.inst('choir', 52, pan=64, vol=100)
oohs  = S.inst('oohs', 53, pan=64, vol=90)
taiko = S.inst('taiko', 116, pan=64, vol=127, rev=30)
timp  = S.inst('timp', 47, pan=58, vol=120)
rcym  = S.inst('rcym', 119, pan=64, vol=110)
kit   = S.inst('kit', 0, drums=True, vol=120, rev=50)

B = lambda bar: bar * 4.0
def swell(target, vel=115):
    lead = 1.16 * BPM / 60
    S.note(rcym, target - lead, lead, 'C5', vel, human=False)
PROG_A = ['Dm', 'Bb', 'F', 'C', 'Dm', 'Bb', 'Gm', 'A']
THEME = [(0,1.5,'D4'),(1.5,.5,'A4'),(2,2,'A4'), (4,.5,'G4'),(4.5,.5,'F4'),(5,1,'D4'),(6,2,'F4'),
         (8,1.5,'C5'),(9.5,.5,'A4'),(10,1,'F4'),(11,1,'A4'), (12,3,'G4'),(15,1,'E4'),
         (16,1.5,'D4'),(17.5,.5,'A4'),(18,1,'A4'),(19,1,'D5'), (20,1.5,'D5'),(21.5,.5,'C5'),(22,1,'Bb4'),(23,1,'F4'),
         (24,1,'G4'),(25,1,'Bb4'),(26,1,'D5'),(27,1,'G5'), (28,2,'E5'),(30,2,'C#5')]

def transpose_sym(sym, k):
    from theory import root
    names = ['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B']
    r, q = root(sym); return names[(r + k) % 12] + q

def ostinato(bar, sym, div, vel, k=0, octs=(0, 12)):
    r = rootn(sym, 3) + k
    while r < n('A3'): r += 12
    third = r + (3 if sym.endswith('m') else 4); fifth_dn = r - 5
    pat = [r, r, fifth_dn, r, third, r, fifth_dn, r] if div == 2 else \
          [r, r, fifth_dn, r, third, r, fifth_dn, r, r, r, fifth_dn, r, third + 2 if div == 4 else third, third, r, fifth_dn]
    step = 1 / div
    for i, p in enumerate(pat[: 4 * div]):
        acc = 14 if i % div == 0 else 0
        for o in octs: S.note(ost, B(bar) + i * step, step * 0.55, p + o, vel + acc)

def taiko_bar(bar, big=True, vel=110):
    hits = [(0, 'C3', 1.0), (0.75, 'G3', .6), (1.5, 'G3', .7), (2, 'C3', 1.0), (2.5, 'G3', .6),
            (3, 'C3', .85), (3.5, 'G3', .7), (3.75, 'G3', .8)] if big else [(0, 'C3', 1), (2.5, 'G3', .6), (3, 'C3', .8)]
    for b, p, a in hits: S.note(taiko, B(bar) + b, 0.5, p, vel * a)

def theme(bar, part, oct_shift, vel, k=0, dur_scale=1.0):
    for b, d, p in THEME:
        S.note(part, B(bar) + b, d * dur_scale - .05, sh(p, oct_shift + k), vel + (8 if d >= 2 else 0))

# ---------------- INTRO (bars 0-7)
for bar in range(8):
    sym = ['Dm', 'Dm', 'Bb', 'Bb', 'F', 'F', 'C', 'C'][bar]
    S.note(cb, B(bar), 4, 'D2', 70); S.note(cel, B(bar), 4, 'D3', 55)
    ch = tri(sym, 4)
    for i, p in enumerate([ch[0] + 12, ch[2], ch[1] + 12, ch[2], ch[0] + 12, ch[2], ch[1] + 12, ch[0] + 24]):
        S.note(piano, B(bar) + i * .5, 0.45, p, 42 + (10 if i == 0 else 0))
    if bar % 2 == 0: S.pedal(piano, B(bar) - .02, False); S.pedal(piano, B(bar) + .02, True)
    if bar >= 4: S.chord(oohs, B(bar), 4, tri(sym, 4), 55)
S.ramp(cel, 0, B(8), 50, 100); S.ramp(cb, 0, B(8), 50, 100)
S.ramp(oohs, B(4), B(8), 40, 110)
swell(B(8), 100)          # reverse cymbal swell into the build
S.pedal(piano, B(8), False)

# ---------------- BUILD (bars 8-23)
for i, bar in enumerate(range(8, 24)):
    sym = PROG_A[i % 4] if i < 8 else PROG_A[i % 4]
    ostinato(bar, sym, 2 if i < 8 else 4, 70 + i * 2)
    r = rootn(sym, 2)
    for b8 in range(8): S.note(cb, B(bar) + b8 * .5, .35, r, 75 + (15 if b8 % 2 == 0 else 0))
    S.note(cel, B(bar), 4, r + 12, 70)
    if i >= 4: taiko_bar(bar, big=i >= 10, vel=80 + i * 2)
    if i >= 8:
        S.chord(oohs, B(bar), 4, tri(sym, 4), 70)
    S.note(timp, B(bar), .8, rootn(sym, 2) if rootn(sym, 2) >= n('F2') else rootn(sym, 3), 70 + i * 3)
theme(16, hrn, 0, 80)
S.ramp(ost, B(8), B(23), 62, 100); S.ramp(hrn, B(16), B(23), 70, 105); S.ramp(oohs, B(16), B(23), 60, 100); S.cc(taiko, B(8), 11, 100)
# riser: snare roll + timpani roll + reverse cymbal, then a sucker-punch silence
for k in range(44):
    b = B(22) + k * (5.5 / 44)
    S.note(kit, b, .05, 38, 30 + k * 2, human=False)
for k in range(22): S.note(timp, B(22) + k * .25, .2, 'A2', 50 + k * 3, human=False)
swell(B(23) + 2.0, 120)
for p in (ost, oohs, hrn, cel, cb, taiko):
    pass  # everything is written to stop before beat 3 of bar 23 below
# silence the last 1.5 beats of bar 23 by stopping writes there (ostinato bar 23 is shortened)
STOP = B(23) + 2.0

# ---------------- EPIC (bars 24-39) — the drop
def epic_block(start, k=0, big=1.0, prog=PROG_A, high=False):
    for i in range(16):
        bar = start + i; sym = transpose_sym(prog[i % 8], k)
        ostinato(bar, sym, 4, 92, k=0)
        r = rootn(sym, 2)
        for b8 in range(8): S.note(cb, B(bar) + b8 * .5, .4, r, 100 + (10 if b8 % 2 == 0 else 0))
        S.note(cel, B(bar), 2, r + 12, 100); S.note(cel, B(bar) + 2, 2, r + 12, 95)
        S.note(tuba, B(bar), 3.5, r, 105)
        tb = tri(sym, 3)
        S.chord(tbn, B(bar), 1.4, tb, 105); S.chord(tbn, B(bar) + 1.5, .4, tb, 95); S.chord(tbn, B(bar) + 2, 1.9, tb, 100)
        S.chord(choir, B(bar), 4, tri(sym, 4) + [tri(sym, 4)[0] + 12], 105)
        for t16 in range(16):
            p = tri(sym, 5)[t16 % 3] if high else tri(sym, 4)[[0, 1, 2, 1][t16 % 4]] + 12
            S.note(vln, B(bar) + t16 * .25, .22, p, 75 + (15 if t16 % 4 == 0 else 0))
        taiko_bar(bar, True, 118 * big)
        S.note(kit, B(bar), .5, 36, 120); S.note(kit, B(bar) + 2.5, .5, 36, 100)
        S.note(kit, B(bar) + 2, .3, 38, 110)                    # half-time backbeat
        if i % 4 == 0: S.note(kit, B(bar), 2, 49, 120); S.note(kit, B(bar), 2, 57, 110)
        S.note(timp, B(bar), 1, rootn(sym, 2) if rootn(sym, 2) >= n('F2') else rootn(sym, 3), 120)
        if i % 4 == 3:  # taiko fill into each phrase
            for f in range(8): S.note(taiko, B(bar) + 2 + f * .25, .2, 'G3', 80 + f * 6)
    theme(start, hrn, 0, 112, k); theme(start + 8, hrn, 0, 116, k)
    theme(start, tpt, 12 if high else 0, 100, k); theme(start + 8, tpt, 12, 112, k)
    for p in (ost, choir, hrn, tpt, vln, cel, cb, tbn, tuba): S.cc(p, B(start), 11, 127)

# bar 23 ostinato/accompaniment: overwrite by not writing beyond STOP — easiest: shorten via CC11 cut
for p in (ost, oohs, hrn, cel, cb, taiko):
    S.cc(p, STOP, 11, 0)
S.cc(timp, STOP + 0.9, 11, 0)
epic_block(24)
# BOOM at the drop
S.note(kit, B(24), 3, 49, 127); S.note(kit, B(24), 3, 57, 127); S.note(kit, B(24), 1, 35, 127)
S.chord(tuba, B(24), 3, ['D1', 'D2'], 127); S.chord(taiko, B(24), 2, ['C2', 'C3'], 127)

# ---------------- BREAKDOWN (bars 40-47)
for i in range(8):
    bar = 40 + i; sym = PROG_A[i % 4]
    S.chord(oohs, B(bar), 4, tri(sym, 4), 60)
    ch = tri(sym, 4)
    for j, p in enumerate([ch[0], ch[2], ch[1] + 12, ch[2], ch[0] + 12, ch[2], ch[1] + 12, ch[2]]):
        S.note(piano, B(bar) + j * .5, .45, p, 50)
    S.pedal(piano, B(bar) - .02, False); S.pedal(piano, B(bar) + .02, True)
    S.note(cb, B(bar), 4, rootn(sym, 2), 60)
    if i >= 6:
        ostinato(bar, sym, 4, 60 + (i - 6) * 20)
        taiko_bar(bar, True, 70 + (i - 6) * 25)
for b, d, p in THEME[:14]: S.note(cel, B(40) + b, d - .05, sh(p, -12), 85)
for p in (oohs, cb, cel): S.cc(p, B(40), 11, 85)
S.cc(ost, B(46), 11, 60); S.ramp(ost, B(46), B(48), 60, 127)
S.ramp(taiko, B(46), B(48), 70, 127); S.cc(taiko, B(40), 11, 127)
for k in range(32): S.note(kit, B(46) + k * .25, .05, 38, 30 + k * 3, human=False)
swell(B(48), 120)
S.pedal(piano, B(48), False)

# ---------------- FINAL CLIMAX in E minor (bars 48-63), +2 semitones
S.cc(vln, B(48), 11, 127)
epic_block(48, k=2, big=1.1, high=True)
S.note(kit, B(48), 3, 49, 127); S.note(kit, B(48), 3, 57, 127); S.note(kit, B(48), 1, 35, 127)
S.chord(tuba, B(48), 3, ['E1', 'E2'], 127)

# ---------------- ENDING (bars 64-67): braams & final hit
hits = [0, 0.75, 1.5, 3]
for bar in (64, 65):
    for h in hits:
        b = B(bar) + h
        S.chord(tbn, b, .35, ['E2', 'B2', 'E3', 'G3'], 125); S.chord(tuba, b, .35, ['E1', 'E2'], 125)
        S.chord(hrn, b, .35, ['E4', 'G4', 'B4'], 120); S.chord(tpt, b, .35, ['E5', 'G5'], 115)
        S.chord(taiko, b, .4, ['C2', 'C3'], 127); S.note(kit, b, .2, 36, 127); S.note(timp, b, .4, 'E2', 125)
        S.chord(choir, b, .35, ['E4', 'G4', 'B4', 'E5'], 120)
        S.chord(ost, b, .3, ['E3', 'E4', 'B4'], 120)
for k in range(16): S.note(timp, B(66) - 2 + k * .125, .1, 'B2', 70 + k * 3, human=False)
fin = B(66)
S.chord(tbn, fin, 7, ['E2', 'B2', 'E3', 'G3', 'B3'], 127); S.chord(tuba, fin, 7, ['E1', 'E2'], 127)
S.chord(hrn, fin, 7, ['E4', 'G4', 'B4'], 127); S.chord(tpt, fin, 7, ['B4', 'E5', 'G5', 'B5'], 120)
S.chord(choir, fin, 7, ['E3', 'B3', 'E4', 'G4', 'B4', 'E5'], 125); S.chord(oohs, fin, 7, ['E4', 'G4', 'B4'], 110)
S.chord(ost, fin, 7, ['E2', 'E3', 'B3', 'G4', 'E5'], 120); S.chord(cb, fin, 7, ['E1', 'E2'], 125)
S.chord(cel, fin, 7, ['E2', 'E3'], 120); S.chord(vln, fin, 7, ['E5', 'G5', 'B5', 'E6'], 110)
S.chord(taiko, fin, 2, ['C2', 'C3'], 127); S.note(kit, fin, 6, 49, 127); S.note(kit, fin, 6, 57, 127); S.note(kit, fin, 1, 35, 127)
for k in range(40): S.note(timp, fin + .25 + k * .125, .1, 'E2', 110 - k * 2, human=False)
for p in (tbn, tuba, hrn, tpt, choir, oohs, ost, cb, cel, vln): S.ramp(p, fin + 3, fin + 7, 127, 50)

if __name__ == '__main__':
    mp3, secs = render(S, '01_TITAN_Epic_Orchestra', sys.argv[1], wet=0.30, rt60=2.8, bass_boost=0.35, gain=0.35)
    print(mp3, round(secs, 1), 's')
