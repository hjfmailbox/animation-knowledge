#!/usr/bin/env python3
"""关键姿势 Key Pose 示例：一串可读性极强的定格姿势依次切换，靠姿势本身讲清情绪转折。
PIL 逐帧绘制，MP4 480x320 24fps + GIF 360x240 12fps。运行：python3 key-pose.py
"""
import math
from PIL import Image, ImageDraw
from _batch2_common import *

# (名称, arm, expr, lean, crouch)
POSES = [("① 平静", "down", "calm", 0.0, 0.0),
         ("② 惊讶", "up", "surprise", -0.7, 0.15),
         ("③ 顿悟", "point", "idea", 0.25, 0.0),
         ("④ 捧腹大笑", "belly", "laugh", 0.55, 0.35)]
HOLD, SNAP = 0.85, 0.18


def frame(t):
    img = Image.new("RGB", (W, H))
    d = sky(img, (246, 238, 222), (252, 248, 238))
    d.rectangle([0, 262, W, H], fill=(216, 196, 168))
    d.line([(0, 262), (W, 262)], fill=(190, 166, 132), width=3)
    cycle = HOLD + SNAP
    idx = min(int(t // cycle), 3)
    lt = t - idx * cycle
    name, arm, expr, lean, crouch = POSES[idx]
    # 切换瞬间的小弹跳，强调"切到新姿势"
    bounce = 6 * math.sin(math.pi * clamp01(lt / SNAP)) if lt < SNAP else 0
    hx, hy, r = person_front(d, 240, 262 - bounce, h=168, arm=arm, expr=expr,
                             lean=lean, crouch=crouch)
    if idx == 2:  # 顿悟灯泡
        bx, by = hx + 52, hy - 58
        d.ellipse([bx - 17, by - 17, bx + 17, by + 17], fill=(255, 224, 110),
                   outline=(230, 180, 60), width=3)
        for a in range(0, 360, 45):
            rad = math.radians(a)
            d.line([(bx + 24 * math.cos(rad), by + 24 * math.sin(rad)),
                    (bx + 33 * math.cos(rad), by + 33 * math.sin(rad))],
                   fill=(240, 190, 70), width=4)
        d.rectangle([bx - 7, by + 16, bx + 7, by + 24], fill=(150, 150, 160))
    if idx == 1:  # 惊讶符号
        d.text((hx + 56, hy - 44), "!", font=font(44), fill=(224, 84, 64), anchor="mm")
    # 姿势编号点
    for i in range(4):
        cx = 392 + i * 22
        d.ellipse([cx - 7, 20, cx + 7, 34],
                  fill=(224, 120, 70) if i == idx else (205, 196, 182))
    img = title_bar(img, "关键姿势 Key Pose")
    return caption(img, f"姿势{name}：定格即可读懂")


if __name__ == "__main__":
    save([frame(i / FPS) for i in range(int(4.3 * FPS))], "key-pose", "04-表演")
