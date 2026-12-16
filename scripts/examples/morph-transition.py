"""元素变形转场 Morph Transition 示例：发光圆连续形变成拱门，
背景同步由夜晚房间渐变为白天花园，全程无硬切。

时长 4.5s：A停留0.9s → 形变2.2s → B停留1.4s。
圆与拱门轮廓各重采样为 72 点后逐点插值。
"""
import math

from PIL import Image

from _common import D, FPS, H, W, canvas, finish, lerp, mix, save, smooth

N = 72


def resample(pts, n=N):
    """按弧长均匀重采样闭合轮廓。"""
    seg = [math.hypot(pts[(i + 1) % len(pts)][0] - pts[i][0],
                      pts[(i + 1) % len(pts)][1] - pts[i][1])
           for i in range(len(pts))]
    total, out, acc, j = sum(seg), [], 0.0, 0
    for k in range(n):
        target = total * k / n
        while acc + seg[j] < target:
            acc += seg[j]
            j = (j + 1) % len(pts)
        f = (target - acc) / seg[j] if seg[j] else 0
        p, q = pts[j], pts[(j + 1) % len(pts)]
        out.append((lerp(p[0], q[0], f), lerp(p[1], q[1], f)))
    return out


def circle_pts(cx, cy, r):
    # 自顶部起顺时针，与拱门轮廓起点/方向一致，避免形变扭转
    return [(cx + r * math.sin(2 * math.pi * k / N),
             cy - r * math.cos(2 * math.pi * k / N)) for k in range(N)]


def door_pts(cx, top, w, bottom):
    """拱门轮廓：自拱顶起顺时针（右半拱→右边→底边→左边→左半拱）。"""
    r, spring = w / 2, top + w / 2  # 拱的起拱线
    pts = []
    for k in range(25):             # 右半拱：拱顶到右侧
        a = math.pi / 2 * k / 24
        pts.append((cx + r * math.sin(a), spring - r * math.cos(a)))
    pts += [(cx + r, bottom), (cx - r, bottom), (cx - r, spring)]
    for k in range(1, 25):          # 左半拱：左侧回到拱顶
        a = math.pi / 2 * k / 24
        pts.append((cx - r * math.cos(a), spring - r * math.sin(a)))
    return resample(pts)


def scene_a():
    img, d = canvas((38, 44, 78))                                 # 夜晚房间
    for x, y in [(60, 50), (120, 90), (380, 44), (430, 96), (330, 70)]:
        d.circle(x, y, 2, fill=(255, 255, 220))
    d.rect([0, 268, W, H], fill=(52, 48, 72))
    d.rect([330, 226, 446, 236], fill=(90, 66, 50))               # 书桌
    d.rect([338, 236, 346, 268], fill=(70, 50, 38))
    d.rect([430, 236, 438, 268], fill=(70, 50, 38))
    d.rect([366, 192, 412, 226], fill=(30, 34, 48))               # 显示器
    d.rect([370, 196, 408, 222], fill=(120, 170, 220))
    d.rect([40, 120, 104, 268], fill=(58, 54, 88))                # 书架剪影
    return img


def scene_b():
    img, d = canvas((150, 216, 248))                              # 白天花园
    d.circle(424, 50, 28, fill=(255, 214, 80))
    d.ellipse([-70, 216, 200, 286], fill=(126, 200, 116))
    d.ellipse([290, 210, 560, 288], fill=(112, 192, 106))
    d.rect([0, 268, W, H], fill=(96, 178, 96))
    for x in (52, 428):
        d.rect([x - 5, 196, x + 5, 268], fill=(110, 76, 44))
        d.circle(x, 172, 34, fill=(70, 160, 80))
    for x, c in [(90, (240, 110, 130)), (140, (250, 200, 80)),
                 (350, (240, 110, 130)), (396, (180, 130, 230))]:
        d.circle(x, 284, 6, fill=c)
    return img


def main():
    a, b = scene_a(), scene_b()
    circ = circle_pts(240, 138, 46)
    door = door_pts(240, 58, 132, 268)
    frames = []
    for i in range(int(4.5 * FPS)):
        t = i / FPS
        if t < 0.9:
            p, phase = 0.0, "元素变形转场 · 场景A：一颗发光的圆"
        elif t < 3.1:
            p = smooth((t - 0.9) / 2.2)
            phase = "圆连续形变成门（无硬切）…"
        else:
            p, phase = 1.0, "场景B：花园里的门"
        img = Image.blend(a, b, p)
        d = D(img)
        pts = [(lerp(x1, x2, p), lerp(y1, y2, p))
               for (x1, y1), (x2, y2) in zip(circ, door)]
        glow = int(52 * (1 - p) + 18)
        cx = sum(x for x, _ in pts) / N
        cy = sum(y for _, y in pts) / N
        for gr, ga in [(64, glow // 3), (55, glow // 2)]:
            d.circle(cx, cy, gr * (1 - 0.35 * p), fill=(255, 220, 130, ga))
        d.polygon(pts, fill=mix((255, 205, 80), (38, 150, 140), p),
                  outline=mix((240, 170, 40), (24, 110, 102), p), width=4)
        if p > 0.55:  # 门的内嵌线与门把手随形变后段淡入
            alpha = int(255 * (p - 0.55) / 0.45)
            inner = [(lerp(cx, x, 0.82), lerp(268, y, 0.88)) for x, y in pts]
            d.line(inner + [inner[0]], fill=(220, 245, 238, alpha), width=3)
            d.circle(282, 182, 6, fill=(255, 214, 90, alpha))
        d.label(phase)
        frames.append(finish(img))
    save(frames, "morph-transition")


if __name__ == "__main__":
    main()
