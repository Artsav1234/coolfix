"""Общая библиотека для рекламных Reels MIK Design Workshop (1080x1920, 30 fps).

Стиль по дизайн-системе MIK: светлая «бумажная» основа, почти-чёрные чернила,
один акцент #FF3B00 на экран, Garet (Heavy/Book) для текста, JetBrains Mono для
чертёжных подписей, hairline-линии, индексы «01 / 06». Видео и фото цветные.

Ролик описывается списком сцен. Сцена = (длительность, функция t -> PIL.Image).
"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

W, H, FPS = 1080, 1920, 30
M = 72                                  # боковые поля
SAFE_TOP, SAFE_BOT = 250, 1620          # всё важное между этими y (UI Reels)

BG    = "#E8E8E8"                       # бетонный светло-серый
PAPER = "#F4F4F4"
INK   = "#0A0A0A"
INK2  = "#2E2E2E"
GREY  = "#6B6B6B"
RULE  = "#B5B5B5"
ACC   = "#FF3B00"                       # единственный акцент

ROOT  = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LOCAL = os.path.join(ROOT, "local")
FONTS = os.path.join(LOCAL, "fonts")
IMG   = os.path.join(LOCAL, "img")
CLIPS = os.path.join(LOCAL, "clips")
ASSETS = os.path.join(ROOT, "assets")
MONO_TTF = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf"

_fc = {}
def garet(size, heavy=True):
    k = ("g", size, heavy)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(os.path.join(FONTS, "Garet-Heavy.ttf" if heavy else "Garet-Book.ttf"), size)
    return _fc[k]

def mono(size):
    k = ("m", size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(MONO_TTF, size)
    return _fc[k]

def ease(t):
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3

def clamp01(t): return max(0.0, min(1.0, t))

# ---------------------------------------------------------------- text
def text_img(txt, f, fill, track=0):
    """Строка текста на прозрачном фоне (с трекингом для mono-лейблов)."""
    asc, desc = f.getmetrics()
    w = (sum(f.getlength(c) + track for c in txt) if track else f.getlength(txt)) + 4
    im = Image.new("RGBA", (int(w) + 2, asc + desc + 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if track:
        x = 0
        for c in txt:
            d.text((x, 0), c, font=f, fill=fill); x += f.getlength(c) + track
    else:
        d.text((0, 0), txt, font=f, fill=fill)
    return im

def rich_line(parts, f, track=0):
    """parts: [(text, color), ...] -> одна строка с разными цветами."""
    ims = [text_img(t, f, c, track) for t, c in parts]
    w = sum(i.width - 4 for i in ims) + 4; h = max(i.height for i in ims)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); x = 0
    for i in ims:
        out.paste(i, (x, 0), i); x += i.width - 4
    return out

def fade(img, k):
    if k >= 1: return img
    a = img.copy(); a.putalpha(a.getchannel("A").point(lambda v: int(v * k))); return a

def reveal(base, img, x, y, t, delay=0.0, dur=0.5, rise=36):
    """Появление снизу вверх из-под маски + проявление (спокойно, без рывков)."""
    k = ease((t - delay) / dur)
    if k <= 0: return
    shown = fade(img, k)
    dy = int(rise * (1 - k))
    # маска: видна только область [y, y+h]
    crop_h = img.height - dy
    if crop_h <= 0: return
    base.paste(shown.crop((0, 0, img.width, crop_h)), (x, y + dy), shown.crop((0, 0, img.width, crop_h)))

def lines_block(base, lines, f, color, x, y, t, d0=0.15, step=0.12, lead=1.08, accent=None):
    """Многострочный заголовок. accent: {номер строки: [(text,color),...]}"""
    for i, ln in enumerate(lines):
        im = rich_line(accent[i], f) if accent and i in accent else text_img(ln, f, color)
        reveal(base, im, x, y + int(i * f.size * lead), t, d0 + i * step)
    return y + int(len(lines) * f.size * lead)

# ---------------------------------------------------------------- media
_ic = {}
def load(name):
    if name not in _ic:
        p = name if os.path.isabs(name) else os.path.join(IMG, name)
        _ic[name] = Image.open(p).convert("RGB")
    return _ic[name]

def cover(img, w, h, zoom=1.0, fx=0.5, fy=0.5):
    """Заполнить w x h (crop по центру фокуса), zoom >= 1 — медленный наезд."""
    s = max(w / img.width, h / img.height) * zoom
    cw, ch = w / s, h / s
    x0 = (img.width - cw) * fx; y0 = (img.height - ch) * fy
    return img.resize((w, h), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))

def kenburns(name, w, h, t, dur, z0=1.0, z1=1.08, fx=0.5, fy=0.5):
    return cover(load(name), w, h, z0 + (z1 - z0) * clamp01(t / dur), fx, fy)

def read_clip(path, ss, dur, w=W, h=H):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(dur), "-i", path,
           "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}",
           "-r", str(FPS), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // (w * h * 3)
    return [Image.frombuffer("RGB", (w, h), raw[i*w*h*3:(i+1)*w*h*3]) for i in range(n)]

# ---------------------------------------------------------------- brand parts
def hairline(d, x0, y0, x1, y1, fill=INK, width=2): d.line([(x0, y0), (x1, y1)], fill=fill, width=width)

def header(img, idx, total, dark=False, y=SAFE_TOP - 140):
    """Шапка-чертёж: MIK DESIGN WORKSHOP ……… 01 / 06 + линия."""
    c = "white" if dark else INK; c2 = "#BBBBBB" if dark else GREY
    m = mono(24); d = ImageDraw.Draw(img)
    t = text_img("MIK DESIGN WORKSHOP", m, c, 3); img.paste(t, (M, y), t)
    s = text_img(f"{idx} / {total}", m, c2, 3); img.paste(s, (W - M - s.width, y), s)
    hairline(d, M, y + 46, W - M, y + 46, c, 2)

def label(txt, dark=True, color=None, size=24):
    t = text_img(txt, mono(size), color or ("white" if dark else INK), 3)
    box = Image.new("RGBA", (t.width + 32, t.height + 14), INK if dark else PAPER)
    box.paste(t, (16, 6), t); return box

def placeholder_tag(lines, w=W - 2 * M, fs=40):
    """Помеченная заглушка: пунктирная рамка, оранжевый лейбл, что заменить."""
    f = garet(fs, heavy=False)
    h = 92 + int(fs * 1.3) * len(lines) + 24
    im = Image.new("RGBA", (w, h), (10, 10, 10, 215)); d = ImageDraw.Draw(im)
    for x in range(0, w, 24):
        d.line([(x, 1), (x + 12, 1)], fill="white", width=2); d.line([(x, h - 2), (x + 12, h - 2)], fill="white", width=2)
    for y in range(0, h, 24):
        d.line([(1, y), (1, y + 12)], fill="white", width=2); d.line([(w - 2, y), (w - 2, y + 12)], fill="white", width=2)
    t = text_img("ЗАГЛУШКА · ЗАМЕНИТЬ", mono(24 if w >= 500 else 17), ACC, 3 if w >= 500 else 1); im.paste(t, (28, 30), t)
    for i, ln in enumerate(lines):
        t = text_img(ln, f, "white"); im.paste(t, (28, 88 + i * int(fs * 1.3)), t)
    return im

def placeholder_frame(lines, w=W, h=H, under=None):
    """Полноэкранная заглушка (если кадра нет совсем)."""
    base = Image.new("RGB", (w, h), INK2) if under is None else \
        Image.blend(ImageOps.grayscale(under).convert("RGB").filter(ImageFilter.GaussianBlur(8)),
                    Image.new("RGB", (w, h), INK), 0.55)
    tag = placeholder_tag(lines, w - 2 * M)
    base.paste(tag, (M, (h - tag.height) // 2), tag); return base

def gradient_dark(img, y0, y1, a0=0, a1=200):
    """Мягкое затемнение под текстом (только для текста на фото)."""
    g = np.zeros((img.height, 1), np.float32)
    g[y0:y1, 0] = np.linspace(a0, a1, max(1, y1 - y0))
    g[y1:, 0] = a1
    mask = Image.fromarray(np.repeat(g, img.width, 1).astype(np.uint8), "L")
    img.paste(Image.new("RGB", img.size, INK), (0, 0), mask)

def logo(w, dark_bg=False):
    p = os.path.join(ASSETS, "logo-square-onblack.png" if dark_bg else "logo-horizontal-black.png")
    lg = Image.open(p).convert("RGBA"); s = w / lg.width
    return lg.resize((w, int(lg.height * s)), Image.LANCZOS)

def end_card(t, idx, total, head, sub, handle="@mikdesign.workshop", size=104):
    """Финальная карточка с призывом. head — список строк, последняя строка с акцентом."""
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    for k in range(1, 4):                                  # видимая сетка 4 колонки
        x = M + k * (W - 2 * M) // 4; d.line([(x, 0), (x, H)], fill="#D4D4D4", width=1)
    header(img, idx, total)
    lg = logo(420); img.paste(lg, (M, 300), lg)
    y = lines_block(img, head, garet(size), INK, M, 560, t, d0=0.2, step=0.14, lead=1.06,
                    accent={len(head) - 1: [(head[-1], ACC)]})
    y += 40
    lines_block(img, sub, garet(44, False), INK2, M, y, t, d0=0.7, step=0.1, lead=1.3)
    k = ease((t - 1.0) / 0.6)
    if k > 0: d.rectangle([M, 1470, M + int(160 * k), 1478], fill=ACC)
    m = text_img(handle.upper(), mono(26), INK, 3); reveal(img, m, M, 1510, t, 1.1)
    m = text_img("КИШИНЁВ · ДИЗАЙН ИНТЕРЬЕРОВ", mono(22), GREY, 3); reveal(img, m, M, 1556, t, 1.2)
    return img

# ---------------------------------------------------------------- plans
PLAN_EMPTY = ("plan_sheet_empty.png", (203, 219, 984, 1634))        # Movileni, лист 1.5, 1 этаж
PLAN_FURN  = ("plan_sheet_furniture.png", (760, 223, 1541, 1639))   # Movileni, лист 1.11, 1 этаж

def plan_crop(sheet, box):
    return load(sheet).crop(box)

_pc = {}
def plan(kind="empty", clean=True):
    k = (kind, clean)
    if k not in _pc:
        sheet, box = PLAN_EMPTY if kind == "empty" else PLAN_FURN
        im = plan_crop(sheet, box)
        _pc[k] = clean_plan(im, PLAN_TEXT_BOXES if kind == "empty" else ()) if clean else im
    return _pc[k]

PLAN_TEXT_BOXES = [(90, 560, 492, 805), (330, 1085, 570, 1150), (100, 900, 520, 1045)]  # подписи на листе 1.5

def clean_plan(img, boxes=()):
    """Убирает цветные пометки (красные размеры, зелёные перегородки) и подписи — «голый» план."""
    a = np.asarray(img).astype(np.int16)
    sat = a.max(2) - a.min(2)
    a = a.copy(); a[sat > 22] = 255
    out = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(out)
    for b in boxes:
        # стираем только светлые/серые штрихи текста, стены (тёмные заливки) не трогаем
        reg = np.asarray(out.crop(b)).astype(np.int16); m = reg.mean(2) > 60
        reg[m] = 255; out.paste(Image.fromarray(reg.astype(np.uint8)), b[:2])
    return out

# ---------------------------------------------------------------- render
def render(scenes, out, preview=None):
    """scenes: [(dur, fn(t)->Image)]. Пишет MP4 (H.264 + тихая AAC-дорожка)."""
    os.makedirs(os.path.dirname(out), exist_ok=True)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-s", f"{W}x{H}", "-pix_fmt", "rgb24",
                            "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                            "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    stills = []
    for si, (dur, fn) in enumerate(scenes):
        n = int(round(dur * FPS))
        for i in range(n):
            fr = fn(i / FPS).convert("RGB")
            if fr.size != (W, H): fr = fr.resize((W, H))
            enc.stdin.write(fr.tobytes())
            if i == int(n * 0.8): stills.append(fr.copy())
        print(f"  scene {si + 1}/{len(scenes)} ok", file=sys.stderr)
    enc.stdin.close(); enc.wait()
    if preview:                                            # контактный лист для проверки
        tw = 300; th = int(tw * H / W); cols = min(len(stills), 6); rows = (len(stills) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * (tw + 12) + 12, rows * (th + 12) + 12), "white")
        for i, s in enumerate(stills):
            sheet.paste(s.resize((tw, th), Image.LANCZOS), (12 + (i % cols) * (tw + 12), 12 + (i // cols) * (th + 12)))
        sheet.save(preview, quality=88)
    print(f"-> {out} ({sum(d for d, _ in scenes):.1f} s)", file=sys.stderr)
