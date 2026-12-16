#!/usr/bin/env python3
"""定格动画示例（程序模拟，非实拍）：黏土感小人+积木逐帧微移，
8fps 抽帧感、帧间停顿、每帧轻微抖动与不规则边缘，模拟实物逐帧挪动。
PIL 逐帧绘制，输出 GIF + MP4 到 01-风格/examples/。"""
import math, os, random, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 480, 320, 8, 4.0   # 8fps = 定格的低帧率抽帧感
N = int(FPS * DUR)                    # 32 个姿势
ROOT = os.path.expanduser("~/workspace/animation-knowledge")
OUT = os.path.join(ROOT, "01-风格/examples")
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
def font(s): return ImageFont.truetype(FONT, s)

def label(d, xy, text, size=15):
    f = font(size); x, y = xy
    bb = d.textbbox((0, 0), text, font=f)
    d.rounded_rectangle([x, y, x + bb[2] - bb[0] + 14, y + bb[3] - bb[1] + 10], 6, fill=(255, 255, 255, 215))
    d.text((x + 7, y + 3), text, font=f, fill=(40, 36, 30))

def clay_blob(d, cx, cy, rx, ry, color, rng):
    """边缘带随机凸凹的黏土团块 + 指纹斑点。"""
    pts = []
    for a in range(0, 360, 15):
        r = 1 + rng.uniform(-0.06, 0.06)
        pts.append((cx + rx * r * math.cos(math.radians(a)), cy + ry * r * math.sin(math.radians(a))))
    d.polygon(pts, fill=color)
    for _ in range(14):
        px, py = cx + rng.uniform(-rx, rx) * 0.7, cy + rng.uniform(-ry, ry) * 0.7
        d.ellipse([px - 2, py - 1.5, px + 2, py + 1.5], fill=tuple(max(0, c - 22) for c in color))

def clay_block(d, x, y, s, color, rng, tilt=0):
    pts = [(x + rng.uniform(-2, 2), y + rng.uniform(-2, 2)),
           (x + s + rng.uniform(-2, 2), y + tilt + rng.uniform(-2, 2)),
           (x + s + rng.uniform(-2, 2), y + s + tilt + rng.uniform(-2, 2)),
           (x + rng.uniform(-2, 2), y + s + rng.uniform(-2, 2))]
    d.polygon(pts, fill=color)
    for _ in range(10):
        px, py = x + rng.uniform(4, s - 4), y + rng.uniform(4, s - 4)
        d.ellipse([px - 2, py - 1.5, px + 2, py + 1.5], fill=tuple(max(0, c - 24) for c in color))

def frame(i):
    rng = random.Random(1000 + i)          # 每帧独立抖动（实物被手碰过的痕迹）
    jx, jy = rng.uniform(-1.6, 1.6), rng.uniform(-1.2, 1.2)
    img = Image.new("RGB", (W, H), (238, 226, 204))   # 桌面布景
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 0, W, 216], fill=(214, 196, 168)) # 背景板
    d.rectangle([0, 216, W, H], fill=(176, 140, 102)) # 桌面
    d.line([0, 216, W, 216], fill=(150, 116, 82), width=3)
    for _ in range(60):  # 桌面颗粒
        px, py = rng.uniform(0, W), rng.uniform(220, H)
        d.ellipse([px, py, px + 3, py + 2], fill=(160, 126, 90))
    # 积木：底座两块静止，第三块被小人逐帧搬上塔顶（前半程跟随小人手，后半程落位）
    clay_block(d, 356, 216 - 44, 44, (84, 140, 200), rng)
    clay_block(d, 356, 216 - 88, 44, (240, 180, 60), rng)
    prog = i / (N - 1)
    # 小人从左走到积木塔旁（逐帧挪动，无补间）
    cx = 70 + prog * 215 + jx
    ground = 216
    step = i % 2                            # 双脚交替的定格步态
    bob = -3 if step else 0
    # 搬运的积木：举在头顶前方，末段放上塔顶
    if prog < 0.82:
        bx, by = cx + 26, ground - 118 + bob + jy
    else:
        k = (prog - 0.82) / 0.18
        bx = (cx + 26) * (1 - k) + 356 * k
        by = (ground - 118) * (1 - k) + (216 - 132) * k
    clay_block(d, bx, by, 40, (214, 84, 74), rng, tilt=rng.uniform(-3, 3))
    # 黏土小人：团块身体/头/四肢，边缘每帧微变
    leg_swing = 12 if step else -12
    clay_blob(d, cx - 10 + leg_swing * 0.4, ground - 8, 13, 8, (70, 90, 160), rng)   # 脚
    clay_blob(d, cx + 10 - leg_swing * 0.4, ground - 8, 13, 8, (70, 90, 160), rng)
    clay_blob(d, cx, ground - 46 + bob + jy, 24, 34, (240, 130, 60), rng)            # 身体
    # 手臂上举托积木
    d.line([cx + 14, ground - 62 + bob, bx + 8, by + 38], fill=(240, 130, 60), width=13)
    d.line([cx - 14, ground - 62 + bob, cx - 30, ground - 34 + bob], fill=(240, 130, 60), width=13)
    clay_blob(d, cx + jx, ground - 96 + bob + jy, 21, 21, (246, 205, 168), rng)      # 头
    clay_blob(d, cx + jx, ground - 112 + bob + jy, 20, 10, (90, 60, 40), rng)        # 头发
    d.ellipse([cx + 4, ground - 100 + bob, cx + 9, ground - 94 + bob], fill=(35, 30, 28))
    d.arc([cx + 2, ground - 94 + bob, cx + 16, ground - 82 + bob], 15, 95, fill=(150, 80, 60), width=3)
    label(d, (10, 8), "定格动画（程序模拟）", size=19)
    label(d, (10, 282), "实物逐帧挪动 · 8fps 停顿跳变", size=14)
    label(d, (396, 8), f"帧 {i + 1}/{N}", size=14)
    return img

def main():
    os.makedirs(OUT, exist_ok=True)
    frames = [frame(i) for i in range(N)]
    frames[0].save(os.path.join(OUT, "stop-motion.gif"), save_all=True,
                   append_images=frames[1:], duration=int(1000 / FPS), loop=0, optimize=True)
    with tempfile.TemporaryDirectory() as td:
        for i, f in enumerate(frames):
            f.save(os.path.join(td, f"{i:04d}.png"))
        # MP4 24fps 容器，每姿势定格 3 帧，保留停顿感
        subprocess.run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", os.path.join(td, "%04d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "24",
                        os.path.join(OUT, "stop-motion.mp4")], check=True, capture_output=True)
    print("done", N, "poses")

if __name__ == "__main__":
    main()
