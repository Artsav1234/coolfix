#!/usr/bin/env python3
"""MIK Design Workshop — рекламный Reels «Сколько стоит дизайн квартиры?» (ad v2) в фирменном стиле.

Что изменилось относительно ads/ad_v2_improved.mp4:
  * настоящий логотип MIK (SVG из дизайн-системы) вместо набранного текстом;
  * шрифт Garet (Heavy — заголовки и подписи, Book — не используется в кадре, лежит для полноты);
  * палитра брендбука: чёрный / белый + один акцент #FF3B00, плоские плашки, без градиентов и теней;
  * мгновенные появления (~120 мс), жёсткие склейки;
  * фон — цветное видео интерьеров (клипы из ветки claude/vibrant-einstein-n0u6or, см. fetch_clips.sh).

Запуск:
  ./fetch_clips.sh                       # один раз, скачивает клипы в clips/
  python3 build.py                       # -> out/MIK_reel_ad_v2_brand.mp4
  python3 build.py --still 2.0 3.5 ...   # стоп-кадры -> out/still_*.png
  python3 build.py --sheet               # контрольный лист -> out/MIK_reel_ad_v2_brand_frames.jpg

Зависимости: python3, Pillow, numpy, cairosvg, ffmpeg.
"""
import argparse, io, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import cairosvg

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
BLACK = (0, 0, 0, 255); WHITE = (255, 255, 255, 255); ORANGE = (0xFF, 0x3B, 0x00, 255)
HEAVY = os.path.join(HERE, "assets/fonts/Garet-Heavy.ttf")
LOGO_SQ = os.path.join(HERE, "assets/logo/MIK_square_mark_white_transparent.svg")
CLIPS = os.path.join(HERE, "clips")
LEFT = 80          # поле слева; весь текст в безопасной зоне y ≈ 300..1470
APPEAR = 0.12      # мгновенное появление по брендбуку

_fonts = {}
def font(size):
    if size not in _fonts: _fonts[size] = ImageFont.truetype(HEAVY, size)
    return _fonts[size]


# ---------- элементы ----------
class Plate:
    """Строка Garet Heavy (ЗАГЛАВНЫЕ) на плоской плашке. x,y — левый верхний угол плашки."""
    def __init__(self, text, size, x, y, fg=WHITE, bg=BLACK, track=-0.02, pad=None, t=0.0, upper=True):
        f = font(size); text = text.upper() if upper else text
        tr = track * size
        cap = f.getbbox("H")[3] - f.getbbox("H")[1]
        px = pad if pad is not None else max(10, int(size * 0.22))
        py = max(6, int(size * 0.20))
        tw = sum(f.getlength(c) for c in text) + tr * (len(text) - 1)
        self.w = int(round(tw + 2 * px)); self.h = int(round(cap + 2 * py))
        im = Image.new("RGBA", (self.w, self.h), bg if bg else (0, 0, 0, 0))
        d = ImageDraw.Draw(im); cx = px; base = py + cap
        for c in text:
            d.text((cx, base), c, font=f, fill=fg, anchor="ls"); cx += f.getlength(c) + tr
        self.img, self.x, self.y, self.t = im, int(x), int(y), t
    @property
    def bottom(self): return self.y + self.h
    @property
    def right(self): return self.x + self.w

class Rect:
    def __init__(self, x, y, w, h, fill=ORANGE, t=0.0):
        self.img = Image.new("RGBA", (int(w), int(h)), fill); self.x, self.y, self.t = int(x), int(y), t

class Pic:
    def __init__(self, img, x, y, t=0.0): self.img, self.x, self.y, self.t = img, int(x), int(y), t


def svg_png(path, width):
    return Image.open(io.BytesIO(cairosvg.svg2png(url=path, output_width=width))).convert("RGBA")


# ---------- сцены (тексты и тайминги из ads/VOICEOVER_ad_v2.md) ----------
GAP = 10  # зазор между строками-плашками

def stack(lines, x, y, t0, dt, size, gap=GAP):
    """Столбик плашек: lines = [(text, fg, bg)], каждая появляется через dt."""
    out = []
    for i, (txt, fg, bg) in enumerate(lines):
        p = Plate(txt, size, x, y, fg=fg, bg=bg, t=t0 + i * dt); out.append(p); y = p.bottom + gap
    return out

