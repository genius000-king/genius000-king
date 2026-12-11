"""STORM — solo piano. A C-minor nocturne that snaps into a presto tempest, ends in C major."""
from engine import Song, render, n
from theory import tri, rootn
import sys

S = Song(66, seed=5)
pno = S.inst('pno', 0, pan=64, vol=120, rev=60)
def pedal_at(b): S.pedal(pno, b - .03, False); S.pedal(pno, b + .03, True)

# ---------------- PART 1: Nocturne (16 bars, 66 bpm, rubato)
P1 = ['Cm','Ab','Eb','G','Cm','Fm','Db','G7','Ab','Eb','Fm','G','Cm','Ab','Fm','G']
MEL = [[('G5',2),('Eb5',1),('D5',.5),('C5',.5)], [('C5',1.5),('Bb4',.5),('Ab4',1),('C5',1)],
       [('Bb4',1.5),('Eb5',.5),('G5',2)], [('F5',1),('Eb5',.5),('D5',.5),('B4',2)],
       [('G5',1.5),('Ab5',.5),('G5',1),('Eb5',1)], [('F5',1.5),('Ab5',.5),('C6',2)],
       [('Bb5',1),('Ab5',1),('F5',1),('Db5',1)], [('D5',2),('B4',2)],
       [('C6',2),('Bb5',.5),('Ab5',.5),('G5',1)], [('G5',1.5),('F5',.5),('Eb5',2)],
       [('Ab5',1),('G5',.5),('F5',.5),('Eb5',1),('D5',1)], [('D5',1),('F5',1),('Ab5',1),('B5',1)],
       [('C6',3),('G5',1)], [('Eb6',2),('D6',.5),('C6',.5),('Ab5',1)],
       [('F5',1),('Ab5',1),('C6',1),('D6',1)], [('B5',2),('D6',1),('G6',1)]]
for bar, (sym, mel) in enumerate(zip(P1, MEL)):
    b0 = bar * 4; pedal_at(b0)
    r = rootn(sym, 2); third = 3 if 'm' in sym and 'maj' not in sym else 4
    arp = [r, r + 7, r + 12, r + 12 + third, r + 19, r + 12 + third, r + 12, r + 7]
    lv = 38 + bar * 2
    for i, p in enumerate(arp): S.note(pno, b0 + i * .5, .5, p, lv + (8 if i == 0 else 0))
    t = b0; mv = 52 + bar * 2.5
    for k, (p, d) in enumerate(mel):
        S.note(pno, t, d, p, mv + (6 if d >= 2 else 0))
        if bar >= 8: S.note(pno, t, d, n(p) - 12, mv - 14)          # octaves in the second half
        t += d
# rubato & accelerando into the storm
for bar, bpm in [(3, 62), (4, 66), (7, 60), (8, 68), (11, 64), (12, 72), (13, 78), (14, 86), (15, 96)]:
    S.tempo(bar * 4, bpm)
S.tempo(15 * 4 + 3, 70)          # a held breath on the last beat
S.pedal(pno, 64 - .05, False)

# ---------------- PART 2: Presto storm (from bar 16, 152 bpm)
T0 = 64; S.tempo(T0, 152)
def B(bar): return T0 + bar * 4
# the strike
S.chord(pno, B(0), 2, ['C1', 'C2', 'G2', 'C3', 'Eb3', 'G3', 'C4', 'Eb4', 'G4', 'C5'], 127)

STORM = ['Cm','Cm','Ab','Ab','Fm','Fm','G','G', 'Cm','Cm','Ab','Ab','Db','Db','G','G',
         'Fm','Bbm','Eb','Ab', 'Fm','G','Cm','C7', 'Fm','G','Ab','Bdim7', 'Cm','Ab','Fm','G']
TH = [[('C5',.75),('C5',.25),('Eb5',1),('G5',1),('C6',1)], [('Eb6',1.5),('D6',.5),('C6',1),('G5',1)],
      [('Ab5',.75),('Ab5',.25),('C6',1),('Eb6',2)], [('D6',1),('C6',1),('Bb5',1),('Ab5',1)],
      [('F5',.75),('F5',.25),('Ab5',1),('C6',1),('F6',1)], [('Eb6',1.5),('D6',.5),('C6',1),('Ab5',1)],
      [('G5',.75),('G5',.25),('B5',1),('D6',1),('F6',1)], [('Eb6',1),('D6',1),('B5',1),('G5',1)]]
TH2 = TH[:4] + [[('Db6',.75),('Db6',.25),('F6',1),('Ab6',2)], [('G6',1),('F6',1),('Eb6',1),('Db6',1)],
                TH[6], [('D6',1),('B5',1),('G5',2)]]
