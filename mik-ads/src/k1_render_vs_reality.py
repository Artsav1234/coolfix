#!/usr/bin/env python3
"""К1 «Рендер против реальности». Закрывает страх «на картинке красиво, а в жизни не так».
Кадры: реальные пары рендер → фото чайной CHA (Кишинёв) из архива дизайн-системы.
Первый кадр: рендер под светлой панелью-чертежом."""
import sys
from PIL import Image, ImageDraw
from lib import *

TOTAL = "06"
PH = 640                                  # высота верхней панели; ниже — кадр
VH = H - PH

def panel(idx, bottom, head, t, size=84, accent_line=None):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    for k in range(1, 4):
        x = M + k * (W - 2 * M) // 4; d.line([(x, 0), (x, PH)], fill="#D4D4D4", width=1)
    header(img, idx, TOTAL)
    acc = {accent_line: [(head[accent_line], ACC)]} if accent_line is not None else None
    lines_block(img, head, garet(size), INK, M, 210, t, accent=acc)
    b = text_img(f"{idx} — {bottom}", mono(24), GREY, 3); img.paste(b, (M, PH - 70), b)
    hairline(d, 0, PH - 1, W, PH - 1, INK, 3)
    return img

def media(img, frame, tag, t):
    img.paste(frame, (0, PH))
    tg = label(tag); reveal(img, tg, M, PH + 36, t, 0.1, rise=0)

def single(idx, bottom, head, pic, tag, dur, **kw):
    def fn(t):
        img = panel(idx, bottom, head, t, **kw)
        media(img, kenburns(pic, W, VH, t, dur, 1.0, 1.06), tag, t); return img
    return dur, fn

def compare(idx, bottom, head, a, b, dur, cut=1.4, wipe=0.9, **kw):
    """рендер -> оранжевая линия-шторка -> фото того же ракурса."""
    def fn(t):
        img = panel(idx, bottom, head, t, **kw)
        fa = kenburns(a, W, VH, t, dur, 1.02, 1.08); fb = kenburns(b, W, VH, t, dur, 1.02, 1.08)
        k = ease((t - cut) / wipe); x = int(W * k)
        fr = fa.copy()
        if x > 0: fr.paste(fb.crop((0, 0, x, VH)), (0, 0))
        img.paste(fr, (0, PH))
        d = ImageDraw.Draw(img)
        if 0 < k < 1: d.rectangle([x - 4, PH, x + 4, H], fill=ACC)
        tg = label("ПРОЕКТ · 3D" if k < 0.5 else "РЕАЛЬНОСТЬ · ФОТО"); img.paste(tg, (M, PH + 36), tg)
        return img
    return dur, fn

def facts(dur):
    rows = [("ОБЪЕКТ", "ЧАЙНАЯ CHA"), ("ГОРОД", "КИШИНЁВ"), ("СРОК", "[N] МЕСЯЦЕВ"), ("БЮДЖЕТ РЕМОНТА", "[СУММА] €")]
    def fn(t):
        img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
        header(img, "05", TOTAL)
        lines_block(img, ["[м²]"], garet(150), INK, M, 190, t)
        y = 390
        for i, (k_, v) in enumerate(rows):
            a = text_img(k_, mono(26), GREY, 3); b = text_img(v, mono(26), INK, 3)
            reveal(img, a, M, y + i * 50, t, 0.4 + i * 0.1); reveal(img, b, W - M - b.width, y + i * 50, t, 0.4 + i * 0.1)
            if i < len(rows) - 1: d.line([(M, y + i * 50 + 42), (W - M, y + i * 50 + 42)], fill=RULE, width=1)
        hairline(d, 0, PH - 1, W, PH - 1, INK, 3)
        media(img, kenburns("cha_hall_photo.jpg", W, VH, t, dur, 1.08, 1.0), "ГОТОВЫЙ ИНТЕРЬЕР", t)
        tag = placeholder_tag(["Цифры в [ ] — реальные данные", "проекта (с согласия клиента)"])
        img.paste(tag, (M, H - 330 - tag.height), tag)
        return img
    return dur, fn

SCENES = [
    single("01", "ВОПРОС", ["Это рендер."], "cha_hall_render.png", "ПРОЕКТ · 3D", 3.0, size=110),
    compare("02", "ЗАЛ", ["А это та же", "комната после", "ремонта."], "cha_hall_render.png", "cha_hall_photo.jpg",
            4.2, cut=0.6, accent_line=None),
    compare("03", "ПОСАДКА У СТЕНЫ", ["Проект", "и реальность —", "сравните сами."], "cha_wall_render.png", "cha_wall_photo.jpg", 4.0),
    compare("04", "ОКНА И ШТОРЫ", ["Мы показываем", "оба варианта:", "проект и факт."], "cha_window_render.png", "cha_window_photo.jpg", 4.0),
    facts(4.5),
    (4.3, lambda t: end_card(t, "06", TOTAL, ["Пришлите", "планировку", "в Direct"],
                             ["покажем, как может выглядеть", "ваша квартира"])),
]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "out", "K1_Render_vs_Reality_RU.mp4")
    render(SCENES, out, preview=out.replace(".mp4", "_frames.jpg"))
