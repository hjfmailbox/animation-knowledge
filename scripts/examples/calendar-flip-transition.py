#!/usr/bin/env python3
"""日历/时钟翻页转场 Calendar Flip Transition 示例：
日历页逐年翻动（2014→2017），翻页完成时背景景物与时间已推进。
Python PIL 逐帧绘制，输出 MP4 (480x320, 24fps) + GIF (360x240, 12fps)。
运行：python3 calendar-flip-transition.py
"""
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 480, 320, 24
OUT = Path(__file__).resolve().parents[2] / "02-转场" / "examples"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
YEARS = [2014, 2015, 2016, 2017]
ACCENTS = [(214, 72, 62), (62, 132, 196), (58, 160, 96), (150, 92, 190)]
# 背景随年份推进：天空色、太阳位置、树高、楼高
STAGES = [
    ((120, 196, 242), (224, 244, 250), 392, 0.62, 46),
    ((104, 182, 238), (216, 240, 246), 408, 0.82, 86),
    ((96, 168, 232), (252, 232, 196), 424, 1.0, 126),
    ((86, 140, 220), (252, 214, 170), 438, 1.16, 164),
]
PAGE = (58, 66, 250, 290)   # 日历页区域


def font(size, bold=True):
    return ImageFont.truetype(FONT_B if bold else FONT_R, size, index=2)


def lerp(a, b, t):
    if isinstance(a, tuple):
        return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
    return a + (b - a) * t


def background(stage):
    """stage 为浮点：翻页过程中在相邻年份的背景之间插值。"""
    i = min(int(stage), len(STAGES) - 2)
    t = max(0.0, min(1.0, stage - i)) if stage < len(STAGES) - 1 else 1.0
    if stage >= len(STAGES) - 1:
        i, t = len(STAGES) - 2, 1.0
    s0, s1 = STAGES[i], STAGES[i + 1]
    top, bottom = lerp(s0[0], s1[0], t), lerp(s0[1], s1[1], t)
    sun_x, tree_s, bld_h = lerp(s0[2], s1[2], t), lerp(s0[3], s1[3], t), lerp(s0[4], s1[4], t)
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp(top, bottom, y / H))
    d.ellipse([sun_x - 30, 58, sun_x + 30, 118], fill=(255, 210, 72),
              outline=(246, 176, 48), width=4)
    # 远楼（逐年长高）
    bx0, bx1, ground = 356, 452, 292
    d.rectangle([bx0, ground - bld_h, bx1, ground], fill=(128, 142, 178),
                outline=(92, 106, 144), width=3)
    wy = ground - bld_h + 14
    while wy < ground - 18:
        for wx in range(bx0 + 12, bx1 - 16, 26):
            d.rectangle([wx, wy, wx + 13, wy + 15], fill=(255, 226, 150))
        wy += 28
    d.rectangle([0, 292, W, H], fill=(92, 170, 92))
    # 树（逐年长大），在日历与高楼之间
    tx, ty = 306, 292
    d.rectangle([tx - 6, ty - 58 * tree_s, tx + 6, ty], fill=(120, 82, 52))
    for dx, dy, r in [(0, -52, 44), (-34, -20, 30), (34, -20, 30)]:
        rr = r * tree_s
        cy = ty - 58 * tree_s + dy * tree_s
        d.ellipse([tx + dx * tree_s - rr, cy - rr, tx + dx * tree_s + rr, cy + rr],
                  fill=(56, 150, 74))
    return img


def calendar_page(year, accent):
    x0, y0, x1, y1 = PAGE
    page = Image.new("RGB", (x1 - x0, y1 - y0), (255, 252, 244))
    d = ImageDraw.Draw(page)
    pw, ph = page.size
    d.rectangle([0, 0, pw, 46], fill=accent)
    d.text((pw / 2, 23), "日 历", font=font(22), fill=(255, 255, 255), anchor="mm")
    d.text((pw / 2, 92), str(year), font=font(54), fill=(40, 44, 60), anchor="mm")
    d.text((pw / 2, 130), "年", font=font(20, bold=False), fill=(120, 124, 140), anchor="mm")
    # 月历格子
    for row in range(4):
        for col in range(7):
            cx, cy = 24 + col * 24, 158 + row * 17
            if row == 1 and col == 3:
                d.ellipse([cx - 9, cy - 8, cx + 9, cy + 8], outline=accent, width=3)
            d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3],
                      fill=accent if (row * 7 + col) % 9 == 0 else (176, 180, 192))
    d.rectangle([0, 0, pw - 1, ph - 1], outline=(150, 146, 138), width=3)
    return page


