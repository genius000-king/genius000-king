#!/usr/bin/env python3
"""Numeric design audit of a style frame against the framework's own rules.

Checks (each with its source rule):
  contrast   WCAG 2.x ratio for every (text colour, background colour) pair you declare  ≥ 4.5 body, ≥ 3 large
             (skills/color-typography, C-14-010)
  palette    share of frame area per palette colour (nearest-colour assignment in Lab) vs a 60-30-10 target
             (research/14 §2.3)
  scale      font sizes used vs a modular scale: max deviation of consecutive ratios from the chosen ratio
             (research/14 §4.1: ratio 1.25-1.333)
  zones      text boxes inside the 9:16 text box x 60-920 (Arabic right margin), y 250-1440 (C-14-018)
  squint     greyscale + heavy blur: the declared hero box must be the highest-contrast region (research/14 §2.3 squint test)

Hard checks (block a gate): contrast, zones. They rest on standards (WCAG 2.x; platform UI overlays).
Advisory checks (reported, block only with --strict): palette 60-30-10, type scale, squint. Their thresholds
are this framework's own reading of design practice (E4/K), not standards, so they inform the director's
eye instead of replacing it.

Usage: python3 design_audit.py frame.png spec.json [--out report.json] [--strict]
spec.json: {"palette": {"bg": "#..", ...}, "target": {"bg": 60, "mid": 30, "accent": 10} (optional, keys = palette roles),
            "pairs": [["text-name", "#fg", "#bg", "large|body"]], "sizes": [24, 30, 40, 58, 124, 200], "ratio": 1.333,
            "boxes": [["name", x, y, w, h]], "hero": [x, y, w, h]}   (coordinates in the frame's own pixels)
Exit 1 if a hard check fails (or any check with --strict).
"""
import argparse, json, sys
import numpy as np
from PIL import Image, ImageFilter


def hex_rgb(h):
    h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def rel_lum(rgb):
    c = rgb / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def contrast(a, b):
    la, lb = sorted([rel_lum(a), rel_lum(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


def to_lab(rgb):
    c = rgb / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ m.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("frame"); ap.add_argument("spec"); ap.add_argument("--out")
    ap.add_argument("--strict", action="store_true", help="advisory checks also fail the audit")
    a = ap.parse_args()
    img = Image.open(a.frame).convert("RGB"); W, H = img.size
    sp = json.load(open(a.spec, encoding="utf-8"))
    k = W / sp.get("design_width", W)  # spec coordinates may be in design px (e.g. 1080) while the PNG is scaled
    rep, ok, adv = {"frame": a.frame}, True, True   # ok = hard checks, adv = advisory checks

    # contrast
    rows = []
    for name, fg, bg, kind in sp.get("pairs", []):
        r = contrast(hex_rgb(fg), hex_rgb(bg)); need = 3.0 if kind == "large" else 4.5
        rows.append({"text": name, "ratio": round(float(r), 2), "need": need, "pass": bool(r >= need)}); ok &= r >= need
    rep["contrast"] = rows

    # palette coverage (Lab nearest)
    pal = sp["palette"]; names = list(pal)
    px = np.asarray(img.resize((W // 4, H // 4)), float).reshape(-1, 3)
    lab = to_lab(px); plab = to_lab(np.stack([hex_rgb(pal[n]) for n in names]))
    idx = np.argmin(((lab[:, None, :] - plab[None]) ** 2).sum(-1), 1)
    share = {n: round(float((idx == i).mean() * 100), 1) for i, n in enumerate(names)}
    rep["palette_share_pct"] = share
    if "target" in sp:
        groups = sp.get("groups", {n: [n] for n in sp["target"]})
        got = {g: round(sum(share.get(n, 0) for n in members), 1) for g, members in groups.items()}
        dev = {g: round(got[g] - sp["target"][g], 1) for g in got}
        rep["six_three_one"] = {"got": got, "target": sp["target"], "deviation": dev,
                                "pass": bool(all(abs(d) <= 12 for d in dev.values()))}
        adv &= rep["six_three_one"]["pass"]

    # modular scale
    sizes = sorted(set(sp.get("sizes", [])))
    if len(sizes) > 1:
        ratio = sp.get("ratio", 1.333)
        steps = [np.log(b / a_) / np.log(ratio) for a_, b in zip(sizes, sizes[1:])]
        off = [round(float(abs(s - round(s))), 2) for s in steps]
        rep["type_scale"] = {"sizes": sizes, "ratio": ratio, "steps_on_scale": [round(float(s), 2) for s in steps],
                             "max_offgrid": float(max(off)), "pass": bool(max(off) <= 0.2)}
        adv &= rep["type_scale"]["pass"]

    # zones
    zx0, zx1, zy0, zy1 = sp.get("zone", [60, 920, 250, 1440])
    zr = []
    for name, x, y, w, h in sp.get("boxes", []):
        inside = x >= zx0 and x + w <= zx1 and y >= zy0 and y + h <= zy1   # right edge: the 9:16 button column
        zr.append({"box": name, "y0": y, "y1": y + h, "pass": bool(inside)}); ok &= inside
    rep["safe_zone"] = zr

    # squint: blurred luminance contrast of hero region vs the rest
    if "hero" in sp:
        g = np.asarray(img.convert("L").filter(ImageFilter.GaussianBlur(W / 60)), float)
        x, y, w, h = [int(v * k) for v in sp["hero"]]
        hero = g[y:y + h, x:x + w]; rest = g.copy(); rest[y:y + h, x:x + w] = np.nan
        loc = lambda arr: float(np.nanpercentile(arr, 95) - np.nanpercentile(arr, 5))
        hero_c, tiles = loc(hero), []
        th, tw = h, w
        for yy in range(0, g.shape[0] - th, th // 2):
            for xx in range(0, g.shape[1] - tw, tw // 2):
                if abs(yy - y) < th // 2 and abs(xx - x) < tw // 2: continue
                tiles.append(loc(g[yy:yy + th, xx:xx + tw]))
        rank = 1 + sum(t > hero_c for t in tiles)
        rep["squint"] = {"hero_contrast": round(hero_c, 1), "max_other": round(max(tiles), 1) if tiles else None,
                         "hero_rank": int(rank), "pass": bool(rank == 1)}
        adv &= rank == 1
    rep["hard_pass"], rep["advisory_pass"] = bool(ok), bool(adv)
    ok = ok and (adv or not a.strict)
    rep["pass"] = bool(ok)
    rep = json.loads(json.dumps(rep, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    if a.out: json.dump(rep, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
