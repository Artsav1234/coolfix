#!/usr/bin/env python3
"""К4 «Разбор планировки за 48 часов» (оффер, лёгкий вход).
По сценарию — запись экрана: план с пометками + голос дизайнера. Здесь пометки
рисуются поверх реального плана 1 этажа (Movileni, MIK); голос — заглушка.
Первый кадр: план с оранжевыми отметками."""
import sys
from PIL import Image, ImageDraw
from lib import *

TOTAL = "05"
PY, PHGT = 470, 1100
S = PHGT / 1415
PX = M
COLX = M + int(781 * S) + 34                     # правая колонка для подписей

def P(x, y): return (PX + x * S, PY + y * S)

def base(idx, plan_kind="empty", mix=0.0):
    img = Image.new("RGB", (W, H), BG)
    header(img, idx, TOTAL)
    a = plan("empty").resize((int(781 * S), PHGT), Image.LANCZOS)
    if mix > 0:
        b = plan("furn", clean=False).resize(a.size, Image.LANCZOS); a = Image.blend(a, b, mix)
    img.paste(a, (PX, PY)); ImageDraw.Draw(img).rectangle([PX, PY, PX + a.width, PY + PHGT], outline=INK, width=2)
    return img

def rec(img, t):
    on = int(t * 2) % 2 == 0
    d = ImageDraw.Draw(img); x, y = COLX, PY
    if on: d.ellipse([x, y + 6, x + 18, y + 24], fill=ACC)
    tt = text_img(f"ЗАПИСЬ ЭКРАНА  00:{int(t) % 60:02d}", mono(20), INK, 2); img.paste(tt, (x + 28, y + 2), tt)

# отметки: (тип, геометрия в координатах плана, подпись, y подписи)
MARKS = [
    ("rect", (40, 225, 330, 430), ["здесь", "гардероб"], 260),
    ("rect", (225, 1035, 600, 1195), ["коридор можно", "сократить"], 600),
    ("arrow", ((300, 1085), (420, 1000)), ["эту дверь", "перенести"], 850),
    ("rect", (628, 790, 742, 1062), ["хранение", "под лестницей"], 1100),
]

def draw_mark(img, d, m, k, t, t0):
    kind, g, txt, ly = m
    if kind == "rect":
        x0, y0 = P(g[0], g[1]); x1, y1 = P(g[2], g[3])
        # «маркер рисует» прямоугольник по периметру
        per = 2 * ((x1 - x0) + (y1 - y0)); L = per * k
        segs = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
        for (ax, ay), (bx, by) in segs:
            ln = abs(bx - ax) + abs(by - ay)
            if L <= 0: break
            f = min(1, L / ln); d.line([(ax, ay), (ax + (bx - ax) * f, ay + (by - ay) * f)], fill=ACC, width=6); L -= ln
        ax, ay = x1, (y0 + y1) / 2
    else:
        (sx, sy), (ex, ey) = P(*g[0]), P(*g[1])
        cx, cy = sx + (ex - sx) * k, sy + (ey - sy) * k
        d.line([(sx, sy), (cx, cy)], fill=ACC, width=6)
        if k >= 1: d.polygon([(ex, ey), (ex - 26, ey + 4), (ex - 8, ey + 22)], fill=ACC)
        ax, ay = max(sx, ex), (sy + ey) / 2
    if k >= 1:
        lk = ease((t - t0 - 0.55) / 0.4)
        if lk > 0:
            ly2 = PY + ly * S if ly < 2000 else ly
            d.line([(ax + 6, ay), (ax + 6 + (COLX - ax - 12) * lk, ly2 + 20)], fill=INK, width=2)
            for i, s in enumerate(txt):
                reveal(img, text_img(s, garet(34), INK), COLX, int(ly2 + i * 40), t, t0 + 0.75 + i * 0.08)

def marks_scene(idx, dur, head, t_marks, show_rec=True, fixed=None):
    def fn(t):
        img = base(idx); d = ImageDraw.Draw(img)
        lines_block(img, head, garet(70 if len(head) < 3 else 62), INK, M, 200, t, d0=0.1, accent={len(head) - 1: [(head[-1], ACC)]})
        for i, m in enumerate(MARKS):
            t0 = t_marks[i] if i < len(t_marks) else None
            if fixed and i < fixed: draw_mark(img, d, m, 1.0, 99, 0); continue
            if t0 is None: continue
            draw_mark(img, d, m, ease((t - t0) / 0.7), t, t0)
        if show_rec: rec(img, t + (3.0 if idx != "01" else 0))
        return img
    return fn

def variants(dur):
    def fn(t):
        mix = ease((t - 0.4) / 1.0)
        img = base("03", mix=mix); d = ImageDraw.Draw(img)
        lines_block(img, ["Через 48 часов —", "видео-разбор"], garet(70), INK, M, 200, t, d0=0.1, accent={1: [("видео-разбор", ACC)]})
        y = PY
        for i in range(3):
            on = i == 0
            box = [COLX, y + i * 92, W - M, y + i * 92 + 72]
            d.rectangle(box, fill=INK if on else None, outline=INK, width=2)
            tt = text_img(f"ВАРИАНТ 0{i + 1}", mono(24), "white" if on else INK, 3); img.paste(tt, (COLX + 20, y + i * 92 + 22), tt)
        lines_block(img, ["и 3 варианта", "расстановки", "мебели"], garet(40, False), INK2, COLX, y + 320, t, d0=1.0, lead=1.25)
        tag = placeholder_tag(["Варианты 02, 03 —", "из реального", "разбора"], W - M - COLX, fs=28)
        reveal(img, tag, COLX, PY + PHGT - tag.height, t, 1.6, rise=0)
        return img
    return dur, fn

def limit(dur):
    def fn(t):
        img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
        for k in range(1, 4):
            x = M + k * (W - 2 * M) // 4; d.line([(x, 0), (x, H)], fill="#D4D4D4", width=1)
        header(img, "04", TOTAL)
        lines_block(img, ["Беру"], garet(110), INK, M, 330, t, d0=0.1)
        reveal(img, text_img("[N]", garet(360), ACC), M - 10, 440, t, 0.3, 0.6, rise=50)
        lines_block(img, ["разборов", "в месяц."], garet(110), INK, M, 830, t, d0=0.5)
        k = ease((t - 1.2) / 0.5)
        if k > 0: d.line([(M, 1120), (M + int((W - 2 * M) * k), 1120)], fill=INK, width=2)
        lines_block(img, ["Нужен только", "план квартиры."], garet(56, False), INK2, M, 1160, t, d0=1.3, lead=1.2)
        tag = placeholder_tag(["[N] — реальный лимит в месяц"], W - 2 * M, fs=30)
        reveal(img, tag, M, 1390, t, 1.8, rise=0)
        return img
    return dur, fn

SCENES = [
    (3.0, marks_scene("01", 3.0, ["Пришлите планировку —", "покажу, где вы", "теряете метры"], [1.2])),
    (7.6, marks_scene("02", 7.6, ["Пример", "разбора"], [99, 0.3, 2.1, 3.9], fixed=1)),
    variants(5.0),
    limit(4.6),
    (4.6, lambda t: end_card(t, "05", TOTAL, ["Разбор", "планировки", "за 48 часов"],
                             ["пришлите план в Direct", "или по кнопке ниже"])),
]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "out", "K4_Plan_Review_48h_RU.mp4")
    render(SCENES, out, preview=out.replace(".mp4", "_frames.jpg"))
