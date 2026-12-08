# Шаблоны для вертикальных Reels 1080×1920

Переиспользуемые скрипты, которые раньше писались заново в каждой сессии.
Всё настраивается JSON-конфигом или флагами: тексты, шрифты, цвета, входные клипы.
Готовые MP4 в git не кладём — они собираются локально в `templates/out/` (в `.gitignore`).

| Что | Файл | Результат |
|---|---|---|
| Текст поверх клипов | `reels_text.py` + JSON | MP4 1080×1920, 30 fps |
| Голос + музыка с приглушением | `audio_mix.py` (флаги) | M4A / WAV / MP3, −14 LUFS |
| Обложка Reels с зоной 3:4 | `reels_cover.py` + JSON | PNG 9:16 + превью сетки 3:4 |
| Демо «неоновые карточки» | `neon_cards/template.html` + `render.py` | MP4 1080×1920 |

## Установка

```bash
# ffmpeg: macOS — brew install ffmpeg; Ubuntu — sudo apt install ffmpeg
pip install -r templates/requirements.txt
python3 -m playwright install chromium   # только для неоновых карточек
```

## Быстрый старт (на тестовых файлах)

```bash
bash templates/examples/run_all.sh
```

Скрипт сгенерирует тестовые клипы/фото/звук в `examples/media/` и соберёт все четыре примера в `templates/out/`.

## 1. Текст поверх клипов — `reels_text.py`

```bash
python3 templates/reels_text.py templates/examples/text_overlay.json
python3 templates/reels_text.py my.json --guides        # красным — зоны, куда текст нельзя
python3 templates/reels_text.py my.json --preview 2.5   # PNG слоя титров на 2,5 с, без рендера
```

- **Клипы** (`clips`): видео или фото. Любой формат кадрируется в 9:16 по центру. Для видео — `start`/`dur` (откуда и сколько брать), для фото — `dur` и `zoom` (медленный наезд, 1.0 = без него). Между клипами — мягкий переход `crossfade` (с; 0 = склейка встык).
- **Титры** (`captions`): `text`, `start`, `end`, `pos` (`top` / `center` / `bottom` или число y в px), `align`, `size`, `weight` (`bold`/`regular`), `color`, `highlight` (слова акцентным цветом), `plate` (`true` или цвет `#RRGGBBAA` — плашка под текстом), `anim` (`rise` / `fade` / `none`), `in` / `out` (длительность появления/ухода), `stagger` (задержка между строками).
- **Общий стиль** (`style`): то же, что в титре, — применяется ко всем титрам, титр может переопределить. Здесь же `font_bold` / `font_regular` — пути к TTF/OTF.
- **Безопасная зона**: по умолчанию сверху 250, снизу 420, слева 72, справа 150 px (под ник, подпись, CTA и кнопки Reels). Текст в неё не заходит; поменять — ключ `"safe": {"top": 250, "bottom": 420, "left": 72, "right": 150}`. Если титр не влезает — скрипт предупредит.
- **Звук**: `"audio": "mix.m4a"` — готовая дорожка, обрежется по длине ролика.

## 2. Голос + музыка — `audio_mix.py`

```bash
python3 templates/audio_mix.py --voice voice.wav --music music.mp3 --out mix.m4a
python3 templates/audio_mix.py --voice v.wav --music m.mp3 --out mix.m4a \
  --voice-delay 0.6 --music-db -16 --duck 10 --duration 30
```

Музыка зацикливается, плавно входит и уходит, под голосом опускается примерно на `--duck` дБ и возвращается в паузах (`--attack` / `--release` — скорость). Итог выравнивается до `--lufs` (−14 по умолчанию) в два прохода, одним коэффициентом — поэтому приглушение не «съедается». Длина по умолчанию = задержка + голос + `--tail`. Без `--voice` получится просто подрезанная музыка с фейдами. Все флаги: `--help`.

## 3. Обложка — `reels_cover.py`

```bash
python3 templates/reels_cover.py templates/examples/cover.json --guides
```

В ленте обложка видна целиком (9:16), а в сетке профиля — только центр **1080×1440 (3:4, y 240…1680)**. Метка, заголовок, подзаголовок и логотип ставятся внутрь этой зоны, заголовок сам уменьшается, чтобы влезть. На выходе:

- `cover.png` — загружать как обложку;
- `cover_grid.png` — как будет в сетке профиля;
- `cover_guides.png` (с `--guides`) — с разметкой зон.

Параметры: `background` (фото; без него — `bg_color`), `focus` `[x, y]` (точка кадрирования 0…1), `darken` (затемнение для читаемости), `label`, `title`, `highlight`, `subtitle`, `title_size`, `align`, `valign`, `colors`, `logo`, `logo_width`, `font_bold`, `font_regular`.

## 4. Неоновые карточки — `neon_cards/`

```bash
python3 templates/neon_cards/render.py templates/examples/neon_cards.json --audio mix.m4a
python3 templates/neon_cards/render.py cfg.json --preview 4   # один кадр PNG
python3 templates/neon_cards/render.py cfg.json --chrome "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
```

`template.html` можно просто открыть в браузере — анимация проиграется вживую (демо-тексты). Анимации — обычный CSS; при рендере `render.py` останавливает их и выставляет время покадрово, поэтому результат одинаковый при каждом запуске. В конфиге: `duration`, `kicker`, `title` (акцент — `<em>слово</em>`), `cards` (`title`, `text`, свой `color`), `colors`, `bg`, `start` / `step` (когда появляется первая карточка и интервал), `cta`, `fonts` (`bold` / `regular` / `mono` — пути к файлам), `safe`. Рендер ~3 кадра/с: 10 с ролика ≈ 2 мин.

## Шрифты

Пути к шрифтам задаются в конфигах. Если не указаны или файл не найден — берётся системный шрифт с кириллицей (DejaVu Sans / Arial). Фирменный Garet и полный Golos Text (с кириллицей — из Google Fonts, а не латинские woff2 из архива дизайн-системы) держим локально, например в `templates/local/fonts/` — папка в `.gitignore`, репозиторий публичный.

## Пути

Относительные пути внутри JSON считаются **от папки конфига**. Удобно класть свой конфиг рядом с исходниками ролика.