def scene1():
    el = [Plate("Дизайн интерьера · Кишинёв", 30, LEFT, 360, fg=BLACK, bg=WHITE, track=0.14, t=0.15)]
    el += stack([("Сколько стоит", WHITE, BLACK), ("дизайн", WHITE, BLACK), ("квартиры?", WHITE, ORANGE)],
                LEFT, el[-1].bottom + 24, 0.45, 0.30, 92)
    el.append(Rect(LEFT, el[-1].bottom + 30, 180, 8, t=1.45))
    el.append(Plate("Открытые цены.", 30, LEFT, el[-1].y + 34, track=0.12, t=1.65))
    el.append(Plate("Вы знаете, за что платите.", 30, LEFT, el[-1].bottom + 6, track=0.12, t=1.65))
    return dict(clip="reel_A_kitchen_dining.mp4", start=0.0, dur=4.5, el=el)

def scene2():
    el = [Plate("Дизайн-проект · квартира 55 м²", 30, LEFT, 420, fg=BLACK, bg=WHITE, track=0.14, t=0.15)]
    ot = Plate("от", 84, LEFT, el[-1].bottom + 26, t=0.40); el.append(ot)
    big = Plate("900 €", 250, LEFT, ot.bottom + 10, fg=WHITE, bg=ORANGE, track=-0.03, t=0.70); el.append(big)
    el.append(Rect(LEFT, big.bottom + 30, 180, 8, t=1.20))
    el.append(Plate("Стоимость дизайн-проекта,", 34, LEFT, big.bottom + 64, track=0.10, t=1.45))
    el.append(Plate("не ремонта.", 34, LEFT, el[-1].bottom + 6, fg=WHITE, bg=ORANGE, track=0.10, t=1.45))
    return dict(clip="reel2_B_living_tv.mp4", start=0.0, dur=5.0, el=el)

def scene3():
    el = [Plate("В проект входит:", 70, LEFT, 330, t=0.15)]
    el.append(Rect(LEFT, el[-1].bottom + 24, 180, 8, t=0.40))
    y = el[-1].y + 8 + 34
    items = ["Планировка", "3D-визуализации", "Рабочие чертежи", "Полный список материалов"]
    for i, txt in enumerate(items):
        t = 0.70 + 0.85 * i
        n = Plate(f"0{i+1}", 52, LEFT, y, fg=WHITE, bg=ORANGE, track=0.0, t=t)
        r = Plate(txt, 52 if len(txt) < 20 else 44, n.right + 10, y, t=t)
        r.y = y + (n.h - r.h) // 2
        el += [n, r]; y = n.bottom + 18
    t = 0.70 + 0.85 * 4
    el.append(Plate("Всё, чтобы строители", 30, LEFT, y + 22, fg=BLACK, bg=WHITE, track=0.12, t=t))
    el.append(Plate("реализовали ремонт по проекту.", 30, LEFT, el[-1].bottom + 6, fg=BLACK, bg=WHITE, track=0.12, t=t))
    return dict(clip="reel5_A_bedroom_bed.mp4", start=0.0, dur=6.0, el=el)

def scene4():
    el = stack([("Партнёрские скидки", WHITE, BLACK), ("возвращают часть", WHITE, ORANGE), ("стоимости проекта.", WHITE, BLACK)],
               LEFT, 360, 0.15, 0.30, 70)
    el.append(Rect(LEFT, el[-1].bottom + 30, 180, 8, t=1.15))
    y = el[-1].y + 8 + 40
    n1 = Plate("30+", 170, LEFT, y, t=1.45); c1 = Plate("проектов", 30, LEFT, n1.bottom + 8, fg=BLACK, bg=WHITE, track=0.14, t=1.65)
    n2 = Plate("10+", 170, 560, y, fg=WHITE, bg=ORANGE, t=1.95); c2 = Plate("лет опыта", 30, 560, n2.bottom + 8, fg=BLACK, bg=WHITE, track=0.14, t=2.15)
    el += [n1, c1, n2, c2]
    return dict(clip="reel4_dining_hall_mirror.mp4", start=0.0, dur=5.0, el=el)

