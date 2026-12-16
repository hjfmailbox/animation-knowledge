#!/usr/bin/env python3
"""甩镜转场 Whip Pan 示例：场景 A 快速横甩成运动模糊条纹，甩停后是场景 B。
Python PIL 逐帧绘制，输出 MP4 (480x320, 24fps) + GIF (360x240, 12fps)。
运行：python3 whip-pan.py
"""
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 480, 320, 24
OUT = Path(__file__).resolve().parents[2] / "02-转场" / "examples"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"


def font(size, bold=True):
    return ImageFont.truetype(FONT_B if bold else FONT_R, size, index=2)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(top, bottom):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp(top, bottom, y / H))
    return img


def badge(d, letter, color):
    d.ellipse([414, 56, 462, 104], fill=color, outline=(255, 255, 255), width=3)
    d.text((438, 80), letter, font=font(28), fill=(255, 255, 255), anchor="mm")


def scene_a():
    """白天公园：一排树、草地、长椅。"""
    img = gradient((105, 185, 238), (220, 242, 248))
    d = ImageDraw.Draw(img)
    d.ellipse([36, 54, 100, 118], fill=(255, 205, 60), outline=(245, 170, 40), width=4)
    d.rectangle([0, 238, W, H], fill=(86, 172, 88))
    d.polygon([(0, 320), (190, 252), (300, 252), (480, 320)], fill=(232, 214, 168))
    for cx, s in [(78, 1.0), (196, 1.25), (330, 0.95), (432, 1.15)]:
        d.rectangle([cx - 7, 238 - 62 * s, cx + 7, 252], fill=(120, 82, 52))
        for dx, dy, r in [(0, -46, 46), (-38, -14, 34), (38, -14, 34)]:
            rr = r * s
            d.ellipse([cx + dx * s - rr, 196 + dy * s - rr, cx + dx * s + rr, 196 + dy * s + rr],
                      fill=(54, 148, 72))
    # 长椅
    d.rectangle([196, 262, 292, 272], fill=(150, 96, 58))
    d.rectangle([196, 246, 292, 254], fill=(170, 112, 66))
    d.rectangle([204, 272, 214, 292], fill=(90, 60, 40))
    d.rectangle([274, 272, 284, 292], fill=(90, 60, 40))
    badge(d, "A", (46, 140, 80))
    return img


def scene_b():
    """黄昏城市街道：高楼、店铺、路灯。"""
    img = gradient((250, 150, 84), (252, 206, 140))
    d = ImageDraw.Draw(img)
    d.ellipse([352, 62, 424, 134], fill=(255, 226, 150), outline=(248, 176, 84), width=4)
    buildings = [(8, 96, 104, 268, (146, 84, 96)), (116, 64, 222, 268, (116, 76, 104)),
                 (234, 118, 330, 268, (162, 96, 92)), (342, 82, 470, 268, (128, 82, 110))]
    for x0, y0, x1, y1, col in buildings:
        d.rectangle([x0, y0, x1, y1], fill=col)
        for wy in range(y0 + 14, y1 - 34, 28):
            for wx in range(x0 + 12, x1 - 16, 26):
                lit = (wx * 5 + wy * 11) % 4 in (0, 2)
                d.rectangle([wx, wy, wx + 13, wy + 16],
                            fill=(255, 214, 120) if lit else (96, 66, 88))
    for x0, x1, col in [(8, 104, (214, 92, 70)), (116, 222, (70, 140, 160)),
                        (234, 330, (232, 168, 64)), (342, 470, (96, 160, 110))]:
        d.polygon([(x0 - 2, 268), (x0 + 10, 240), (x1 - 10, 240), (x1 + 2, 268)], fill=col)
        d.rectangle([x0 + 14, 268, x1 - 14, 292], fill=(255, 238, 200), outline=(120, 84, 70), width=2)
    d.rectangle([0, 292, W, H], fill=(92, 78, 88))
    for x in range(30, W, 90):
        d.rectangle([x, 304, x + 42, 310], fill=(250, 240, 210))
    badge(d, "B", (196, 92, 52))
    return img


def add_labels(img, phase):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle([10, 8, 300, 46], 10, fill=(18, 22, 34, 205))
    d.text((22, 27), "甩镜转场 Whip Pan", font=font(21), fill=(255, 255, 255), anchor="lm")
    tw = d.textlength(phase, font=font(18))
    x0 = (W - tw) / 2 - 16
    d.rounded_rectangle([x0, 280, W - x0, 312], 14, fill=(18, 22, 34, 205))
    d.text((W / 2, 296), phase, font=font(18), fill=(255, 255, 255), anchor="mm")
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def whip_frame(a, b, p):
    """p: 0→1。两景横向拼接快速横移，速度峰值处做强水平运动模糊+条纹。"""
    pe = p * p * (3 - 2 * p)              # 起步加速、甩停减速
    offset = int(pe * W)
    canvas = Image.new("RGB", (W, H))
    canvas.paste(a, (-offset, 0))
    canvas.paste(b, (W - offset, 0))
    speed = math.sin(math.pi * p)          # 0→1→0
    if speed > 0.04:
        small_w = max(14, int(W / (1 + 22 * speed)))
        canvas = canvas.resize((small_w, H), Image.BILINEAR).resize((W, H), Image.BILINEAR)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for i in range(26):
            y = 56 + (i * 47) % 240
            x = (i * 131) % W
            length = int((90 + (i % 5) * 55) * speed)
            alpha = int(120 * speed)
            col = (255, 255, 255, alpha) if i % 3 else (255, 214, 150, alpha)
            d.line([(x - length, y), (x, y)], fill=col, width=3)
        canvas = Image.alpha_composite(canvas.convert("RGBA"), ov).convert("RGB")
    return canvas


def build_frames():
    a, b = scene_a(), scene_b()
    frames = []
    total = int(3.5 * FPS)          # 停留 A 1.0s → 横甩 0.75s → 停留 B 1.75s
    for i in range(total):
        t = i / FPS
        if t < 1.0:
            frame, phase = a.copy(), "场景 A"
        elif t < 1.75:
            frame = whip_frame(a, b, (t - 1.0) / 0.75)
            phase = "快速横甩 → 运动模糊条纹"
        else:
            frame, phase = b.copy(), "甩停：场景 B"
        frames.append(add_labels(frame, phase))
    return frames


def save(frames, name):
    OUT.mkdir(parents=True, exist_ok=True)
    mp4 = OUT / f"{name}.mp4"
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
         "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", str(mp4)],
        stdin=subprocess.PIPE)
    for f in frames:
        proc.stdin.write(f.tobytes())
    proc.stdin.close()
    proc.wait()
    gif_frames = [f.resize((360, 240), Image.LANCZOS).quantize(colors=128)
                  for f in frames[::2]]
    gif = OUT / f"{name}.gif"
    gif_frames[0].save(gif, save_all=True, append_images=gif_frames[1:],
                       duration=83, loop=0, optimize=True)
    print(mp4, mp4.stat().st_size)
    print(gif, gif.stat().st_size)


if __name__ == "__main__":
    save(build_frames(), "whip-pan")
