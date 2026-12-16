#!/usr/bin/env python3
"""分镜 Storyboard 示例：四个分镜格依次画出（草图+镜头标注+箭头），先把镜头想清楚再制作。
PIL 逐帧绘制，MP4 480x320 24fps + GIF 360x240 12fps。运行：python3 storyboard.py
"""
import math
from PIL import Image, ImageDraw
from _batch2_common import *

PANELS = [(28, 58), (252, 58), (28, 168), (252, 168)]
PW, PH = 200, 104
NOTES = ["1 全景：人物入画", "2 中景：抬头惊讶", "3 特写：眼镜反光", "4 全景：走向远方"]


def sketch(d, x, y, idx, p):
    """在分镜格内画简笔草图，p=绘制进度。"""
    gy = y + PH - 18
    d.line([(x + 8, gy), (x + PW - 8, gy)], fill=(150, 150, 160), width=2)
    if idx == 0:
        d.ellipse([x + 150, y + 12, x + 180, y + 42], outline=(230, 180, 60), width=3)
        cx = x + 30 + 70 * p
        person_front(d, cx, gy, h=64, arm="down", expr="calm")
    elif idx == 1:
        person_front(d, x + 100, gy + 16, h=88, arm="up", expr="surprise", lean=-0.4)
        d.text((x + 152, y + 30), "!", font=font(34), fill=(224, 84, 64), anchor="mm")
    elif idx == 2:
        hx, hy, r = x + 100, y + 52, 40
        d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=SKIN, outline=(214, 170, 134), width=2)
        d.pieslice([hx - r - 2, hy - r - 4, hx + r + 2, hy + r - 10], 165, 345, fill=HAIR)
        for sgn in (-1, 1):
            ex = hx + sgn * 19
            d.ellipse([ex - 16, hy - 10, ex + 16, hy + 15], outline=INK, width=4)
            d.line([(ex - 10, hy + 8), (ex + 8, hy - 6)], fill=(170, 215, 250), width=5)
    else:
        for bx, bh in [(x + 130, 56), (x + 164, 76)]:
            d.rectangle([bx, gy - bh, bx + 28, gy], outline=(120, 130, 170), width=3)
        cx = x + 36 + 56 * p
        person_front(d, cx, gy, h=58, arm="spread", expr="laugh")


def frame(t):
    img = Image.new("RGB", (W, H), (244, 242, 236))
    d = ImageDraw.Draw(img)
    for i, (x, y) in enumerate(PANELS):
        start = 0.3 + i * 0.95
        p = ease(seg(t, start, start + 0.8))
        if p <= 0:
            d.rounded_rectangle([x, y, x + PW, y + PH], 8, outline=(205, 200, 190), width=2)
            continue
        d.rounded_rectangle([x, y, x + PW, y + PH], 8, fill=(255, 255, 255),
                            outline=(120, 124, 140), width=3)
        sketch(d, x, y, i, p)
        # 标注条
        d.rectangle([x, y + PH - 24, x + PW, y + PH], fill=(52, 58, 78))
        d.text((x + 10, y + PH - 12), NOTES[i], font=font(15),
               fill=(255, 255, 255), anchor="lm")
        # 格间箭头
        if i < 3 and p > 0.7:
            if i == 0:
                d.polygon([(234, 104), (248, 110), (234, 116)], fill=(224, 120, 70))
            elif i == 1:
                d.polygon([(346, 162), (358, 162), (352, 176)], fill=(224, 120, 70))
            else:
                d.polygon([(234, 214), (248, 220), (234, 226)], fill=(224, 120, 70))
    done = sum(1 for i in range(4) if t > 0.3 + i * 0.95 + 0.8)
    cap = "分镜格依次画出：先想清镜头" if done < 4 else "四格分镜完成，再进入制作"
    img = title_bar(img, "分镜 Storyboard")
    return caption(img, cap)


if __name__ == "__main__":
    save([frame(i / FPS) for i in range(int(4.6 * FPS))], "storyboard", "07-流程")
