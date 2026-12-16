#!/usr/bin/env python3
"""转描示例（程序模拟，非真实转描流程）：灰色“实拍”剪影行走，
描摹线条逐段出现并跟随轮廓，关节描点+铅笔跟随手腕。
PIL 逐帧绘制，输出 GIF + MP4 到 01-风格/examples/。"""
import math, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 480, 320, 12, 4.0
N = int(FPS * DUR)
ROOT = os.path.expanduser("~/workspace/animation-knowledge")
OUT = os.path.join(ROOT, "01-风格/examples")
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
def font(s): return ImageFont.truetype(FONT, s)

def label(d, xy, text, size=15):
    f = font(size); x, y = xy
    bb = d.textbbox((0, 0), text, font=f)
    d.rounded_rectangle([x, y, x + bb[2] - bb[0] + 14, y + bb[3] - bb[1] + 10], 6, fill=(255, 255, 255, 220))
    d.text((x + 7, y + 3), text, font=f, fill=(35, 38, 48))

def joints(t):
    """侧面行走骨骼点。"""
    cx, ground = 225, 278
    bob = abs(math.sin(t * math.pi * 2)) * 5
    hip = (cx, ground - 88 - bob)
    neck = (cx + 6, ground - 140 - bob)
    head = (cx + 10, ground - 162 - bob)
    legs, arms = [], []
    for ph in (0, math.pi):
        s = math.sin(t * math.pi * 2 + ph)
        knee = (cx + s * 26, ground - 46 - bob + max(0, -math.cos(t * math.pi * 2 + ph)) * 8)
        foot = (cx + s * 42, ground - max(0, math.sin(t * math.pi * 2 + ph + 0.6)) * 14)
        legs.append((hip, knee, foot))
        sh = (neck[0], neck[1] + 8)
        elbow = (sh[0] - s * 20, sh[1] + 34)
        hand = (sh[0] - s * 34, sh[1] + 62)
        arms.append((sh, elbow, hand))
    return head, neck, hip, legs, arms

def frame(i):
    t = i / FPS
    img = Image.new("RGB", (W, H), (226, 229, 234))   # 灰调“实拍”底
    d = ImageDraw.Draw(img, "RGBA")
    # 简化实拍背景：建筑剪影+地面，缓慢后移
    off = (t * 55) % 120
    for bx in range(-120, W + 120, 120):
        x = bx - off
        d.rectangle([x + 8, 92, x + 78, 278], fill=(198, 203, 212))
        for wy in range(112, 262, 34):
            d.rectangle([x + 20, wy, x + 36, wy + 18], fill=(172, 179, 192))
            d.rectangle([x + 48, wy, x + 64, wy + 18], fill=(172, 179, 192))
    d.rectangle([0, 278, W, H], fill=(178, 184, 196))
    head, neck, hip, legs, arms = joints(t)
    # 描摹进度：0-0.7s 只有灰剪影，0.7-1.6s 线条逐段描出，之后全程跟随
    prog = max(0.0, min(1.0, (t - 0.7) / 0.9))
    segs = []   # (p1, p2, 宽度) 描摹顺序：躯干→头→腿→臂
    segs.append((neck, hip, 30))
    for hip_, knee, foot in legs:
        segs.append((hip_, knee, 17)); segs.append((knee, foot, 14))
    for sh, elbow, hand in arms:
        segs.append((sh, elbow, 13)); segs.append((elbow, hand, 11))
    total = len(segs) + 1  # +1 为头部轮廓
    shown = prog * total
    # 先画描摹线（彩色粗线），再画灰剪影（稍细），形成贴合轮廓的描边
    for idx, (p1, p2, w) in enumerate(segs):
        if shown > idx:
            k = min(1.0, shown - idx)
            end = (p1[0] + (p2[0] - p1[0]) * k, p1[1] + (p2[1] - p1[1]) * k)
            d.line([p1, end], fill=(224, 64, 64), width=w + 7)
            d.ellipse([end[0] - (w + 7) / 2, end[1] - (w + 7) / 2, end[0] + (w + 7) / 2, end[1] + (w + 7) / 2], fill=(224, 64, 64))
    if shown > len(segs):   # 头部轮廓圈
        k = min(1.0, shown - len(segs))
        d.arc([head[0] - 24, head[1] - 24, head[0] + 24, head[1] + 24], -90, -90 + 360 * k, fill=(224, 64, 64), width=5)
    # 灰色实拍剪影
    for p1, p2, w in segs:
        d.line([p1, p2], fill=(96, 102, 116), width=w)
        d.ellipse([p2[0] - w / 2, p2[1] - w / 2, p2[0] + w / 2, p2[1] + w / 2], fill=(96, 102, 116))
    d.ellipse([head[0] - 21, head[1] - 21, head[0] + 21, head[1] + 21], fill=(96, 102, 116))
    # 关节描点
    if prog > 0:
        pts = [neck, hip, head] + [p for leg in legs for p in leg[1:]] + [p for arm in arms for p in arm[1:]]
        for p in pts:
            d.ellipse([p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4], fill=(255, 200, 40), outline=(160, 110, 0))
    # 铅笔跟随前手腕描摹
    if 0 < prog < 1 or t >= 1.6:
        hand = arms[0][2]
        px, py = hand[0] + 4, hand[1] - 2
        d.polygon([(px, py), (px + 34, py - 30), (px + 44, py - 20), (px + 10, py + 10)], fill=(245, 180, 60))
        d.polygon([(px, py), (px + 10, py + 10), (px + 2, py + 12)], fill=(60, 50, 45))
    label(d, (10, 8), "转描（程序模拟）", size=19)
    label(d, (10, 282), "灰色实拍剪影 → 红色描摹线条逐帧贴合", size=14)
    return img

def main():
    os.makedirs(OUT, exist_ok=True)
    frames = [frame(i) for i in range(N)]
    frames[0].save(os.path.join(OUT, "rotoscoping.gif"), save_all=True,
                   append_images=frames[1:], duration=int(1000 / FPS), loop=0, optimize=True)
    with tempfile.TemporaryDirectory() as td:
        for i, f in enumerate(frames):
            f.save(os.path.join(td, f"{i:04d}.png"))
        subprocess.run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", os.path.join(td, "%04d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "24",
                        os.path.join(OUT, "rotoscoping.mp4")], check=True, capture_output=True)
    print("done", N, "frames")

if __name__ == "__main__":
    main()
