#!/usr/bin/env bash
# Render the video from $WORK/plan.json + $WORK/mix.wav into $OUT using N parallel workers.
# Usage: WORK=work FMT=169 ./render.sh output/video.mp4 [workers=4]
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); export WORK=${WORK:-work}; OUT=$1; K=${2:-4}
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$WORK/vo.mp3")
N=$(python3 -c "import math;print(math.ceil($DUR*30))")
mkdir -p "$WORK/parts"; : > "$WORK/parts/list.txt"
for ((i=0;i<K;i++)); do
  a=$((N*i/K)); b=$((N*(i+1)/K))
  echo "file 'p$i.mp4'" >> "$WORK/parts/list.txt"
  python3 -I "$HERE/scripts/worker.py" $a $b "$WORK/parts/p$i.mp4" > "$WORK/parts/log$i.txt" 2>&1 &
done
wait
grep -h '^done' "$WORK"/parts/log*.txt
mkdir -p "$(dirname "$OUT")"
# mux, then cap bitrate so the 17-min 1080p file stays ~450 MB
ffmpeg -v error -y -f concat -safe 0 -i "$WORK/parts/list.txt" -i "$WORK/mix.wav" -map 0:v -map 1:a \
  -c:v libx264 -preset fast -crf 21 -maxrate 3500k -bufsize 7000k -g 150 -pix_fmt yuv420p \
  -af apad -c:a aac -b:a 192k -t "$DUR" -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration,size:stream=width,height,nb_frames -of compact "$OUT"
