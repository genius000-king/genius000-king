"""Edit list: lay the rendered shots out in story order as a contiguous f0001... sequence (symlinks) for finish.py.

  python3 -I assemble.py FRAMES_DIR OVERLAY_DIR OUT_DIR   -> OUT_DIR/frames, OUT_DIR/overlay

Shots keep their own frame numbers (the two shots added later live at 1441-1776), so nothing already rendered had to
be renumbered. Story order: title/Earth, SLC-41, liftoff ... Centaur, ascent explainer, separation ... surface, end."""
import os, sys

ORDER = (list(range(1, 97)) + list(range(1441, 1537)) + list(range(97, 505)) + list(range(1537, 1777))
         + list(range(505, 1441)))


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
            os.symlink(os.path.join(src, f"f{f:04d}.png"), p)
    print(f"assembled {len(ORDER)} frames ({len(ORDER) / 24:.2f} s)")


if __name__ == "__main__":
    main()
