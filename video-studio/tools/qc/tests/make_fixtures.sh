#!/usr/bin/env bash
# Generates QC fixtures (known defects) into $1 (default ./fixtures). Requires ffmpeg (tested 6.1.1).
set -euo pipefail
O=${1:-fixtures}; mkdir -p "$O"
S=1920x1080; R=30
V="testsrc2=s=$S:r=$R"
TAGS="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"
ENC="-c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p $TAGS -c:a aac -b:a 192k -ar 48000 -ac 2 -shortest"
q="ffmpeg -hide_banner -loglevel error -y"
TONE="sine=f=1000:r=48000:d=6,volume=+6.5dB,aformat=channel_layouts=stereo"   # ~ -14.5 LUFS

# 1 clean
$q -f lavfi -i "$V:d=6" -f lavfi -i "$TONE" $ENC "$O/clean.mp4"
# 2 black gap: 1s black at t=2..3
$q -f lavfi -i "$V:d=2" -f lavfi -i "color=black:s=$S:r=$R:d=1" -f lavfi -i "$V:d=3" -f lavfi -i "$TONE" \
  -filter_complex "[0][1][2]concat=n=3:v=1:a=0,format=yuv420p[v]" -map "[v]" -map 3:a $ENC "$O/black_gap.mp4"
# 3 frozen segment: t=2..4 frozen (temporal noise added to moving segments so low-motion synthetic content is not itself "frozen")
$q -f lavfi -i "$V:d=2" -f lavfi -i "$V:d=1" -f lavfi -i "$V:d=2" -f lavfi -i "$TONE" \
  -filter_complex "[0]noise=alls=14:allf=t[a];[1]noise=alls=14:allf=t,select='eq(n,15)',setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=2,fps=$R[f];[2]noise=alls=14:allf=t[c];[a][f][c]concat=n=3:v=1:a=0,format=yuv420p[v]" \
  -map "[v]" -map 3:a $ENC "$O/freeze.mp4"
# 4 silence gap: 2.5s digital silence at t=2..4.5
$q -f lavfi -i "$V:d=6" \
  -f lavfi -i "sine=f=1000:r=48000:d=2,volume=+6.5dB,aformat=channel_layouts=stereo" \
  -f lavfi -i "anullsrc=r=48000:cl=stereo:d=2.5" \
  -f lavfi -i "sine=f=1000:r=48000:d=1.5,volume=+6.5dB,aformat=channel_layouts=stereo" \
  -filter_complex "[1][2][3]concat=n=3:v=0:a=1[a]" -map 0:v -map "[a]" $ENC "$O/silence_gap.mp4"
# 5 too loud + hard clipping
$q -f lavfi -i "$V:d=6" -f lavfi -i "sine=f=1000:r=48000:d=6,volume=+30dB,aformat=channel_layouts=stereo" \
  -filter_complex "[1:a]alimiter=limit=1:level=disabled[a]" -map 0:v -map "[a]" $ENC "$O/loud_clip.mp4"
# 6 wrong pixel format (yuv444p), untagged colour
$q -f lavfi -i "$V:d=6" -f lavfi -i "$TONE" -c:v libx264 -preset veryfast -pix_fmt yuv444p -c:a aac -ar 48000 -ac 2 -shortest "$O/wrong_pixfmt_untagged.mp4"
# 7 strobe: 2s normal, 2s 8 Hz full-frame white/black (t=2..4), 2s normal
$q -f lavfi -i "$V:d=2" -f lavfi -i "nullsrc=s=$S:r=$R:d=2,format=yuv420p,geq=lum='255*lt(mod(T*8,1),0.5)':cb=128:cr=128" -f lavfi -i "$V:d=2" -f lavfi -i "$TONE" \
  -filter_complex "[0]format=yuv420p[a];[2]format=yuv420p[c];[a][1][c]concat=n=3:v=1:a=0[v]" -map "[v]" -map 3:a $ENC "$O/strobe.mp4"
# 8 odd resolution + 25 fps
$q -f lavfi -i "testsrc2=s=1280x720:r=25:d=6" -f lavfi -i "$TONE" $ENC "$O/odd_res_25fps.mp4"
# 9 letterboxed (black bars baked in)
$q -f lavfi -i "$V:d=6" -f lavfi -i "$TONE" -vf "scale=1920:800,setsar=1,pad=1920:1080:0:140:black" $ENC "$O/letterboxed.mp4"
# 10 multi-cut: 5 distinct scenes x 2s (cuts at 2,4,6,8)
$q -f lavfi -i "mandelbrot=s=$S:r=$R" -f lavfi -i "$V" -f lavfi -i "color=c=0x2255aa:s=$S:r=$R" \
  -f lavfi -i "smptebars=s=$S:r=$R" -f lavfi -i "gradients=s=$S:r=$R:speed=0.05" -f lavfi -i "sine=f=1000:r=48000:d=12,volume=+6.5dB,aformat=channel_layouts=stereo" \
  -filter_complex "[0]trim=0:2,setpts=PTS-STARTPTS[a];[1]trim=0:2,setpts=PTS-STARTPTS[b];[2]trim=0:2,setpts=PTS-STARTPTS,drawtext=text='SCENE C':fontsize=140:fontcolor=white:x=(w-tw)/2:y=(h-th)/2[c];[3]trim=0:2,setpts=PTS-STARTPTS[d];[4]trim=0:2,setpts=PTS-STARTPTS[e];[a][b][c][d][e]concat=n=5:v=1:a=0,format=yuv420p[v]" \
  -map "[v]" -map 5:a $ENC "$O/multicut.mp4"
ls -la "$O"
