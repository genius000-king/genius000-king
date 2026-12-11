"""FURY — virtuoso solo violin vs. string orchestra. Baroque circle-of-fifths fire, A minor."""
from engine import Song, render, n
from theory import tri, rootn, root
import sys

S = Song(60, seed=21)
vio  = S.inst('vio', 40, pan=46, vol=118, rev=50)
strs = S.inst('strs', 48, pan=74, vol=88)
trem = S.inst('trem', 44, pan=30, vol=92)
pizz = S.inst('pizz', 45, pan=70, vol=112)
cel  = S.inst('cel', 42, pan=92, vol=105)
cb   = S.inst('cb', 43, pan=98, vol=108)
hpsi = S.inst('hpsi', 6, pan=58, vol=78, rev=35)
timp = S.inst('timp', 47, pan=62, vol=118)
kit  = S.inst('kit', 0, drums=True, vol=110)

NAT = [9, 11, 0, 2, 4, 5, 7]; HARM = [9, 11, 0, 2, 4, 5, 8]
def scale_for(sym): return HARM if sym[0] in 'EB' or sym.startswith('G#') else NAT
def scale_notes(sym, lo, hi): sc = scale_for(sym); return [p for p in range(lo, hi) if p % 12 in sc]
def ctones(sym, lo, hi): cs = {p % 12 for p in tri(sym, 4)}; return [p for p in range(lo, hi) if p % 12 in cs]

def pat(kind, sym, hi=False):
    lo = n('A4') if hi else n('E4')
    r = [p for p in ctones(sym, lo, lo + 40)]
    if kind == 'arp':   up = r[:8]; return up + up[::-1]
    if kind == 'bari':  ped = n('E6') if hi else n('E5'); c = r[:8][::-1]; return [x for q in c for x in (q, ped)]
    if kind == 'run':
        sc = scale_notes(sym, r[0], r[0] + 30); return sc[:16]
    if kind == 'down':
        sc = scale_notes(sym, r[0], r[0] + 30)[:16]; return sc[::-1]
    if kind == 'turn':
        sc = scale_notes(sym, lo - 3, lo + 40); out = []
        for q in r[:4]:
            i = sc.index(q) if q in sc else 1; out += [q, sc[i + 1], q, sc[i - 1]]
        return out

def violin_bar(b0, sym, kind, vel, hi=False):
    for k, p in enumerate(pat(kind, sym, hi)[:16]):
        S.note(vio, b0 + k * .25, .24, p, vel + (12 if k % 4 == 0 else 0))

def orch_bar(b0, sym, vel, tutti=True):
    ch = tri(sym, 3) + [tri(sym, 4)[1]]
    for k in range(8):
        S.chord(strs, b0 + k * .5, .3, ch, vel + (12 if k % 2 == 0 else 0))
    r = rootn(sym, 2)
    for k in range(8): S.note(cel, b0 + k * .5, .35, r + (12 if k % 2 else 0), vel + 5)
    for k in range(4): S.note(cb, b0 + k, .5, r, vel + 8)
    for k in range(4): S.chord(hpsi, b0 + k, .45, tri(sym, 4), 70 + (10 if k == 0 else 0))
    if tutti and sym[0] in 'AE':
        S.note(timp, b0, .5, n('A2') if sym[0] == 'A' else n('E2'), vel + 15)

# ---------------- CADENZA (free, solo violin over a low drone)
S.note(cel, 0, 22, 'A2', 50); S.note(cb, 0, 22, 'A1', 50); S.ramp(cel, 0, 20, 40, 90); S.ramp(cb, 0, 20, 40, 90)
S.note(vio, 0, 4, 'A4', 70); S.ramp(vio, 0, 4, 60, 127)
run = ['A4','B4','C5','D5','E5','F5','G#5','A5','B5','C6','D6','E6']
for k, p in enumerate(run): S.note(vio, 4 + k * .18, .2, p, 75 + k * 3)
S.note(vio, 4 + 12 * .18, 3.2, 'E6', 105)
dn = ['E6','C6','A5','E5','D6','B5','G#5','E5','C6','A5','E5','C5','B5','G#5','E5','B4']
for k, p in enumerate(dn): S.note(vio, 10.5 + k * .2, .21, p, 95 - k * 1.5)
S.note(vio, 14, 1.5, 'A4', 85); S.note(vio, 15.6, .5, 'G#4', 80); S.note(vio, 16.2, 3.5, 'A4', 90)
S.tempo(10, 66); S.tempo(14, 54)