def scene5():
    # Финал: чёрный фон бренда, белый логотип прямо на поверхности (без плашки), CTA.
    logo = svg_png(LOGO_SQ, 640)
    bb = logo.getbbox(); logo = logo.crop(bb)             # только по габариту знака
    s = 560 / logo.width; logo = logo.resize((560, int(logo.height * s)), Image.LANCZOS)
    lx = (W - logo.width) // 2; ly = 330
    el = [Pic(logo, lx, ly, t=0.10)]
    y = ly + logo.height + 60
    sub = Plate("Квартиры, дома и коммерция.", 34, 0, y, bg=None, track=0.08, t=0.45); sub.x = (W - sub.w) // 2; el.append(sub)
    r = Rect((W - 180) // 2, sub.bottom + 34, 180, 8, t=0.70); el.append(r)
    a = Plate("Напишите в Direct", 40, 0, r.y + 8 + 44, fg=BLACK, bg=WHITE, track=0.10, t=0.95); a.x = (W - a.w) // 2; el.append(a)
    b = Plate("«Проект»", 128, 0, a.bottom + 12, fg=WHITE, bg=ORANGE, t=1.20); b.x = (W - b.w) // 2; el.append(b)
    h = Plate("@mikdesign.workshop", 34, 0, b.bottom + 40, bg=None, track=0.06, t=1.55, upper=False)
    h.x = (W - h.w) // 2; el.append(h)
    return dict(clip=None, bg=(0, 0, 0), dur=4.5, el=el)

SCENES = [scene1, scene2, scene3, scene4, scene5]


# ---------- рендер ----------
def read_clip(path, start, dur):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", path, "-t", str(dur), "-vf",
           f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, check=True, stdout=subprocess.PIPE).stdout
    n = len(raw) // (W * H * 3)
    return np.frombuffer(raw, np.uint8)[: n * W * H * 3].reshape(n, H, W, 3)

def compose(bg_rgb, elements, t):
    base = Image.fromarray(bg_rgb).convert("RGBA")
    for e in elements:
        if t < e.t: continue
        a = min(1.0, (t - e.t) / APPEAR)
        im = e.img
        if a < 1:
            im = im.copy(); al = np.array(im.getchannel("A"), np.float32) * a
            im.putalpha(Image.fromarray(al.astype(np.uint8)))
        base.alpha_composite(im, (e.x, e.y))
    return base.convert("RGB")

def build_scenes():
    out = []
    for fn in SCENES:
        sc = fn()
        n = int(round(sc["dur"] * FPS))
        if sc.get("clip"):
            frames = read_clip(os.path.join(CLIPS, sc["clip"]), sc["start"], sc["dur"])
            if len(frames) < n: frames = np.concatenate([frames, np.repeat(frames[-1:], n - len(frames), 0)])
        else:
            frames = None
        sc["n"], sc["frames"] = n, frames
        out.append(sc)
    return out

def frame_at(scenes, T):
    for sc in scenes:
        d = sc["n"] / FPS
        if T < d - 1e-9:
            i = min(sc["n"] - 1, int(round(T * FPS)))
            bg = sc["frames"][i] if sc["frames"] is not None else np.full((H, W, 3), sc["bg"], np.uint8)
            return compose(bg, sc["el"], T)
        T -= d
    return frame_at(scenes, sum(s["n"] for s in scenes) / FPS - 1 / FPS)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "out/MIK_reel_ad_v2_brand.mp4"))
    ap.add_argument("--still", nargs="*", type=float)
    ap.add_argument("--sheet", action="store_true")
    a = ap.parse_args()
    scenes = build_scenes()
    total = sum(s["n"] for s in scenes)
    if a.still is not None:
        for T in a.still: frame_at(scenes, T).save(os.path.join(HERE, f"out/still_{T:05.2f}.png"))
        return
    if a.sheet:
        ts = [1.0, 3.5, 6.5, 9.0, 11.0, 14.0, 17.0, 19.5, 21.0, 24.5]
        th = [frame_at(scenes, T).resize((270, 480), Image.LANCZOS) for T in ts]
        sheet = Image.new("RGB", (270 * 5 + 6 * 4, 480 * 2 + 6), (255, 255, 255))
        for k, im in enumerate(th): sheet.paste(im, ((k % 5) * 276, (k // 5) * 486))
        sheet.save(os.path.join(HERE, "out/MIK_reel_ad_v2_brand_frames.jpg"), quality=88)
        return
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.out]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(total):
        enc.stdin.write(np.asarray(frame_at(scenes, i / FPS)).tobytes())
    enc.stdin.close(); sys.exit(enc.wait())

if __name__ == "__main__":
    main()
