"""MG动画示例：图形元素按节奏入场/缩放/位移/形变的信息图形动画。
运行: python3 motion-graphics.py  (输出 01-风格/examples/motion-graphics.{mp4,gif})"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
from _glossary_common import W, H, font, label, ease_out, ease_out_back, seg, save

FPS, DUR = 20, 4.0
BG, INK = (24, 30, 48), (240, 244, 255)
C1, C2, C3, C4 = (255, 107, 107), (78, 205, 196), (255, 209, 102), (120, 140, 255)

def frame(t):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    # 背景网格点（信息图底纹）
    for x in range(30, W, 40):
        for y in range(90, H - 10, 40):
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(52, 62, 88))
    label(d, "MG动画", "Motion Graphics · 图形元素动起来传达信息")
    # 1) 圆：弹性缩放入场，随后呼吸
    s = ease_out_back(seg(t, 0.1, 0.8)) * (1 + 0.05 * math.sin(t * 4))
    r = 42 * max(s, 0.001)
    d.ellipse([105 - r, 192 - r, 105 + r, 192 + r], fill=C1)
    d.ellipse([105 - r * .55, 192 - r * .55, 105 + r * .55, 192 + r * .55], fill=BG)
    d.text((105, 192), "72%", font=font(22), fill=INK, anchor="mm")
    # 2) 方→圆形变（圆角半径渐增）+ 旋转
    m = ease_out(seg(t, 0.6, 1.6)); size = 68
    cx, cy = 235, 192
    if t > 2.6:  # 后段位移上浮
        cy -= 26 * ease_out(seg(t, 2.6, 3.4))
    d.rounded_rectangle([cx - size/2, cy - size/2, cx + size/2, cy + size/2],
                        radius=size/2 * m, fill=C2)
    # 3) 柱状条依次生长
    for i, hmax in enumerate([52, 88, 66, 108]):
        h = hmax * ease_out(seg(t, 1.0 + i * 0.18, 1.9 + i * 0.18))
        x = 330 + i * 34
        d.rounded_rectangle([x, 238 - h, x + 22, 238], 5, fill=[C3, C4, C1, C2][i])
    d.line([322, 240, 472, 240], fill=(120, 132, 165), width=3)
    # 4) 折线描边生长 + 端点圆点
    pts = [(52, 298), (130, 276), (205, 290), (285, 262), (360, 278), (440, 254)]
    p = seg(t, 1.6, 3.0)
    total = sum(math.dist(pts[i], pts[i+1]) for i in range(len(pts)-1))
    left, drawn = total * p, []
    for i in range(len(pts)-1):
        seglen = math.dist(pts[i], pts[i+1])
        if left >= seglen:
            drawn.append((pts[i], pts[i+1])); left -= seglen
        elif left > 0:
            k = left / seglen
            end = (pts[i][0] + (pts[i+1][0]-pts[i][0])*k,
                   pts[i][1] + (pts[i+1][1]-pts[i][1])*k)
            drawn.append((pts[i], end)); left = 0
    for a, b in drawn:
        d.line([a, b], fill=C3, width=5)
    if drawn:
        ex, ey = drawn[-1][1]
        d.ellipse([ex-7, ey-7, ex+7, ey+7], fill=C3, outline=BG, width=3)
    # 5) 文字条滑入（标题条 + 正文条）
    for i, (wbar, col) in enumerate([(150, INK), (110, (150, 162, 195)), (128, (150, 162, 195))]):
        x = -wbar + (52 + wbar) * ease_out(seg(t, 0.3 + i * 0.22, 1.1 + i * 0.22))
        y = 94 + i * 19
        d.rounded_rectangle([x, y, x + wbar, y + 11], 5, fill=col)
    return img

if __name__ == "__main__":
    save([frame(i / FPS) for i in range(int(FPS * DUR))], "motion-graphics", FPS)
