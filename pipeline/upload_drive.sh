#!/usr/bin/env bash
# Resumable upload of large files straight into a Google Drive folder (no 7 MB connector limit).
# Needs a Drive access token: in a Claude cloud session the network proxy injects the saved
# "Google Drive access token" credential for www.googleapis.com, so TOKEN can stay a placeholder.
# Usage: ./upload_drive.sh <folder_id> file1.mp4 [file2.mp4 ...]
set -euo pipefail
P=$1; shift; TOKEN=${TOKEN:-proxy-injected}
for f in "$@"; do n=$(basename "$f"); sz=$(stat -c%s "$f")
  for try in 1 2 3; do
    loc=$(curl -s -D - -o /dev/null -X POST "https://www.googleapis.com/upload/drive/v3/files?uploadType=resumable&fields=id,name,size,md5Checksum" \
      -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json; charset=UTF-8" -H "X-Upload-Content-Type: video/mp4" \
      -H "X-Upload-Content-Length: $sz" -d "{\"name\":\"$n\",\"parents\":[\"$P\"]}" | tr -d '\r' | awk -F': ' 'tolower($1)=="location"{print $2}')
    r=$(curl -s -X PUT "$loc" -H "Authorization: Bearer $TOKEN" -H "Content-Type: video/mp4" --data-binary @"$f")
    if echo "$r" | grep -q "\"md5Checksum\": *\"$(md5sum "$f" | cut -c1-32)\""; then echo "OK $n $(echo "$r" | tr -d '\n ')"; break
    else echo "retry $n: $r"; [ $try = 3 ] && exit 1; fi
  done
done
