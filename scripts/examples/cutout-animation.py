"""剪纸动画示例：平面纸片部件（头/躯干/四肢独立纸片）拼贴行走，接缝与投影可见。
运行: python3 cutout-animation.py"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
from _glossary_common import W, H, font, label, save

FPS, DUR = 12, 4.0  # 较低帧率强化剪纸的跳格感
random.seed(7)
# 纸纹噪点（固定，贴在背景纸上）
SPECK = [(random.randrange(W), random.randrange(H), random.choice([(238,232,216),(250,246,236)]))
         for _ in range(900)]

def paper(d, poly, fill, shadow=(0, 0, 0, 60)):
    """一片纸：先画偏移半透明投影，再画带白边的纸片本体。"""
    d.polygon([(x + 5, y + 6) for x, y in poly], fill=(196, 188, 168))
    d.polygon(poly, fill=fill, outline=(255, 255, 255), width=3)

def limb(d, x, y, ang, length, width, fill):
    """独立纸片肢体：以关节为轴旋转的长条纸片，末端圆头。"""
    ex, ey = x + length * math.sin(ang), y + length * math.cos(ang)
    px, py = math.cos(ang) * width / 2, -math.sin(ang) * width / 2
    paper(d, [(x+px, y+py), (x-px, y-py), (ex-px, ey-py), (ex+px, ey+py)], fill)
    d.ellipse([ex-width/2, ey-width/2, ex+width/2, ey+width/2],
              fill=fill, outline=(255, 255, 255), width=3)
    return ex, ey

def frame(t):
    img = Image.new("RGB", (W, H), (245, 240, 226)); d = ImageDraw.Draw(img)
    for x, y, c in SPECK:
        d.point((x, y), fill=c)
    label(d, "剪纸动画", "Cutout Animation · 纸片部件拼贴移动")
    # 背景纸片：太阳、云、山、地面（全部平面拼贴）
    paper(d, [(W-70+34*math.cos(a), 78+34*math.sin(a)) for a in
              [i*math.pi/8 for i in range(16)]], (245, 197, 66))
    for cx, cy, s in [(90, 105, 1.0), (330, 92, 0.75)]:
        paper(d, [(cx-46*s, cy+14*s), (cx-30*s, cy-12*s), (cx-6*s, cy-20*s),
                  (cx+22*s, cy-14*s), (cx+46*s, cy+14*s)], (255, 255, 255))
    paper(d, [(-10, 262), (110, 176), (215, 262)], (168, 197, 160))
    paper(d, [(300, 262), (405, 186), (495, 262)], (148, 184, 148))
    paper(d, [(-5, 262), (W+5, 262), (W+5, H+5), (-5, H+5)], (214, 188, 138))
    # 人物：原地行走，各部件独立纸片绕关节摆动
    ph = t * math.pi * 2 * 1.4
    bob = abs(math.sin(ph)) * 5
    hip = (240, 210 - bob); sho = (240, 146 - bob)
    swing = math.sin(ph) * 0.62
    limb(d, hip[0], hip[1], -swing, 56, 20, (70, 82, 128))          # 后腿
    limb(d, sho[0], sho[1] + 8, swing * 0.95, 50, 16, (158, 58, 52)) # 后臂
    paper(d, [(sho[0]-27, sho[1]-4), (sho[0]+27, sho[1]-4),
              (hip[0]+22, hip[1]+6), (hip[0]-22, hip[1]+6)], (232, 122, 102))  # 躯干纸片
    limb(d, hip[0], hip[1], swing, 56, 20, (96, 112, 162))         # 前腿
    limb(d, sho[0], sho[1] + 8, -swing * 0.95, 50, 16, (178, 70, 62))  # 前臂
    hx, hy = sho[0] + 3, sho[1] - 36
    paper(d, [(hx+27*math.cos(a), hy+27*math.sin(a)) for a in
              [i*math.pi/10 for i in range(20)]], (250, 214, 170))  # 头纸片
    paper(d, [(hx-27, hy-6), (hx-20, hy-27), (hx+22, hy-27), (hx+27, hy-6)],
          (70, 58, 52))                                              # 头发纸片
    d.ellipse([hx+9, hy-3, hx+15, hy+3], fill=(50, 44, 40))         # 眼
    d.arc([hx+2, hy+4, hx+20, hy+18], 15, 95, fill=(50, 44, 40), width=3)
    d.text((240, 296), "头 / 躯干 / 四肢 = 独立纸片，接缝可见", font=font(16),
           fill=(110, 96, 70), anchor="mm")
    return img

if __name__ == "__main__":
    save([frame(i / FPS) for i in range(int(FPS * DUR))], "cutout-animation", FPS)
