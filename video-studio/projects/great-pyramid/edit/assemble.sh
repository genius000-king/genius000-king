#!/usr/bin/env bash
# «الهرم الأكبر» — assembly: picture (composite.py) + measured audio master + VO-ready stems + QC.
# Usage: bash assemble.sh [v001]
set -euo pipefail
V=${1:-v001}
HERE=$(cd "$(dirname "$0")" && pwd); P=$(dirname "$HERE"); R="$P/renders/$V"; W="$R/work"; mkdir -p "$W" "$R/stems"
A="$P/audio"

# 1. sound: synthesise stems (deterministic)
python3 -I "$A/design.py" "$A/stems" >/dev/null
PRE="$A/stems/premix.wav"

# 2. picture: grade + FX + Arabic callouts, 1080p
PLATES="$P/renders/${PLATES_V:-v001}/frames"     # 3D plates are versioned separately from the finish
missing=$(cd "$PLATES" && for f in $(seq -f "f%04g.png" 1 1320); do [ -s "$f" ] || echo "$f"; done | wc -l)
[ "$missing" -eq 0 ] || { echo "frames missing: $missing"; exit 1; }
python3 "$HERE/composite.py" --out "$W/picture.mp4"

# 3+4. audio master + mux: measured gain -> 4x oversampled limiter -> AAC; the true peak is measured on the
# ENCODED file (AAC overshoots the PCM peak by ~1.5 dB: v001 PCM -1.9 -> AAC -0.4 dBTP), ceiling lowered until <= -1.2
lufs() { ffmpeg -hide_banner -nostats -i "$1" -af ebur128=peak=true -f null - 2>&1 | awk '/Summary/{s=1} s&&/ I:/{i=$2} s&&/Peak:/{p=$2} END{print i, p}'; }
master() { ffmpeg -v error -y -i "$PRE" -af "volume=${1}dB,aresample=192000,alimiter=limit=${2}:level=false:attack=3:release=120:asc=1,aresample=48000" -c:a pcm_s24le "$W/audio_master.wav"; }
OUT="$R/great_pyramid_16x9_$V.mp4"
read I0 _ < <(lufs "$PRE")
LIM=0.63; G=$(python3 -c "print(round(-14-($I0)+0.3,2))")
for pass in 1 2 3 4; do
  master "$G" "$LIM"
  read I1 _ < <(lufs "$W/audio_master.wav")
  G=$(python3 -c "print(round($G+(-14-($I1)),2))"); master "$G" "$LIM"
  ffmpeg -v error -y -i "$W/picture.mp4" -i "$W/audio_master.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k \
    -shortest -movflags +faststart "$OUT"
  read I2 TP2 < <(lufs "$OUT")
  echo "audio pass $pass: limit=$LIM gain=${G} dB -> encoded I=$I2 LUFS, TP=$TP2 dBTP"
  python3 -c "import sys; sys.exit(0 if $TP2 <= -1.2 else 1)" && break
  LIM=$(python3 -c "print(round($LIM*0.89,3))")
done

# 5. stems for the voice-over session (same gain as the master, 48 kHz, sample-aligned to frame 1).
# 32-bit float: the stems are pre-limiter, so at master gain they exceed 0 dBFS (v001 24-bit stems clipped at 0.0)
for s in music sfx ambience; do
  ffmpeg -v error -y -i "$A/stems/$s.wav" -af "volume=${G}dB" -c:a pcm_f32le "$R/stems/great_pyramid_${s}_$V.wav"
done
ffmpeg -v error -y -i "$W/audio_master.wav" -c:a pcm_s24le "$R/stems/great_pyramid_full_mix_no_vo_$V.wav"

# share copy (the master is ~38 Mb/s CRF 15; this is for phones and messaging)
ffmpeg -v error -y -i "$OUT" -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 \
  -colorspace bt709 -c:a copy -movflags +faststart "$R/great_pyramid_16x9_${V}_share.mp4"

# 6. QC (last 0.45 s fade to black is intentional)
python3 "$P/../../tools/qc/qc.py" "$OUT" --profile web_16x9 --fps 24 --allow 54.5-55.0 --out "$R/qc.json" --report || true
echo "DONE $OUT"
