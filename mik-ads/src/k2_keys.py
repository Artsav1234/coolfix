#!/usr/bin/env python3
"""К2 «Получили ключи?». Закрывает «с чего начать» и «это про меня».
По сценарию — дизайнер говорит в камеру в пустой квартире. Такого видео пока нет:
на его месте фото голых стен (объект CHA до ремонта) с пометкой-заглушкой.
Первый кадр: голый бетон на весь экран + «Получили ключи?»."""
import sys
from PIL import Image, ImageDraw
from lib import *

TOTAL = "06"

def photo_bg(name, t, dur, dark=0.0, z=(1.0, 1.07)):
    img = kenburns(name, W, H, t, dur, *z)
    if dark: img = Image.blend(img, Image.new("RGB", img.size, INK), dark)
    return img

def s_hook(dur):
    def fn(t):
        img = photo_bg("before_2.jpg", t, dur, 0.15)
        gradient_dark(img, 700, 1250, 0, 200)
        header(img, "01", TOTAL, dark=True)
        tag = placeholder_tag(["Видео: дизайнер в камеру", "в пустой квартире"]); img.paste(fade(tag, 0.92), (M, 230), fade(tag, 0.92))
        reveal(img, label("БЕЛЫЙ ВАРИАНТ · НОВОСТРОЙКА", dark=False), M, 1010, t, 0.1)
        lines_block(img, ["Получили", "ключи?"], garet(150), "white", M, 1080, t, d0=0.2, step=0.16,
                    accent={1: [("ключи?", ACC)]})
        reveal(img, text_img("Не звоните сразу бригаде.", garet(54, False), "white"), M, 1430, t, 1.5)
        return img
    return dur, fn

def s_three(dur):
    items = ["Где будут стены", "Куда встанет мебель", "Где розетки и свет"]
    def fn(t):
        img = photo_bg("before_3.jpg", t, dur, 0.62, (1.06, 1.0))
        header(img, "02", TOTAL, dark=True)
        lines_block(img, ["Сначала решите", "три вещи:"], garet(84), "white", M, 330, t, d0=0.1)
        d = ImageDraw.Draw(img)
        for i, it in enumerate(items):
            y = 650 + i * 170; dl = 0.8 + i * 0.6
            k = ease((t - dl) / 0.5)
            if k > 0: d.line([(M, y), (M + int((W - 2 * M) * k), y)], fill="white", width=2)
            reveal(img, text_img(f"0{i + 1}", mono(30), "#BBBBBB", 3), M, y + 26, t, dl + 0.1)
            reveal(img, text_img(it, garet(64), "white"), M + 110, y + 18, t, dl + 0.15)
        y = 650 + 3 * 170
        reveal(img, text_img("Если решать это потом,", garet(50, False), "white"), M, y + 40, t, 3.3)
        reveal(img, rich_line([("переделка стоит ", "white"), ("дорого.", ACC)], garet(50, False)), M, y + 106, t, 3.45)
        return img
    return dur, fn

def step_frame(t, n, title, draw_body):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    header(img, "03", TOTAL)
    lines_block(img, ["Мы делаем", "в таком порядке:"], garet(76), INK, M, 220, t if n == 1 else 99.0, d0=0.1)
    # полоса шагов 01 — 02 — 03
    names = ["ПЛАНИРОВКА", "СМЕТА", "ЧЕРТЕЖИ"]
    cw = (W - 2 * M) // 3
    for i, nm in enumerate(names):
        x = M + i * cw; on = (i + 1 == n); done = (i + 1 < n)
        d.rectangle([x, 430, x + cw - 12, 436], fill=ACC if on else (INK if done else RULE))
        tt = text_img(f"0{i + 1} {nm}", mono(22), INK if (on or done) else GREY, 2); img.paste(tt, (x, 452), tt)
    reveal(img, text_img(title, garet(58), INK), M, 540, t, 0.15)
    draw_body(img, t)
    return img

def plan_body(img, t):
    p = plan("empty"); f = plan("furn")
    box_h = 960; s = box_h / p.height; pw = int(p.width * s)
    a = p.resize((pw, box_h), Image.LANCZOS); b = f.resize((pw, box_h), Image.LANCZOS)
    k = ease((t - 0.9) / 0.9)
    im = Image.blend(a, b, k); x = (W - pw) // 2
    img.paste(im, (x, 640)); ImageDraw.Draw(img).rectangle([x, 640, x + pw, 640 + box_h], outline=INK, width=2)

def smeta_body(img, t):
    rows = [("РАБОТЫ", "[СУММА] €"), ("МАТЕРИАЛЫ", "[СУММА] €"), ("МЕБЕЛЬ", "[СУММА] €"), ("ЗАПАС 10%", "[СУММА] €")]
    d = ImageDraw.Draw(img); y0 = 680
    for i, (a, b) in enumerate(rows):
        y = y0 + i * 110; dl = 0.3 + i * 0.25
        k = ease((t - dl) / 0.5)
        if k > 0: d.line([(M, y), (M + int((W - 2 * M) * k), y)], fill=INK, width=2)
        reveal(img, text_img(a, mono(32), INK, 3), M, y + 30, t, dl + 0.1)
        bb = text_img(b, mono(32), GREY, 3); reveal(img, bb, W - M - bb.width, y + 30, t, dl + 0.1)
    y = y0 + 4 * 110
    d.line([(M, y), (W - M, y)], fill=INK, width=4)
    reveal(img, text_img("ИТОГО", mono(34), INK, 3), M, y + 30, t, 1.4)
    bb = text_img("[СУММА] €", garet(56), INK); reveal(img, bb, W - M - bb.width, y + 22, t, 1.5)
    tg = label("ЦИФРЫ — ИЗ РЕАЛЬНОГО ПРОЕКТА", dark=True); reveal(img, tg, M, y + 160, t, 1.7)

def drawings_body(img, t):
    f = plan("furn", clean=False)
    box_h = 960; s = box_h / f.height; pw = int(f.width * s)
    z = 1.0 + 0.25 * clamp01(t / 2.8)
    cw, ch = f.width / z, f.height / z
    x0 = (f.width - cw) * 0.35; y0 = (f.height - ch) * 0.25
    im = f.resize((pw, box_h), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch)); x = (W - pw) // 2
    img.paste(im, (x, 640)); ImageDraw.Draw(img).rectangle([x, 640, x + pw, 640 + box_h], outline=INK, width=2)

SCENES = [
    s_hook(3.6),
    s_three(6.2),
    (3.0, lambda t: step_frame(t, 1, "Планировка", plan_body)),
    (2.8, lambda t: step_frame(t, 2, "Смета", smeta_body)),
    (2.8, lambda t: step_frame(t, 3, "Чертежи для бригады", drawings_body)),
    (4.6, lambda t: end_card(t, "06", TOTAL, ["Ключи", "на руках?", "Пришлите план"],
                             ["разберём его за 48 часов —", "до того, как придёт бригада"], size=100)),
]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "out", "K2_Keys_RU.mp4")
    render(SCENES, out, preview=out.replace(".mp4", "_frames.jpg"))
