#!/usr/bin/env python3
"""lut.py - generate .cube 3D LUTs (Adobe/Iridas spec: red index varies fastest).
Usage:
  python3 -I lut.py identity out.cube [size=33]
  python3 -I lut.py teal_orange out.cube [size=33]
  python3 -I lut.py verify out.cube          # checks identity LUT round-trips through ffmpeg lut3d (max abs err)
Library: write_cube(path, fn, size) where fn maps float array (N,3) in [0,1] -> (N,3).
Apply:   ffmpeg -i in -vf "format=gbrp,lut3d=file=x.cube:interp=tetrahedral,format=yuv420p" out
Tested: numpy + ffmpeg 6.1.1 (see research/14 section 3.8).
"""
import sys, subprocess, tempfile, os
import numpy as np

LUMA = np.array([0.2126, 0.7152, 0.0722])

def write_cube(path, fn, size=33, title="studio_look"):
    g = np.linspace(0, 1, size)
    B, G, R = np.meshgrid(g, g, g, indexing="ij")          # b outer, r inner -> red fastest
    rgb = np.stack([R, G, B], -1).reshape(-1, 3)
    out = np.clip(fn(rgb), 0, 1)
    with open(path, "w") as f:
        f.write(f'TITLE "{title}"\nLUT_3D_SIZE {size}\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
        np.savetxt(f, out, fmt="%.6f")

def identity(rgb): return rgb

def s_curve(x, k=0.35):
    return x + k * (x - 0.5) * (1 - np.abs(2 * x - 1))

def teal_orange(rgb, shadow_t=(-0.04, 0.01, 0.07), high_t=(0.06, 0.02, -0.06), sat=1.05, k=0.30):
    lum = (rgb @ LUMA)[:, None]
    sh = np.clip(1 - lum * 2, 0, 1); hi = np.clip(lum * 2 - 1, 0, 1)
    out = s_curve(rgb + sh * np.array(shadow_t) + hi * np.array(high_t), k)
    gray = (out @ LUMA)[:, None]
    return gray + (out - gray) * sat

def verify(cube):
    """Round-trip a gradient/colour-chart PNG through ffmpeg lut3d using an identity LUT."""
    with tempfile.TemporaryDirectory() as d:
        idc = os.path.join(d, "id.cube"); write_cube(idc, identity, 17)
        src = os.path.join(d, "s.png"); dst = os.path.join(d, "o.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "haldclutsrc=8", "-frames:v", "1", src], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", f"format=gbrp,lut3d=file={idc}:interp=tetrahedral,format=rgb24", dst], check=True)
        import cv2
        a = cv2.imread(src).astype(int); b = cv2.imread(dst).astype(int)
        return int(np.abs(a - b).max())

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "identity": write_cube(sys.argv[2], identity, int(sys.argv[3]) if len(sys.argv) > 3 else 33)
    elif cmd == "teal_orange": write_cube(sys.argv[2], teal_orange, int(sys.argv[3]) if len(sys.argv) > 3 else 33, "teal_orange")
    elif cmd == "verify": print("max abs error (0-255):", verify(sys.argv[2] if len(sys.argv) > 2 else ""))
    else: print(__doc__)
