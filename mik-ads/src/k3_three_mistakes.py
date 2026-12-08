#!/usr/bin/env python3
"""К3 «3 ошибки планировки». Закрывает страх ошибки и «меня разведут».
Кадры: реальный план 1 этажа (Movileni, MIK), отметки рисуются поверх.
Первый кадр: типографика — огромная «3» на светлом фоне."""
import sys
from PIL import Image, ImageDraw
from lib import *

TOTAL = "05"
PY, PHGT = 540, 880                          # план: верх и высота

def s_hook(dur):
    def fn(t):
        img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
        for k in range(1, 4):
            x = M + k * (W - 2 * M) // 4; d.line([(x, 0), (x, H)], fill="#D4D4D4", width=1)
        header(img, "01", TOTAL)
        reveal(img, text_img("3", garet(760), ACC), M - 30, 170, t, 0.05, 0.6, rise=60)
        lines_block(img, ["ошибки", "планировки,", "которые", "удорожают", "ремонт"], garet(92), INK, M, 1000, t, d0=0.35, step=0.1)
        reveal(img, text_img("НОВОСТРОЙКА · ДОМ · КВАРТИРА", mono(24), GREY, 3), M, 1560, t, 1.0)
        return img
    return dur, fn

def plan_img():
    p = plan("empty"); s = PHGT / p.height
    return p.resize((int(p.width * s), PHGT), Image.LANCZOS), s

def dashed_rect(d, box, color, w=5, dash=18):
    x0, y0, x1, y1 = box
    for x in range(int(x0), int(x1), dash * 2):
        d.line([(x, y0), (min(x + dash, x1), y0)], fill=color, width=w); d.line([(x, y1), (min(x + dash, x1), y1)], fill=color, width=w)
    for y in range(int(y0), int(y1), dash * 2):
        d.line([(x0, y), (x0, min(y + dash, y1))], fill=color, width=w); d.line([(x1, y), (x1, min(y + dash, y1))], fill=color, width=w)

def s_error(n, title, body, ph, mark, dur=5.6):
    def fn(t):
        img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
        header(img, f"0{n + 1}", TOTAL)
        reveal(img, rich_line([(f"ОШИБКА 0{n}", ACC), (" / 03", GREY)], mono(30), 3), M, 210, t, 0.05)
        lines_block(img, title, garet(66), INK, M, 270, t, d0=0.15)
        p, s = plan_img(); img.paste(p, (M, PY)); d.rectangle([M, PY, M + p.width, PY + PHGT], outline=INK, width=2)
        mark(img, d, M, PY, s, t)
        cx = M + p.width + 44
        lines_block(img, body, garet(38, False), INK2, cx, PY + 10, t, d0=0.9, step=0.08, lead=1.32)
        tag = placeholder_tag(ph, W - M - cx, fs=30)
        reveal(img, tag, cx, PY + PHGT - tag.height, t, 1.6, rise=0)
        reveal(img, text_img("ПОСЛЕДСТВИЕ:", mono(22), GREY, 3), cx, PY + PHGT - tag.height - 44, t, 1.5)
        return img
    return fn

def mark_partition(img, d, x, y, s, t):
    k = ease((t - 0.8) / 0.8)
    if k <= 0: return
    box = [x + 35 * s, y + 877 * s, x + (35 + 445 * k) * s, y + 1208 * s]
    dashed_rect(d, box, ACC)
    if k >= 1: reveal(img, label("ПЕРЕГОРОДКИ ДО МЕБЕЛИ", dark=True, size=20), int(x + 40 * s), int(y + 1215 * s), t, 1.7, rise=0)

def mark_sockets(img, d, x, y, s, t):
    pts = [(718, 290), (718, 470), (300, 228), (500, 228), (62, 420), (62, 640), (300, 860), (470, 640)]
    for i, (px, py) in enumerate(pts):
        k = ease((t - 0.8 - i * 0.12) / 0.3)
        if k <= 0: continue
        r = 16 * k; cx, cy = x + px * s, y + py * s
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=ACC, width=5)
        d.line([(cx - r * 0.5, cy), (cx + r * 0.5, cy)], fill=ACC, width=4)

def mark_storage(img, d, x, y, s, t):
    k = ease((t - 0.8) / 0.6)
    if k <= 0: return
    box = [x + 628 * s, y + 790 * s, x + 742 * s, y + 1062 * s]
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rectangle(box, fill=(255, 59, 0, int(70 * k))); img.paste(ov, (0, 0), ov)
    dashed_rect(d, box, ACC)
    if k >= 1: reveal(img, label("ПУСТЫЕ МЕТРЫ", dark=True, size=20), int(box[0] - 175), int(box[3] + 12), t, 1.5, rise=0)

SCENES = [
    s_hook(3.4),
    (5.6, s_error(1, ["Перегородки ставят", "раньше мебели"],
                  ["Потом диван", "не встаёт,", "а дверь бьёт", "в шкаф."],
                  ["Пример из практики:", "что переносили", "и сколько стоило"], mark_partition)),
    (5.6, s_error(2, ["Розетки и свет —", "«как привыкла бригада»"],
                  ["А не по", "расстановке", "мебели и", "сценариям жизни."],
                  ["Пример из практики:", "что переделывали"], mark_sockets)),
    (5.6, s_error(3, ["Хранение —", "«придумаем потом»"],
                  ["Под лестницей", "и в прихожей", "остаются", "пустые метры."],
                  ["Пример из практики:", "сколько метров", "потеряли"], mark_storage)),
    (4.6, lambda t: end_card(t, "05", TOTAL, ["Пришлите", "планировку"],
                             ["покажем, где вы можете", "потерять метры или деньги"])),
]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "out", "K3_3_Mistakes_RU.mp4")
    render(SCENES, out, preview=out.replace(".mp4", "_frames.jpg"))
