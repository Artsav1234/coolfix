#!/usr/bin/env python3
"""Рендер HTML-шаблона «неоновые карточки» в MP4 1080×1920.

Берёт template.html, подставляет JSON-конфиг (тексты, цвета, шрифты, тайминг),
открывает в headless Chrome через Playwright, покадрово двигает время
анимаций и склеивает кадры в видео ffmpeg-ом.

    pip install playwright && python3 -m playwright install chromium
    python3 templates/neon_cards/render.py templates/examples/neon_cards.json
    python3 templates/neon_cards/render.py cfg.json --audio mix.m4a --preview 4

Уже установленный Chrome можно взять вместо скачанного: --chrome /path/to/chrome
(или переменная окружения CHROME_PATH).
"""
import argparse
import json
import os
import pathlib
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from common import FPS, H, W, load_config, need, resolve  # noqa: E402


def build_html(cfg):
    page_cfg = {k: v for k, v in cfg.items() if not k.startswith("_") and k not in ("out", "fonts")}
    fonts = {k: pathlib.Path(resolve(cfg, v)).as_uri() for k, v in cfg.get("fonts", {}).items() if v}
    if fonts:
        page_cfg["fonts"] = fonts
    tpl = open(resolve(cfg, cfg.get("template")) if cfg.get("template") else os.path.join(HERE, "template.html"),
               encoding="utf-8").read()
    # "</" экранируем, чтобы текст из конфига не мог закрыть тег <script>
    return tpl.replace("/*CONFIG*/null", json.dumps(page_cfg, ensure_ascii=False).replace("</", "<\\/"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("--out", help="переопределить путь .mp4")
    ap.add_argument("--audio", help="подложить готовый звук (например, из audio_mix.py)")
    ap.add_argument("--preview", type=float, metavar="СЕК", help="сохранить только один кадр PNG на этой секунде")
    ap.add_argument("--chrome", default=os.environ.get("CHROME_PATH"), help="путь к установленному Chrome/Chromium")
    a = ap.parse_args()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Нужен Playwright: pip install playwright && python3 -m playwright install chromium")

    cfg = load_config(a.config)
    dur = float(cfg.get("duration", 10))
    out = resolve(cfg, a.out or cfg.get("out", "out/neon_cards.mp4"))
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)

    # собранный HTML кладём во временный файл рядом с конфигом, чтобы работали file:// шрифты
    with tempfile.NamedTemporaryFile("w", suffix=".html", dir=cfg["_dir"], delete=False, encoding="utf-8") as tf:
        tf.write(build_html(cfg))
        html_path = tf.name
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=a.chrome) if a.chrome else p.chromium.launch()
            page = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
            page.goto(pathlib.Path(html_path).as_uri())
            page.evaluate("window.ready()")

            if a.preview is not None:
                page.evaluate(f"window.seek({a.preview})")
                png = os.path.splitext(out)[0] + f"_t{a.preview:g}.png"
                page.screenshot(path=png)
                print(png)
                b.close()
                return

            need("ffmpeg")
            cmd = ["ffmpeg", "-y", "-v", "error", "-stats", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-"]
            if a.audio:
                cmd += ["-i", a.audio, "-map", "0:v", "-map", "1:a", "-af", f"apad,atrim=0:{dur}", "-c:a", "aac", "-b:a", "192k"]
            cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", str(cfg.get("crf", 18)), "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", "-t", str(dur), out]
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
            for f in range(int(round(dur * FPS))):
                page.evaluate(f"window.seek({f / FPS})")
                proc.stdin.write(page.screenshot(type="jpeg", quality=95))  # jpeg заметно быстрее png
            proc.stdin.close()
            b.close()
            if proc.wait() != 0:
                sys.exit("ffmpeg завершился с ошибкой")
            print(f"\nГотово: {out}  ({dur:g} с)")
    finally:
        os.unlink(html_path)


if __name__ == "__main__":
    main()
