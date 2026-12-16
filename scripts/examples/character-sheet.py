#!/usr/bin/env python3
"""角色设定表 Character Sheet 示例：正面/侧面/背面三视图+表情行+标注线依次画上设定纸。
PIL 逐帧绘制，MP4 480x320 24fps + GIF 360x240 12fps。运行：python3 character-sheet.py
"""
import math
from PIL import Image, ImageDraw
from _batch2_common import *

GY = 216


def person_side(d, cx, ground, h=150, back=False):
    s = h / 150.0
    hip = (cx, ground - 62 * s)
    sh = (cx + 4 * s, ground - 114 * s)
    d.ellipse([cx - 42 * s, ground + 2, cx + 46 * s, ground + 12], fill=(205, 198, 186))
    for dx, col in [(-14, (62, 72, 110)), (16, PANTS)]:
        foot = (cx + dx * s, ground)
        knee = ((hip[0] + foot[0]) / 2 + 8 * s, (hip[1] + ground) / 2)
        d.line([hip, knee], fill=col, width=max(3, int(13 * s)))
        d.line([knee, foot], fill=col, width=max(3, int(11 * s)))
        d.line([(foot[0] - 6 * s, ground - 2), (foot[0] + 15 * s, ground - 2)],
               fill=(52, 48, 58), width=max(3, int(8 * s)))
    d.polygon([(sh[0] - 16 * s, sh[1]), (sh[0] + 18 * s, sh[1]),
               (hip[0] + 15 * s, hip[1] + 8 * s), (hip[0] - 15 * s, hip[1] + 8 * s)],
              fill=SHIRT, outline=SHIRT_D)
    for gx in range(-12, 18, 10):
        d.line([(sh[0] + gx * s, sh[1] + 2), (hip[0] + gx * s, hip[1] + 6 * s)],
               fill=(210, 228, 248), width=max(1, int(3 * s)))
    hand = (sh[0] + 8 * s, hip[1] + 2 * s)
    elbow = ((sh[0] + hand[0]) / 2 - 4 * s, (sh[1] + hand[1]) / 2)
    d.line([sh, elbow], fill=SHIRT, width=max(3, int(12 * s)))
    d.line([elbow, hand], fill=SKIN, width=max(3, int(9 * s)))
    hx, hy, r = cx + 8 * s, ground - 140 * s, 24 * s
    if back:  # 背面：整头头发、无五官
        d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=HAIR)
        d.rectangle([hx - r, hy, hx + r, hy + r - 4 * s], fill=HAIR)
    else:
        d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=SKIN,
                  outline=(214, 170, 134), width=2)
        d.pieslice([hx - r - 2, hy - r - 4, hx + r + 2, hy + r - 6], 150, 330, fill=HAIR)
        d.ellipse([hx + 5 * s, hy - 8 * s, hx + 25 * s, hy + 11 * s], outline=INK, width=3)
        d.line([(hx + 5 * s, hy - 2 * s), (hx - 15 * s, hy - 4 * s)], fill=INK, width=3)
        d.ellipse([hx + 13 * s, hy - 2 * s, hx + 18 * s, hy + 3 * s], fill=INK)


def frame(t):
    img = Image.new("RGB", (W, H), (232, 230, 224))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([22, 54, 458, 272], 10, fill=(255, 253, 248),
                        outline=(180, 176, 166), width=3)
    d.line([(34, GY), (446, GY)], fill=(205, 200, 190), width=2)
    views = [(96, "正面"), (240, "侧面"), (384, "背面")]
    for i, (cx, lab) in enumerate(views):
        p = ease(seg(t, 0.3 + i * 0.85, 1.0 + i * 0.85))
        if p <= 0:
            continue
        dy = (1 - p) * 18
        if i == 0:
            person_front(d, cx, GY + dy, h=150, arm="down", expr="calm")
        else:
            person_side(d, cx, GY + dy, h=150, back=(i == 2))
        d.text((cx, GY + 26), lab, font=font(16), fill=(90, 94, 110), anchor="mm")
    # 标注线（2.9s 起）
    p = ease(seg(t, 2.9, 3.6))
    if p > 0:
        notes = [(96, 76, 138, 66, "短发平发际线"), (118, 92, 150, 96, "眼镜粗眉"),
                 (96, 150, 144, 158, "蓝白格子衫")]
        for x0, y0, x1, y1, txt in notes:
            ex = lerp(x0, x1, p)
            d.line([(x0, y0), (ex, lerp(y0, y1, p))], fill=(224, 120, 70), width=2)
            d.ellipse([x0 - 3, y0 - 3, x0 + 3, y0 + 3], fill=(224, 120, 70))
            if p > 0.85:
                d.text((x1 + 6, y1), txt, font=font(13), fill=(160, 90, 50), anchor="lm")
    # 表情行（3.7s 起，纸面底部小脸）
    exprs = [("calm", "平静"), ("surprise", "惊讶"), ("laugh", "大笑")]
    for i, (expr, lab) in enumerate(exprs):
        p = ease(seg(t, 3.7 + i * 0.3, 4.1 + i * 0.3))
        if p <= 0:
            continue
        cx = 262 + i * 54
        person_front(d, cx, 266, h=44, arm="down", expr=expr)
    if t < 2.9:
        cap = "三视图：正面 / 侧面 / 背面"
    elif t < 3.7:
        cap = "标注身份锚点，跨场景不变"
    else:
        cap = "表情行：常用表情先定稿"
    img = title_bar(img, "角色设定表 Character Sheet")
    return caption(img, cap)


if __name__ == "__main__":
    save([frame(i / FPS) for i in range(int(5.0 * FPS))], "character-sheet", "07-流程")
