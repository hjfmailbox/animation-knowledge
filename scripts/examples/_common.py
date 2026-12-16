"""Shared helpers for glossary transition examples.

Each entry script renders frames with PIL at 2x supersampling, downscales to
480x320, and writes a GIF (<=2MB target) + MP4 pair into 02-转场/examples/.
"""
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, SS, FPS = 480, 320, 2, 20
FONT_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "02-转场" / "examples"

_fonts = {}


def font(size):
    size = int(size * SS)
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT_PATH, size)
    return _fonts[size]


class D:
    """ImageDraw wrapper taking 480x320 logical coordinates."""

    def __init__(self, img):
        self.d = ImageDraw.Draw(img, "RGBA")

    def _box(self, box):
        return [v * SS for v in box]

    def _pts(self, pts):
        return [(x * SS, y * SS) for x, y in pts]

    def _kw(self, kw):
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * SS))
        return kw

    def ellipse(self, box, **kw):
        self.d.ellipse(self._box(box), **self._kw(kw))

    def circle(self, cx, cy, r, **kw):
        self.ellipse([cx - r, cy - r, cx + r, cy + r], **kw)

    def rect(self, box, **kw):
        self.d.rectangle(self._box(box), **self._kw(kw))

    def rrect(self, box, radius, **kw):
        self.d.rounded_rectangle(self._box(box), radius * SS, **self._kw(kw))

    def line(self, pts, **kw):
        self.d.line(self._pts(pts), **self._kw(kw))

    def polygon(self, pts, **kw):
        self.d.polygon(self._pts(pts), **self._kw(kw))

    def arc(self, box, start, end, **kw):
        self.d.arc(self._box(box), start, end, **self._kw(kw))

    def pieslice(self, box, start, end, **kw):
        self.d.pieslice(self._box(box), start, end, **self._kw(kw))

    def text(self, xy, s, size=17, fill=(255, 255, 255), anchor="mm"):
        self.d.text((xy[0] * SS, xy[1] * SS), s, font=font(size),
                    fill=fill, anchor=anchor)

    def label(self, s):
        """Bottom caption strip with Chinese phase label."""
        self.rect([0, H - 34, W, H], fill=(18, 20, 28, 215))
        self.text((W / 2, H - 17), s, size=17, fill=(255, 240, 200))


def canvas(color=(255, 255, 255)):
    img = Image.new("RGBA", (W * SS, H * SS), color + (255,) if len(color) == 3 else color)
    return img, D(img)


def finish(img):
    return img.convert("RGB").resize((W, H), Image.LANCZOS)


def lerp(a, b, t):
    return a + (b - a) * t


def clamp01(t):
    return max(0.0, min(1.0, t))


def smooth(t):
    t = clamp01(t)
    return t * t * (3 - 2 * t)


def ease_in(t):
    t = clamp01(t)
    return t * t


def mix(c1, c2, t):
    return tuple(int(round(lerp(a, b, t))) for a, b in zip(c1, c2))


def ramp(t, stops):
    """Piecewise color ramp: stops = [(pos, color), ...] sorted by pos."""
    if t <= stops[0][0]:
        return stops[0][1]
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if t <= p1:
            return mix(c0, c1, (t - p0) / (p1 - p0))
    return stops[-1][1]


def save(frames, name):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    gif_path = OUT_DIR / f"{name}.gif"
    mp4_path = OUT_DIR / f"{name}.mp4"
    frames[0].save(gif_path, save_all=True, append_images=frames[1:],
                   duration=int(1000 / FPS), loop=0, optimize=True)
    proc = subprocess.run(
        ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
         "-movflags", "+faststart", str(mp4_path)],
        input=b"".join(f.tobytes() for f in frames),
        capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.decode()[-2000:])
    print(f"{name}: {len(frames)} frames, {len(frames)/FPS:.1f}s, "
          f"gif {gif_path.stat().st_size/1024:.0f}KB, "
          f"mp4 {mp4_path.stat().st_size/1024:.0f}KB")
