"""Общие вещи для шаблонов вертикальных Reels 1080×1920.

Здесь: размеры кадра, безопасная зона, загрузка шрифтов с запасным вариантом,
плавные кривые, рендер строк текста с выделением слов акцентным цветом.
"""
import json
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageColor, ImageDraw, ImageFont

W, H = 1080, 1920
FPS = 30

# Безопасная зона Reels: сверху ник/звук, снизу подпись и CTA, справа кнопки.
# Значения можно переопределить в конфиге ключом "safe": {"top":..,"bottom":..,"left":..,"right":..}
SAFE = {"top": 250, "bottom": 420, "left": 72, "right": 150}

# Центральная зона 3:4, которую Instagram показывает в сетке профиля.
GRID_W, GRID_H = 1080, 1440
GRID_Y = (H - GRID_H) // 2  # 240

# Запасные шрифты с кириллицей, если в конфиге шрифт не указан или не найден.
FALLBACK_FONTS = {
    "bold": ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
             "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
             "C:/Windows/Fonts/arialbd.ttf"],
    "regular": ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/System/Library/Fonts/Supplemental/Arial.ttf",
                "C:/Windows/Fonts/arial.ttf"],
}


def need(tool):
    if not shutil.which(tool):
        sys.exit(f"Не найден {tool}. Установите ffmpeg (brew install ffmpeg / apt install ffmpeg).")


def load_config(path):
    """JSON-конфиг; относительные пути внутри считаются от папки конфига."""
    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)
    cfg["_dir"] = os.path.dirname(os.path.abspath(path))
    return cfg


def resolve(cfg, p):
    if not p:
        return p
    p = os.path.expanduser(p)
    return p if os.path.isabs(p) else os.path.normpath(os.path.join(cfg["_dir"], p))


def safe_zone(cfg):
    s = dict(SAFE)
    s.update(cfg.get("safe", {}))
    return s


_fonts = {}


def font(path, size, weight="bold"):
    """Шрифт по пути; если путь пустой или файла нет — системный с кириллицей."""
    key = (path, size, weight)
    if key in _fonts:
        return _fonts[key]
    cands = ([path] if path else []) + FALLBACK_FONTS["bold" if weight == "bold" else "regular"]
    for c in cands:
        if c and os.path.exists(c):
            _fonts[key] = ImageFont.truetype(c, size)
            return _fonts[key]
    if path:
        print(f"! шрифт {path} не найден, беру встроенный", file=sys.stderr)
    _fonts[key] = ImageFont.load_default(size)
    return _fonts[key]


def rgba(c, alpha=None):
    """'#RRGGBB', '#RRGGBBAA' или имя цвета -> (r,g,b,a)."""
    v = ImageColor.getrgb(c)
    if len(v) == 3:
        v = (*v, 255)
    if alpha is not None:
        v = (*v[:3], int(alpha * 255))
    return v


def clamp01(t):
    return max(0.0, min(1.0, t))


def ease_out(t):
    """Плавное торможение (cubic) — спокойные появления без рывков."""
    t = clamp01(t)
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    t = clamp01(t)
    return 3 * t * t - 2 * t * t * t


def wrap_words(text, fnt, max_w):
    """Перенос по словам. Явный \\n в тексте сохраняется."""
    out = []
    for para in text.split("\n"):
        line = ""
        for w in para.split(" "):
            test = (line + " " + w).strip()
            if fnt.getlength(test) <= max_w or not line:
                line = test
            else:
                out.append(line)
                line = w
        out.append(line)
    return out


def _norm(w):
    return w.strip(".,!?:;«»\"'()—–-").lower()


def render_lines(lines, fnt, color, accent=None, highlight=(), lead=1.12, align="left", width=None):
    """Блок строк в RGBA. Слова из highlight красятся в accent."""
    hl = {_norm(h) for h in highlight}
    asc, desc = fnt.getmetrics()
    lh = int(fnt.size * lead)
    widths = [fnt.getlength(l) for l in lines]
    bw = int(width or (max(widths) if widths else 1)) + 4
    bh = lh * (len(lines) - 1) + asc + desc + 4
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    space = fnt.getlength(" ")
    for i, (ln, lw) in enumerate(zip(lines, widths)):
        x = {"left": 0, "center": (bw - lw) / 2, "right": bw - lw}[align]
        y = i * lh
        for w in ln.split(" "):
            c = accent if (accent and _norm(w) in hl) else color
            d.text((x, y), w, font=fnt, fill=c)
            x += fnt.getlength(w) + space
    return im


def ffprobe_duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", path], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def has_audio(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                        "stream=index", "-of", "csv=p=0", path], capture_output=True, text=True)
    return bool(r.stdout.strip())


def draw_guides(img, cfg=None, grid=True):
    """Полупрозрачная разметка безопасной зоны и зоны сетки 3:4 — для проверки."""
    s = safe_zone(cfg or {"safe": {}})
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    red = (255, 40, 40, 70)
    d.rectangle([0, 0, W, s["top"]], fill=red)
    d.rectangle([0, H - s["bottom"], W, H], fill=red)
    d.rectangle([0, 0, s["left"], H], fill=red)
    d.rectangle([W - s["right"], 0, W, H], fill=red)
    if grid:
        d.rectangle([0, GRID_Y, W - 1, GRID_Y + GRID_H], outline=(0, 200, 255, 220), width=4)
        d.text((16, GRID_Y + 10), "3:4 grid", fill=(0, 200, 255, 255), font=font(None, 28))
    out = img.convert("RGBA")
    out.alpha_composite(ov)
    return out
