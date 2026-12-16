"""Shared helpers for batch-2 glossary examples (运镜/表演/构图/声音/流程).
PIL-drawn MG-style clips: MP4 480x320 24fps + GIF 360x240 12fps.
"""
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 480, 320, 24
ROOT = Path(__file__).resolve().parents[2]
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

SKIN = (250, 214, 180)
HAIR = (44, 40, 44)
SHIRT = (92, 140, 205)
SHIRT_D = (62, 100, 160)
PANTS = (84, 96, 140)
INK = (40, 42, 52)


def font(size, bold=True):
    return ImageFont.truetype(FONT_B if bold else FONT_R, size, index=2)


def lerp(a, b, t):
    if isinstance(a, tuple):
        return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
    return a + (b - a) * t


def clamp01(x):
    return min(max(x, 0.0), 1.0)


def seg(t, a, b):
    return clamp01((t - a) / (b - a))


def ease(t):
    t = clamp01(t)
    return t * t * (3 - 2 * t)


def sky(img, top, bot):
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp(top, bot, y / H))
    return d


def title_bar(img, text):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    tw = d.textlength(text, font=font(19))
    d.rounded_rectangle([10, 8, 34 + tw, 46], 10, fill=(18, 22, 34, 205))
    d.text((22, 27), text, font=font(19), fill=(255, 255, 255), anchor="lm")
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def caption(img, text):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    tw = d.textlength(text, font=font(18))
    x0 = (W - tw) / 2 - 16
    d.rounded_rectangle([x0, 280, W - x0, 312], 14, fill=(18, 22, 34, 205))
    d.text((W / 2, 296), text, font=font(18), fill=(255, 255, 255), anchor="mm")
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def person_front(d, cx, ground, h=150, arm="down", expr="calm", lean=0.0,
                 crouch=0.0, air=0.0):
    """Front-view plaid-shirt character. h = standing height px.
    arm: down|up|point|belly|spread ; expr: calm|surprise|laugh|idea
    crouch 0..1 squat amount; air = px above ground."""
    s = h / 150.0
    gy = ground - air
    hip_y = gy - 62 * s + crouch * 34 * s
    sh_y = hip_y - 52 * s + crouch * 8 * s
    hx, hy, r = cx + lean * 18 * s, sh_y - 26 * s, 24 * s
    # contact shadow (shrinks when airborne)
    sh_w = 46 * s * (1 - min(air / 160.0, 0.55))
    d.ellipse([cx - sh_w, ground + 2, cx + sh_w, ground + 13],
              fill=(60, 80, 70))
    # legs
    spread = 16 * s + crouch * 20 * s
    knee_y = (hip_y + gy) / 2
    for sgn in (-1, 1):
        foot = (cx + sgn * spread, gy)
        knee = (cx + sgn * (spread + crouch * 16 * s), knee_y)
        d.line([(cx + sgn * 9 * s, hip_y), knee], fill=PANTS, width=max(3, int(14 * s)))
        d.line([knee, foot], fill=PANTS, width=max(3, int(11 * s)))
        d.line([(foot[0] - 8 * s, gy - 2), (foot[0] + 13 * s, gy - 2)],
               fill=(52, 48, 58), width=max(3, int(8 * s)))
    # torso (plaid)
    tx = cx + lean * 10 * s
    d.polygon([(tx - 20 * s, sh_y), (tx + 20 * s, sh_y),
               (cx + 17 * s, hip_y + 8 * s), (cx - 17 * s, hip_y + 8 * s)],
              fill=SHIRT, outline=SHIRT_D)
    for gx in range(-15, 18, 10):
        d.line([(tx + gx * s, sh_y + 2), (cx + gx * s, hip_y + 6 * s)],
               fill=(210, 228, 248), width=max(1, int(3 * s)))
    for gy2 in range(12, 52, 13):
        yy = sh_y + gy2 * s
        d.line([(tx - 18 * s, yy), (tx + 18 * s, yy)],
               fill=(210, 228, 248), width=max(1, int(3 * s)))
    # arms
    sh_l, sh_r = (tx - 19 * s, sh_y + 5 * s), (tx + 19 * s, sh_y + 5 * s)
    if arm == "up":
        hands = [(sh_l[0] - 26 * s, sh_y - 34 * s), (sh_r[0] + 26 * s, sh_y - 34 * s)]
    elif arm == "point":
        hands = [(sh_l[0] - 12 * s, hip_y - 4 * s), (sh_r[0] + 20 * s, sh_y - 52 * s)]
    elif arm == "belly":
        hands = [(cx - 8 * s, hip_y - 16 * s), (cx + 10 * s, hip_y - 10 * s)]
    elif arm == "spread":
        hands = [(sh_l[0] - 34 * s, sh_y + 16 * s), (sh_r[0] + 34 * s, sh_y + 16 * s)]
    else:
        hands = [(sh_l[0] - 10 * s, hip_y + 2 * s), (sh_r[0] + 10 * s, hip_y + 2 * s)]
    for sh, hand in zip((sh_l, sh_r), hands):
        elbow = ((sh[0] + hand[0]) / 2, (sh[1] + hand[1]) / 2 + 7 * s)
        d.line([sh, elbow], fill=SHIRT, width=max(3, int(12 * s)))
        d.line([elbow, hand], fill=SKIN, width=max(3, int(9 * s)))
        d.ellipse([hand[0] - 6 * s, hand[1] - 6 * s, hand[0] + 6 * s, hand[1] + 6 * s],
                  fill=SKIN)
    # head
    d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=SKIN,
              outline=(214, 170, 134), width=max(1, int(2 * s)))
    d.pieslice([hx - r - 2, hy - r - 4, hx + r + 2, hy + r - 8], 165, 345, fill=HAIR)
    for sgn in (-1, 1):  # glasses
        ex = hx + sgn * 11 * s
        d.ellipse([ex - 9 * s, hy - 6 * s, ex + 9 * s, hy + 9 * s],
                  outline=INK, width=max(1, int(3 * s)))
        d.ellipse([ex - 2.5 * s, hy - 1 * s, ex + 2.5 * s, hy + 4 * s], fill=INK)
        d.line([(ex - 8 * s, hy - 8 * s), (ex + 8 * s, hy - 9 * s)],
               fill=HAIR, width=max(2, int(4 * s)))  # brow
    d.line([(hx - 2 * s, hy + 1), (hx + 2 * s, hy + 1)], fill=INK, width=max(1, int(3 * s)))
    if expr == "surprise":
        d.ellipse([hx - 5 * s, hy + 11 * s, hx + 5 * s, hy + 21 * s], fill=(150, 70, 60))
    elif expr == "laugh":
        d.pieslice([hx - 11 * s, hy + 4 * s, hx + 11 * s, hy + 24 * s], 0, 180,
                   fill=(150, 70, 60))
        d.rectangle([hx - 11 * s, hy + 12 * s, hx + 11 * s, hy + 16 * s],
                    fill=(255, 255, 255))
    elif expr == "idea":
        d.arc([hx - 8 * s, hy + 6 * s, hx + 8 * s, hy + 20 * s], 15, 165,
              fill=(150, 90, 70), width=max(2, int(3 * s)))
    else:
        d.line([(hx - 6 * s, hy + 15 * s), (hx + 6 * s, hy + 15 * s)],
               fill=(150, 90, 70), width=max(2, int(3 * s)))
    return (hx, hy, r)


def save(frames, name, category, audio_wav=None):
    out = ROOT / category / "examples"
    out.mkdir(parents=True, exist_ok=True)
    mp4 = out / f"{name}.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if audio_wav:
        cmd += ["-i", str(audio_wav)]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18"]
    if audio_wav:
        cmd += ["-c:a", "aac", "-b:a", "96k", "-shortest"]
    cmd += ["-movflags", "+faststart", str(mp4)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in frames:
        proc.stdin.write(f.tobytes())
    proc.stdin.close()
    proc.wait()
    assert proc.returncode == 0, f"ffmpeg failed for {name}"
    gif_frames = [f.resize((360, 240), Image.LANCZOS).quantize(colors=128)
                  for f in frames[::2]]
    gif = out / f"{name}.gif"
    gif_frames[0].save(gif, save_all=True, append_images=gif_frames[1:],
                       duration=83, loop=0, optimize=True)
    print(mp4, mp4.stat().st_size)
    print(gif, gif.stat().st_size)
