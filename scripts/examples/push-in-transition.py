"""推镜穿屏转场 Push-in Transition 示例：镜头推向一扇门，门打开，
画面放大穿过门洞，门后花园全景展开。

时长 4.5s：A停留0.8s → 推镜穿门2.6s → B停留1.1s。
实现：场景A（带透明门洞）以门中心为锚点放大，场景B在门后同步缓放大；
门扇在屏幕坐标中按开启比例透视收窄。
"""
from PIL import Image

from _common import D, FPS, H, SS, W, canvas, finish, lerp, save, smooth

DOOR = (185, 66, 295, 272)          # 门洞（场景A逻辑坐标）
DCX, DCY = 240, 169                 # 推镜锚点 = 门中心
SCX, SCY = 240, 158                 # 锚点在屏幕上的位置（略上移，避开标签条）


def scene_a():
    img, d = canvas((240, 228, 208))                              # 墙面
    d.rect([0, 272, W, H], fill=(178, 134, 94))                   # 地板
    d.line([(0, 272), (W, 272)], fill=(150, 108, 72), width=3)
    for x in (56, 356):                                           # 挂画
        d.rect([x, 84, x + 68, 156], fill=(120, 88, 58))
        d.rect([x + 7, 91, x + 61, 149], fill=(170, 210, 235))
        d.circle(x + 46, 112, 11, fill=(255, 214, 80))
        d.polygon([(x + 7, 149), (x + 30, 118), (x + 52, 149)], fill=(110, 180, 110))
    d.rect([176, 56, 304, 272], fill=(110, 76, 44))               # 门框
    d.rect([181, 61, 299, 272], fill=(140, 100, 62))
    # 挖出门洞（透明，露出门后场景B）
    hole = Image.new("RGBA", img.size, (0, 0, 0, 0))
    hd = D(hole)
    hd.rect(list(DOOR), fill=(0, 0, 0, 255))
    img.paste(Image.new("RGBA", img.size, (0, 0, 0, 0)), (0, 0), hole)
    return img


def scene_b():
    img, d = canvas((150, 216, 248))                              # 门后花园
    d.circle(400, 54, 32, fill=(255, 214, 80))
    d.ellipse([-80, 190, 230, 286], fill=(126, 200, 116))
    d.ellipse([260, 182, 570, 290], fill=(108, 190, 104))
    d.rect([0, 262, W, H], fill=(92, 174, 92))
    d.polygon([(196, H), (228, 262), (258, 262), (300, H)], fill=(238, 226, 196))
    d.rect([66, 196, 140, 262], fill=(250, 244, 232))             # 小屋
    d.polygon([(58, 198), (103, 162), (148, 198)], fill=(196, 84, 60))
    d.rect([94, 226, 114, 262], fill=(120, 80, 50))
    for x in (330, 420):
        d.rect([x - 6, 196, x + 6, 266], fill=(110, 76, 44))
        d.circle(x, 168, 38, fill=(66, 156, 76))
        d.circle(x - 28, 188, 26, fill=(82, 170, 90))
    for x, c in [(160, (240, 110, 130)), (330, (250, 200, 80)), (380, (240, 110, 130))]:
        d.circle(x, 292, 7, fill=c)
    return img


def scaled_paste(base, layer, scale, anchor):
    """把 layer 以 anchor（逻辑坐标）为锚点放大 scale 倍贴到 base，
    锚点落在屏幕 (SCX, SCY)。"""
    nw, nh = int(W * SS * scale), int(H * SS * scale)
    big = layer.resize((nw, nh), Image.LANCZOS)
    ox = int((SCX - anchor[0] * scale) * SS)
    oy = int((SCY - anchor[1] * scale) * SS)
    base.alpha_composite(big, (ox, oy))
    return ox, oy


def main():
    a, b = scene_a(), scene_b()
    frames = []
    for i in range(int(4.5 * FPS)):
        t = i / FPS
        if t < 0.8:
            p, phase = 0.0, "推镜穿屏转场 · 场景A：一扇门"
        elif t < 3.4:
            p = smooth((t - 0.8) / 2.6)
            phase = "镜头推向门、穿过门洞…" if p < 0.85 else "穿过门面…"
        else:
            p, phase = 1.0, "场景B：门后花园全景"
        scale_a = lerp(1.0, 5.2, p * p * 0.35 + p * 0.65)         # 推镜加速感
        scale_b = lerp(1.02, 1.16, p)                             # 门后景缓放大
        img = Image.new("RGBA", (W * SS, H * SS), (150, 216, 248, 255))
        scaled_paste(img, b, scale_b, (DCX, DCY))
        scaled_paste(img, a, scale_a, (DCX, DCY))
        # 门扇：开启比例随推镜前段完成，屏幕坐标透视收窄
        open_p = smooth(min(1.0, p / 0.45)) if p > 0 else 0.0
        if open_p < 1.0:
            d = D(img)
            x0 = SCX + (DOOR[0] - DCX) * scale_a
            x1 = SCX + (DOOR[2] - DCX) * scale_a
            y0 = SCY + (DOOR[1] - DCY) * scale_a
            y1 = SCY + (DOOR[3] - DCY) * scale_a
            mid = (x0 + x1) / 2
            squeeze = 1 - 0.92 * open_p
            inset = 14 * scale_a * open_p
            frees = [x0 + (mid - x0) * squeeze, x1 - (x1 - mid) * squeeze]
            for hinge, free in [(x0, frees[0]), (x1, frees[1])]:
                d.polygon([(hinge, y0), (free, y0 + inset * 0.35),
                           (free, y1 - inset * 0.35), (hinge, y1)],
                          fill=(38, 150, 140), outline=(24, 110, 102), width=3)
            if open_p < 0.7:
                d.circle(frees[0] - 10 * scale_a, (y0 + y1) / 2, 5 * scale_a,
                         fill=(255, 214, 90))
                d.circle(frees[1] + 10 * scale_a, (y0 + y1) / 2, 5 * scale_a,
                         fill=(255, 214, 90))
        d = D(img)
        d.label(phase)
        frames.append(finish(img))
    save(frames, "push-in-transition")


if __name__ == "__main__":
    main()
