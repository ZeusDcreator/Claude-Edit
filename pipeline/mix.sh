#!/usr/bin/env bash
# Voice + music bed (-21 dB, ducked under the voice), loudness-normalised to -14 LUFS -> $WORK/mix.wav
set -euo pipefail
W=${WORK:-work}
ffmpeg -v error -y -i "$W/vo.mp3" -i "$W/music.wav" -filter_complex \
 "[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[v][sc];[1:a]aresample=48000,volume=-21dB[m];[m][sc]sidechaincompress=threshold=0.03:ratio=4:attack=80:release=600[md];[v][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
 -map "[a]" -c:a pcm_s16le -ar 48000 "$W/mix.wav"
