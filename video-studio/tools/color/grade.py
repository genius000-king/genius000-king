#!/usr/bin/env python3
"""grade.py - ffmpeg grading recipes (look + finishing) as one CLI. Works on images or video.
Usage:
  python3 -I grade.py IN OUT --look teal_orange|bleach|kodak2383|faded|noir|none
        [--lut x.cube --lut-strength 0.8] [--grain 12] [--halation 0.3] [--vignette 1] [--dry]
  --dry prints the ffmpeg command. Video out gets bt709 tags, yuv420p, limited range, crf 16.
Order: look -> (LUT blend) -> halation -> vignette -> grain. Grain is last so compression keeps it.
Tested: ffmpeg 6.1.1 (research/14 sections 3.6-3.7).
"""
import argparse, subprocess, shlex, os

LOOKS = {
 "teal_orange": "colorbalance=rs=-0.05:bs=0.08:rm=-0.01:bm=0.02:rh=0.06:gh=0.015:bh=-0.06,eq=saturation=1.05:contrast=1.05",
 "kodak2383": "curves=all='0/0.02 0.18/0.14 0.5/0.5 0.82/0.88 1/0.97',colorbalance=rs=-0.03:bs=0.05:rm=0.03:bm=-0.02:rh=0.05:bh=-0.05,eq=saturation=0.92:contrast=1.05",
 "bleach": "eq=saturation=0.6:contrast=1.2,curves=all='0/0 0.25/0.2 0.75/0.8 1/1'",
 "faded": "curves=all='0/0.07 1/0.95',eq=saturation=0.85",
 "noir": "hue=s=0,eq=contrast=1.25",
 "none": "null",
}

def build(a):
    v = ["format=gbrp", LOOKS[a.look]]
    if a.lut:
        s = a.lut_strength
        v = [f"format=gbrp,split[o][l];[l]lut3d=file={a.lut}:interp=tetrahedral[lg];[lg][o]blend=all_mode=normal:all_opacity={s},{LOOKS[a.look]}"]
    chain = ",".join(v)
    if a.halation > 0:
        chain += (f",format=gbrp,split[a][b];[b]lutrgb=r='if(gt(val,200),val,0)':g='if(gt(val,200),val*0.5,0)':b=0,gblur=sigma=18[h];"
                  f"[a][h]blend=all_mode=screen:all_opacity={a.halation},format=gbrp")
    if a.vignette: chain += ",vignette=angle=PI/5"
    if a.grain > 0: chain += f",noise=alls={a.grain}:allf=t+u"
    return chain

p = argparse.ArgumentParser()
p.add_argument("inp"); p.add_argument("out")
p.add_argument("--look", default="teal_orange", choices=LOOKS)
p.add_argument("--lut"); p.add_argument("--lut-strength", type=float, default=0.8)
p.add_argument("--grain", type=float, default=0); p.add_argument("--halation", type=float, default=0)
p.add_argument("--vignette", type=int, default=0); p.add_argument("--dry", action="store_true")
a = p.parse_args()
vf = build(a)
is_img = a.out.lower().endswith((".png", ".jpg", ".jpeg"))
cmd = ["ffmpeg", "-y", "-v", "error", "-i", a.inp, "-vf", vf + ("" if is_img else ",scale=out_color_matrix=bt709:out_range=tv,format=yuv420p")]
if is_img: cmd += ["-frames:v", "1", a.out]
else: cmd += ["-c:v", "libx264", "-crf", "16", "-preset", "slow", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", a.out]
print(shlex.join(cmd))
if not a.dry: subprocess.run(cmd, check=True)
