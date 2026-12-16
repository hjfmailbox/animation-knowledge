#!/usr/bin/env python3
"""赛璐璐上色示例：单个卡通人物，只有 2-3 阶硬边明暗色块+高光，无渐变。
阴影形状随挥手/浮动以阶梯方式跳变（不平滑过渡），强调硬边分阶。
PIL 逐帧绘制，输出 GIF + MP4 到 01-风格/examples/。"""
import math, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 480, 320, 12, 4.0
N = int(FPS * DUR)
ROOT = os.path.expanduser("~/workspace/animation-knowledge")
OUT = os.path.join(ROOT, "01-风格/examples")
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
def font(s): return ImageFont.truetype(FONT, s)

# 每种材质只用 2-3 个平涂色阶：亮面 / 暗面 /（高光）
SKIN, SKIN_SH = (250, 214, 178), (226, 164, 118)
HAIR, HAIR_SH, HAIR_HL = (92, 72, 118), (52, 40, 70), (196, 176, 235)
SHIRT, SHIRT_SH = (64, 150, 200), (42, 108, 156)
PANTS, PANTS_SH = (240, 170, 70), (208, 138, 48)
OUTLINE = (38, 34, 48)

def label(d, xy, text, size=15):
    f = font(size); x, y = xy
    bb = d.textbbox((0, 0), text, font=f)
    d.rounded_rectangle([x, y, x + bb[2] - bb[0] + 14, y + bb[3] - bb[1] + 10], 6, fill=(255, 255, 255, 225))
    d.text((x + 7, y + 3), text, font=f, fill=(35, 34, 48))

