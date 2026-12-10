#!/usr/bin/env bash
# «ما تبقّى» assembly: frames -> upscale -> finishing grade -> title -> audio master -> 16:9 master + 9:16 social.
# Usage: bash assemble.sh VERSION   (e.g. v001; reads renders/VERSION/frames, writes renders/VERSION/*)
set -euo pipefail
V=${1:-v001}
HERE=$(cd "$(dirname "$0")" && pwd)
P=$(dirname "$HERE")
FW=$(cd "$P/../.." && pwd)
R=$P/renders/$V
W=$R/work; mkdir -p "$W"
FR=$R/frames

n=$(ls "$FR"/f_*.png | wc -l)
echo "frames: $n"
[ "$n" -eq 720 ] || { echo "expected 720 frames"; exit 1; }

# 1. picture: desk shots S2/S5 desaturated to 0.8 (lamp-lit wood read pink), 960x540 render -> 1920x1080 (lanczos + light unsharp), fade to black over the last 0.75 s of S7
ffmpeg -v error -y -framerate 24 -i "$FR/f_%04d.png" \
  -vf "hue=s='if(between(t\,4\,7)+between(t\,15\,18)\,0.8\,1)',scale=1920:1080:flags=lanczos,unsharp=5:5:0.35:5:5:0,fade=t=out:st=29.25:d=0.75" \
  -c:v ffv1 -level 3 "$W/picture_up.mkv"
# 2. finishing (framework tool): neutral look, halation on the fire, vignette, fine grain (masks denoise smear)
python3 -I "$FW/tools/color/grade.py" "$W/picture_up.mkv" "$W/picture_graded.mp4" --look none --halation 0.2 --vignette 1 --grain 6
# 3. title: 2 s, Amiri, fade in/out
ffmpeg -v error -y -loop 1 -framerate 24 -t 2 -i "$HERE/title.png" \
  -vf "fade=t=in:st=0:d=0.5,fade=t=out:st=1.4:d=0.6,format=yuv420p" \
  -c:v libx264 -crf 16 -preset slow -color_primaries bt709 -color_trc bt709 -colorspace bt709 "$W/title.mp4"
printf "file '%s'\nfile '%s'\n" "$W/picture_graded.mp4" "$W/title.mp4" > "$W/concat.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$W/concat.txt" -c copy "$W/picture_full.mp4"

# 4. audio: synthesised design -> premix -> master at -14 LUFS / <= -1.5 dBTP, measured.
# loudnorm cannot stay linear on this mix (peak-to-loudness ~19 dB) and its dynamic mode undershoots a 32 s file
# (v001 measured -15.8). So: measured gain + 4x-oversampled peak limiter at -2.5 dBFS (AAC adds ~0.7 dB of
# overshoot: -1.2 dBTP in the wav became -0.5 in the mp4), then one corrective pass.
python3 -I "$P/audio/design.py" "$W/audio"
PRE=$W/audio/premix.wav
lufs() { ffmpeg -hide_banner -nostats -i "$1" -af ebur128=peak=true -f null - 2>&1 | awk '/Summary/{s=1} s&&/ I:/{i=$2} s&&/Peak:/{p=$2} END{print i, p}'; }
master() { ffmpeg -v error -y -i "$PRE" -af "volume=${1}dB,aresample=192000,alimiter=limit=0.75:level=false:attack=3:release=120:asc=1,aresample=48000" -c:a pcm_s24le "$W/audio_master.wav"; }
read I0 _ < <(lufs "$PRE")
G=$(python3 -c "print(round(-14-($I0)+0.3,2))"); master "$G"
read I1 TP1 < <(lufs "$W/audio_master.wav")
G=$(python3 -c "print(round($G+(-14-($I1)),2))"); master "$G"
read I2 TP2 < <(lufs "$W/audio_master.wav")
echo "audio master: premix I=$I0 -> gain ${G} dB -> I=$I2 LUFS, TP=$TP2 dBTP"

# 5. master
ffmpeg -v error -y -i "$W/picture_full.mp4" -i "$W/audio_master.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k \
  -shortest -movflags +faststart "$R/ma_tabaqqa_16x9_$V.mp4"
# 6. social 9:16: the 16:9 frame centred over a blurred, enlarged copy of itself (no fake reframing)
ffmpeg -v error -y -i "$R/ma_tabaqqa_16x9_$V.mp4" -filter_complex \
  "[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40,eq=brightness=-0.12[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1,format=yuv420p" \
  -c:v libx264 -crf 18 -preset slow -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a copy -movflags +faststart \
  "$R/ma_tabaqqa_9x16_$V.mp4"
echo "DONE $R"
