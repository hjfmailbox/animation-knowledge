#!/usr/bin/env python3
"""预备动作 Anticipation 示例：起跳前先下蹲蓄力（反向预备），跳跃因此更有力、更可读。
PIL 逐帧绘制，MP4 480x320 24fps + GIF 360x240 12fps。运行：python3 anticipation.py
"""
import math
from PIL import Image, ImageDraw
from _batch2_common import *

GROUND = 268


def frame(t):
    img = Image.new("RGB", (W, H))
    d = sky(img, (150, 205, 242), (232, 247, 250))
    d.rectangle([0, GROUND, W, H], fill=(112, 182, 112))
    d.line([(0, GROUND), (W, GROUND)], fill=(88, 156, 88), width=4)
    # 高台目标
    d.rectangle([352, GROUND - 92, 448, GROUND], fill=(196, 140, 96),
                outline=(158, 108, 70), width=3)
    d.rectangle([352, GROUND - 92, 448, GROUND - 78], fill=(222, 172, 122))
    # 时间轴：站立 0-0.7 / 下蹲蓄力 0.7-1.7（停顿微颤）/ 起跳 1.7-2.5 / 落台 2.5-3.1 / 站稳 3.1-
    cx, air, crouch, arm, expr = 168, 0.0, 0.0, "down", "calm"
    if t < 0.7:
        cap = "准备起跳"
    elif t < 1.7:
        p = ease(seg(t, 0.7, 1.25))
        crouch = p
        arm = "spread"
        expr = "idea"
        if t > 1.25:  # 蓄力停顿微颤
            crouch = 1.0 + 0.04 * math.sin((t - 1.25) * 40)
        cap = "预备：先下蹲蓄力"
    elif t < 2.5:
        p = seg(t, 1.7, 2.5)
        cx = lerp(168, 400, ease(p))
        air = 150 * math.sin(math.pi * p) + 92 * p
        crouch = 0.25 * (1 - p)
        arm, expr = "up", "surprise"
        cap = "起跳！"
    elif t < 3.1:
        p = ease(seg(t, 2.5, 3.1))
        cx, air = 400, 92
        crouch = 0.55 * math.sin(math.pi * p)
        arm, expr = "spread", "laugh"
        cap = "落地缓冲"
    else:
        cx, air, arm, expr = 400, 92, "point", "laugh"
        cap = "站稳：预备让动作可读"
    # 蓄力箭头（向下）与起跳箭头（向上）
    if 0.7 <= t < 1.7:
        ay = 96 + 10 * math.sin((t - 0.7) * 6)
        d.polygon([(150, ay), (186, ay), (168, ay + 30)], fill=(224, 120, 70))
    if 1.7 <= t < 2.5:
        d.polygon([(cx - 16, 78), (cx + 16, 78), (cx, 48)], fill=(90, 170, 90))
    person_front(d, cx, GROUND, h=158, arm=arm, expr=expr, crouch=crouch, air=air)
    img = title_bar(img, "预备动作 Anticipation")
    return caption(img, cap)


if __name__ == "__main__":
    save([frame(i / FPS) for i in range(int(4.2 * FPS))], "anticipation", "04-表演")
