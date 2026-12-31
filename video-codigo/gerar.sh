#!/bin/bash
# Gera o video inteiro so com codigo. Requer ffmpeg e: pip install numpy scipy pillow
set -e; cd "$(dirname "$0")"; PY=${PY:-python3}; OUT=$(realpath -m "${1:-../dor-no-biceps-codigo.mp4}"); T=$(mktemp -d)
$PY audio.py; mv audio2.wav "$T/a.wav"
pids=(); for k in 0 1 2 3; do $PY video.py r $k 4 "$T" & pids+=($!); echo "file '$T/p$k.mp4'" >> "$T/l.txt"; done; for p in "${pids[@]}"; do wait $p; done
ffmpeg -v error -y -f concat -safe 0 -i "$T/l.txt" -i "$T/a.wav" -c:v libx264 -preset faster -tune animation -b:v 8500k -maxrate 13000k -bufsize 16000k -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$OUT"
rm -r "$T"; echo "pronto: $OUT"