def frame(i):
    t = i / FPS
    img = Image.new("RGB", (W, H), (250, 240, 214))   # 平涂背景，无渐变
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 272, W, H], fill=(196, 222, 170))
    d.rectangle([0, 272, W, 280], fill=(170, 202, 146))
    # 光源指示（左上太阳，平涂）
    d.ellipse([26, 22, 72, 68], fill=(255, 205, 64), outline=OUTLINE, width=3)
    for a in range(0, 360, 45):
        x1, y1 = 49 + 30 * math.cos(math.radians(a)), 45 + 30 * math.sin(math.radians(a))
        x2, y2 = 49 + 40 * math.cos(math.radians(a)), 45 + 40 * math.sin(math.radians(a))
        d.line([x1, y1, x2, y2], fill=(255, 180, 50), width=4)
    label(d, (318, 10), "赛璐璐上色", size=19)
    label(d, (286, 282), "2–3 阶硬边色块 · 无渐变", size=14)

    cx = 240
    bob = round(math.sin(t * math.pi * 2) * 3)          # 阶梯量化浮动
    ground = 292
    # 阴影阶梯偏移：只取 3 个离散位置，硬边跳变而非平滑滑动
    sh_step = round(math.sin(t * math.pi * 2)) * 5
    # 腿（裤子两阶：左亮右暗，中间硬边分界）
    d.polygon([(cx - 34, 218 + bob), (cx - 2, 218 + bob), (cx - 6, ground), (cx - 38, ground)], fill=PANTS, outline=OUTLINE)
    d.polygon([(cx + 2, 218 + bob), (cx + 34, 218 + bob), (cx + 38, ground), (cx + 6, ground)], fill=PANTS_SH, outline=OUTLINE)
    d.ellipse([cx - 44, ground - 6, cx - 4, ground + 6], fill=(210, 80, 80), outline=OUTLINE, width=3)
    d.ellipse([cx + 4, ground - 6, cx + 44, ground + 6], fill=(176, 58, 58), outline=OUTLINE, width=3)
    # 左臂下垂（亮面+暗边），右臂挥手
    d.line([cx - 44, 158 + bob, cx - 66, 208 + bob], fill=SHIRT, width=24)
    d.line([cx - 52, 160 + bob, cx - 72, 206 + bob], fill=SHIRT_SH, width=9)
    d.ellipse([cx - 78, 200 + bob, cx - 54, 224 + bob], fill=SKIN, outline=OUTLINE, width=3)
    wave = round(math.sin(t * math.pi * 4) * 3) * 7     # 挥手角度阶梯化
    hand = (cx + 84 + wave, 104 + bob)
    d.line([cx + 44, 158 + bob, hand], fill=SHIRT, width=24)
    d.line([cx + 50, 166 + bob, hand[0] - 2, hand[1] + 8], fill=SHIRT_SH, width=9)
    d.ellipse([hand[0] - 13, hand[1] - 13, hand[0] + 13, hand[1] + 13], fill=SKIN, outline=OUTLINE, width=3)
    d.pieslice([hand[0] - 13, hand[1] - 13, hand[0] + 13, hand[1] + 13], 300, 90, fill=SKIN_SH)
    # 躯干衬衫：亮面底 + 右侧一整块硬边暗面 + 白色高光条
    d.rounded_rectangle([cx - 50, 142 + bob, cx + 50, 226 + bob], 18, fill=SHIRT, outline=OUTLINE, width=3)
    d.polygon([(cx + 8 + sh_step, 144 + bob), (cx + 48, 150 + bob), (cx + 48, 224 + bob),
               (cx + 16 + sh_step, 224 + bob), (cx + 22 + sh_step, 186 + bob)], fill=SHIRT_SH)
    d.polygon([(cx - 40, 152 + bob), (cx - 26, 150 + bob), (cx - 32, 196 + bob), (cx - 42, 196 + bob)], fill=(190, 228, 250))
    # 头：肤色亮面 + 右侧硬边暗面（一块，不渐变）
    hy = 92 + bob
    d.ellipse([cx - 46, hy - 48, cx + 46, hy + 48], fill=SKIN, outline=OUTLINE, width=3)
    d.pieslice([cx - 46, hy - 48, cx + 46, hy + 48], -62, 62, fill=SKIN_SH)
    d.arc([cx - 46, hy - 48, cx + 46, hy + 48], 0, 360, fill=OUTLINE, width=3)
    # 头发：暗面底 + 亮面块 + 一道高光带，三阶分明
    d.pieslice([cx - 48, hy - 56, cx + 48, hy + 30], 180, 360, fill=HAIR_SH, outline=OUTLINE, width=3)
    d.polygon([(cx - 48, hy - 14), (cx - 20, hy - 50), (cx + 6 + sh_step, hy - 52),
               (cx - 6 + sh_step, hy - 20), (cx - 30, hy - 12)], fill=HAIR)
    d.arc([cx - 36, hy - 52, cx + 26, hy + 2], 200, 295, fill=HAIR_HL, width=13)
    # 五官
    for ex in (cx - 20, cx + 14):
        d.ellipse([ex, hy - 6, ex + 9, hy + 8], fill=OUTLINE)
        d.ellipse([ex + 2, hy - 4, ex + 5, hy - 1], fill=(255, 255, 255))
    d.arc([cx - 14, hy + 8, cx + 16, hy + 34], 15, 150, fill=OUTLINE, width=4)
    d.ellipse([cx - 40, hy + 12, cx - 24, hy + 24], fill=(250, 170, 160))  # 腮红平涂块
    return img

def main():
    os.makedirs(OUT, exist_ok=True)
    frames = [frame(i) for i in range(N)]
    frames[0].save(os.path.join(OUT, "cel-shading.gif"), save_all=True,
                   append_images=frames[1:], duration=int(1000 / FPS), loop=0, optimize=True)
    with tempfile.TemporaryDirectory() as td:
        for i, f in enumerate(frames):
            f.save(os.path.join(td, f"{i:04d}.png"))
        subprocess.run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", os.path.join(td, "%04d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "24",
                        os.path.join(OUT, "cel-shading.mp4")], check=True, capture_output=True)
    print("done", N, "frames")

if __name__ == "__main__":
    main()
