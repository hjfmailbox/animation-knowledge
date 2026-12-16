#!/usr/bin/env python3
"""静音留白 Silence Gap 示例：背景音→真静音→关键音效单独响起→静音→背景音恢复。
画面用波形条可视化；MP4 带真实音轨（合成垫音+铃声），GIF 无声仅看波形。
PIL 逐帧绘制，MP4 480x320 24fps + GIF 360x240 12fps。运行：python3 silence-gap.py
"""
import math
import struct
import tempfile
import wave
from pathlib import Path
from PIL import Image, ImageDraw
from _batch2_common import *

DUR = 5.0
# 时间轴：垫音 0-1.4 / 静音 1.4-2.2 / 铃声 2.2-3.0 / 静音 3.0-3.8 / 垫音 3.8-5.0
PHASES = [(0.0, 1.4, "bgm", "背景音铺底"),
          (1.4, 2.2, "silence", "静音留白：先安静下来"),
          (2.2, 3.0, "ding", "关键音效单独响起"),
          (3.0, 3.8, "silence", "再留白，让余韵落下"),
          (3.8, 5.0, "bgm", "背景音恢复")]


def phase_at(t):
    for a, b, kind, cap in PHASES:
        if a <= t < b:
            return kind, cap
    return "bgm", PHASES[-1][3]


def amp_at(t):
    kind, _ = phase_at(t)
    if kind == "silence":
        return 0.0
    if kind == "ding":
        return math.exp(-(t - 2.2) * 3.2)
    return 0.45 + 0.25 * math.sin(t * 9.0) ** 2


def frame(t):
    img = Image.new("RGB", (W, H), (26, 30, 44))
    d = ImageDraw.Draw(img)
    kind, cap = phase_at(t)
    # 历史波形条（左→右为时间，亮线为当前时刻）
    base_y, max_h = 190, 92
    d.line([(36, base_y), (444, base_y)], fill=(90, 100, 130), width=2)
    n = 68
    for i in range(n):
        bt = i / n * DUR
        x = 40 + i * 6
        a = amp_at(bt)
        played = bt <= t
        if a < 0.02:
            col = (120, 200, 160) if played else (70, 84, 96)
            d.ellipse([x - 2, base_y - 2, x + 2, base_y + 2], fill=col)
        else:
            h = 8 + a * max_h * (0.55 + 0.45 * abs(math.sin(bt * 23.0)))
            k2, _ = phase_at(bt)
            col = ((255, 210, 110) if k2 == "ding" else (130, 180, 240)) if played \
                else (70, 84, 110)
            d.rounded_rectangle([x - 2, base_y - h / 2, x + 2, base_y + h / 2], 2, fill=col)
    px = 40 + t / DUR * 404
    d.line([(px, 74), (px, 238)], fill=(255, 255, 255), width=3)
    # 阶段标记
    for a, b, k, _ in PHASES:
        x0, x1 = 40 + a / DUR * 404, 40 + b / DUR * 404
        lab = {"bgm": "背景音", "silence": "静音", "ding": "音效"}[k]
        col = {"bgm": (130, 180, 240), "silence": (120, 200, 160),
               "ding": (255, 210, 110)}[k]
        d.text(((x0 + x1) / 2, 252), lab, font=font(15), fill=col, anchor="mm")
    if kind == "ding":  # 铃声扩散圈
        r = 14 + (t - 2.2) * 90
        cx = 40 + 2.2 / DUR * 404
        d.ellipse([cx - r, base_y - r * 0.62, cx + r, base_y + r * 0.62],
                  outline=(255, 210, 110), width=3)
    img = title_bar(img, "静音留白 Silence Gap")
    return caption(img, cap)


def make_audio(path):
    sr = 44100
    frames = []
    for i in range(int(DUR * sr)):
        t = i / sr
        kind, _ = phase_at(t)
        v = 0.0
        if kind == "bgm":  # 柔和垫音（C 大三和弦）
            fade = min(1.0, min(t, DUR - t) / 0.25) if t > 3.8 else min(1.0, (1.4 - t) / 0.2 + 0.2)
            v = 0.10 * fade * (math.sin(2 * math.pi * 261.6 * t)
                               + math.sin(2 * math.pi * 329.6 * t)
                               + math.sin(2 * math.pi * 392.0 * t)) / 3
        elif kind == "ding":  # 铃声
            dt = t - 2.2
            v = 0.5 * math.exp(-dt * 3.2) * math.sin(2 * math.pi * 1318.5 * dt)
        frames.append(struct.pack("<h", int(max(-1, min(1, v)) * 32767)))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(b"".join(frames))


if __name__ == "__main__":
    wav = Path(tempfile.mkdtemp()) / "silence-gap.wav"
    make_audio(wav)
    save([frame(i / FPS) for i in range(int(DUR * FPS))], "silence-gap",
         "06-声音", audio_wav=wav)
