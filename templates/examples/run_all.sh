#!/usr/bin/env bash
# Полный прогон всех шаблонов на тестовых медиа. Результаты — в templates/out/.
set -euo pipefail
T="$(cd "$(dirname "$0")/.." && pwd)"
bash "$T/examples/make_test_media.sh"
python3 "$T/audio_mix.py" --voice "$T/examples/media/voice.wav" --music "$T/examples/media/music.mp3" \
  --out "$T/out/mix_demo.m4a" --duration 11
python3 "$T/reels_text.py" "$T/examples/text_overlay.json"
python3 "$T/reels_cover.py" "$T/examples/cover.json" --guides
python3 "$T/neon_cards/render.py" "$T/examples/neon_cards.json" --audio "$T/out/mix_demo.m4a"
ls -la "$T/out"
