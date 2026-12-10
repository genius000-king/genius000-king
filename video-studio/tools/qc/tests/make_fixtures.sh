#!/usr/bin/env bash
# Generates QC fixtures (known defects) into $1 (default ./fixtures). Requires ffmpeg.
set -euo pipefail
O=${1:-fixtures}; mkdir -p "$O"
S=1920x1080; R=30
V="testsrc2=s=$S:r=$R"
TAGS="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"
ENC="-c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p $TAGS -c:a aac -b:a 192k -ar 48000 -ac 2"
q="ffmpeg -hide_banner -loglevel error -y"
# tone at about -14 LUFS: sine 1 kHz, 0.2 amplitude ~ -14 dBFS (+K weighting)
TONE="sine=f=1000:r=48000:d=6,volume=-13.5dB,aformat=channel_layouts=stereo"

# 1 clean 6s
$q -f lavfi -i "$V:d=6" -f lavfi -i "$TONE" $ENC -shortest "$O/clean.mp4"
# 2 black gap (1s black in the middle)
$q -f lavfi -i "$V:d=2" -f lavfi -i "color=black:s=$S:r=$R:d=1" -f lavfi -i "$V:d=3" \
  -filter_complex "[0][1][2]concat=n=3:v=1:a=0,format=yuv420p[v]" -map "[v]" -f lavfi -i "$TONE" -map 3:a $ENC -shortest "$O/black_gap.mp4"
# 3 frozen segment (2s freeze at t=2..4)
$q -f lavfi -i "$V:d=2" -f lavfi -i "$V:d=1" -f lavfi -i "$V:d=3" \
  -filter_complex "[1]select='eq(n,0)',tpad=stop_mode=clone:stop_duration=2,fps=$R[f];[0][f][2]concat=n=3:v=1:a=0,format=yuv420p[v]" \
  -map "[v]" -f lavfi -i "$TONE" -map 3:a $ENC -shortest "$O/freeze.mp4"
# 4 silence gap (2.5s of digital silence in the middle)
$q -f lavfi -i "$V:d=6" -f lavfi -i "sine=f=1000:r=48000:d=2,volume=-13.5dB[a];sine=f=1000:r=48000:d=1.5,volume=-13.5dB" \
  -filter_complex "[1:a]anull[x]" -map 0:v -map 1:a $ENC -shortest "$O/_tmp.mp4" 2>/dev/null || true
$q -f lavfi -i "$V:d=6" \
  -f lavfi -i "sine=f=1000:r=48000:d=2,volume=-13.5dB,aformat=channel_layouts=stereo" \
  -f lavfi -i "anullsrc=r=48000:cl=stereo:d=2.5" \
  -f lavfi -i "sine=f=1000:r=48000:d=1.5,volume=-13.5dB,aformat=channel_layouts=stereo" \
  -filter_complex "[1][2][3]concat=n=3:v=0:a=1[a]" -map 0:v -map "[a]" $ENC -shortest "$O/silence_gap.mp4"
rm -f "$O/_tmp.mp4"
# 5 loud + clipping (+14 dB hard-clipped square-ish)
$q -f lavfi -i "$V:d=6" -f lavfi -i "sine=f=1000:r=48000:d=6,volume=+12dB,alimiter=limit=1:level=disabled,aformat=channel_layouts=stereo" $ENC -shortest "$O/loud_clip.mp4"
# 6 wrong pixel format + no color tags + full range
$q -f lavfi -i "$V:d=6" -f lavfi -i "$TONE" -c:v libx264 -preset veryfast -pix_fmt yuv444p -c:a aac -ar 48000 -ac 2 -shortest "$O/wrong_pixfmt_untagged.mp4"
# 7 strobe: 2s normal, 2s of 8 Hz full-frame white/black, 2s normal
$q -f lavfi -i "$V:d=2" -f lavfi -i "nullsrc=s=$S:r=$R:d=2,format=yuv420p,geq=lum='255*lt(mod(T*8,1),0.5)':cb=128:cr=128" -f lavfi -i "$V:d=2" \
  -filter_complex "[0]format=yuv420p[a];[2]format=yuv420p[c];[a][1][c]concat=n=3:v=1:a=0[v]" -map "[v]" -f lavfi -i "$TONE" -map 3:a $ENC -shortest "$O/strobe.mp4"
# 8 odd resolution + 25 fps
$q -f lavfi -i "testsrc2=s=1280x720:r=25:d=6" -f lavfi -i "$TONE" $ENC -shortest "$O/odd_res_25fps.mp4"
# 9 letterboxed (black bars baked in)
$q -f lavfi -i "$V:d=6" -f lavfi -i "$TONE" -vf "scale=1920:800,pad=1920:1080:0:140:black" $ENC -shortest "$O/letterboxed.mp4"
# 10 multi-cut clip for contact sheet (5 distinct scenes, 2s each)
$q -f lavfi -i "mandelbrot=s=$S:r=$R:d=2" -f lavfi -i "testsrc2=s=$S:r=$R:d=2" -f lavfi -i "color=c=0x2255aa:s=$S:r=$R:d=2,drawtext=text='SCENE C':fontsize=120:fontcolor=white:x=(w-tw)/2:y=(h-th)/2" \
  -f lavfi -i "smptebars=s=$S:r=$R:d=2" -f lavfi -i "life=s=$S:r=$R:d=2:mold=10:ratio=0.1:death_color=#C83232:life_color=#00ff00,scale=$S" \
  -filter_complex "[0][1][2][3][4]concat=n=5:v=1:a=0,format=yuv420p[v]" -map "[v]" -f lavfi -i "$TONE" -map 5:a $ENC -shortest "$O/multicut.mp4"
ls -la "$O"
