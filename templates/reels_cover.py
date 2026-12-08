#!/usr/bin/env python3
"""Обложка Reels 1080×1920 с центральной зоной 3:4 для сетки Instagram.

В ленте Reels обложка видна целиком (9:16), а в сетке профиля Instagram
показывает только центр 1080×1440 (3:4). Поэтому всё важное — метка,
заголовок, подзаголовок, логотип — ставится внутрь этой зоны, а края
занимает только фон.

    python3 templates/reels_cover.py templates/examples/cover.json
    python3 templates/reels_cover.py cover.json --guides   # + PNG с разметкой зон

Результат: <out>.png (загружать как обложку) и <out>_grid.png (как это
будет выглядеть в сетке профиля).
"""
import argparse
import os
import sys

from PIL import Image, ImageDraw, ImageOps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (GRID_H, GRID_W, GRID_Y, H, SAFE, W, draw_guides, font, load_config,  # noqa: E402
                    render_lines, resolve, rgba, wrap_words)


def background(cfg):
    p = resolve(cfg, cfg.get("background"))
    if p:
        im = Image.open(p).convert("RGB")
        fx, fy = cfg.get("focus", [0.5, 0.5])
        im = ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(fx, fy))
    else:
        im = Image.new("RGB", (W, H), cfg.get("bg_color", "#0A0A0A"))
    im = im.convert("RGBA")
    # затемнение к низу/верху, чтобы текст читался на любом фото
    dk = float(cfg.get("darken", 0.45 if p else 0))
    if dk > 0:
        grad = Image.new("L", (1, H))
        for y in range(H):
            k = abs(y - H * 0.45) / (H * 0.55)
            grad.putpixel((0, y), int(255 * dk * min(1, 0.35 + k)))
        shade = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        shade.putalpha(grad.resize((W, H)))
        im.alpha_composite(shade)
    return im


def fit_title(text, fpath, max_w, max_h, size, lead):
    """Подбирает кегль, чтобы заголовок влез в ширину и высоту."""
    while size > 40:
        f = font(fpath, size, "bold")
        lines = wrap_words(text, f, max_w)
        if all(f.getlength(l) <= max_w for l in lines) and len(lines) * size * lead <= max_h:
            return f, lines
        size -= 4
    f = font(fpath, size, "bold")
    return f, wrap_words(text, f, max_w)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("--out", help="переопределить путь результата (.png)")
    ap.add_argument("--guides", action="store_true", help="дополнительно сохранить версию с разметкой зон")
    a = ap.parse_args()
    cfg = load_config(a.config)
    col = {"text": "#FFFFFF", "accent": "#FF3B00", "label_bg": "#FF3B00", "label_text": "#FFFFFF", "sub": "#E6E6E6"}
    col.update(cfg.get("colors", {}))
    fb, fr = resolve(cfg, cfg.get("font_bold")), resolve(cfg, cfg.get("font_regular"))
    align = cfg.get("align", "left")

    img = background(cfg)
    d = ImageDraw.Draw(img)

    # рабочая область = зона сетки 3:4 минус внутренние поля
    mx = int(cfg.get("margin_x", SAFE["left"]))
    my = int(cfg.get("margin_y", 72))
    zx0, zx1 = mx, W - mx
    zy0, zy1 = GRID_Y + my, GRID_Y + GRID_H - my
    zw = zx1 - zx0

    blocks = []  # (image, gap_after)
    if cfg.get("label"):
        lf = font(fr, int(cfg.get("label_size", 34)), "regular")
        t = render_lines([cfg["label"]], lf, rgba(col["label_text"]))
        box = Image.new("RGBA", (t.width + 40, t.height + 22), (0, 0, 0, 0))
        ImageDraw.Draw(box).rounded_rectangle([0, 0, box.width - 1, box.height - 1], 10, fill=rgba(col["label_bg"]))
        box.alpha_composite(t, (20, 10))
        blocks.append((box, 36))
    lead = float(cfg.get("lead", 1.05))
    tf, tl = fit_title(cfg.get("title", ""), fb, zw, (zy1 - zy0) * 0.62, int(cfg.get("title_size", 128)), lead)
    blocks.append((render_lines(tl, tf, rgba(col["text"]), rgba(col["accent"]), cfg.get("highlight", []),
                                lead, align, zw if align != "left" else None), 32))
    if cfg.get("subtitle"):
        sf = font(fr, int(cfg.get("subtitle_size", 46)), "regular")
        sl = wrap_words(cfg["subtitle"], sf, zw)
        blocks.append((render_lines(sl, sf, rgba(col["sub"]), lead=1.25, align=align,
                                    width=zw if align != "left" else None), 0))

    total_h = sum(b.height + g for b, g in blocks) - blocks[-1][1]
    valign = cfg.get("valign", "center")
    y = {"top": zy0, "center": (zy0 + zy1 - total_h) // 2, "bottom": zy1 - total_h}[valign]
    for b, gap in blocks:
        x = zx0 if align == "left" else zx0 + (zw - b.width) // 2 if align == "center" else zx1 - b.width
        img.alpha_composite(b, (int(x), int(y)))
        y += b.height + gap
    if y > zy1:
        print("! текст вылезает за зону 3:4 — сократите заголовок или уменьшите title_size", file=sys.stderr)

    # логотип — в нижний угол зоны 3:4
    lp = resolve(cfg, cfg.get("logo"))
    if lp:
        logo = Image.open(lp).convert("RGBA")
        lw = int(cfg.get("logo_width", 220))
        logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
        img.alpha_composite(logo, (zx1 - lw, GRID_Y + GRID_H - my // 2 - logo.height))

    # тонкая линия-акцент сверху зоны (по желанию)
    if cfg.get("accent_rule", True):
        d.line([(zx0, GRID_Y + my // 2), (zx0 + 120, GRID_Y + my // 2)], fill=rgba(col["accent"]), width=6)

    out = resolve(cfg, a.out or cfg.get("out", "out/cover.png"))
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    base = os.path.splitext(out)[0]
    img.convert("RGB").save(out, quality=95)
    img.crop((0, GRID_Y, GRID_W, GRID_Y + GRID_H)).convert("RGB").save(base + "_grid.png")
    print(out)
    print(base + "_grid.png")
    if a.guides:
        draw_guides(img, cfg).convert("RGB").save(base + "_guides.png")
        print(base + "_guides.png")


if __name__ == "__main__":
    main()
