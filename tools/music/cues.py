"""Compositions as data. Every cue returns (Score, rt60). See CUES at the bottom.
Degrees are scale degrees of the cue's maqam (0 = tonic, 7 = octave in 7-note maqamat)."""
from synth import Score, Maqam, noise_bed

# ---- the "brothers" leitmotif (Sakhr's six-note whistle, Saba). (degree, beats)
MOT = [(2, 1), (3, .5), (4, .5), (3, 1), (2, .5), (1, 1.5)]      # question: stops on the 2nd degree
MOT_R = [(2, 1), (3, .5), (4, .5), (3, 1), (1, .5), (0, 1.5)]    # answer: resolves on the tonic


def aug(items, k):
    return [(d, b * k) + tuple(r) for d, b, *r in items]


def inv(items, axis=3):          # Ghanim's version: mirror around an axis degree
    return [((2 * axis - d) if d is not None else None, b) for d, b, *_ in items]


# =============================================================== loops
def menu():
    sc = Score(64, 20, seed=1)
    m = Maqam('saba', 62)
    sc.drone([m.f(-14), m.f(-10)], vel=.5, bright=.3)
    sc.put_loop(noise_bed(sc.L, 300, 2500, .05, 3), send=.3)
    for b0, f in ((32, [-7, -3, -5]), (48, [-8, -7, -3]), (64, [-7, -3])):
        sc.padn(b0, 16, [m.f(d) for d in f], vel=.3, att=4, rel=4, bright=.35)
    sc.line('qanun', 4, MOT, m, shift=7, vel=.45, pan=.25, T=2.6)
    sc.line('qanun', 36, MOT, m, shift=7, vel=.42, pan=.25, T=2.6)
    sc.line('oud', 41, inv(MOT, 3), m, shift=-7, vel=.5, pan=-.3, T=1.0)      # Ghanim answers, low
    sc.line('qanun', 56, MOT, m, shift=8, vel=.38, pan=.3, T=2.6)
    sc.line('qanun', 68, aug(MOT_R, 1.4), m, shift=7, vel=.4, pan=.2, T=3.0)
    for b, d in ((22, 11), (29, 9), (60, 8), (75, 11)):
        sc.qanun(b, 1, m.f(d), .25, pan=-.4 if d % 2 else .4, T=3.2)
    for b in range(40, 80, 4):
        sc.perc('daff', b, .3, send=.3)
    return sc, 3.2


def cave_explore():
    sc = Score(48, 16, seed=2)
    m = Maqam('hijaz', 50)
    sc.drone([m.f(-7), m.f(-3)], vel=.55, bright=.25)
    sc.put_loop(noise_bed(sc.L, 200, 1800, .05, 2), send=.3)
    sc.padn(8, 16, [m.f(0), m.f(1)], vel=.28, att=4, rel=4, bright=.3)
    sc.padn(40, 16, [m.f(0), m.f(1), m.f(4)], vel=.28, att=4, rel=4, bright=.3)
    sc.brass(24, 8, m.f(-7), vel=.3, att=5)
    drips = [(5, 14), (12.5, 11), (19, 15), (26.5, 11), (31, 14), (40, 15), (47.5, 11), (54, 18), (61, 14)]
    for i, (b, d) in enumerate(drips):
        sc.qanun(b, 1, m.f(d), .28, pan=(-.6, .5, .1)[i % 3], T=.9, bright=1.1, send=.6)
    for b in (16, 38, 52):
        sc.perc('daff', b, .5, send=.4)
    return sc, 4.0


def cave_tension():          # same tempo / key / length as cave_explore: sum them in sync
    sc = Score(48, 16, seed=3)
    m = Maqam('hijaz', 50)
    for b in range(0, 64):
        sc.perc('daff', b, .42 if b % 4 else .55, send=.25)
        sc.perc('daff', b + .42, .22, send=.25)
    sc.padn(0, 28, [m.f(7), m.f(8)], vel=.28, att=6, rel=4, bright=.8)
    sc.padn(32, 28, [m.f(7), m.f(8), m.f(11)], vel=.28, att=6, rel=4, bright=.8)
    for b in (12, 28, 44, 60):
        sc.brass(b, 3.2, m.f(-7), vel=.45, att=2.4)
    sc.oud(16, 6, m.f(1), .35, trem=True, pan=-.3)
    sc.oud(48, 6, m.f(0), .35, trem=True, pan=.3)
    for b in (30, 46):
        sc.qanun(b, 1, m.f(15), .28, T=1.4)
    return sc, 2.8


