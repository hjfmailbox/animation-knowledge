#!/usr/bin/env python3
"""空间层级 Spatial Layering 示例：背景/中景/人物/前景依次入画，前景柱扫过遮挡人物，
遮挡关系讲清谁在谁前面。PIL 逐帧绘制，MP4 480x320 24fps + GIF 360x240 12fps。
运行：python3 spatial-layering.py
"""
import math
from PIL import Image, ImageDraw
from _batch2_common import *

GROUND = 272


def tree(d, x, s, col):
    d.rectangle([x - 6 * s, GROUND - 60 * s, x + 6 * s, GROUND], fill=(120, 82, 52))
    for dx, dy, r in [(0, -56, 46), (-36, -20, 32), (36, -20, 32)]:
        d.ellipse([x + dx * s - r * s, GROUND - 60 * s + dy * s - r * s,
                   x + dx * s + r * s, GROUND - 60 * s + dy * s + r * s], fill=col)


def tag(d, x, y, text, col):
    tw = d.textlength(text, font=font(16))
    d.rounded_rectangle([x, y, x + tw + 18, y + 28], 8, fill=col)
    d.text((x + 9, y + 14), text, font=font(16), fill=(255, 255, 255), anchor="lm")


def frame(t):
    img = Image.new("RGB", (W, H))
    d = sky(img, (150, 205, 242), (232, 247, 250))
    # 背景层：远山+太阳（0s 起）
    d.ellipse([384, 40, 438, 94], fill=(255, 208, 72), outline=(246, 176, 48), width=4)
    for bx, bh in [(30, 120), (150, 160), (300, 110), (420, 140)]:
        d.polygon([(bx - 110, GROUND), (bx, GROUND - bh), (bx + 110, GROUND)],
                  fill=(150, 196, 178))
    d.rectangle([0, GROUND, W, H], fill=(112, 182, 112))
    tag(d, 356, 108, "背景", (110, 150, 170))
    # 中景层：树（0.8s 淡入上移）
    p = ease(seg(t, 0.8, 1.5))
    if p > 0:
        dy = (1 - p) * 26
        for x, s in [(78, 1.0), (402, 0.85)]:
            tree(d, x, s, (56, 150, 74))
        tag(d, 44, 96 + dy, "中景", (70, 150, 90))
    # 人物层（1.6s 入画）
    p = ease(seg(t, 1.6, 2.2))
    if p > 0:
        person_front(d, 240, GROUND + (1 - p) * 30, h=160, arm="spread", expr="idea")
        tag(d, 196, 66, "人物", (92, 130, 200))
    # 前景层：大柱+草丛（2.4s 起横扫，遮挡人物）
    p = seg(t, 2.4, 4.2)
    if p > 0:
        px = lerp(560, -90, ease(p))
        d.rectangle([px - 34, 40, px + 34, H], fill=(96, 76, 64),
                    outline=(74, 58, 48), width=3)
        for gy in range(70, 300, 46):
            d.line([(px - 26, gy), (px + 26, gy + 18)], fill=(120, 98, 80), width=5)
        tag(d, min(max(px - 40, 8), 396), 52, "前景", (190, 110, 70))
        for gx in range(-20, W + 20, 34):
            d.polygon([(gx, H), (gx + 12, H - 44), (gx + 24, H)], fill=(70, 150, 80))
    if t < 0.8:
        cap = "背景层先立住空间"
    elif t < 1.6:
        cap = "中景层给出活动场地"
    elif t < 2.4:
        cap = "人物在中景之前"
    else:
        cap = "前景遮挡人物＝它在最前面"
    img = title_bar(img, "空间层级 Spatial Layering")
    return caption(img, cap)


if __name__ == "__main__":
    save([frame(i / FPS) for i in range(int(4.4 * FPS))], "spatial-layering", "05-构图")
