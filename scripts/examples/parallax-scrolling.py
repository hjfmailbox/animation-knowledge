#!/usr/bin/env python3
"""视差滚动示例：远山/中景树/近景地面三层以不同速度横移，人物居中行走。
PIL 逐帧绘制，输出 GIF + MP4 到 01-风格/examples/。"""
import math, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 480, 320, 12, 4.0
N = int(FPS * DUR)
ROOT = os.path.expanduser("~/workspace/animation-knowledge")
OUT = os.path.join(ROOT, "01-风格/examples")
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
def font(s): return ImageFont.truetype(FONT, s)

def label(d, xy, text, fill=(30, 40, 60), bg=(255, 255, 255, 210), size=15):
    f = font(size); x, y = xy
    bb = d.textbbox((0, 0), text, font=f)
    d.rounded_rectangle([x, y, x + bb[2] - bb[0] + 14, y + bb[3] - bb[1] + 10], 6, fill=bg)
    d.text((x + 7, y + 3), text, font=f, fill=fill)

def frame(i):
    t = i / FPS
    img = Image.new("RGB", (W, H), (174, 216, 240))
    d = ImageDraw.Draw(img, "RGBA")
    # 太阳与云（最远，几乎不动）
    d.ellipse([398, 26, 442, 70], fill=(255, 222, 89))
    for cx in range(-60, W + 120, 170):
        x = cx - (t * 8) % 170
        d.ellipse([x, 34, x + 64, 58], fill=(255, 255, 255, 220))
        d.ellipse([x + 18, 24, x + 52, 52], fill=(255, 255, 255, 220))
    # 远山层：30px/s，图案周期 120px（4s 位移 120px，无缝循环）
    off = (t * 30) % 120
    for bx in range(-120, W + 120, 120):
        x = bx - off
        d.polygon([(x, 205), (x + 60, 105), (x + 120, 205)], fill=(122, 158, 196))
        d.polygon([(x + 44, 132), (x + 60, 105), (x + 76, 132), (x + 66, 124), (x + 58, 134), (x + 50, 124)], fill=(240, 248, 255))
    d.rectangle([0, 200, W, 232], fill=(140, 175, 205))
    # 中景树层：80px/s，周期 80px
    off = (t * 80) % 80
    d.rectangle([0, 228, W, 262], fill=(106, 176, 110))
    for bx in range(-80, W + 80, 80):
        x = bx - off + 40
        d.rectangle([x - 4, 205, x + 4, 240], fill=(110, 76, 48))
        d.ellipse([x - 26, 158, x + 26, 212], fill=(58, 140, 74))
        d.ellipse([x - 16, 146, x + 16, 188], fill=(74, 160, 88))
    # 近景地面层：180px/s，周期 60px（草丛+石块快速掠过）
    off = (t * 180) % 60
    d.rectangle([0, 258, W, H], fill=(84, 150, 80))
    d.rectangle([0, 258, W, 266], fill=(70, 132, 68))
    for bx in range(-60, W + 60, 60):
        x = bx - off
        for k in range(5):
            gx = x + 6 + k * 5
            d.line([gx, 306, gx - 4, 286], fill=(46, 110, 52), width=3)
        d.ellipse([x + 36, 296, x + 54, 308], fill=(150, 150, 145))
        d.rectangle([x, 312, x + 26, 318], fill=(70, 132, 68))
    # 居中人物原地行走（步态摆动+上下浮动）
    cx, ground = 240, 302
    bob = abs(math.sin(t * math.pi * 4)) * 5
    hip = (cx, ground - 68 - bob); sh = (cx, ground - 116 - bob)
    sw = math.sin(t * math.pi * 4) * 30
    for sgn, ph, col in ((1, sw, (44, 56, 104)), (-1, -sw, (86, 100, 150))):
        knee = (cx + ph * 0.55, ground - 36 - bob)
        foot = (cx + ph, ground - max(0, math.sin(t * math.pi * 4 + (0 if sgn > 0 else math.pi))) * 12)
        d.line([hip, knee, foot], fill=col, width=13, joint="curve")
        d.ellipse([foot[0] - 6, foot[1] - 5, foot[0] + 13, foot[1] + 5], fill=(36, 36, 44))
    d.line([hip, sh], fill=(216, 84, 74), width=20)
    for ph, col in ((-sw, (186, 64, 56)), (sw, (216, 84, 74))):
        hand = (cx + ph * 0.85, ground - 66 - bob)
        d.line([sh, (cx + ph * 0.4, ground - 92 - bob), hand], fill=col, width=11, joint="curve")
        d.ellipse([hand[0] - 6, hand[1] - 6, hand[0] + 6, hand[1] + 6], fill=(246, 205, 168))
    d.ellipse([cx - 19, sh[1] - 42, cx + 19, sh[1] - 4], fill=(246, 205, 168))
    d.pieslice([cx - 19, sh[1] - 45, cx + 19, sh[1] - 7], 180, 360, fill=(58, 44, 36))
    d.ellipse([cx + 6, sh[1] - 24, cx + 11, sh[1] - 19], fill=(30, 30, 30))
    # 层速度标注
    label(d, (10, 8), "视差滚动", size=19)
    label(d, (10, 118), "远山 · 慢", size=13)
    label(d, (10, 178), "中景树 · 中", size=13)
    label(d, (10, 268), "近景地面 · 快", size=13)
    return img

def main():
    os.makedirs(OUT, exist_ok=True)
    frames = [frame(i) for i in range(N)]
    frames[0].save(os.path.join(OUT, "parallax-scrolling.gif"), save_all=True,
                   append_images=frames[1:], duration=int(1000 / FPS), loop=0, optimize=True)
    with tempfile.TemporaryDirectory() as td:
        for i, f in enumerate(frames):
            f.save(os.path.join(td, f"{i:04d}.png"))
        subprocess.run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", os.path.join(td, "%04d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "24",
                        os.path.join(OUT, "parallax-scrolling.mp4")], check=True, capture_output=True)
    print("done", N, "frames")

if __name__ == "__main__":
    main()
