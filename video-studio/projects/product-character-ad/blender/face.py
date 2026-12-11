"""Dot-matrix face glyphs (16x16) for the robot display. Pure numpy; writes 8-bit grey PNGs.
A glyph is a 16x16 float array 0..1. Expressions are built from primitives so they can be
tweened (blink = eyes squashed in y, look = eyes shifted, pulse = ring radius)."""
import numpy as np

N = 22                                   # physical dots; glyphs are designed on a 16-unit canvas
_S = 16.0 / N
YY, XX = (np.mgrid[0:N, 0:N].astype(np.float32) + 0.5) * _S   # row 0 = TOP of the face


def blank():
    return np.zeros((N, N), np.float32)


def disc(cx, cy, rx, ry, soft=0.55):
    d = np.sqrt(((XX - cx) / max(rx, 1e-3)) ** 2 + ((YY - cy) / max(ry, 1e-3)) ** 2)
    return np.clip((1.0 - d) / soft * max(rx, ry) * 0.5 + 0.5, 0, 1)


def ring(cx, cy, r, w=0.9):
    d = np.sqrt((XX - cx) ** 2 + (YY - cy) ** 2)
    return np.clip(1.0 - np.abs(d - r) / w, 0, 1)


def eyes(open_=1.0, look=(0.0, 0.0), size=1.0, gap=3.4):
    """Two round eyes. open_ 0 = closed line, 1 = full."""
    g = blank()
    ry = max(0.35, 2.1 * size * open_)
    for sx in (-1, 1):
        g = np.maximum(g, disc(8 + sx * gap + look[0], 7.2 + look[1], 1.9 * size, ry))
    return g


def happy(look=(0.0, 0.0)):
    """Closed, smiling eyes: two upward arcs."""
    g = blank()
    for sx in (-1, 1):
        cx = 8 + sx * 3.4 + look[0]
        d = np.sqrt((XX - cx) ** 2 + ((YY - (8.6 + look[1])) * 1.1) ** 2)
        arc = np.clip(1.0 - np.abs(d - 2.2) / 0.85, 0, 1) * (YY < 8.6 + look[1])
        g = np.maximum(g, arc)
    return g


def smile(w=1.0, y=11.8):
    d = np.sqrt((XX - 8) ** 2 + ((YY - (y - 3.5)) * 1.0) ** 2)
    return np.clip(1.0 - np.abs(d - 3.6 * w) / 0.8, 0, 1) * (YY > y - 1.2)


def bars(levels):
    """Equaliser: one column height per entry (len 16), from the bottom."""
    g = blank()
    col = np.clip((XX - 0.5).astype(int), 0, len(levels) - 1)
    hgt = np.array(levels, np.float32)[col] * 12
    return ((16 - 2 - YY) < hgt).astype(np.float32) * (YY < 14.5) * (XX > 1) * (XX < 15)


def heart(s=1.0):
    x = (XX - 8) / (4.6 * s); y = -(YY - 7.6) / (4.6 * s)
    v = (x * x + y * y - 1) ** 3 - x * x * y ** 3
    return np.clip(-v * 6, 0, 1)


def boot(t):
    """0..1: dots sweep from the centre outwards (power-on)."""
    d = np.sqrt((XX - 8) ** 2 + (YY - 8) ** 2)
    return np.clip(1.0 - np.abs(d - t * 11) / 1.2, 0, 1)


def quantise(g, levels=4):
    """Real LED matrices have few brightness steps; this keeps edges crisp and dot-like."""
    return np.round(np.clip(g, 0, 1) * (levels - 1)) / (levels - 1)


def save(g, path):
    from PIL import Image
    Image.fromarray((quantise(g) * 255).astype(np.uint8), "L").save(path)