def chase():
    sc = Score(132, 24, seed=4)
    m = Maqam('hijaz', 50)
    for bar in range(24):
        b = bar * 4
        pat = [0, 0, 1, 0, 0, 0, 1, 0] if bar < 16 else [0, 0, 1, 0, 4, 4, 1, 0]
        for i, d in enumerate(pat):
            sc.oud(b + i * .5, .5, m.f(d - 7), .55 + .12 * (i % 2 == 0), pan=-.15, T=.5, bright=1.2)
        sc.pattern(b, 8, .5, 'D.TTD.T.', kind_vel=.9, send=.1)
        sc.pattern(b, 16, .25, 'rrRrrrRrrrRrrrRr', kind_vel=.6, pan=.3)
        if bar >= 8:
            sc.perc('daff', b, .7)
            sc.perc('daff', b + 2, .6)
        if bar >= 12:
            sc.perc('clap', b + 1, .4, pan=-.2)
            sc.perc('clap', b + 3, .4, pan=.2)
    fast = aug(MOT, .5)
    for bar in range(2, 24, 2):
        sc.line('oud', bar * 4, fast, m, shift=7, vel=.7, pan=.1, bright=1.0, T=.7)
    for bar in range(8, 16, 2):
        sc.brass(bar * 4, 1, m.f(0), vel=.55, att=.25)
        sc.brass(bar * 4 + 2, 1, m.f(1), vel=.55, att=.25)
    sc.ney(64, 8, m.f(11), vel=.5, scoop=90, pan=.2)
    for bar in range(16, 24, 2):
        sc.line('qanun', bar * 4 + 2.5, fast, m, shift=14, vel=.4, pan=.4, T=.6)
    sc.line('qanun', 23 * 4 + 1, [(i, .25) for i in range(0, 8)], m, shift=0, vel=.55, T=.6)
    return sc, 1.8


def desert_walk():
    sc = Score(56, 16, seed=17)
    m = Maqam('rast', 50)
    sc.drone([m.f(-7), m.f(-3)], vel=.5, bright=.25)
    sc.put_loop(noise_bed(sc.L, 400, 3000, .05, 3), send=.4)
    sc.padn(16, 16, [m.f(7), m.f(11)], vel=.2, att=5, rel=5, bright=.3)
    sc.padn(48, 16, [m.f(7), m.f(9), m.f(11)], vel=.2, att=5, rel=5, bright=.3)
    sc.line('ney', 8, [(4, 2), (3, 1), (2, 3)], m, shift=7, vel=.45, pan=.1)
    sc.line('ney', 24, aug(MOT, 1.5), m, shift=7, vel=.42, pan=.1)
    sc.line('ney', 56, MOT[:3], m, shift=7, vel=.4, pan=.1)
    for b, d in ((4, 14), (20, 16), (44, 14)):
        sc.qanun(b, 1, m.f(d), .25, T=3.0, send=.6)
    for b in (32, 36, 52):
        sc.perc('daff', b, .35, send=.5)
    return sc, 4.0


