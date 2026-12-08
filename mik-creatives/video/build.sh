#!/bin/bash
# Re-skin the client's footage to the MIK design system.
# usage: build.sh <input.mp4> <output.mp4>
set -e
IN="$1"; OUT="$2"; O="$(dirname "$0")/overlays"
# scene windows (seconds): original burned-in text is visible 0.3-5.0, 5.9-10.0, 10.9-15.0, 15.8-20.0, 20.8-25.0, 25.9-30.0, 31.0-36.5
ffmpeg -y -v error -i "$IN" \
 -loop 1 -framerate 30 -i $O/s0.png -loop 1 -framerate 30 -i $O/s1.png -loop 1 -framerate 30 -i $O/s2.png \
 -loop 1 -framerate 30 -i $O/s3.png -loop 1 -framerate 30 -i $O/s4.png -loop 1 -framerate 30 -i $O/s5.png \
 -loop 1 -framerate 30 -i $O/s6.png -loop 1 -framerate 30 -i $O/s7.png -loop 1 -framerate 30 -i $O/s8.png \
 -filter_complex "
 [0:v]hue=s=0,eq=contrast=1.08[g];
 [g][2:v]overlay=enable='between(t,0.2,5.1)'[a1];
 [a1][3:v]overlay=enable='between(t,5.8,10.1)'[a2];
 [a2][4:v]overlay=enable='between(t,10.8,15.1)'[a3];
 [a3][5:v]overlay=enable='between(t,15.7,20.1)'[a4];
 [a4][6:v]overlay=enable='between(t,20.7,25.2)'[a5];
 [a5][7:v]overlay=enable='between(t,25.8,30.1)'[a6];
 [a6][8:v]overlay=enable='between(t,30.9,36.6)'[a7];
 [a7][9:v]overlay=enable='between(t,31.7,36.6)'[a8];
 [a8][1:v]overlay[v]" \
 -map "[v]" -t 36.5 -r 30 -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -movflags +faststart "$OUT"
