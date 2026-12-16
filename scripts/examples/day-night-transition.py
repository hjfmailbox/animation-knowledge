"""昼夜光线转场 Day-Night Transition 示例：同一场景不变，
光线由白天渐变黄昏到夜晚——天空变色、太阳落下、月亮升起、星星与灯光亮起。

时长 5.0s：白天停留0.8s → 光线渐变3.0s → 夜晚停留1.2s。
"""
import math
import random

from _common import D, FPS, H, W, canvas, finish, lerp, mix, ramp, save, smooth

random.seed(7)
STARS = [(random.uniform(8, W - 8), random.uniform(8, 190),
          random.uniform(1.2, 2.6)) for _ in range(70)]

SKY = [(0.0, (135, 206, 250)), (0.45, (252, 178, 106)),
       (0.72, (123, 94, 167)), (1.0, (20, 30, 64))]
HILL = [(0.0, (126, 200, 116)), (0.5, (150, 140, 96)), (1.0, (34, 54, 58))]
GROUND = [(0.0, (96, 178, 96)), (0.5, (128, 122, 84)), (1.0, (28, 44, 48))]


def frame(p, phase):
    img, d = canvas(ramp(p, SKY))
    if p > 0.55:                                                  # 星星渐显
        alpha = int(255 * smooth((p - 0.55) / 0.4))
        for x, y, r in STARS:
            d.circle(x, y, r, fill=(255, 255, 230, alpha))
    # 太阳沿弧线落向右侧地平线
    if p < 0.78:
        a = lerp(math.radians(125), math.radians(4), smooth(min(1, p / 0.78)))
        sx, sy = 240 + 265 * math.cos(a), 262 - 215 * math.sin(a)
        sun_c = mix((255, 220, 90), (255, 110, 50), smooth(p / 0.78))
        d.circle(sx, sy, 44, fill=sun_c + (70,))
        d.circle(sx, sy, 30, fill=sun_c)
    # 月亮自左侧升起
    if p > 0.45:
        q = smooth((p - 0.45) / 0.55)
        mx, my = lerp(56, 108, q), lerp(238, 66, q)
        d.circle(mx, my, 32, fill=(240, 244, 255, int(50 * q)))
        d.circle(mx, my, 22, fill=(246, 248, 255))
        d.circle(mx + 13, my - 5, 18, fill=ramp(p, SKY))          # 弯月缺口
    d.ellipse([-80, 196, 240, 292], fill=ramp(p, HILL))
    d.ellipse([250, 188, 570, 296], fill=mix(ramp(p, HILL), (0, 0, 0), 0.08))
    d.rect([0, 262, W, H], fill=ramp(p, GROUND))
    # 小屋（场景主体全程不变，只变光）
    wall = mix((250, 244, 232), (96, 100, 122), p)
    roof = mix((196, 84, 60), (84, 52, 62), p)
    d.rect([176, 196, 304, 272], fill=wall)
    d.polygon([(164, 198), (240, 148), (316, 198)], fill=roof)
    d.rect([228, 228, 254, 272], fill=mix((120, 80, 50), (62, 48, 44), p))
    lit = smooth((p - 0.5) / 0.35)                                # 窗灯亮起
    win = mix((170, 210, 235), (255, 206, 96), lit)
    for x in (192, 266):
        d.rect([x, 210, x + 26, 234], fill=win)
        d.line([(x + 13, 210), (x + 13, 234)], fill=(90, 80, 70), width=2)
    for x in (84, 404):                                           # 树
        d.rect([x - 6, 204, x + 6, 272], fill=mix((110, 76, 44), (44, 40, 44), p))
        leaf = mix((66, 156, 76), (26, 52, 46), p)
        d.circle(x, 176, 38, fill=leaf)
        d.circle(x - 28, 196, 26, fill=leaf)
        d.circle(x + 28, 196, 26, fill=leaf)
    # 路灯
    d.rect([348, 216, 353, 272], fill=(60, 60, 72))
    if lit > 0:
        d.circle(350, 208, 17, fill=(255, 220, 130, int(42 * lit)))
    d.circle(350, 208, 8, fill=mix((220, 224, 230), (255, 236, 170), lit))
    d.label(phase)
    return finish(img)


def main():
    frames = []
    for i in range(int(5.0 * FPS)):
        t = i / FPS
        if t < 0.8:
            p, phase = 0.0, "昼夜光线转场 · 白天"
        elif t < 3.8:
            p = smooth((t - 0.8) / 3.0)
            phase = ("光线渐变：黄昏…" if p < 0.62 else "光线渐变：入夜…")
        else:
            p, phase = 1.0, "夜晚（同一场景，只变光）"
        frames.append(frame(p, phase))
    save(frames, "day-night-transition")


if __name__ == "__main__":
    main()
