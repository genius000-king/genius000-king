"""Render budget BEFORE promising anything. Feed it one measured frame; it prints wall-clock hours for options.

  python3 budget.py --sec 45 --at 540x960 --spp 28 --workers 2 --frames 840 [--reuse 140] [--holds 40]

--sec      seconds for ONE representative frame by ONE worker at --at / --spp (measure it: render the heaviest
           shot's frame with the final settings; never guess)
--workers  parallel processes sharing the cores (2 workers x 2 threads on 4 cores measured ~2x throughput)
Scaling model (K, rough): time ~ pixels x (0.35 + 0.65 x spp/spp0). Re-measure after any big change."""
import sys


def arg(a, k, d=None):
    return a[a.index(k) + 1] if k in a else d


def main():
    a = sys.argv[1:]
    if "--sec" not in a:
        sys.exit(__doc__)
    sec = float(arg(a, "--sec")); w0, h0 = map(int, arg(a, "--at", "540x960").split("x")); spp0 = int(arg(a, "--spp", 28))
    workers = int(arg(a, "--workers", 2)); frames = int(arg(a, "--frames")); reuse = int(arg(a, "--reuse", 0)); holds = int(arg(a, "--holds", 0))
    n = frames - reuse - holds
    print(f"{frames} frames: {reuse} reused, {holds} held -> {n} to render on {workers} workers\n")
    print(f"{'option':34s} {'s/frame eff':>11s} {'hours':>7s}")
    opts = [("as measured", 1.0, 1.0, spp0),
            ("half res (upscale in finish)", 0.5, 0.5, spp0),
            ("75% res", 0.75, 0.75, spp0),
            ("same res, spp x0.5", 1.0, 1.0, max(4, spp0 // 2)),
            ("75% res, spp x0.5", 0.75, 0.75, max(4, spp0 // 2)),
            ("flipbook 270x480, 6 spp, step 2", 270 / w0, 480 / h0, 6)]
    for name, sx, sy, spp in opts:
        t = sec * sx * sy * (0.35 + 0.65 * spp / spp0) / workers
        nn = n // 2 if "step 2" in name else n
        print(f"{name:34s} {t:11.1f} {t * nn / 3600:7.2f}")
    print("\nTell the user the number and the trade-off BEFORE starting; render a full-length flipbook first.")


if __name__ == "__main__":
    main()
