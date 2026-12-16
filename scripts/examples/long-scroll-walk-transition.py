#!/usr/bin/env python3
"""长卷行走转场 Long-scroll Walk Transition 示例：
人物侧面行走位置基本固定，背景长卷持续横移，景物由校园渐变为城市，人物不停步。
Python PIL 逐帧绘制，输出 MP4 (480x320, 24fps) + GIF (360x240, 12fps)。
运行：python3 long-scroll-walk-transition.py
"""
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 480, 320, 24
OUT = Path(__file__).resolve().parents[2] / "02-转场" / "examples"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
GROUND = 284
CX = 188            # 人物横向位置基本固定


def font(size, bold=True):
    return ImageFont.truetype(FONT_B if bold else FONT_R, size, index=2)


def lerp(a, b, t):
    if isinstance(a, tuple):
        return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
    return a + (b - a) * t


def tree(d, x, s=1.0):
    d.rectangle([x - 6, GROUND - 56 * s, x + 6, GROUND], fill=(120, 82, 52))
    for dx, dy, r in [(0, -50, 44), (-34, -18, 30), (34, -18, 30)]:
        rr = r * s
        cy = GROUND - 56 * s + dy * s
        d.ellipse([x + dx * s - rr, cy - rr, x + dx * s + rr, cy + rr], fill=(56, 150, 74))


def lamp(d, x):
    d.line([(x, GROUND), (x, GROUND - 104)], fill=(70, 74, 92), width=6)
    d.line([(x, GROUND - 104), (x + 26, GROUND - 104)], fill=(70, 74, 92), width=6)
    d.ellipse([x + 16, GROUND - 114, x + 38, GROUND - 94], fill=(255, 222, 140),
              outline=(200, 160, 80), width=2)


def school(d, x):
    d.rectangle([x, GROUND - 152, x + 190, GROUND], fill=(246, 232, 204),
                outline=(168, 138, 104), width=3)
    d.polygon([(x - 12, GROUND - 152), (x + 95, GROUND - 200), (x + 202, GROUND - 152)],
              fill=(198, 88, 66), outline=(150, 62, 46))
    for wy in (GROUND - 128, GROUND - 84, GROUND - 40):
        for wx in range(x + 18, x + 168, 38):
            d.rectangle([wx, wy, wx + 22, wy + 24], fill=(168, 216, 242),
                        outline=(168, 138, 104), width=2)
    d.rectangle([x + 62, GROUND - 178, x + 128, GROUND - 150], fill=(255, 252, 240),
                outline=(168, 138, 104), width=2)
    d.text((x + 95, GROUND - 164), "学校", font=font(20), fill=(150, 62, 46), anchor="mm")


def gate(d, x):
    for px in (x, x + 104):
        d.rectangle([px, GROUND - 132, px + 16, GROUND], fill=(176, 96, 76),
                    outline=(140, 70, 54), width=2)
    d.rectangle([x - 8, GROUND - 160, x + 128, GROUND - 130], fill=(198, 88, 66),
                outline=(140, 70, 54), width=2)
    d.text((x + 60, GROUND - 145), "校园", font=font(20), fill=(255, 246, 226), anchor="mm")


def shop(d, x):
    d.rectangle([x, GROUND - 104, x + 132, GROUND], fill=(250, 238, 216),
                outline=(160, 128, 96), width=3)
    d.polygon([(x - 6, GROUND - 78), (x + 12, GROUND - 104), (x + 120, GROUND - 104),
               (x + 138, GROUND - 78)], fill=(66, 148, 168))
    d.rectangle([x + 16, GROUND - 66, x + 116, GROUND - 8], fill=(196, 230, 240),
                outline=(160, 128, 96), width=2)
    d.text((x + 66, GROUND - 92), "商店", font=font(18), fill=(255, 255, 255), anchor="mm")


def tower(d, x, hgt, col):
    d.rectangle([x, GROUND - hgt, x + 118, GROUND], fill=col, outline=(70, 72, 100), width=3)
    wy = GROUND - hgt + 16
    while wy < GROUND - 22:
        for wx in range(x + 14, x + 100, 28):
            lit = (wx * 3 + wy * 7) % 4 in (0, 1)
            d.rectangle([wx, wy, wx + 15, wy + 17],
                        fill=(255, 216, 130) if lit else (120, 130, 168))
        wy += 30