def camp_day():
    sc = Score(84, 16, seed=5)
    m = Maqam('rast', 55)
    A = [(4, 1.5), (3, .5), (2, 1), (3, 1), (2, 1), (1, .5), (2, .5), (0, 2),
         (1, 1), (2, 1), (3, 1.5), (2, .5), (1, 1), (0, .5), (-1, .5), (0, 2)]
    A2 = A[:12] + [(4, .25), (3, .25), (2, .25), (1, .25), (0, .5), (1, .5), (0, 2)]
    B = [(4, 1), (5, 1), (6, 1), (7, 1), (8, 1.5), (7, .5), (6, 1), (5, 1),
         (6, 1), (5, .5), (4, .5), (3, 1), (4, 1), (3, 1), (2, 1), (1, .5), (2, .5), (0, 1)]
    t = 0
    for ph in (A, A2, B, A2):
        t = sc.line('oud', t, ph, m, vel=.62, pan=-.1, T=1.1, send=.28)
    sc.drone([m.f(-14)], vel=.25, bright=.4)
    for bar in range(16):
        b = bar * 4
        sc.oud(b, 1, m.f(-7), .5, pan=-.3, T=1.4)
        sc.oud(b + 2.5, 1, m.f(-7), .4, pan=-.3, T=1.4)
        sc.oud(b + 3.5, .5, m.f(-3), .32, pan=-.3, T=1.0)
        sc.pattern(b, 8, .5, 'D.TTD.T.', kind_vel=.45, pan=.25, send=.2)
    return sc, 2.2


def _herd_melody():
    A = [(4, .5), (5, .5), (4, .5), (2, .5), (3, 1), (1, 1),
         (2, .5), (3, .5), (2, .5), (0, .5), (1, 1), (-1, 1),
         (4, .5), (5, .5), (6, .5), (5, .5), (4, .5), (3, .5), (2, 1),
         (3, .5), (2, .5), (1, .5), (2, .5), (0, 2)]
    A2 = A[:-5] + [(3, .5), (2, .5), (3, .5), (4, .5), (2, 2)]
    A3 = A[:-5] + [(4, .25), (3, .25), (2, .25), (1, .25), (0, .5), (1, .5), (0, 2)]
    B = [(7, 1), (6, .5), (5, .5), (6, 1), (4, 1),
         (5, .5), (4, .5), (3, .5), (4, .5), (2, 2),
         (7, 1), (6, .5), (5, .5), (6, 1), (8, 1),
         (7, .5), (6, .5), (5, .5), (4, .5), (3, 1), (2, 1)]
    B2 = B[:-6] + [(3, .5), (4, .5), (3, .5), (2, .5), (0, 2)]
    return [A, A2, B, B2, A, A3]


def mission_herding():
    sc = Score(108, 24, seed=6)
    m = Maqam('rast', 55)
    t = 0
    for ph in _herd_melody():
        t = sc.line('oud', t, ph, m, shift=7, vel=.62, pan=-.1, T=.6, bright=1.15, send=.2)
    for bar in range(24):
        b = bar * 4
        for bt, d, v in ((0, -7, .6), (1.5, -7, .45), (2, -3, .5), (3, -7, .45)):
            sc.oud(b + bt, .5, m.f(d), v, pan=-.3, T=.8)
        sc.pattern(b, 8, .5, 'D.TTD.T.', kind_vel=.5, pan=.2, send=.1)
    return sc, 1.8


def mission_herding_hi():
    sc = Score(108, 24, seed=7)
    m = Maqam('rast', 55)
    t = 0
    for ph in _herd_melody():
        t = sc.line('qanun', t, ph, m, shift=14, vel=.36, pan=.3, T=1.0, bright=1.0, send=.2)
    for bar in range(24):
        b = bar * 4
        sc.pattern(b, 8, .5, 'DT.DD.T.', kind_vel=.9, pan=.15, send=.1)           # saidi
        sc.pattern(b, 8, .5, 'RrRrRrRr', kind_vel=.65, pan=.4)
        sc.perc('daff', b, .6)
        sc.perc('daff', b + 2, .5)
        sc.perc('clap', b + 1, .4, pan=-.25)
        sc.perc('clap', b + 3, .4, pan=.25)
        if bar % 4 == 3:
            sc.pattern(b + 3, 4, .25, 'KkTT', kind_vel=.8)
    return sc, 1.6