DEV = [[('Ab5',1),('G5',.5),('F5',.5),('C6',2)], [('Db6',1),('C6',.5),('Bb5',.5),('F6',2)],
       [('Eb6',1),('D6',.5),('C6',.5),('Bb5',2)], [('C6',1),('Bb5',.5),('Ab5',.5),('Eb6',2)],
       [('F6',1.5),('Eb6',.5),('D6',1),('C6',1)], [('B5',1),('D6',1),('F6',1),('Ab6',1)],
       [('G6',2),('Eb6',1),('C6',1)], [('Bb5',1),('C6',1),('E6',1),('G6',1)],
       [('Ab6',1.5),('G6',.5),('F6',1),('C6',1)], [('B5',1),('D6',1),('G6',1),('F6',1)],
       [('Eb6',1.5),('D6',.5),('C6',1),('Ab5',1)], [('F6',1),('Ab6',1),('B6',1),('D7',1)],
       [('C7',2),('G6',1),('Eb6',1)], [('C6',1),('Eb6',1),('Ab6',2)],
       [('G6',1),('F6',1),('Eb6',1),('D6',1)], [('B5',1),('D6',1),('F6',1),('G6',1)]]
MELS = TH + TH2 + DEV

def chord_tones(sym):
    return {p % 12 for p in tri(sym, 4)}
def rh(b, p, d, sym, v, full):
    m = n(p); S.note(pno, b, d, m, v); S.note(pno, b, d, m - 12, v - 12)
    if full:
        for q in range(m - 11, m):
            if q % 12 in chord_tones(sym) and q not in (m - 12,): S.note(pno, b, d * .9, q, v - 20); break

for i, sym in enumerate(STORM):
    b0 = B(i); pedal_at(b0) if i else S.pedal(pno, b0 + .03, True)
    r = rootn(sym, 1 if rootn(sym, 1) >= n('F1') else 2)
    ct = sorted({q for q in range(r, r + 40) if q % 12 in chord_tones(sym)})[:8]
    sweep = ct + ct[::-1]                                     # 16ths up and back down, two+ octaves
    lv = 70 + min(i, 24)
    for k, p in enumerate(sweep):
        S.note(pno, b0 + k * .25, .25, p, lv + (16 if k % 4 == 0 else 0) + (6 if k == 0 else 0))
    t = b0; mv = 92 + min(i, 28) * .8
    for p, d in MELS[i]:
        rh(t, p, d, sym, mv, full=i >= 8); t += d

# ---------------- CLIMAX & final cadence (after 32 storm bars)
C0 = B(32)
# chromatic descending octaves, both hands
for k in range(16):
    S.note(pno, C0 + k * .25, .25, n('G6') - k, 115 - k); S.note(pno, C0 + k * .25, .25, n('G5') - k, 105 - k)
    S.note(pno, C0 + k * .25, .25, n('G3') - k, 100); S.note(pno, C0 + k * .25, .25, n('G2') - k, 100)
pedal_at(C0 + 4)
# dominant hammering G7 chords
for k, b in enumerate([0, 1, 1.5, 2, 3]):
    S.chord(pno, C0 + 4 + b, .4, ['G1', 'G2', 'B3', 'D4', 'F4', 'G4', 'B4', 'D5', 'F5', 'G5'], 112 + k * 3)
# sweeping arpeggio across the whole keyboard into the final tonic
pedal_at(C0 + 8)
arp = [p for o in range(1, 7) for p in tri('Cm', o)] + [n('C7')]
for k, p in enumerate(arp): S.note(pno, C0 + 8 + k * (2 / len(arp)), .3, p, 70 + k * 2.6)
F = C0 + 10
S.chord(pno, F, 1.5, ['C1', 'C2', 'G2', 'C3', 'Eb4', 'G4', 'C5', 'Eb5', 'G5', 'C6'], 127)
S.chord(pno, F + 2, 1.5, ['C1', 'C2', 'G2', 'C3', 'Eb4', 'G4', 'C5', 'Eb5', 'G5', 'C6'], 127)
pedal_at(F + 4)
S.chord(pno, F + 4, 6, ['C1', 'C2', 'G2', 'C3', 'G3', 'C4', 'Eb4', 'G4', 'C5', 'Eb5', 'G5', 'C6'], 127)
S.tempo(F + 4, 60)

# ---------------- CODA: the nocturne returns, in C MAJOR (the storm has passed)
K0 = F + 12; S.pedal(pno, K0 - .2, False); S.tempo(K0, 58)
coda = [('C', [('G5', 2), ('E5', 1), ('D5', .5), ('C5', .5)]), ('Ab', [('C5', 1.5), ('Bb4', .5), ('Ab4', 1), ('C5', 1)]),
        ('Fm', [('Ab4', 2), ('C5', 2)]), ('C', [('C5', 4)])]
for bar, (sym, mel) in enumerate(coda):
    b0 = K0 + bar * 4; pedal_at(b0)
    r = rootn(sym, 2); third = 3 if sym.endswith('m') else 4
    for i, p in enumerate([r, r + 7, r + 12, r + 12 + third, r + 19, r + 12 + third, r + 12, r + 7] if bar < 3 else [r]):
        S.note(pno, b0 + i * .5, .5 if bar < 3 else 6, p, 34 if bar < 3 else 30)
    t = b0
    for p, d in mel: S.note(pno, t, d if bar < 3 else 6, p, 48 - bar * 3); t += d
S.chord(pno, K0 + 12, 6, ['E5', 'G5', 'C6', 'E6'], 30)
S.tempo(K0 + 8, 50)
S.pedal(pno, K0 + 19, False)

if __name__ == '__main__':
    mp3, secs = render(S, '02_STORM_Piano', sys.argv[1], wet=0.26, rt60=2.4, gain=0.55)
    print(mp3, round(secs, 1), 's')