def traffic_light(d, x):
    d.line([(x, GROUND), (x, GROUND - 116)], fill=(60, 64, 80), width=6)
    d.rounded_rectangle([x - 13, GROUND - 162, x + 13, GROUND - 108], 6, fill=(44, 48, 64))
    for i, col in enumerate([(232, 76, 64), (250, 196, 72), (84, 200, 110)]):
        cy = GROUND - 148 + i * 17
        d.ellipse([x - 6, cy - 6, x + 6, cy + 6], fill=col)


# 长卷景物表：(世界坐标 x, 类型) —— 左端校园，右端城市
ELEMENTS = [(30, "tree"), (120, "school"), (392, "gate"), (560, "tree"),
            (640, "shop"), (820, "tree"), (900, "tower1"), (1046, "traffic"),
            (1100, "tower2"), (1250, "lamp"), (1300, "tower3"), (1450, "lamp")]


def background(offset, p):
    sky_top = lerp((108, 188, 240), (96, 92, 168), p)
    sky_bot = lerp((222, 244, 248), (250, 196, 150), p)
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp(sky_top, sky_bot, y / H))
    # 太阳随长卷缓移（远景视差）
    sun_x = 404 - offset * 0.08
    d.ellipse([sun_x - 28, 56, sun_x + 28, 112],
              fill=lerp((255, 208, 72), (255, 164, 92), p),
              outline=(246, 176, 48), width=4)
    # 远景层（慢速视差）：山丘渐变为楼群剪影
    far_col = lerp((150, 204, 160), (110, 104, 156), p)
    far_off = offset * 0.35
    for i in range(8):
        bx = i * 150 - (far_off % 150) - 60
        bh = 70 + (i * 37) % 80
        if p < 0.5:
            d.ellipse([bx - 90, GROUND - bh, bx + 90, GROUND + 40], fill=far_col)
        else:
            d.rectangle([bx - 46, GROUND - bh - 30, bx + 46, GROUND], fill=far_col)
    # 地面：草地渐变为城市路面
    d.rectangle([0, GROUND, W, H], fill=lerp((92, 172, 92), (96, 96, 112), p))
    d.line([(0, GROUND), (W, GROUND)], fill=lerp((70, 148, 74), (210, 210, 220), p), width=4)
    if p > 0.45:    # 路面虚线随长卷移动
        dash_off = int(offset) % 84
        for x in range(-dash_off, W, 84):
            d.rectangle([x, GROUND + 20, x + 44, GROUND + 26], fill=(248, 240, 214))
    # 近景长卷景物
    for wx, kind in ELEMENTS:
        x = int(wx - offset)
        if x < -240 or x > W + 60:
            continue
        if kind == "tree":
            tree(d, x)
        elif kind == "school":
            school(d, x)
        elif kind == "gate":
            gate(d, x)
        elif kind == "shop":
            shop(d, x)
        elif kind == "tower1":
            tower(d, x, 196, (118, 126, 170))
        elif kind == "tower2":
            tower(d, x, 228, (100, 104, 152))
        elif kind == "tower3":
            tower(d, x, 178, (132, 122, 172))
        elif kind == "traffic":
            traffic_light(d, x)
        elif kind == "lamp":
            lamp(d, x)
    return img


