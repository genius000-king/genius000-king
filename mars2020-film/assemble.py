"""Edit list: lay the rendered shots out in story order as a contiguous f0001... sequence (symlinks) for finish.py.

  python3 -I assemble.py FRAMES_DIR OVERLAY_DIR OUT_DIR   -> OUT_DIR/frames, OUT_DIR/overlay

Shots keep their own frame numbers (shots added later live at 1441-2112), so nothing already rendered had to be
renumbered. Story order: title/Earth, SLC-41, liftoff ... Centaur, ascent explainer, separation ... surface (cut at
1335), Ingenuity deploy / first flight / its shadow, end.

The Ingenuity shadow shot (2065-2112) is the rover's navigation-camera view, which is black-and-white, so those
frames are written as greyscale copies instead of symlinks."""
import os, sys
from PIL import Image, ImageOps

ORDER = (list(range(1, 97)) + list(range(1441, 1537)) + list(range(97, 505)) + list(range(1537, 1777))
         + list(range(505, 1336)) + list(range(1777, 2113)) + list(range(1393, 1441)))
NAVCAM = range(2065, 2113)


def navcam(src, dst):
    g = ImageOps.grayscale(Image.open(src).convert("RGB"))
    g = ImageOps.autocontrast(g, cutoff=0.5)
    Image.merge("RGB", (g, g, g)).save(dst)


def main():
    fd, od, out = sys.argv[1:4]
    def ok(f):
        p = os.path.join(fd, f"f{f:04d}.png")
        return os.path.exists(p) and os.path.getsize(p) > 0
    missing = [f for f in ORDER if not ok(f)]
    if missing:
        sys.exit(f"{len(missing)} frames missing or empty, first: {sorted(missing)[:10]}")
    for sub, src in (("frames", fd), ("overlay", od)):
        d = os.path.join(out, sub); os.makedirs(d, exist_ok=True)
        for i, f in enumerate(ORDER, 1):
            p = os.path.join(d, f"f{i:04d}.png")
            if os.path.lexists(p):
                os.remove(p)
            if sub == "frames" and f in NAVCAM:
                navcam(os.path.join(src, f"f{f:04d}.png"), p)
            else:
                os.symlink(os.path.join(src, f"f{f:04d}.png"), p)
    print(f"assembled {len(ORDER)} frames ({len(ORDER) / 24:.2f} s)")


if __name__ == "__main__":
    main()
