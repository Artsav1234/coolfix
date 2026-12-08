#!/usr/bin/env bash
# Генерирует тестовые клипы, фото и звук, чтобы примеры запускались без своих файлов.
# Всё кладётся в templates/examples/media/ (папка в .gitignore).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p media
q() { ffmpeg -y -v error "$@"; }

# три «клипа» по 4 с: разные цветные движущиеся фоны, горизонтальные — шаблон сам кадрирует в 9:16
q -f lavfi -i "gradients=s=1920x1080:c0=0x1d3557:c1=0x3a0ca3:x0=0:y0=0:x1=1920:y1=1080:speed=0.02:d=4" -r 30 -c:v libx264 -pix_fmt yuv420p media/clip1.mp4
q -f lavfi -i "testsrc2=s=1280x720:d=4" -r 30 -c:v libx264 -pix_fmt yuv420p media/clip2.mp4
q -f lavfi -i "cellauto=s=640x360:rule=110,scale=1920:1080:flags=neighbor,hue=h=200" -t 4 -r 30 -c:v libx264 -pix_fmt yuv420p media/clip3.mp4
# фото для обложки и для клипа-картинки
q -f lavfi -i "gradients=s=1600x2400:c0=0x2b2d42:c1=0xd9a066:c2=0x8d99ae:n=3:seed=7" -frames:v 1 media/photo.jpg

# «голос»: три фразы-тона с паузами (чтобы было слышно приглушение музыки)
q -f lavfi -i "sine=f=220:d=1.6" -f lavfi -i "anullsrc=r=48000:cl=mono:d=0.9" \
  -f lavfi -i "sine=f=262:d=1.8" -f lavfi -i "anullsrc=r=48000:cl=mono:d=0.9" -f lavfi -i "sine=f=196:d=1.6" \
  -filter_complex "[0][1][2][3][4]concat=n=5:v=0:a=1,volume=0.8" media/voice.wav
# «музыка»: мягкий аккорд, 6 с (шаблон сам зациклит)
q -f lavfi -i "sine=f=330:d=6" -f lavfi -i "sine=f=415:d=6" -f lavfi -i "sine=f=494:d=6" \
  -filter_complex "amix=inputs=3,tremolo=f=2:d=0.4" media/music.mp3
echo "Тестовые файлы: $(pwd)/media"
