"""逐帧动画示例：弹跳球每帧重画轮廓（手绘抖动/形变），帧序号递增。
运行: python3 frame-by-frame.py"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
from _glossary_common import W, H, font, label, save

FPS, DUR = 12, 4.0
N = int(FPS * DUR)
INK = (52, 56, 72)

def wobbly_circle(d, cx, cy, rx, ry, seed, fill=None, width=4, outline=INK):
    """每帧用不同随机种子重画的抖动轮廓——模拟逐帧手绘的线条不稳定。"""
    rnd = random.Random(seed)
    pts = []
    for i in range(28):
        a = i / 28 * math.pi * 2
        wob = 1 + rnd.uniform(-0.055, 0.055)
        pts.append((cx + rx * wob * math.cos(a), cy + ry * wob * math.sin(a)))
    d.polygon(pts, fill=fill)
    d.line(pts + [pts[0]], fill=outline, width=width, joint="curve")

def frame(i):
    t = i / FPS
    img = Image.new("RGB", (W, H), (252, 250, 244)); d = ImageDraw.Draw(img)
    label(d, "逐帧动画", "Frame-by-frame · 每一帧都是新画的一张")
    # 地面线也每帧重画（抖动）
    rnd = random.Random(1000 + i)
    ground = [(x, 262 + rnd.uniform(-2.2, 2.2)) for x in range(36, 452, 24)]
    d.line(ground, fill=INK, width=4, joint="curve")
    for x in range(60, 450, 46):  # 地面排线
        d.line([(x, 268), (x - 12, 282)], fill=(170, 172, 180), width=3)
    # 弹跳球：抛物线 + 落地挤压/上升拉伸，轮廓每帧重画
    cyc = (t % 1.0)
    hgt = 1 - (2 * cyc - 1) ** 2            # 0..1..0
    cx = 90 + 300 * (t / DUR)               # 横向缓行
    cy = 222 - 92 * hgt
    squash = 1 - 0.34 * max(0.0, 1 - hgt * 6)   # 近地面挤压
    stretch = 1 + 0.16 * abs(2 * cyc - 1) * (1 if hgt > 0.08 else 0)
    rx, ry = 38 / squash ** 0.5, 38 * squash * stretch
    cy = min(cy, 262 - ry)
    # 前两帧的残影轮廓（洋葱皮，示意逐张绘制）
    for back, col in [(2, (205, 208, 218)), (1, (178, 182, 196))]:
        j = i - back
        if j >= 0:
            tj = j / FPS; cj = tj % 1.0; hj = 1 - (2 * cj - 1) ** 2
            wobbly_circle(d, 90 + 300 * (tj / DUR), min(222 - 92 * hj, 224),
                          38, 38, seed=j, width=3, outline=col)
    wobbly_circle(d, cx, cy, rx, ry, seed=i, fill=(255, 196, 86))
    # 球面弧线也每帧重画
    rnd2 = random.Random(500 + i)
    arc = [(cx + rx * 0.62 * math.cos(a) + rnd2.uniform(-2, 2),
            cy + ry * math.sin(a) + rnd2.uniform(-2, 2))
           for a in [(-1.1 + k * 0.22) for k in range(11)]]
    d.line(arc, fill=INK, width=3, joint="curve")
    # 帧序号牌
    d.rounded_rectangle([356, 14, 466, 54], 8, fill=(20, 24, 38))
    d.text((411, 34), f"第 {i+1} / {N} 帧", font=font(19), fill=(255, 255, 255), anchor="mm")
    d.text((240, 300), "轮廓每帧略有抖动与形变——因为每帧都是重画的",
           font=font(16), fill=(110, 112, 124), anchor="mm")
    return img

if __name__ == "__main__":
    save([frame(i) for i in range(N)], "frame-by-frame", FPS)
