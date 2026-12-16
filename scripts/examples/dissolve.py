#!/usr/bin/env python3
"""叠化 Dissolve 示例：场景 A 透明度渐降、场景 B 渐升，中间叠影共存。
Python PIL 逐帧绘制，输出 MP4 (480x320, 24fps) + GIF (360x240, 12fps)。
运行：python3 dissolve.py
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
    """白天公园：太阳、山丘、树、小屋。"""
    img = gradient((110, 190, 240), (215, 240, 250))
    d = ImageDraw.Draw(img)
    d.ellipse([52, 58, 122, 128], fill=(255, 205, 60), outline=(245, 170, 40), width=4)
    for cx, cy in [(300, 78), (372, 104)]:
        for dx, dy, r in [(-34, 6, 24), (0, -8, 32), (36, 6, 24)]:
            d.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r], fill=(255, 255, 255))
    d.polygon([(0, 320), (0, 238), (170, 196), (340, 244), (480, 214), (480, 320)], fill=(120, 195, 110))
    d.polygon([(0, 320), (0, 276), (220, 240), (480, 282), (480, 320)], fill=(82, 168, 86))
    # 小屋
    d.rectangle([86, 214, 196, 288], fill=(250, 238, 214), outline=(150, 105, 70), width=3)
    d.polygon([(72, 216), (141, 168), (210, 216)], fill=(205, 84, 62), outline=(150, 60, 45))
    d.rectangle([126, 242, 156, 288], fill=(140, 92, 58))
    d.rectangle([98, 230, 118, 250], fill=(170, 220, 245), outline=(150, 105, 70), width=2)
    d.rectangle([164, 230, 184, 250], fill=(170, 220, 245), outline=(150, 105, 70), width=2)
    # 树
    d.rectangle([332, 226, 348, 292], fill=(120, 82, 52))
    for dx, dy, r in [(0, -52, 52), (-42, -18, 38), (42, -18, 38)]:
        d.ellipse([340 + dx - r, 226 + dy - r, 340 + dx + r, 226 + dy + r], fill=(58, 150, 74))
    badge(d, "A", (46, 140, 80))
    return img


def scene_b():
    """夜晚城市：月亮、星星、高楼灯火。"""
    img = gradient((24, 30, 72), (74, 62, 118))
    d = ImageDraw.Draw(img)
    for i in range(46):
        x = (i * 97 + 31) % W
        y = 52 + (i * 53) % 130
        r = 1 + (i % 3)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 244, 190))
    d.ellipse([58, 58, 128, 128], fill=(246, 240, 205))
    d.ellipse([88, 50, 142, 120], fill=(33, 39, 84))
    buildings = [(18, 168, 92, 320, (38, 44, 86)), (104, 128, 186, 320, (48, 52, 100)),
                 (198, 188, 272, 320, (34, 40, 80)), (284, 108, 372, 320, (54, 56, 108)),
                 (384, 158, 466, 320, (40, 46, 90))]
    for x0, y0, x1, y1, col in buildings:
        d.rectangle([x0, y0, x1, y1], fill=col)
        for wy in range(y0 + 16, y1 - 14, 26):
            for wx in range(x0 + 12, x1 - 14, 24):
                if (wx * 7 + wy * 13) % 5 in (0, 1, 3):
                    d.rectangle([wx, wy, wx + 11, wy + 14], fill=(255, 205, 92))
    d.rectangle([0, 306, W, H], fill=(22, 24, 52))
    badge(d, "B", (92, 72, 170))
    return img


def add_labels(img, phase):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle([10, 8, 252, 46], 10, fill=(18, 22, 34, 205))
    d.text((22, 27), "叠化 Dissolve", font=font(21), fill=(255, 255, 255), anchor="lm")
    tw = d.textlength(phase, font=font(18))
    x0 = (W - tw) / 2 - 16
    d.rounded_rectangle([x0, 280, W - x0, 312], 14, fill=(18, 22, 34, 205))
    d.text((W / 2, 296), phase, font=font(18), fill=(255, 255, 255), anchor="mm")
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def smooth(t):
    return t * t * (3 - 2 * t)


def build_frames():
    a, b = scene_a(), scene_b()
    frames = []
    total = int(4.0 * FPS)          # 停留 A 1.0s → 叠化 1.6s → 停留 B 1.4s
    for i in range(total):
        t = i / FPS
        if t < 1.0:
            alpha, phase = 0.0, "场景 A"
        elif t < 2.6:
            alpha = smooth((t - 1.0) / 1.6)
            phase = "A 渐隐 · B 渐显（叠影共存）"
        else:
            alpha, phase = 1.0, "场景 B"
        frame = Image.blend(a, b, alpha) if 0 < alpha < 1 else (a if alpha == 0 else b).copy()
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
    save(build_frames(), "dissolve")