# ---------------- ALLEGRO (150 bpm): circle of fifths x2
A0 = 21; S.tempo(A0, 150)
def B(bar): return A0 + bar * 4
CIRCLE = ['Am', 'Dm', 'G', 'C', 'F', 'Bdim', 'E', 'Am']
KINDS = ['arp', 'bari', 'run', 'turn', 'arp', 'down', 'bari', 'arp']
for p in (vio, strs, cel, cb): S.cc(p, B(0), 11, 120)
S.chord(strs, B(0), 1, ['A2', 'E3', 'A3', 'C4', 'E4'], 120); S.note(timp, B(0), 1, 'A2', 120); S.note(kit, B(0), 1.5, 49, 100)
for i in range(16):
    sym = CIRCLE[i % 8]
    orch_bar(B(i), sym, 78 + (i // 8) * 10)
    violin_bar(B(i), sym, KINDS[(i + (i // 8) * 3) % 8], 88 + (i // 8) * 8, hi=i >= 8)

# ---------------- THEME (bars 16-23): soaring melody over agitated tremolo
TP = ['Am', 'F', 'Dm', 'E', 'Am', 'F', 'Dm', 'E']
TM = [[('E6',3),('D6',.5),('C6',.5)], [('C6',2),('A5',1),('C6',1)], [('F6',3),('E6',.5),('D6',.5)],
      [('D6',2),('B5',1),('G#5',1)], [('A5',1),('C6',1),('E6',1),('A6',1)], [('A6',2),('G6',.5),('F6',.5),('E6',1)],
      [('D6',1.5),('C6',.5),('B5',1),('A5',1)], [('G#5',2),('B5',1),('E6',1)]]
for i, (sym, mel) in enumerate(zip(TP, TM)):
    b0 = B(16 + i); t = b0
    for p, d in mel: S.note(vio, t, d - .03, p, 108 + (6 if d >= 2 else 0)); t += d
    ch = tri(sym, 4)
    for k in range(16): S.note(trem, b0 + k * .25, .25, ch[k % 3], 80)
    S.chord(strs, b0, 4, tri(sym, 3), 85); S.note(cel, b0, 4, rootn(sym, 2) + 12, 95); S.note(cb, b0, 4, rootn(sym, 2), 100)
    S.chord(hpsi, b0, 1, tri(sym, 4), 70); S.chord(hpsi, b0 + 2, 1, tri(sym, 4), 65)
    if sym[0] in 'AE': S.note(timp, b0, .6, 'A2' if sym[0] == 'A' else 'E2', 100)
S.cc(trem, B(16), 11, 110); S.ramp(trem, B(20), B(24), 110, 127)

# ---------------- SUDDEN PIZZICATO HUSH (bars 24-27) then crescendo
PZ = ['Am', 'Dm', 'E', 'E7']
for i, sym in enumerate(PZ):
    b0 = B(24 + i); ch = tri(sym, 3)
    for k in range(8):
        S.note(pizz, b0 + k * .5, .3, ch[k % len(ch)] + (12 if k % 4 == 3 else 0), 60 + i * 12)
    S.note(pizz, b0, .4, rootn(sym, 2), 70 + i * 12)
    for k in range(8):   # violin: playful spiccato
        tones = ctones(sym, n('A4'), n('A6'))
        S.note(vio, b0 + k * .5, .18, tones[(k * 2 + i) % len(tones)], 62 + i * 14)
S.cc(vio, B(24), 11, 90); S.ramp(vio, B(26), B(28), 90, 127)
for k in range(16): S.note(timp, B(27) + k * .25, .2, 'E2', 50 + k * 4, human=False)

# ---------------- PRESTO FINALE (bars 28-43, accelerating)
S.tempo(B(28), 160); S.tempo(B(36), 168)
S.note(kit, B(28), 2, 49, 120); S.note(kit, B(28), 2, 57, 110)
FIN = ['Am', 'Dm', 'G', 'C', 'F', 'Dm', 'E', 'E7', 'Am', 'F', 'Dm', 'Bdim', 'Am', 'Dm', 'E', 'E7']
FK = ['run', 'down', 'arp', 'bari', 'run', 'turn', 'arp', 'down', 'arp', 'run', 'bari', 'down', 'run', 'arp', 'turn', 'run']
for i, sym in enumerate(FIN):
    b0 = B(28 + i)
    orch_bar(b0, sym, 96 + min(i, 10))
    violin_bar(b0, sym, FK[i], 104 + min(i, 12), hi=i >= 8)
    if i % 4 == 0: S.note(kit, b0, 2, 49, 105)
    S.note(kit, b0, .3, 36, 100); S.note(kit, b0 + 2, .3, 36, 90)
for p in (strs, cel, cb, vio): S.cc(p, B(28), 11, 127)
# chromatic flight to the top
E0 = B(44)
for k in range(24): S.note(vio, E0 + k * (4 / 24), .17, n('E5') + k, 100 + k)
S.chord(strs, E0, 3.6, ['E3', 'B3', 'D4', 'G#4'], 110); S.note(cb, E0, 3.6, 'E1', 115); S.note(cel, E0, 3.6, 'E2', 115)
for k in range(16): S.note(timp, E0 + k * .25, .2, 'E2', 70 + k * 3, human=False)
# final hits
F0 = E0 + 4
for k, b in enumerate([0, 1.5, 3]):
    sym = 'E7' if k == 1 else 'Am'
    ch = tri(sym, 3) + tri(sym, 4)
    S.chord(strs, F0 + b, .45, ch, 122); S.note(cb, F0 + b, .45, rootn(sym, 1), 125); S.note(cel, F0 + b, .45, rootn(sym, 2), 125)
    S.note(timp, F0 + b, .5, 'A2' if sym == 'Am' else 'E2', 125); S.chord(hpsi, F0 + b, .4, tri(sym, 4), 100)
    S.note(kit, F0 + b, .3, 36, 110)
L0 = F0 + 4
for k in range(40):   # trill on the last A
    S.note(vio, L0 + k * .1, .11, 'A6' if k % 2 == 0 else 'B6', 110, human=False)
S.note(vio, L0 + 4, 5, 'A6', 120)
S.chord(strs, L0 + 4, 5, ['A2', 'E3', 'A3', 'C4', 'E4', 'A4'], 125); S.note(cb, L0 + 4, 5, 'A1', 125); S.note(cel, L0 + 4, 5, 'A2', 125)
S.chord(strs, L0, 4, ['E3', 'G#3', 'B3', 'D4'], 105)
S.note(kit, L0 + 4, 4, 49, 120); S.note(kit, L0 + 4, 4, 57, 115)
for k in range(30): S.note(timp, L0 + 4 + k * .125, .1, 'A2', 115 - k * 2, human=False)
S.tempo(L0, 120)

if __name__ == '__main__':
    mp3, secs = render(S, '03_FURY_Violin', sys.argv[1], wet=0.27, rt60=2.3, bass_boost=0.2, gain=0.45)
    print(mp3, round(secs, 1), 's')
