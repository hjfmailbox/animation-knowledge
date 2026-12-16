"""匹配剪辑 Match Cut 示例：圆形太阳硬切为同位置同大小的圆形时钟。

场景A停留 1.8s → 硬切 → 场景B停留 2.2s（循环跳回A亦为一次匹配剪辑）。
虚线圈标示两场景中圆形的位置与大小完全一致。
"""
import math

from _common import D, FPS, H, W, canvas, finish, save

CX, CY, R = 240, 128, 56  # 匹配元素：两场景共用同一圆心与半径


def dashed_ring(d):
    for a in range(0, 360, 12):
        d.arc([CX - R - 9, CY - R - 9, CX + R + 9, CY + R + 9],
              a, a + 7, fill=(255, 255, 255, 200), width=2)


def scene_a(t):
    img, d = canvas((135, 206, 250))
    d.rect([0, 238, W, H], fill=(96, 176, 96))                    # 草地
    d.ellipse([-90, 205, 190, 275], fill=(120, 196, 110))         # 山丘
    d.ellipse([300, 200, 570, 278], fill=(110, 188, 104))
    d.circle(CX, CY, R, fill=(255, 201, 60), outline=(240, 165, 30), width=4)
    dashed_ring(d)
    # 小屋与树（场景标识，与场景B完全不同）
    d.rect([52, 196, 118, 246], fill=(245, 240, 230))
    d.polygon([(44, 198), (85, 168), (126, 198)], fill=(196, 84, 60))
    d.rect([76, 216, 94, 246], fill=(120, 80, 50))
    d.rect([392, 210, 402, 248], fill=(110, 76, 44))
    d.circle(397, 192, 30, fill=(62, 148, 72))
    # 飞鸟移动，表明时间在走、太阳不动
    for i, (bx, by) in enumerate([(90, 70), (140, 48), (350, 62)]):
        x = bx + 26 * t + i * 6
        flap = 4 * math.sin(t * 10 + i * 2)
        d.line([(x - 10, by + flap), (x, by), (x + 10, by + flap)],
               fill=(60, 70, 90), width=2)
    d.label("匹配剪辑 · 场景A：太阳")
    return finish(img)


def scene_b(t):
    img, d = canvas((238, 226, 205))                              # 室内墙面
    d.rect([0, 252, W, H], fill=(176, 132, 92))                   # 地板
    d.rect([0, 246, W, 254], fill=(150, 108, 72))
    # 时钟：与太阳同圆心、同半径，表圈沿用太阳的金黄色
    d.circle(CX, CY, R, fill=(255, 251, 240), outline=(255, 201, 60), width=10)
    for k in range(12):
        a = math.radians(k * 30)
        r1 = R - 16 if k % 3 == 0 else R - 12
        d.line([(CX + r1 * math.sin(a), CY - r1 * math.cos(a)),
                (CX + (R - 8) * math.sin(a), CY - (R - 8) * math.cos(a))],
               fill=(90, 80, 70), width=3 if k % 3 == 0 else 2)
    minute = math.radians(50 + 90 * t)                            # 分针走动
    hour = math.radians(305 + 8 * t)
    d.line([(CX, CY), (CX + 30 * math.sin(hour), CY - 30 * math.cos(hour))],
           fill=(50, 45, 40), width=6)
    d.line([(CX, CY), (CX + 42 * math.sin(minute), CY - 42 * math.cos(minute))],
           fill=(50, 45, 40), width=4)
    d.circle(CX, CY, 5, fill=(196, 84, 60))
    dashed_ring(d)
    # 书架与书桌（场景标识）
    d.rect([36, 120, 118, 252], fill=(140, 100, 66))
    for row in range(3):
        y = 132 + row * 42
        for i, c in enumerate([(196, 84, 60), (70, 130, 180), (90, 170, 100),
                               (230, 180, 70), (150, 100, 180)]):
            d.rect([44 + i * 14, y, 55 + i * 14, y + 32], fill=c)
        d.rect([36, y + 32, 118, y + 37], fill=(110, 76, 44))
    d.rect([348, 214, 452, 224], fill=(140, 100, 66))
    d.rect([356, 224, 364, 252], fill=(110, 76, 44))
    d.rect([436, 224, 444, 252], fill=(110, 76, 44))
    d.rect([378, 186, 424, 214], fill=(60, 64, 78))               # 显示器
    d.rect([382, 190, 420, 210], fill=(150, 205, 235))
    d.label("硬切 · 场景B：时钟（同位置同大小）")
    return finish(img)


def main():
    frames = []
    for i in range(int(1.8 * FPS)):
        frames.append(scene_a(i / FPS))
    for i in range(int(2.2 * FPS)):
        frames.append(scene_b(i / FPS))
    save(frames, "match-cut")


if __name__ == "__main__":
    main()
