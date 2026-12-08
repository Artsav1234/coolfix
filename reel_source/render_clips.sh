#!/bin/bash
# 1) Семь плавных панорам слева направо (скорость 70 px/с). Результат: segs/*.mp4
set -e; cd "$(dirname "$0")"; mkdir -p segs
python3 pan.py 5.webp segs/img5L.mp4 '[30,811,46,1023]' 30 7 0 &
python3 pan.py 2.webp segs/img2R.mp4 '[860,1644,41,1019]' 40 9 0 &
python3 pan.py 3.webp segs/img3L.mp4 '[33,815,40,1017]' 70 7 0 &
python3 pan.py 3.webp segs/img3R.mp4 '[861,1643,40,1017]' 70 7 0 &
python3 pan.py 1.webp segs/img1L.mp4 '[33,816,39,1018]' 40 7 0 &
python3 pan.py 2.webp segs/img2L.mp4 '[33,816,41,1019]' 30 7 0 &
python3 pan.py 5.webp segs/img5R.mp4 '[857,1638,46,1023]' 30 7 0 &
wait
