#!/usr/bin/env python3
"""Сведение голоса и музыки для Reels с приглушением музыки под голос.

Музыка зацикливается под нужную длину, плавно входит и уходит, а когда
звучит голос — автоматически опускается (sidechain-компрессия) и
возвращается в паузах. Итог нормализуется по громкости (по умолчанию
-14 LUFS, как любят соцсети) и пишется в .m4a, .wav или .mp3.

    python3 templates/audio_mix.py --voice voice.wav --music music.mp3 --out mix.m4a
    python3 templates/audio_mix.py --voice v.wav --music m.mp3 --out mix.m4a \\
        --voice-delay 0.6 --music-db -16 --duck 10 --duration 30

Без --voice получится просто подрезанная музыка с фейдами (удобно для
роликов без озвучки). Готовый файл подставляется в reels_text.py
ключом "audio" или в neon_cards/render.py флагом --audio.
"""
import argparse
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ffprobe_duration, need  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--voice", help="файл голоса (wav/mp3/m4a)")
    ap.add_argument("--music", help="файл музыки")
    ap.add_argument("--out", required=True, help="результат: .m4a / .wav / .mp3")
    ap.add_argument("--duration", type=float, help="длина итога, с (по умолчанию: голос + задержка + хвост)")
    ap.add_argument("--voice-delay", type=float, default=0.5, help="голос начинается через N с (0.5)")
    ap.add_argument("--tail", type=float, default=1.5, help="музыка после конца голоса, с (1.5)")
    ap.add_argument("--voice-db", type=float, default=0.0, help="усиление голоса, дБ (0)")
    ap.add_argument("--music-db", type=float, default=-14.0, help="уровень музыки без голоса, дБ (-14)")
    ap.add_argument("--duck", type=float, default=9.0, help="на сколько дБ примерно опускать музыку под голосом (9)")
    ap.add_argument("--attack", type=float, default=30, help="как быстро музыка уходит вниз, мс (30)")
    ap.add_argument("--release", type=float, default=450, help="как плавно возвращается, мс (450)")
    ap.add_argument("--music-start", type=float, default=0.0, help="с какой секунды трека брать музыку")
    ap.add_argument("--fade-in", type=float, default=0.8)
    ap.add_argument("--fade-out", type=float, default=1.5)
    ap.add_argument("--lufs", type=float, default=-14.0, help="целевая громкость, LUFS (-14)")
    a = ap.parse_args()
    need("ffmpeg")
    if not a.voice and not a.music:
        sys.exit("Нужен хотя бы --voice или --music")

    if a.duration:
        dur = a.duration
    elif a.voice:
        dur = a.voice_delay + ffprobe_duration(a.voice) + a.tail
    else:
        dur = ffprobe_duration(a.music) - a.music_start
    fo_st = max(0.0, dur - a.fade_out)

    cmd = ["ffmpeg", "-y", "-v", "error"]
    fc = []
    idx = 0
    if a.voice:
        cmd += ["-i", a.voice]
        ms = int(a.voice_delay * 1000)
        fc.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
                  f"highpass=f=80,volume={a.voice_db}dB,adelay={ms}|{ms},apad,atrim=0:{dur:.3f}[vo]")
        idx += 1
    if a.music:
        cmd += ["-stream_loop", "-1", "-ss", str(a.music_start), "-i", a.music]
        fc.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,"
                  f"volume={a.music_db}dB,afade=t=in:d={a.fade_in},afade=t=out:st={fo_st:.3f}:d={a.fade_out}[mu]")

    if a.voice and a.music:
        # ratio подбираем так, чтобы громкий голос опускал музыку примерно на --duck дБ
        ratio = max(2.0, min(20.0, 1 + a.duck / 2.5))
        fc.append("[vo]asplit=2[vo1][sc]")
        fc.append(f"[mu][sc]sidechaincompress=threshold=0.02:ratio={ratio:.1f}:attack={a.attack}:"
                  f"release={a.release}:makeup=1[md]")
        fc.append("[vo1][md]amix=inputs=2:duration=first:normalize=0[mix]")
    else:
        fc.append(f"[{'vo' if a.voice else 'mu'}]anull[mix]")
    graph = ";".join(fc)
    inputs = cmd[4:]

    # Проход 1: меряем громкость. Проход 2: линейная нормализация — одним коэффициентом
    # на весь файл, чтобы loudnorm не «вытягивал» обратно приглушённую музыку.
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *inputs, "-filter_complex",
                        graph + f";[mix]loudnorm=I={a.lufs}:TP=-1.5:LRA=20:print_format=json[out]",
                        "-map", "[out]", "-f", "null", "-"], capture_output=True, text=True, check=True)
    m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    ln = (f"loudnorm=I={a.lufs}:TP=-1.5:LRA=20:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
    fc.append(f"[mix]{ln},aresample=48000,atrim=0:{dur:.3f}[out]")

    ext = os.path.splitext(a.out)[1].lower()
    codec = {".wav": ["-c:a", "pcm_s16le"], ".mp3": ["-c:a", "libmp3lame", "-b:a", "256k"]}.get(
        ext, ["-c:a", "aac", "-b:a", "192k"])
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    cmd += ["-filter_complex", ";".join(fc), "-map", "[out]", *codec, a.out]
    subprocess.run(cmd, check=True)
    print(f"Готово: {a.out}  ({dur:.1f} с, {a.lufs:g} LUFS)")


if __name__ == "__main__":
    main()
