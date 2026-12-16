"""Shared helpers for animation-glossary example clips (PIL-drawn, MG-style)."""
import math, os, shutil, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

W, H = 480, 320
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
ROOT = os.path.expanduser("~/workspace/animation-knowledge")
OUT = os.path.join(ROOT, "01-风格", "examples")

def font(size, bold=True):
    return ImageFont.truetype(FONT_B if bold else FONT_R, size)

def label(d, text, sub=""):
    """Chinese concept label, top-left, with translucent backing."""
    f = font(24)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle([14, 12, 30 + tw, 52], 8, fill=(20, 24, 38))
    d.text((22, 18), text, font=f, fill=(255, 255, 255))
    if sub:
        d.text((22, 56), sub, font=font(15, False), fill=(90, 100, 120))

def ease_out_back(t):
    t = min(max(t, 0.0), 1.0); c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

def ease_out(t):
    t = min(max(t, 0.0), 1.0); return 1 - (1 - t) ** 3

def seg(t, a, b):
    """Progress 0..1 of time t within [a,b]."""
    return min(max((t - a) / (b - a), 0.0), 1.0)

def save(frames, name, fps):
    os.makedirs(OUT, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="gloss_")
    try:
        for i, fr in enumerate(frames):
            fr.save(os.path.join(tmp, f"f{i:04d}.png"))
        mp4 = os.path.join(OUT, name + ".mp4")
        gif = os.path.join(OUT, name + ".gif")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(fps),
                        "-i", os.path.join(tmp, "f%04d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                        "-movflags", "+faststart", mp4], check=True)
        pal = os.path.join(tmp, "pal.png")
        vf = "scale=360:240:flags=lanczos"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(fps),
                        "-i", os.path.join(tmp, "f%04d.png"),
                        "-vf", vf + ",palettegen=max_colors=128", pal], check=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(fps),
                        "-i", os.path.join(tmp, "f%04d.png"), "-i", pal,
                        "-lavfi", vf + " [x]; [x][1:v] paletteuse=dither=bayer",
                        "-loop", "0", gif], check=True)
        for p in (mp4, gif):
            print(p, os.path.getsize(p), "bytes")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
