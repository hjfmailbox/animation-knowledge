"""遮挡擦除 Occlusion Wipe 示例：前景大树横移扫过并遮满画面，
遮满瞬间背景由公园（场景A）切换为黄昏街道（场景B），大树移出后露出新场景。

时长 4.6s：A停留0.9s → 大树扫过2.4s → B停留1.3s。
"""
from PIL import Image, ImageFilter

from _common import D, FPS, H, SS, W, canvas, finish, lerp, save, smooth

TREE_W = 580  # 大树剪影宽度 > 画面宽，保证中途完全遮满


def scene_a():
    img, d = canvas((140, 210, 250))
    d.circle(420, 52, 30, fill=(255, 214, 80))
    d.rect([0, 220, W, H], fill=(100, 185, 100))
    d.polygon([(200, H), (232, 220), (262, 220), (310, H)], fill=(232, 220, 190))
    for x in (60, 150, 360):
        d.rect([x - 5, 178, x + 5, 228], fill=(110, 76, 44))
        d.circle(x, 152, 36, fill=(70, 160, 80))
        d.circle(x - 26, 170, 24, fill=(84, 172, 92))
        d.circle(x + 26, 170, 24, fill=(84, 172, 92))
    d.rect([316, 238, 396, 246], fill=(140, 100, 66))             # 长椅
    d.rect([322, 246, 330, 264], fill=(110, 76, 44))
    d.rect([382, 246, 390, 264], fill=(110, 76, 44))
    return img


def scene_b():
    img, d = canvas((250, 160, 90))                               # 黄昏天空
    d.circle(84, 176, 34, fill=(255, 120, 60))                    # 落日
    for x, w, h, c in [(0, 96, 190, (120, 84, 110)), (104, 84, 150, (140, 96, 116)),
                       (300, 88, 176, (112, 78, 104)), (394, 86, 140, (132, 90, 112))]:
        d.rect([x, 252 - h, x + w, 252], fill=c)
        for wy in range(252 - h + 16, 236, 30):
            for wx in range(x + 12, x + w - 14, 26):
                d.rect([wx, wy, wx + 14, wy + 18], fill=(255, 214, 120))
    d.rect([0, 252, W, H], fill=(84, 70, 88))                     # 街道
    d.line([(0, 286), (W, 286)], fill=(255, 230, 160), width=3)
    for x in (226, 262):                                          # 路灯
        d.rect([x, 196, x + 4, 256], fill=(52, 46, 60))
        d.circle(x + 2, 190, 16, fill=(255, 220, 130, 90))
        d.circle(x + 2, 190, 7, fill=(255, 236, 170))
    return img


def tree_layer():
    """前景大树剪影（深色、略虚焦，示意贴近镜头）。"""
    img = Image.new("RGBA", ((TREE_W + 40) * SS, H * SS), (0, 0, 0, 0))
    d = D(img)
    cx = (TREE_W + 40) / 2
    dark, darker = (34, 74, 44), (26, 58, 36)
    d.rect([20, 96, TREE_W + 20, H], fill=dark)                   # 树冠主体保证遮满
    for x in range(40, TREE_W + 20, 64):                          # 树冠圆团
        d.circle(x, 84, 58, fill=dark)
        d.circle(x + 30, 130, 52, fill=darker)
    for x in range(30, TREE_W + 30, 52):                          # 底部灌木
        d.circle(x, 296, 40, fill=darker)
    d.polygon([(cx - 52, H), (cx - 26, 120), (cx + 26, 120), (cx + 52, H)],
              fill=(52, 38, 28))                                  # 粗树干
    d.line([(cx, 150), (cx - 110, 74)], fill=(52, 38, 28), width=20)
    d.line([(cx, 140), (cx + 116, 66)], fill=(52, 38, 28), width=20)
    for x in range(70, TREE_W, 88):                               # 叶团高光
        d.circle(x, 96, 30, fill=(48, 98, 58))
    return img.filter(ImageFilter.GaussianBlur(2.2 * SS))


def main():
    a, b, tree = scene_a(), scene_b(), tree_layer()
    frames = []
    total = int(4.6 * FPS)
    for i in range(total):
        t = i / FPS
        if t < 0.9:
            x, bg, phase = -TREE_W - 60, a, "遮挡擦除 · 场景A：公园"
        elif t < 3.3:
            p = smooth((t - 0.9) / 2.4)
            x = lerp(-TREE_W - 60, W + 60, p)
            covered = x <= -20 and x + TREE_W >= W + 20
            # 背景只在完全遮满期间切换（p=0.5 时树冠覆盖 -50..530），
            # 切换瞬间画面被全遮、不可见；移出后才露出新场景。
            bg = b if p >= 0.5 else a
            phase = "前景大树遮满画面…" if covered else "前景大树横移扫过…"
        else:
            x, bg, phase = W + 60, b, "遮挡后露出场景B：黄昏街道"
        img = bg.copy()
        img.alpha_composite(tree, (int((x - 20) * SS), 0))
        d = D(img)
        d.label(phase)
        frames.append(finish(img))
    save(frames, "occlusion-wipe")


if __name__ == "__main__":
    main()
