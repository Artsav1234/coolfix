#!/bin/bash
# Полная сборка: ./make.sh overlay_v7_brand.html Reel.mp4
set -e; cd "$(dirname "$0")"
HTML=${1:-overlay_v7_brand.html}; OUT=${2:-Reel.mp4}
[ -f bg.mp4 ] || { ./render_clips.sh; python3 build_bg.py; }
rm -rf frames_out
for r in "0 274" "274 548" "548 822" "822 1095"; do node frames.js $HTML frames_out $r & done; wait
ffmpeg -y -i bg.mp4 -framerate 30 -i frames_out/%04d.png -filter_complex "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]" -map "[v]" -frames:v 1095 -c:v libx264 -b:v 9M -maxrate 12M -bufsize 18M -preset slow -movflags +faststart "$OUT"
