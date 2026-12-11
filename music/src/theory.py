from engine import n, NAMES
def root(sym):
    r = NAMES[sym[0]]; i = 1
    while i < len(sym) and sym[i] in '#b':
        r += 1 if sym[i] == '#' else -1; i += 1
    return r % 12, sym[i:]
def tri(sym, octave=4, inv=0):
    """chord symbol -> midi notes. supports m, 7, m7, sus4, dim, maj7."""
    r, q = root(sym); base = r + 12 * (octave + 1)
    iv = {'': [0,4,7], 'm': [0,3,7], '7': [0,4,7,10], 'm7': [0,3,7,10], 'sus4': [0,5,7],
          'dim': [0,3,6], 'maj7': [0,4,7,11], 'dim7': [0,3,6,9], '5': [0,7,12]}[q]
    notes = [base + i for i in iv]
    for _ in range(inv): notes = notes[1:] + [notes[0] + 12]
    return notes
def rootn(sym, octave): return root(sym)[0] + 12 * (octave + 1)
def sh(p, k): return n(p) + k
