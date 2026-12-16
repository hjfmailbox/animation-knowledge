#!/usr/bin/env python3
"""景别 Shot Scale 示例：同一人物同一场景，取景范围由全景→中景→近景→特写逐级收紧。
PIL 逐帧绘制，MP4 480x320 24fps + GIF 360x240 12fps。运行：python3 shot-scale.py
"""
import math
from PIL import Image, ImageDraw
from _batch2_common import *

# 景别档位：(名称, 人物高px, 地面y, 说明)
SHOTS = [("全景", 120, 272, "全景：人物与环境关系"),
         ("中景", 230, 336, "中景：膝盖以上与动作"),
         ("近景", 370, 446, "近景：胸部以上，表情可读"),
         ("特写", 610, 656, "特写：只看脸与眼镜")]


def frame(t):
    img = Image.new("RGB", (W, H))
    d = sky(img, (140, 200, 240), (226, 244, 248))
    # 背景：窗与书架（随景别放大而移出画外，模拟取景收紧）
    # 用档位插值得到当前人物高与地面，再按比例画背景
    # 时间轴：每档停留 0.75s，档间过渡 0.45s，共约 4.35s 后停在特写
    idx_f = 0.0
    tt = t
    for i in range(3):
        hold_end = 0.75 + i * 1.2
        idx_f = i + ease(seg(tt, hold_end, hold_end + 0.45))
        if tt < hold_end + 0.45:
            break
    else:
        idx_f = 3.0
    i0 = min(int(math.floor(idx_f)), 2)
    fr = idx_f - i0 if idx_f < 3 else 0.0
    if idx_f >= 3:
        name, h, gy, cap = SHOTS[3]
    else:
        a, b = SHOTS[i0], SHOTS[i0 + 1]
        h = lerp(a[1], b[1], fr)
        gy = lerp(a[2], b[2], fr)
        name, cap = (a[0], a[3]) if fr < 0.5 else (b[0], b[3])
    s = h / 120.0
    # 地面与背景元素按 s 放大
    if gy < H:
        d.rectangle([0, gy, W, H], fill=(150, 190, 150))
    wx, wy = 240 - 150 * s, 150 - 90 * s
    d.rectangle([wx, wy, wx + 110 * s, wy + 130 * s], fill=(210, 235, 250),
                outline=(120, 140, 170), width=3)
    d.line([(wx + 55 * s, wy), (wx + 55 * s, wy + 130 * s)], fill=(120, 140, 170), width=3)
    bx = 240 + 120 * s
    d.rectangle([bx, 150 - 80 * s, bx + 90 * s, gy], fill=(170, 130, 90),
                outline=(130, 96, 64), width=3)
    for r_i in range(3):
        for b_i in range(4):
            d.rectangle([bx + 8 * s + b_i * 20 * s, 150 - 68 * s + r_i * 42 * s,
                         bx + 22 * s + b_i * 20 * s, 150 - 34 * s + r_i * 42 * s],
                        fill=[(220, 110, 90), (90, 150, 210), (240, 200, 90),
                              (120, 190, 130)][b_i])
    person_front(d, 240, gy, h=h, arm="down", expr="calm")
    # 取景框四角
    for cx, cy, dx, dy in [(16, 58, 1, 1), (464, 58, -1, 1), (16, 268, 1, -1), (464, 268, -1, -1)]:
        d.line([(cx, cy), (cx + 26 * dx, cy)], fill=(255, 255, 255), width=4)
        d.line([(cx, cy), (cx, cy + 26 * dy)], fill=(255, 255, 255), width=4)
    img = title_bar(img, "景别 Shot Scale")
    return caption(img, cap)


if __name__ == "__main__":
    save([frame(i / FPS) for i in range(int(4.6 * FPS))], "shot-scale", "03-运镜")
