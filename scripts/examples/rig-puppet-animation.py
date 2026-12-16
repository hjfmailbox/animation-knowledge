"""骨骼/木偶动画示例：关节骨骼点与连线半透明叠加可见，关节旋转带动肢体，软件补间平滑。
运行: python3 rig-puppet-animation.py"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
from _glossary_common import W, H, font, label, save

FPS, DUR = 24, 4.0  # 高帧率呈现软件补间的平滑
BODY, BONE, JOINT = (96, 130, 190), (255, 90, 160), (255, 220, 80)

def frame(t):
    img = Image.new("RGB", (W, H), (238, 242, 248)); d = ImageDraw.Draw(img, "RGBA")
    label(d, "骨骼/木偶动画", "Rig / Puppet Animation · 骨骼驱动，软件补间")
    d.line([30, 282, 450, 282], fill=(180, 190, 205), width=4)
    ph = t * math.pi * 2 * 1.25
    bob = abs(math.sin(ph)) * 6
    hip = (215, 196 - bob); neck = (222, 128 - bob); head = (228, 98 - bob)
    def joint(base, ang, length):
        return (base[0] + length * math.sin(ang), base[1] + length * math.cos(ang))
    swing = math.sin(ph) * 0.58
    # 腿：髋→膝→脚（膝关节弯曲随步态）
    legs = []
    for sgn in (-1, 1):
        knee = joint(hip, sgn * swing, 44)
        bend = max(0.0, math.sin(ph + (0 if sgn > 0 else math.pi))) * 0.7
        foot = joint(knee, sgn * swing - bend, 44)
        legs.append((knee, foot))
    # 手臂：左臂随步摆动，右臂挥手（肘关节持续旋转）
    elb_l = joint(neck, -swing * 0.85, 38); hand_l = joint(elb_l, -swing * 0.85 - 0.25, 34)
    wave = math.sin(t * math.pi * 2 * 2.2) * 0.55
    elb_r = joint(neck, 1.95, 38)                       # 上臂抬起
    hand_r = joint(elb_r, 2.75 + wave, 34)              # 前臂绕肘旋转挥手
    # —— 人体（半透明填充的木偶部件）——
    for knee, foot in legs:
        d.line([hip, knee, foot], fill=BODY + (235,), width=19, joint="curve")
    d.line([hip, neck], fill=(70, 100, 160, 255), width=34)
    d.line([neck, elb_l, hand_l], fill=BODY + (235,), width=15, joint="curve")
    d.line([neck, elb_r, hand_r], fill=BODY + (235,), width=15, joint="curve")
    d.ellipse([head[0]-25, head[1]-25, head[0]+25, head[1]+25],
              fill=(250, 214, 170, 255), outline=(70, 100, 160), width=3)
    d.ellipse([head[0]+8, head[1]-5, head[0]+14, head[1]+1], fill=(50, 44, 40))
    d.arc([head[0]+1, head[1]+3, head[0]+19, head[1]+17], 15, 95,
          fill=(50, 44, 40), width=3)
    # —— 骨骼叠加：连线 + 关节圆点（半透明，透出人体）——
    bones = [(hip, neck), (neck, head),
             (hip, legs[0][0]), (legs[0][0], legs[0][1]),
             (hip, legs[1][0]), (legs[1][0], legs[1][1]),
             (neck, elb_l), (elb_l, hand_l), (neck, elb_r), (elb_r, hand_r)]
    for a, b in bones:
        d.line([a, b], fill=BONE + (210,), width=4)
    joints = [hip, neck, head, legs[0][0], legs[0][1], legs[1][0], legs[1][1],
              elb_l, hand_l, elb_r, hand_r]
    for jx, jy in joints:
        d.ellipse([jx-7, jy-7, jx+7, jy+7], fill=JOINT + (255,),
                  outline=(180, 60, 110), width=3)
    d.text((392, 108), "关节旋转\n带动肢体", font=font(17), fill=(190, 60, 115), anchor="mm")
    d.line([362, 108, hand_r[0] + 12, hand_r[1]], fill=(190, 60, 115), width=2)
    d.text((240, 304), "粉线=骨骼，黄点=关节；只摆关键姿势，中间帧软件补间",
           font=font(16), fill=(90, 104, 128), anchor="mm")
    return img.convert("RGB")

if __name__ == "__main__":
    save([frame(i / FPS) for i in range(int(FPS * DUR))], "rig-puppet-animation", FPS)
