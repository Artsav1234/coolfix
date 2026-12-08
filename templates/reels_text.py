#!/usr/bin/env python3
"""Текст поверх клипов для вертикальных Reels 1080×1920.

Склеивает клипы (видео или картинки) с мягкими переходами, кладёт сверху
титры со спокойным появлением (строки поднимаются по очереди и проявляются)
строго внутри безопасной зоны, по желанию подкладывает готовый звук.

    python3 templates/reels_text.py templates/examples/text_overlay.json
    python3 templates/reels_text.py config.json --guides      # с разметкой зон
    python3 templates/reels_text.py config.json --preview 2.5 # один кадр в PNG

Все параметры — в JSON (см. examples/text_overlay.json и README.md).
"""
import argparse
import os
import subprocess
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (FPS, H, W, draw_guides, ease_out, ffprobe_duration, font,  # noqa: E402
                    load_config, need, render_lines, resolve, rgba, safe_zone, wrap_words)

IMG_EXT = (".jpg", ".jpeg", ".png", ".webp")


# ---------------------------------------------------------------- титры
class Caption:
    """Один титр: текст, время, позиция, стиль, анимация."""

    def __init__(self, d, cfg, total):
        st = cfg.get("style", {})
        g = lambda k, dv=None: d.get(k, st.get(k, dv))  # noqa: E731  поле титра > общий style > default
        self.start = float(d.get("start", 0))
        self.end = float(d.get("end", total))
        self.anim = g("anim", "rise")              # rise | fade | none
        self.t_in = float(g("in", 0.6))
        self.t_out = float(g("out", 0.4))
        self.stagger = float(g("stagger", 0.12))
        self.rise = int(g("rise", 40))

        s = safe_zone(cfg)
        size = int(g("size", 84))
        weight = g("weight", "bold")
        fpath = resolve(cfg, g("font_bold") if weight == "bold" else g("font_regular"))
        fpath = fpath or resolve(cfg, g("font"))
        fnt = font(fpath, size, weight)
        align = g("align", "left")
        side = max(s["left"], s["right"]) if align == "center" else None
        x0 = side if side is not None else s["left"]
        box_w = W - 2 * side if side is not None else W - s["left"] - s["right"]
        pad = int(g("plate_pad", 28)) if g("plate") else 0
        max_w = int(d.get("max_width", box_w)) - 2 * pad

        lines = wrap_words(d["text"], fnt, max_w)
        color = rgba(g("color", "#FFFFFF"))
        accent = rgba(g("accent", "#FF3B00"))
        hl = d.get("highlight", [])
        lead = float(g("lead", 1.12))
        self.lines = [render_lines([ln], fnt, color, accent, hl, lead, "left") for ln in lines]
        lh = int(size * lead)
        block_w = max(im.width for im in self.lines)
        block_h = lh * (len(lines) - 1) + self.lines[-1].height

        # плашка под текстом (для читаемости на пёстром видео)
        self.plate = None
        if g("plate"):
            pc = g("plate") if isinstance(g("plate"), str) else "#0A0A0AB3"
            pw, ph = block_w + 2 * pad, block_h + 2 * pad
            self.plate = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
            ImageDraw.Draw(self.plate).rounded_rectangle([0, 0, pw - 1, ph - 1], int(g("plate_radius", 18)), fill=rgba(pc))

        full_w, full_h = block_w + 2 * pad, block_h + 2 * pad
        pos = d.get("pos", "bottom")
        top, bot = s["top"], H - s["bottom"]
        if isinstance(pos, (int, float)):
            y = int(pos)
        else:
            y = {"top": top, "center": (top + bot - full_h) // 2, "bottom": bot - full_h}[pos]
        y = max(top, min(y, bot - full_h))
        if align == "center":
            x = x0 + (box_w - full_w) // 2
        elif align == "right":
            x = x0 + box_w - full_w
        else:
            x = x0
        if y + full_h > bot or full_w > box_w + 1:
            print(f"! титр «{d['text'][:30]}» не влезает в безопасную зону — уменьшите size", file=sys.stderr)
        self.x, self.y, self.pad, self.lh = x, y, pad, lh
        self.align, self.block_w = align, block_w

    def active(self, t):
        return self.start <= t < self.end

    def animating(self, t):
        a_in = self.start + self.t_in + self.stagger * len(self.lines)
        return self.anim != "none" and (t < a_in or t > self.end - self.t_out)

    def draw(self, base, t):
        if not self.active(t):
            return
        lt = t - self.start
        k_out = 1.0
        if self.anim != "none" and t > self.end - self.t_out:
            k_out = 1 - ease_out((t - (self.end - self.t_out)) / self.t_out)
        if self.plate is not None:
            k = 1.0 if self.anim == "none" else ease_out(lt / self.t_in)
            _paste(base, self.plate, self.x, self.y, k * k_out)
        for i, im in enumerate(self.lines):
            if self.anim == "none":
                k, dy = 1.0, 0
            else:
                k = ease_out((lt - i * self.stagger) / self.t_in)
                dy = int(self.rise * (1 - k)) if self.anim == "rise" else 0
            if k <= 0:
                continue
            lx = self.x + self.pad
            if self.align == "center":
                lx += (self.block_w - im.width) // 2
            elif self.align == "right":
                lx += self.block_w - im.width
            _paste(base, im, lx, self.y + self.pad + i * self.lh + dy, k * k_out)


def _paste(base, im, x, y, alpha):
    if alpha <= 0:
        return
    if alpha < 1:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    base.alpha_composite(im, (int(x), int(y)))


# ---------------------------------------------------------------- клипы
def clip_specs(cfg):
    specs = []
    for c in cfg["clips"]:
        p = resolve(cfg, c["path"])
        if not os.path.exists(p):
            sys.exit(f"Нет файла клипа: {p}")
        is_img = p.lower().endswith(IMG_EXT)
        dur = c.get("dur")
        if dur is None:
            if is_img:
                sys.exit(f"Для картинки {p} укажите dur")
            dur = ffprobe_duration(p) - float(c.get("start", 0))
        specs.append({"path": p, "img": is_img, "start": float(c.get("start", 0)), "dur": float(dur),
                      "zoom": float(c.get("zoom", 1.06 if is_img else 1.0))})
    return specs


def build_filter(specs, xf, n_in):
    """Нормализуем каждый клип к 1080×1920@30, склеиваем через xfade, сверху титры."""
    parts = []
    for i, s in enumerate(specs):
        d = s["dur"]
        chain = f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"
        if s["img"] and s["zoom"] > 1.0:
            # медленный наезд на фото (Ken Burns)
            n = int(d * FPS)
            z = s["zoom"]
            chain = (f"[{i}:v]scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},"
                     f"zoompan=z='1+({z}-1)*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},setsar=1")
        parts.append(f"{chain},fps={FPS},format=yuv420p,trim=duration={d},setpts=PTS-STARTPTS,settb=AVTB[c{i}]")
    cur, acc = "c0", specs[0]["dur"]
    for i in range(1, len(specs)):
        if xf > 0:
            parts.append(f"[{cur}][c{i}]xfade=transition=fade:duration={xf}:offset={acc - xf:.3f}[x{i}]")
            acc += specs[i]["dur"] - xf
        else:
            parts.append(f"[{cur}][c{i}]concat=n=2:v=1:a=0[x{i}]")
            acc += specs[i]["dur"]
        cur = f"x{i}"
    parts.append(f"[{cur}][{n_in}:v]overlay=format=auto:shortest=1,format=yuv420p[v]")
    return ";".join(parts), acc


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("--out", help="переопределить путь результата")
    ap.add_argument("--guides", action="store_true", help="нарисовать безопасную зону поверх (для проверки)")
    ap.add_argument("--preview", type=float, metavar="СЕК", help="сохранить только слой титров в PNG на этой секунде")
    a = ap.parse_args()
    need("ffmpeg")
    cfg = load_config(a.config)
    specs = clip_specs(cfg)
    xf = float(cfg.get("crossfade", 0.4))
    _, total = build_filter(specs, xf, len(specs))
    caps = [Caption(d, cfg, total) for d in cfg.get("captions", [])]

    def layer(t):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for c in caps:
            c.draw(im, t)
        return draw_guides(im, cfg, grid=False) if a.guides else im

    out = resolve(cfg, a.out or cfg.get("out", "out/reel_text.mp4"))
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    if a.preview is not None:
        p = os.path.splitext(out)[0] + f"_t{a.preview:g}.png"
        layer(a.preview).save(p)
        print(p)
        return

    cmd = ["ffmpeg", "-y", "-v", "error", "-stats"]
    for s in specs:
        if s["img"]:
            cmd += ["-loop", "1", "-framerate", str(FPS), "-t", str(s["dur"]), "-i", s["path"]]
        else:
            cmd += ["-ss", str(s["start"]), "-t", str(s["dur"]), "-i", s["path"]]
    cmd += ["-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    fc, _ = build_filter(specs, xf, len(specs))
    audio = resolve(cfg, cfg.get("audio"))
    cmd += ["-filter_complex", fc, "-map", "[v]"]
    if audio:
        cmd = cmd[:cmd.index("-filter_complex")] + ["-i", audio] + cmd[cmd.index("-filter_complex"):]
        cmd += ["-map", f"{len(specs) + 1}:a", "-af", f"apad,atrim=0:{total:.3f}", "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", str(cfg.get("crf", 18)), "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", "-t", f"{total:.3f}", out]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(round(total * FPS))
    last_key, last_bytes = None, None
    try:
        for f in range(n):
            t = f / FPS
            # кадр титров пересчитываем только когда что-то двигается или меняется набор
            key = tuple(c.active(t) for c in caps)
            moving = any(c.active(t) and c.animating(t) for c in caps)
            if moving or key != last_key or last_bytes is None:
                last_bytes = layer(t).tobytes()
                last_key = None if moving else key
            proc.stdin.write(last_bytes)
    except BrokenPipeError:
        pass
    proc.stdin.close()
    if proc.wait() != 0:
        sys.exit("ffmpeg завершился с ошибкой")
    print(f"\nГотово: {out}  ({total:.1f} с)")


if __name__ == "__main__":
    main()