def night_camp():
    sc = Score(50, 12, seed=8)
    m = Maqam('bayati', 55)
    sc.drone([m.f(-14)], vel=.35, bright=.3)
    sc.put_loop(noise_bed(sc.L, 800, 3500, .02, 5), send=.4)
    for b, d in zip((6, 14.5, 22, 30, 38, 43), (4, 2, 0, 3, 1, 0)):
        sc.oud(b, 1, m.f(d + 7), .3, pan=-.2, T=1.6, bright=.6, send=.45)
    sc.qanun(20, 1, m.f(16), .2, T=3.0, send=.6)
    sc.padn(24, 20, [m.f(0), m.f(4)], vel=.18, att=6, rel=5, bright=.25)
    return sc, 3.4


def cairo_market():
    sc = Score(104, 20, seed=9)
    m = Maqam('hijaz', 57)
    A = [(4, .5), (5, .5), (4, .25), (3, .25), (2, .5), (1, .5), (2, .5), (0, 1),
         (1, .5), (2, .5), (3, .5), (4, .5), (5, 1), (4, .5), (3, .5),
         (4, .5), (5, .5), (6, .5), (7, .5), (8, .25), (7, .25), (6, .25), (5, .25), (4, 1),
         (3, .5), (2, .5), (1, .5), (2, .5), (0, 2)]
    sc.line('oud', 0, A, m, vel=.65, pan=-.2, T=.8, bright=1.2)
    sc.line('qanun', 16, A, m, shift=7, vel=.42, pan=.3, T=1.0, bright=1.0)
    sc.line('oud', 32, A, m, shift=2, vel=.65, pan=-.2, T=.8, bright=1.2)
    sc.line('qanun', 48, A, m, shift=9, vel=.42, pan=.3, T=1.0, bright=1.0)
    sc.line('oud', 64, A, m, vel=.6, pan=-.3, T=.8, bright=1.2)
    sc.line('qanun', 64, A, m, shift=7, vel=.4, pan=.35, T=1.0, bright=1.0)
    for bar in range(20):
        b = bar * 4
        for bt, d, v in ((0, -7, .55), (1, -7, .45), (1.5, -6, .35), (2, -7, .5), (3, -3, .4)):
            sc.oud(b + bt, .5, m.f(d), v, pan=-.35, T=.6)
        sc.pattern(b, 8, .5, 'DDT.DT..', kind_vel=.85, pan=.1, send=.1)
        sc.pattern(b, 8, .5, 'RrRrRrRr', kind_vel=.6, pan=-.4)
    return sc, 1.6