def draw_walker(d, t):
    """侧面行走人物：位置固定，靠步态+背景横移读出行走。"""
    phase = 2 * math.pi * t / 0.78
    bob = 2.5 * abs(math.sin(phase))
    hip = (CX, 216 - bob)
    shoulder = (CX + 5, 164 - bob)
    # 接触影
    d.ellipse([CX - 46, GROUND + 2, CX + 50, GROUND + 14], fill=(40, 60, 50))
    legs = []
    for side, ph in enumerate([phase, phase + math.pi]):
        swing = math.sin(ph)
        foot_x = CX + 36 * swing
        foot_y = GROUND - max(0.0, 16 * math.sin(ph + 0.9)) if swing > -0.2 else GROUND
        knee = ((hip[0] + foot_x) / 2 + 12, (hip[1] + foot_y) / 2)
        legs.append((knee, (foot_x, foot_y)))
    # 远侧肢体先画（颜色略暗）
    for idx, (knee, foot) in enumerate(legs):
        col = (62, 72, 110) if idx == 1 else (84, 96, 140)
        d.line([hip, knee], fill=col, width=15)
        d.line([knee, foot], fill=col, width=12)
        d.line([(foot[0] - 6, foot[1] - 2), (foot[0] + 16, foot[1] - 2)],
               fill=(52, 48, 58), width=8)
    # 躯干：蓝白格子衫
    d.polygon([(shoulder[0] - 17, shoulder[1] - 4), (shoulder[0] + 19, shoulder[1] - 2),
               (hip[0] + 16, hip[1] + 8), (hip[0] - 16, hip[1] + 8)],
              fill=(92, 140, 205), outline=(62, 100, 160))
    for gx in range(-12, 18, 10):
        d.line([(shoulder[0] + gx, shoulder[1]), (hip[0] + gx, hip[1] + 6)],
               fill=(210, 228, 248), width=3)
    for gy in range(10, 52, 12):
        d.line([(shoulder[0] - 15, shoulder[1] + gy), (shoulder[0] + 17, shoulder[1] + gy)],
               fill=(210, 228, 248), width=3)
    # 手臂与腿反相摆动
    for idx, ph in enumerate([phase + math.pi, phase]):
        swing = math.sin(ph)
        hand = (shoulder[0] + 28 * swing, shoulder[1] + 52)
        elbow = ((shoulder[0] + hand[0]) / 2 - 4, (shoulder[1] + hand[1]) / 2 + 4)
        col = (74, 118, 182) if idx == 0 else (92, 140, 205)
        d.line([shoulder, elbow], fill=col, width=13)
        d.line([elbow, hand], fill=(246, 205, 170), width=10)
        d.ellipse([hand[0] - 6, hand[1] - 6, hand[0] + 6, hand[1] + 6], fill=(246, 205, 170))
    # 头：侧面、眼镜、头发
    hx, hy, r = CX + 8, 134 - bob, 25
    d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=(250, 214, 180), outline=(214, 170, 134), width=2)
    d.pieslice([hx - r - 2, hy - r - 4, hx + r + 2, hy + r - 6], 150, 330, fill=(44, 40, 44))
    d.ellipse([hx - 4, hy + 2, hx + 6, hy + 12], fill=(246, 205, 170))   # 耳朵
    d.ellipse([hx + 6, hy - 8, hx + 26, hy + 12], outline=(40, 42, 52), width=3)  # 镜片
    d.line([(hx + 6, hy - 2), (hx - 16, hy - 4)], fill=(40, 42, 52), width=3)     # 镜腿
    d.ellipse([hx + 14, hy - 2, hx + 19, hy + 3], fill=(40, 42, 52))              # 眼睛
    d.line([(hx + r - 2, hy + 6), (hx + r + 4, hy + 11)], fill=(214, 170, 134), width=3)  # 鼻


def add_labels(img, phase):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle([10, 8, 340, 46], 10, fill=(18, 22, 34, 205))
    d.text((22, 27), "长卷行走转场 Long-scroll Walk", font=font(19),
           fill=(255, 255, 255), anchor="lm")
    tw = d.textlength(phase, font=font(18))
    x0 = (W - tw) / 2 - 16
    d.rounded_rectangle([x0, 280, W - x0, 312], 14, fill=(18, 22, 34, 205))
    d.text((W / 2, 296), phase, font=font(18), fill=(255, 255, 255), anchor="mm")
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def build_frames():
    frames = []
    total = int(5.0 * FPS)
    for i in range(total):
        t = i / FPS
        p = i / (total - 1)
        # 近似匀速（起收略缓但不停），长卷总横移 980px
        pe = p - 0.035 * math.sin(2 * math.pi * p)
        offset = 980 * pe
        frame = background(offset, p)
        draw_walker(ImageDraw.Draw(frame), t)
        if p < 0.24:
            phase = "校园：人物行走中"
        elif p < 0.76:
            phase = "背景长卷横移，人物不停步"
        else:
            phase = "已到城市，仍在行走"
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
    save(build_frames(), "long-scroll-walk-transition")