def draw_calendar(img, stage):
    """stage 浮点：整数=停留该年，小数部分=正在翻向下一页。"""
    x0, y0, x1, y1 = PAGE
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0 + 6, y0 + 8, x1 + 6, y1 + 8], 6, fill=(40, 50, 70))
    idx = min(int(stage), len(YEARS) - 1)
    frac = stage - idx
    if frac <= 0.001 or idx >= len(YEARS) - 1:
        img.paste(calendar_page(YEARS[idx], ACCENTS[idx]), (x0, y0))
    else:
        # 新页已在下面
        img.paste(calendar_page(YEARS[idx + 1], ACCENTS[idx + 1]), (x0, y0))
        # 旧页绕顶部装订边上翻：高度按 cos 透视压缩，底边上移
        old = calendar_page(YEARS[idx], ACCENTS[idx])
        factor = max(0.03, math.cos(frac * math.pi / 2))
        new_h = max(6, int(old.height * factor))
        squashed = old.resize((old.width, new_h), Image.BILINEAR)
        # 翻起的页受光变亮 + 底边卷曲阴影
        bright = Image.blend(squashed, Image.new("RGB", squashed.size, (255, 255, 255)),
                             0.35 * math.sin(frac * math.pi))
        d.rectangle([x0 + 4, y0 + new_h, x1 - 2, y0 + new_h + 7], fill=(150, 152, 168))
        img.paste(bright, (x0, y0))
        d = ImageDraw.Draw(img)
        d.line([(x0, y0 + new_h), (x1, y0 + new_h)], fill=(120, 116, 108), width=4)
        d.arc([x0 + 8, y0 + new_h - 16, x1 - 8, y0 + new_h + 16], 0, 180,
              fill=(170, 164, 152), width=3)
    # 螺旋装订环（铰链，始终固定）
    d = ImageDraw.Draw(img)
    for cx in range(x0 + 22, x1 - 10, 32):
        d.ellipse([cx - 7, y0 - 10, cx + 7, y0 + 8], outline=(90, 94, 108), width=4)
    return img


def add_labels(img, phase):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle([10, 8, 356, 46], 10, fill=(18, 22, 34, 205))
    d.text((22, 27), "日历翻页转场 Calendar Flip", font=font(20),
           fill=(255, 255, 255), anchor="lm")
    tw = d.textlength(phase, font=font(18))
    x0 = (W - tw) / 2 - 16
    d.rounded_rectangle([x0, 280, W - x0, 312], 14, fill=(18, 22, 34, 205))
    d.text((W / 2, 296), phase, font=font(18), fill=(255, 255, 255), anchor="mm")
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def build_frames():
    # 时间轴：停留0.8 → 翻页0.6 → 停留0.6 → 翻页0.6 → 停留0.6 → 翻页0.6 → 停留1.0（共4.8s）
    segments = [(0.8, 0, 0), (0.6, 0, 1), (0.6, 1, 1), (0.6, 1, 2),
                (0.6, 2, 2), (0.6, 2, 3), (1.0, 3, 3)]
    frames = []
    total_dur = sum(d for d, _, _ in segments)
    for i in range(round(total_dur * FPS)):
        t = i / FPS
        acc = 0.0
        for dur, s_from, s_to in segments:
            if t < acc + dur or (s_from, s_to) == (segments[-1][1], segments[-1][2]):
                p = max(0.0, min(1.0, (t - acc) / dur))
                break
            acc += dur
        stage = s_from + (s_to - s_from) * (p * p * (3 - 2 * p))
        if s_from == s_to:
            phase = f"{YEARS[s_from]} 年"
        else:
            phase = f"翻页：{YEARS[s_from]} → {YEARS[s_to]}，时间推进"
        frame = draw_calendar(background(stage), stage)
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
    save(build_frames(), "calendar-flip-transition")