def alexandria():
    sc = Score(66, 28, bpb=2, seed=10)          # 6/8 : 1 beat = dotted quarter
    m = Maqam('nahawand', 60)
    roots = [0, 5, 3, 4]
    third = 1 / 3
    for bar in range(28):
        b = bar * 2
        r = roots[(bar // 2) % 4]
        for i, d in enumerate([0, 2, 4, 7, 4, 2]):
            sc.qanun(b + i * third, third, m.f(r + d), .28 + .06 * (i == 0), pan=-.4 + .16 * i, T=1.8, send=.45)
        sc.pattern(b, 6, third, 'F..f.f', kind_vel=.7, send=.3)
    for j in range(14):
        r = roots[j % 4]
        sc.padn(j * 4, 4, [m.f(r - 7), m.f(r), m.f(r + 2), m.f(r + 4)], vel=.3, att=2.5, rel=3, bright=.45)
    for b0 in (16, 24, 40, 48):
        sc.brass(b0, 6, m.f(-7 + roots[(b0 // 4) % 4]), vel=.38, att=4)
    A = [(4, 1), (3, third), (2, third), (1, third), (2, 1), (3, 1),
         (4, 1), (5, third), (4, third), (3, third), (2, 1), (0, 1)]
    for b0 in (8, 24, 40):
        sc.line('oud', b0, A, m, shift=7, vel=.6, pan=-.1, T=1.4, send=.35)
    for b0 in (0, 16, 32, 48):
        sc.bell(b0, 1, m.f(7), .3, T=3.0, pan=.5)
    return sc, 3.4


def luxor():
    sc = Score(84, 24, seed=11)
    m = Maqam('hijaz', 52)
    sc.drone([m.f(-14), m.f(-10)], vel=.5, bright=.3)
    sc.drone([m.f(-13)], vel=.12, bright=.2, seed=7)
    for b in range(0, 96):                           # world 1: left, a pulse of 4
        sc.perc('daff' if b % 4 == 0 else 'tek', b, .6 if b % 4 == 0 else .3, pan=-.7, send=.2)
    osc = [0, 1, 0, -1]
    for b in range(0, 96, 2):
        sc.oud(b, 1, m.f(-7 + osc[(b // 2) % 4]), .45, pan=-.6, T=.9)
    for c in range(0, 32):                           # world 2: right, groups of 3
        b = c * 3
        sc.qanun(b, 1, m.f(11), .38, pan=.6, T=1.0, send=.4)
        sc.qanun(b + 1, 1, m.f(12), .28, pan=.6, T=1.0, send=.4)
        sc.qanun(b + 2, 1, m.f(11), .28, pan=.6, T=1.0, send=.4)
    M = [(4, 3), (5, 1), (4, 2), (2, 2), (1, 1), (2, 1), (4, 4)]
    for b0 in (8, 40, 72):
        sc.line('qanun', b0, M, m, shift=7, vel=.5, pan=0, T=3.0, send=.5)
    for b0 in (12, 36, 60, 84):
        sc.brass(b0, 6, m.f(-7), vel=.4, att=4)
    return sc, 3.4


def aswan_nubian():
    sc = Score(92, 20, seed=12)
    m = Maqam('nubian', 50)
    th = 1 / 3
    sc.drone([m.f(-10)], vel=.28, bright=.4)
    for bar in range(20):
        b = bar * 4
        sc.pattern(b, 12, th, 'D..C.tD.tC.t', kind_vel=.85, pan=.15, send=.15)
        for h in (0, 2):
            sc.line('oud', b + h, [(0, 2 * th), (0, th), (2, 2 * th), (1, th)], m, shift=-5, vel=.55, pan=-.3, T=.9)
    call = [(2, 1), (3, 2 * th), (2, th), (1, 1), (0, 1)]
    resp = [(3, 1), (4, 2 * th), (3, th), (2, 1), (1, 1)]
    alt = [(4, 1), (3, 1), (2, 1), (0, 1)]
    for bar in range(2, 20, 2):
        b = bar * 4
        first = alt if (bar // 2) % 3 == 0 else call
        sc.line('oud', b, first, m, shift=5, vel=.65, pan=-.05, T=1.2, bright=1.1)
        sc.line('qanun', b + 4, resp, m, shift=5, vel=.45, pan=.3, T=1.4)
    return sc, 2.2


def finale():
    sc = Score(76, 16, seed=13)
    m = Maqam('saba', 50)
    sc.drone([m.f(-7), m.f(-3)], vel=.6, bright=.35)
    roots = [0, 3, 1, 0]
    for bar in range(16):
        b = bar * 4
        r = roots[(bar // 2) % 4] - (bar % 4 == 3)
        if bar % 4 == 0:
            sc.padn(b, 4, [m.f(r), m.f(r + 4), m.f(r + 7)], vel=.38, att=2.5, rel=3, bright=.5)
        for i, d in enumerate([0, 2, 4, 7, 4, 2, 0, 2]):
            sc.qanun(b + i * .5, .5, m.f(r + d + 7), .3 + .06 * (i == 0), pan=-.3 + .08 * i, T=1.6, send=.4)
        if bar >= 8:
            sc.oud(b, 4, m.f(-7), .45, trem=True, pan=-.2)
        if bar < 8:
            for i in range(4):
                sc.perc('daff', b + i, .75 if i == 0 else .55, send=.3)
        else:
            sc.perc('daff', b, .8, send=.3)
            sc.perc('daff', b + 2, .6, send=.3)
        if bar % 4 == 0:
            sc.perc('dum', b, .6)
    for b in range(0, 64, 8):
        sc.brass(b, 8, m.f(-7), vel=.45, att=6)
    for b0 in (16, 48):
        sc.line('brass', b0, aug(MOT, 2), m, vel=.55, pan=0, att=1.0, rel=1.2)
    sc.line('ney', 32, aug(MOT_R, 1.6), m, shift=7, vel=.55, scoop=90, pan=.1)
    sc.line('qanun', 44, aug(MOT, .5), m, shift=14, vel=.4, pan=.3, T=1.2)
    return sc, 3.6


# =============================================================== one-shots
def dawn_ney():
    sc = Score(52, 8, loop=False, tail=4.0, seed=14)
    m = Maqam('bayati', 62)
    sc.padn(.5, 28, [m.f(-14), m.f(-10)], vel=.5, att=5, rel=4, bright=.25)
    sc.ney(2, 4, m.f(0), vel=.5, scoop=0, vib=8)
    sc.line('ney', 7, aug(MOT, 2), m, vel=.58, scoop=70, pan=.1)
    sc.perc('daff', 18.5, .25, send=.5)
    A = [(4, 1.5), (5, .5), (4, .5), (3, .5), (2, 1), (3, .5), (2, .5), (1, 1), (0, 3)]
    sc.line('ney', 19, A, m, vel=.55, scoop=60, pan=.1)
    sc.ney(29, 3, m.f(0), vel=.35, scoop=0, vib=6)
    return sc, 4.0


def sunset_story():
    sc = Score(60, 14, loop=False, tail=5.0, seed=15)
    m = Maqam('saba', 62)
    sc.padn(0, 52, [m.f(-14), m.f(-10)], vel=.3, att=4, rel=4, bright=.3)
    for bar in range(14):
        b = bar * 4
        ch = [0, 4, 7, 4] if bar < 8 or bar >= 12 else [-1, 2, 6, 2]
        for i, d in enumerate(ch):
            sc.oud(b + i, 1, m.f(d - 7), .35 + .08 * (i == 0), pan=-.35, T=1.3, send=.35)
    sc.line('oud', 4, MOT, m, shift=7, vel=.6, pan=-.1, T=1.6, send=.35)
    sc.line('ney', 20, MOT, m, shift=7, vel=.5, pan=.15)
    dev = [(4, 1), (5, 1), (6, 2), (7, 1), (6, 1), (5, 1), (4, 1), (3, 2), (2, 2)]
    sc.line('ney', 32, dev, m, shift=0, vel=.55, scoop=70, pan=.15)
    sc.padn(32, 14, [m.f(-7), m.f(-3), m.f(0)], vel=.35, att=6, rel=4, bright=.4)
    sc.brass(40, 8, m.f(-14), vel=.3, att=6)
    sc.line('ney', 46, MOT_R, m, shift=7, vel=.5, pan=.1)
    sc.oud(51.5, 1, m.f(0), .5, pan=-.1, T=3)
    return sc, 3.6


def ending_home():
    sc = Score(66, 14, loop=False, tail=5.0, seed=16)
    m = Maqam('rast', 62)
    sc.padn(0, 46, [m.f(-14), m.f(-10)], vel=.25, att=4, rel=4, bright=.3)
    sc.padn(20, 24, [m.f(-7), m.f(-3), m.f(-5)], vel=.3, att=5, rel=4, bright=.4)
    L = [(4, 1.5), (3, .5), (2, 1), (3, 1), (2, 1.5), (1, .5), (0, 2),
         (4, 1.5), (3, .5), (2, 1), (3, 1), (1, 1), (2, 1), (0, 2)]
    sc.line('oud', 4, L, m, vel=.58, pan=-.1, T=1.8, send=.35)
    sc.line('ney', 20, L, m, vel=.42, scoop=50, pan=.15)
    sc.line('oud', 20, L, m, vel=.4, pan=-.2, T=1.8, send=.35)
    sc.line('ney', 38, aug(MOT_R, 1.25), m, shift=7, vel=.5, scoop=70, pan=.1)
    sc.ney(50, 5, m.f(7), vel=.45, scoop=60, vib=10)
    return sc, 3.6


# =============================================================== stingers
def _sting(seed):
    return Score(120, 1, loop=False, tail=3.5, seed=seed, maxlen=3.8)


def sting_statue():
    sc = _sting(20)
    m = Maqam('rast', 62)
    sc.bell(0, 1, m.f(7), .6, T=3.0, pan=0)
    sc.padn(0, 2, [m.f(0), m.f(4), m.f(7)], vel=.3, att=.7, rel=1.5, bright=.8)
    for i, d in enumerate([7, 9, 11, 14]):
        sc.qanun(.5 + i * .25, 1, m.f(d), .38, T=2.4, send=.5)
    sc.bell(1.5, 1, m.f(14), .35, T=3.0, pan=.2)
    return sc, 3.2


def sting_win():
    sc = _sting(21)
    m = Maqam('rast', 62)
    for i, d in enumerate([0, 2, 4]):
        sc.oud(i * .3, 1, m.f(d), .7, T=.9, bright=1.0, send=.3)
    sc.qanun(1.0, 1, m.f(7), .55, T=2.0, send=.4)
    sc.qanun(1.0, 1, m.f(11), .45, T=2.0, send=.4, pan=-.2)
    sc.oud(1.0, 1, m.f(-7), .6, T=1.4)
    sc.padn(1.0, 1.4, [m.f(0), m.f(4), m.f(7)], vel=.28, att=.3, rel=1.5, bright=.6)
    return sc, 2.4


def sting_fail():
    sc = _sting(22)
    m = Maqam('hijaz', 50)
    for i, d in enumerate([4, 2, 1, 0]):
        sc.oud(i * .5, 1, m.f(d), .6 - .06 * i, T=.8, send=.4)
    sc.brass(.4, 2, m.f(-7), vel=.5, att=.4, rel=1.2)
    sc.perc('daff', 1.6, .9, send=.4)
    sc.padn(.5, 2, [m.f(0), m.f(1)], vel=.2, att=.4, rel=1.5, bright=.3)
    return sc, 3.0


def sting_discover():
    sc = _sting(23)
    m = Maqam('bayati', 62)
    sc.ney(0, 2.5, m.f(4), vel=.6, scoop=130, pan=.1)
    sc.qanun(.7, 1, m.f(7), .38, T=2.4, send=.55)
    sc.qanun(1.3, 1, m.f(11), .34, T=2.4, send=.55)
    sc.padn(.2, 2, [m.f(0), m.f(4)], vel=.22, att=.7, rel=1.5, bright=.7)
    return sc, 3.0


def sting_danger():
    sc = _sting(24)
    m = Maqam('hijaz', 50)
    sc.brass(0, .8, m.f(-7), vel=.9, att=.08, rel=.9)
    sc.padn(0, 1, [m.f(0), m.f(1), m.f(7)], vel=.5, att=.06, rel=1.0, bright=.9)
    sc.perc('daff', 0, .95, send=.3)
    sc.oud(.05, 1.2, m.f(1), .5, trem=True)
    return sc, 2.4


# name -> (fn, loop, lufs)
CUES = {
    'menu': (menu, True, -19), 'cave_explore': (cave_explore, True, -19),
    'cave_tension': (cave_tension, True, -21), 'chase': (chase, True, -15.5),
    'dawn_ney': (dawn_ney, False, -19), 'desert_walk': (desert_walk, True, -20),
    'camp_day': (camp_day, True, -17), 'mission_herding': (mission_herding, True, -17),
    'mission_herding_hi': (mission_herding_hi, True, -17),
    'sunset_story': (sunset_story, False, -18), 'night_camp': (night_camp, True, -22),
    'cairo_market': (cairo_market, True, -16), 'alexandria': (alexandria, True, -17),
    'luxor': (luxor, True, -17), 'aswan_nubian': (aswan_nubian, True, -16),
    'finale': (finale, True, -15.5), 'ending_home': (ending_home, False, -18),
    'sting_statue': (sting_statue, False, -13), 'sting_win': (sting_win, False, -13),
    'sting_fail': (sting_fail, False, -13), 'sting_discover': (sting_discover, False, -13),
    'sting_danger': (sting_danger, False, -13),
}
