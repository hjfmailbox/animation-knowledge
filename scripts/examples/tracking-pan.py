#!/usr/bin/env python3
"""跟拍横移 Tracking Pan 示例：镜头与行走人物同速横移，人物在画幅中位置稳定、背景持续流过。
PIL 逐帧绘制，MP4 480x320 24fps + GIF 360x240 12fps。运行：python3 tracking-pan.py
"""
import math
from PIL import Image, ImageDraw
from _batch2_common import *

GROUND = 272
CX = 205  # 人物在画幅中的稳定位置（镜头跟随的结果）


def tree(d, x, s=1.0):
    d.rectangle([x - 5, GROUND - 52 * s, x + 5, GROUND], fill=(120, 82, 52))
    for dx, dy, r in [(0, -48, 40), (-30, -16, 27), (30, -16, 27)]:
        d.ellipse([x + dx * s - r * s, GROUND - 52 * s + dy * s - r * s,
                   x + dx * s + r * s, GROUND - 52 * s + dy * s + r * s],
                  fill=(56, 150, 74))


def lamp(d, x):
    d.line([(x, GROUND), (x, GROUND - 96)], fill=(70, 74, 92), width=6)
    d.ellipse([x - 10, GROUND - 112, x + 10, GROUND - 92], fill=(255, 222, 140),
              outline=(200, 160, 80), width=2)


def frame(t):
    img = Image.new("RGB", (W, H))
    d = sky(img, (120, 195, 242), (228, 246, 250))
    d.ellipse([392, 44, 446, 98], fill=(255, 208, 72), outline=(246, 176, 48), width=4)
    offset = t * 150.0  # 镜头/背景相对速度
    # 远景楼群（慢）
    for i in range(7):
        bx = i * 110 - (offset * 0.35 % 110) - 40
        bh = 90 + (i * 41) % 70
        d.rectangle([bx, GROUND - bh, bx + 76, GROUND], fill=(168, 196, 222))
    d.rectangle([0, GROUND, W, H], fill=(110, 180, 110))
    d.rectangle([0, GROUND + 14, W, GROUND + 22], fill=(196, 200, 206))
    dash = int(offset) % 72
    for x in range(-dash, W, 72):
        d.rectangle([x, GROUND + 30, x + 38, GROUND + 35], fill=(248, 240, 214))
    # 近景元素等距流过（同一条街，不换章）
    for i in range(6):
        x = i * 170 - (offset % 170) - 60
        tree(d, x) if i % 2 == 0 else lamp(d, x)
    # 行走人物（侧面步态，位置稳定）
    phase = 2 * math.pi * t / 0.72
    bob = 2.5 * abs(math.sin(phase))
    hip = (CX, GROUND - 66 - bob)
    sh = (CX + 5, GROUND - 116 - bob)
    d.ellipse([CX - 44, GROUND + 2, CX + 48, GROUND + 13], fill=(60, 90, 66))
    for idx, ph in enumerate([phase, phase + math.pi]):
        swing = math.sin(ph)
        foot = (CX + 34 * swing, GROUND - max(0.0, 15 * math.sin(ph + 0.9)) if swing > -0.2 else GROUND)
        knee = ((hip[0] + foot[0]) / 2 + 11, (hip[1] + foot[1]) / 2)
        col = (62, 72, 110) if idx == 1 else PANTS
        d.line([hip, knee], fill=col, width=14)
        d.line([knee, foot], fill=col, width=11)
        d.line([(foot[0] - 6, foot[1] - 2), (foot[0] + 15, foot[1] - 2)],
               fill=(52, 48, 58), width=8)
    d.polygon([(sh[0] - 16, sh[1] - 4), (sh[0] + 18, sh[1] - 2),
               (hip[0] + 15, hip[1] + 8), (hip[0] - 15, hip[1] + 8)],
              fill=SHIRT, outline=SHIRT_D)
    for gx in range(-12, 18, 10):
        d.line([(sh[0] + gx, sh[1]), (hip[0] + gx, hip[1] + 6)],
               fill=(210, 228, 248), width=3)
    for idx, ph in enumerate([phase + math.pi, phase]):
        hand = (sh[0] + 26 * math.sin(ph), sh[1] + 50)
        elbow = ((sh[0] + hand[0]) / 2 - 4, (sh[1] + hand[1]) / 2 + 4)
        d.line([sh, elbow], fill=SHIRT, width=12)
        d.line([elbow, hand], fill=SKIN, width=9)
        d.ellipse([hand[0] - 6, hand[1] - 6, hand[0] + 6, hand[1] + 6], fill=SKIN)
    hx, hy, r = CX + 8, GROUND - 146 - bob, 24
    d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=SKIN, outline=(214, 170, 134), width=2)
    d.pieslice([hx - r - 2, hy - r - 4, hx + r + 2, hy + r - 6], 150, 330, fill=HAIR)
    d.ellipse([hx + 5, hy - 8, hx + 25, hy + 11], outline=INK, width=3)
    d.line([(hx + 5, hy - 2), (hx - 15, hy - 4)], fill=INK, width=3)
    d.ellipse([hx + 13, hy - 2, hx + 18, hy + 3], fill=INK)
    # 取景框 + 跟随标记：框住人物表示镜头锁定
    d.rounded_rectangle([CX - 78, 58, CX + 88, 268], 12, outline=(255, 255, 255), width=3)
    d.polygon([(CX + 128, 163), (CX + 104, 150), (CX + 104, 176)], fill=(255, 255, 255))
    img = title_bar(img, "跟拍横移 Tracking Pan")
    return caption(img, "镜头随人物同速移动，背景流过")


if __name__ == "__main__":
    save([frame(i / FPS) for i in range(int(4.4 * FPS))], "tracking-pan", "03-运镜")
