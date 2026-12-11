"""Score a render against reference frames with numbers. Look-dev ends when every row is inside the band.

  python3 -I look_metrics.py --ref ref1.jpg ref2.jpg --ours render.png [render2.png] [--hero-hue 170 8]

Metrics (OpenCV HSV, 0-255 except hue 0-180):
  hero_rgb / hero_hue   mean colour of saturated hero pixels (default hue band = red, wraps through 0)
  hero_share            % of frame that is hero colour (the one-colour rule)
  bg_sat / bg_val       mean saturation / value of everything that is not hero (is the world neutral and bright?)
  p5 / p95              luma percentiles (lifted shadows? highlights not clipped?)
  key_fill              p90/p10 of hero luma (how hard the light models the product)
  warmth                mean R - B of the frame
The band = [min, max] over the reference frames, widened by a tolerance. Prints PASS/MISS per metric."""
import sys
import numpy as np, cv2

TOL = dict(hero_hue=4, hero_share=4, bg_sat=8, bg_val=12, p5=12, p95=6, key_fill=0.3, warmth=8)


def measure(path, hero=(170, 8)):
    f = cv2.imread(path)
    if f is None:
        sys.exit(f"cannot read {path}")
    if f.shape[1] > 720:
        f = cv2.resize(f, (720, int(720 * f.shape[0] / f.shape[1])), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); h, s, v = [hsv[..., i].astype(float) for i in range(3)]
    lo, hi = hero
    hm = ((h >= lo) & (h <= hi)) if lo <= hi else ((h >= lo) | (h <= hi))
    hm &= (s > 120) & (v > 50)
    rest = ~hm
    rl = v[hm]
    hh = h[hm]
    if lo > hi and hm.any():                       # circular mean for a band that wraps through 0
        hh = np.where(hh > 90, hh - 180, hh)
    return dict(
        hero_rgb=[int(x) for x in f[hm].mean(0)[::-1]] if hm.any() else None,
        hero_hue=round(float(np.median(hh)), 1) if hm.any() else None,
        hero_share=round(100 * float(hm.mean()), 1),
        bg_sat=round(float(s[rest].mean()), 1), bg_val=round(float(v[rest].mean()), 1),
        p5=float(np.percentile(v, 5)), p95=float(np.percentile(v, 95)),
        key_fill=round(float(np.percentile(rl, 90) / max(np.percentile(rl, 10), 1)), 2) if hm.sum() > 50 else None,
        warmth=round(float(f[..., 2].mean() - f[..., 0].mean()), 1))


def main():
    a = sys.argv[1:]
    if "--ours" not in a:
        sys.exit(__doc__)
    hero = (170, 8)
    if "--hero-hue" in a:
        i = a.index("--hero-hue"); hero = (int(a[i + 1]), int(a[i + 2])); del a[i:i + 3]
    oi = a.index("--ours"); ours = a[oi + 1:]
    refs = a[a.index("--ref") + 1:oi] if "--ref" in a else []
    R = [measure(p, hero) for p in refs]
    for p in refs:
        print("REF ", p.split("/")[-1], measure(p, hero))
    for p in ours:
        m = measure(p, hero)
        print("OURS", p.split("/")[-1], m)
        if not R:
            continue
        miss = 0
        for k, tol in TOL.items():
            vals = [r[k] for r in R if r[k] is not None]
            if not vals or m[k] is None:
                continue
            lo, hi = min(vals) - tol, max(vals) + tol
            ok = lo <= m[k] <= hi
            miss += not ok
            print(f"   {k:10s} {m[k]:>7} band [{lo:.1f}, {hi:.1f}]  {'PASS' if ok else 'MISS'}")
        rr = np.array([r["hero_rgb"] for r in R if r["hero_rgb"]])
        if len(rr) and m["hero_rgb"]:
            d = np.abs(np.array(m["hero_rgb"]) - rr.mean(0))
            print(f"   hero_rgb   {m['hero_rgb']} vs ref mean {rr.mean(0).astype(int).tolist()}  max channel diff {int(d.max())}"
                  f"  {'PASS' if d.max() <= 25 else 'MISS'}")
            miss += d.max() > 25
        print(f"   -> {miss} metric(s) outside the reference band")


if __name__ == "__main__":
    main()
