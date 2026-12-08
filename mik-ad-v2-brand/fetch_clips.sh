#!/bin/bash
# Скачивает чистые цветные клипы интерьеров (без текста) из ветки claude/vibrant-einstein-n0u6or в clips/.
# Нужен gh с доступом к репозиторию. Клипы не коммитятся (см. .gitignore).
set -e
cd "$(dirname "$0")"; mkdir -p clips
REF=claude/vibrant-einstein-n0u6or
for p in reel/A_kitchen_dining.mp4 reel2/B_living_tv.mp4 reel5/A_bedroom_bed.mp4 reel4/dining_hall_mirror.mp4; do
  out="clips/$(echo "$p" | tr / _)"
  [ -s "$out" ] && continue
  gh api -H "Accept: application/vnd.github.raw" "repos/Artsav1234/coolfix/contents/$p?ref=$REF" > "$out"
  echo "ok $out"
done
