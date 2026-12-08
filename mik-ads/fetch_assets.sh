#!/usr/bin/env bash
# Собирает локальные исходники (шрифты Garet, фото и чертежи проектов) в mik-ads/local/.
# Папка local/ в .gitignore: репозиторий публичный, лицензионные шрифты и клиентские
# материалы туда не коммитим.
#   DS_ZIP — путь к архиву «MIK Design Workshop — Design System.zip»
set -euo pipefail
cd "$(dirname "$0")"
DS_ZIP="${DS_ZIP:-/mnt/project-files/MIK Design Workshop — Design System.zip}"
CLIPS="${CLIPS:-/mnt/project-files/uploads/hearth}"
mkdir -p local/fonts local/img local/clips
tmp=$(mktemp -d)
unzip -q -o "$DS_ZIP" -d "$tmp"
DS="$tmp/MIK Design Workshop — Design System"
U="$DS/uploads"
# Чайная CHA: рендер / фото после / до
cp "$U/After3_1.png"  local/img/cha_hall_render.png
cp "$U/After 3.jpeg"  local/img/cha_hall_photo.jpg
cp "$U/Render 3.png"  local/img/cha_wall_render.png
cp "$U/After 2.jpeg"  local/img/cha_wall_photo.jpg
cp "$U/Render 1.png"  local/img/cha_window_render.png
cp "$U/After 1.jpeg"  local/img/cha_window_photo.jpg
cp "$U/Before 1.jpeg" local/img/before_1.jpg
cp "$U/Before 2.jpeg" local/img/before_2.jpg
cp "$U/Before 3.jpeg" local/img/before_3.jpg
# Чертежи Movileni: 1.5 план монтажа (пустой 1 этаж), 1.11 план мебели 1 этажа
pdftoppm -r 150 -png -f 5  -l 5  "$DS/scraps/movileni.pdf" "$tmp/p5"
pdftoppm -r 150 -png -f 11 -l 11 "$DS/scraps/movileni.pdf" "$tmp/p11"
cp "$tmp"/p5-*.png  local/img/plan_sheet_empty.png
cp "$tmp"/p11-*.png local/img/plan_sheet_furniture.png
# Garet: из ветки mik-creatives (claude/hopeful-cori-ro6zx9), если шрифтов ещё нет
if [ ! -f local/fonts/Garet-Heavy.ttf ]; then
  git fetch -q --depth=1 origin claude/hopeful-cori-ro6zx9
  for f in Garet-Book.ttf Garet-Heavy.ttf; do
    git show "FETCH_HEAD:mik-creatives/src/fonts/$f" > "local/fonts/$f"
  done
fi
# Рендер-клипы квартиры (из ветки reel/, копии лежат в файлах проекта)
[ -f "$CLIPS/1ed85cab-5905-4eb5-a9c2-4b221033930c" ] && cp "$CLIPS/1ed85cab-5905-4eb5-a9c2-4b221033930c" local/clips/dining_living.mp4
[ -f "$CLIPS/58baa75f-0b70-4963-a4c8-efac1828790e" ] && cp "$CLIPS/58baa75f-0b70-4963-a4c8-efac1828790e" local/clips/b_dining_living.mp4
rm -rf "$tmp"
echo "ok: $(ls local/img | wc -l) images, $(ls local/fonts | wc -l) fonts"
