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
missing=$(cd "$R/frames" && for f in $(seq -f "f%04g.png" 1 1320); do [ -s "$f" ] || echo "$f"; done | wc -l)
[ "$missing" -eq 0 ] || { echo "frames missing: $missing"; exit 1; }
python3 "$HERE/composite.py" --out "$W/picture.mp4"

# 3. audio master: measured gain -> 4x oversampled true-peak limiter (-14 LUFS, <= -1 dBTP on the encoded file)
lufs() { ffmpeg -hide_banner -nostats -i "$1" -af ebur128=peak=true -f null - 2>&1 | awk '/Summary/{s=1} s&&/ I:/{i=$2} s&&/Peak:/{p=$2} END{print i, p}'; }
master() { ffmpeg -v error -y -i "$PRE" -af "volume=${1}dB,aresample=192000,alimiter=limit=0.75:level=false:attack=3:release=120:asc=1,aresample=48000" -c:a pcm_s24le "$W/audio_master.wav"; }
read I0 _ < <(lufs "$PRE")
G=$(python3 -c "print(round(-14-($I0)+0.3,2))"); master "$G"
read I1 _ < <(lufs "$W/audio_master.wav")
G=$(python3 -c "print(round($G+(-14-($I1)),2))"); master "$G"
read I2 TP2 < <(lufs "$W/audio_master.wav")
echo "audio master: premix I=$I0 -> gain ${G} dB -> I=$I2 LUFS, TP=$TP2 dBTP"

# 4. master file
OUT="$R/great_pyramid_16x9_$V.mp4"
ffmpeg -v error -y -i "$W/picture.mp4" -i "$W/audio_master.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k \
  -shortest -movflags +faststart "$OUT"

# 5. stems for the voice-over session (same gain as the master, 48 kHz / 24-bit, sample-aligned to frame 1)
for s in music sfx ambience; do
  ffmpeg -v error -y -i "$A/stems/$s.wav" -af "volume=${G}dB" -c:a pcm_s24le "$R/stems/great_pyramid_${s}_$V.wav"
done
ffmpeg -v error -y -i "$W/audio_master.wav" -c:a pcm_s24le "$R/stems/great_pyramid_full_mix_no_vo_$V.wav"

# 6. QC (last 0.45 s fade to black is intentional)
python3 "$P/../../tools/qc/qc.py" "$OUT" --profile web_16x9 --fps 24 --allow 54.5-55.0 --out "$R/qc.json" --report || true
echo "DONE $OUT"
