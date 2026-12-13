#!/usr/bin/env bash
# Split a finished video into N chapters (cut at image changes, no re-encode) and prove nothing is lost:
# the rejoined chapters must decode to the same frames and identical audio as the original.
# Usage: WORK=work ./chapters.sh output/video.mp4 [chapters=5] [name_prefix=POV_16x9_Chapter]
set -euo pipefail
W=${WORK:-work}; IN=$1; K=${2:-5}; PRE=${3:-POV_16x9_Chapter}; D="$W/chapters"
rm -rf "$D"; mkdir -p "$D"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
CUTS=$(python3 -c "
import json;p=json.load(open('$W/plan.json'));s=[i['t0'] for i in p]
print(','.join('%.3f'%min(s,key=lambda x:abs(x-k*$DUR/$K)) for k in range(1,$K)))")
ffmpeg -v error -i "$IN" -c copy -map 0 -f segment -segment_times "$CUTS" -reset_timestamps 1 -movflags +faststart "$D/tmp_%d.mp4"
for ((i=0;i<K;i++)); do mv "$D/tmp_$i.mp4" "$D/${PRE}_$((i+1)).mp4"; done
printf "file '%s'\n" $(cd "$D" && ls ${PRE}_*.mp4 | sort -V) > "$D/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$D/list.txt" -map 0 -c copy "$W/rejoined.mp4"
vh(){ ffmpeg -v error -i "$1" -map 0:v -f framemd5 - | grep -v '^#' | awk -F, '{print $6}' | md5sum; }
ah(){ ffmpeg -v error -i "$1" -map 0:a -c copy -f streamhash -hash md5 -; }
[ "$(vh "$IN")" = "$(vh "$W/rejoined.mp4")" ] && [ "$(ah "$IN")" = "$(ah "$W/rejoined.mp4")" ] \
  && echo "VERIFIED: chapters rejoin to identical video frames and audio" || { echo "MISMATCH"; exit 1; }
rm "$W/rejoined.mp4"; ls -l "$D"/*.mp4
