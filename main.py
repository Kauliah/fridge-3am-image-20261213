#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M.

The interrogation: a cake slice with a fresh bite missing stands under the
fridge bulb, halo tilted, crumbs on its mouth, arms up in surrender --
while the milk, the pickle jar, the tomato and the egg all point at it.
Drawn fresh with PIL shapes at 2x and downscaled for smooth edges.
"""

import os

from PIL import Image, ImageDraw

S = 2          # supersample factor
W = H = 1024   # final size


def P(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def pts(coords):
    return [(x * S, y * S) for x, y in coords]


def ellipse(d, cx, cy, rx, ry, **kw):
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), **kw)


def line(d, coords, fill, width):
    d.line(pts(coords), fill=fill, width=width * S, joint="curve")
    for x, y in (coords[0], coords[-1]):
        r = width / 2
        ellipse(d, x, y, r, r, fill=fill)


def eyes(d, cx, cy, gap, r, look_x, look_y=0, brow=None):
    """Two eyes centred on (cx, cy); pupils offset by (look_x, look_y)."""
    for sx in (-1, 1):
        ex = cx + sx * gap
        ellipse(d, ex, cy, r, r * 1.15, fill=(255, 255, 255),
                outline=(30, 30, 40), width=3 * S)
        ellipse(d, ex + look_x, cy + look_y, r * 0.45, r * 0.45,
                fill=(25, 25, 35))
        ellipse(d, ex + look_x - r * 0.15, cy + look_y - r * 0.18,
                r * 0.14, r * 0.14, fill=(255, 255, 255))
        if brow == "angry":      # inner ends low, outer ends high
            line(d, [(ex - sx * r * 1.1, cy - r * 1.15),
                     (ex + sx * r * 0.9, cy - r * 1.95)],
                 (30, 30, 40), 7)
        elif brow == "worried":  # inner ends high, outer ends low
            line(d, [(ex - sx * r * 1.1, cy - r * 1.95),
                     (ex + sx * r * 0.9, cy - r * 1.15)],
                 (90, 55, 30), 7)


def pointing_arm(d, shoulder, hand, skin):
    """An accusing arm: thick line, round hand, one straight finger."""
    line(d, [shoulder, hand], skin, 17)
    ellipse(d, hand[0], hand[1], 17, 17, fill=skin,
            outline=(30, 30, 40), width=3 * S)
    dx = 1 if hand[0] > shoulder[0] else -1
    line(d, [hand, (hand[0] + dx * 34, hand[1] - 4)], skin, 11)


def sweat(d, cx, cy, size):
    d.polygon(pts([(cx, cy - size), (cx - size * 0.62, cy + size * 0.45),
                   (cx + size * 0.62, cy + size * 0.45)]),
              fill=(120, 200, 245))
    ellipse(d, cx, cy + size * 0.45, size * 0.62, size * 0.55,
            fill=(120, 200, 245))
    ellipse(d, cx - size * 0.2, cy + size * 0.3, size * 0.16, size * 0.22,
            fill=(225, 245, 255))


def draw_fridge(d, img):
    # night kitchen around the open fridge
    d.rectangle(box(0, 0, W, H), fill=(8, 12, 30))
    # fridge door frame
    d.rounded_rectangle(box(44, 24, 980, 1000), radius=36 * S,
                        fill=(196, 212, 222))
    d.rounded_rectangle(box(44, 24, 980, 1000), radius=36 * S,
                        outline=(120, 140, 155), width=4 * S)
    # interior: back wall + side walls for depth
    d.rounded_rectangle(box(84, 64, 940, 960), radius=24 * S,
                        fill=(20, 46, 74))
    d.polygon(pts([(84, 88), (176, 152), (176, 856), (84, 936)]),
              fill=(30, 66, 98))
    d.polygon(pts([(940, 88), (848, 152), (848, 856), (940, 936)]),
              fill=(27, 60, 90))
    d.rectangle(box(176, 152, 848, 856), fill=(22, 50, 80))
    # top shelf with sleepy silhouettes
    d.rectangle(box(176, 322, 848, 342), fill=(125, 165, 190))
    d.rectangle(box(176, 342, 848, 350), fill=(80, 115, 140))
    dim = [(52, 84, 110), (64, 92, 96), (88, 70, 104), (58, 96, 84)]
    # jam jar, bottle, tub, carton on the top shelf
    d.rounded_rectangle(box(232, 238, 316, 322), radius=12 * S, fill=dim[0])
    d.rectangle(box(244, 218, 304, 240), fill=(40, 62, 88))
    d.polygon(pts([(392, 322), (392, 252), (412, 224), (412, 196),
                   (438, 196), (438, 224), (458, 252), (458, 322)]),
              fill=dim[1])
    d.rounded_rectangle(box(540, 262, 672, 322), radius=10 * S, fill=dim[2])
    d.rectangle(box(532, 246, 680, 264), fill=(66, 54, 84))
    d.polygon(pts([(726, 322), (726, 252), (764, 222), (802, 252),
                   (802, 322)]), fill=dim[3])
    # main shelf the cast stands on
    d.polygon(pts([(84, 856), (940, 856), (940, 936), (84, 936)]),
              fill=(148, 188, 208))
    d.rectangle(box(84, 856, 940, 872), fill=(196, 224, 238))
    d.rectangle(box(84, 920, 940, 936), fill=(104, 142, 166))


def draw_clock(d):
    cx, cy, r = 770, 228, 48
    ellipse(d, cx, cy, r + 7, r + 7, fill=(70, 95, 120))
    ellipse(d, cx, cy, r, r, fill=(240, 246, 250))
    for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        ellipse(d, cx + dx * (r - 11), cy + dy * (r - 11), 4, 4,
                fill=(60, 80, 100))
    line(d, [(cx, cy), (cx, cy - r + 14)], (30, 40, 55), 7)   # minute: 00
    line(d, [(cx, cy), (cx + r - 20, cy)], (30, 40, 55), 9)   # hour: 3
    ellipse(d, cx, cy, 6, 6, fill=(200, 60, 70))


def draw_bulb_and_glow(img):
    glow = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    # interrogation cone from the bulb down onto the cake
    g.polygon(pts([(512, 150), (322, 862), (702, 862)]),
              fill=(170, 215, 245, 54))
    g.polygon(pts([(512, 150), (392, 862), (632, 862)]),
              fill=(200, 230, 250, 40))
    for r, a in ((300, 15), (210, 21), (130, 32), (76, 50)):
        ellipse(g, 512, 138, r, r * 0.82, fill=(255, 220, 140, a))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"),
              (0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle(box(490, 84, 534, 112), fill=(90, 105, 120))     # socket
    ellipse(d, 512, 142, 36, 42, fill=(255, 232, 160),
            outline=(214, 164, 70), width=4 * S)
    ellipse(d, 500, 128, 11, 15, fill=(255, 250, 225))


def shadow(d, cx, cy, rx):
    ellipse(d, cx, cy, rx, rx * 0.16, fill=(86, 122, 148))


def draw_cake(img):
    """The accused: big slice, fresh bite, tilted halo, crumbs, sweat."""
    layer = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    sponge = (248, 210, 146)
    pink = (244, 114, 160)
    # slice body: tip to the left, tall cut face to the right
    body = [(338, 800), (682, 800), (682, 548), (338, 692)]
    d.polygon(pts(body), fill=sponge + (255,))
    # jam layer through the middle
    d.polygon(pts([(338, 752), (682, 752), (682, 716), (338, 700)]),
              fill=(214, 62, 96, 255))
    # pink frosting cap along the slanted top, dripping down the tall face
    d.polygon(pts([(338, 692), (682, 548), (682, 606), (338, 738)]),
              fill=pink + (255,))
    for dx, dy, r in ((392, 726, 17), (486, 688, 20), (584, 652, 17),
                      (664, 632, 19)):
        ellipse(d, dx, dy, r, r + 12, fill=pink + (255,))
    # sprinkles on the frosting
    for i, (sx, sy) in enumerate(((400, 678), (452, 656), (512, 632),
                                  (566, 610), (622, 588), (430, 700),
                                  (540, 656))):
        col = [(90, 200, 230), (255, 240, 120), (150, 230, 150),
               (255, 255, 255)][i % 4]
        line(d, [(sx - 9, sy + 5), (sx + 9, sy - 5)], col + (255,), 7)
    # cherry near the tip, stem curling up
    line(d, [(410, 600), (436, 560), (464, 548)], (70, 130, 60, 255), 7)
    ellipse(d, 408, 622, 33, 31, fill=(206, 34, 58, 255))
    ellipse(d, 396, 610, 10, 8, fill=(255, 170, 180, 255))
    # punch the bite out of the top-right corner (scalloped tooth marks)
    alpha = layer.getchannel("A")
    ad = ImageDraw.Draw(alpha)
    for bx, by, br in ((714, 526, 80), (638, 498, 58), (700, 622, 62),
                       (688, 700, 54), (706, 762, 44), (702, 812, 42)):
        ellipse(ad, bx, by, br, br, fill=0)
    layer.putalpha(alpha)
    img.paste(layer, (0, 0), layer)

    d = ImageDraw.Draw(img)
    # plate under the slice
    ellipse(d, 512, 838, 228, 40, fill=(232, 242, 248),
            outline=(140, 175, 198), width=4 * S)
    ellipse(d, 512, 832, 188, 30, fill=(205, 226, 238))
    # loose crumbs: on the plate, and guiltily around its own mouth
    for cx, cy, r in ((392, 828, 8), (636, 836, 9), (588, 846, 6),
                      (448, 842, 6)):
        ellipse(d, cx, cy, r, r * 0.75, fill=(196, 140, 74))
    # surrender arms, hands up
    line(d, [(372, 748), (308, 640)], (226, 170, 96), 15)
    ellipse(d, 304, 632, 18, 18, fill=(248, 210, 146),
            outline=(30, 30, 40), width=3 * S)
    line(d, [(640, 752), (706, 652)], (226, 170, 96), 15)
    ellipse(d, 710, 644, 18, 18, fill=(248, 210, 146),
            outline=(30, 30, 40), width=3 * S)
    # face: eyes darting sideways, worried brows, wobbly innocent mouth
    eyes(d, 500, 700, 46, 27, look_x=13, look_y=-4, brow="worried")
    mouth = [(468 + i * 11, 762 + (7 if i % 2 else -7)) for i in range(7)]
    line(d, mouth, (120, 64, 40), 7)
    for cx, cy, r in ((458, 748, 7), (548, 752, 8), (522, 778, 6),
                      (486, 782, 5)):
        ellipse(d, cx, cy, r, r * 0.8, fill=(176, 116, 56))
    # sweat flying off both sides
    sweat(d, 318, 596, 24)
    sweat(d, 356, 512, 18)
    sweat(d, 676, 446, 17)
    # the tilted halo of total innocence, hovering just over the frosting
    halo = Image.new("RGBA", (244 * S, 98 * S), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse(box(14, 24, 230, 74), outline=(255, 208, 64, 255),
               width=14 * S)
    hd.ellipse(box(14, 24, 230, 74), outline=(255, 240, 170, 255),
               width=5 * S)
    halo = halo.rotate(13, resample=Image.BICUBIC, expand=True)
    img.paste(halo, (int((505 - halo.width / S / 2) * S),
                     int((542 - halo.height / S / 2) * S)), halo)


def draw_milk(d):
    shadow(d, 228, 866, 96)
    body = (246, 250, 252)
    # gabled carton
    d.polygon(pts([(152, 612), (228, 540), (304, 612)]), fill=(214, 232, 244))
    d.polygon(pts([(228, 540), (304, 612), (262, 612)]), fill=(176, 205, 226))
    d.rounded_rectangle(box(152, 612, 304, 862), radius=10 * S, fill=body)
    d.rectangle(box(152, 612, 304, 652), fill=(66, 140, 205))   # blue band
    ellipse(d, 228, 792, 44, 44, fill=(214, 236, 250),
            outline=(66, 140, 205), width=5 * S)
    ellipse(d, 228, 792, 20, 26, fill=(255, 255, 255))           # droplet
    d.polygon(pts([(228, 758), (212, 792), (244, 792)]), fill=(255, 255, 255))
    # furious face, glaring right at the cake
    eyes(d, 228, 700, 34, 21, look_x=9, brow="angry")
    line(d, [(206, 738), (250, 738)], (30, 40, 55), 8)
    # the other fist on its hip (accusing arm is drawn last, over the cake)
    line(d, [(156, 742), (112, 792), (150, 826)], (214, 232, 244), 16)


def draw_pickle_jar(d):
    shadow(d, 806, 866, 92)
    # pickles inside first, glass over them
    for px, tilt in ((758, -8), (806, 6), (852, -5)):
        d.rounded_rectangle(box(px - 25, 640, px + 25, 848),
                            radius=24 * S, fill=(96, 168, 74))
        for py in (690, 748, 806):
            ellipse(d, px + tilt, py, 6, 9, fill=(70, 138, 54))
    d.rounded_rectangle(box(722, 606, 890, 862), radius=22 * S,
                        fill=None, outline=(190, 224, 238), width=7 * S)
    d.rectangle(box(714, 566, 898, 610), fill=(204, 52, 64))    # red lid
    for lx in range(736, 890, 26):
        line(d, [(lx, 570), (lx, 606)], (168, 36, 48), 7)
    # three pickle faces glaring left through the glass
    for px in (758, 806, 852):
        eyes(d, px, 700, 13, 10, look_x=-5, brow="angry")
    line(d, [(792, 736), (820, 736)], (34, 70, 30), 6)


def draw_tomato(d):
    shadow(d, 168, 938, 72)
    ellipse(d, 168, 884, 66, 58, fill=(222, 56, 48))
    ellipse(d, 142, 856, 20, 13, fill=(255, 140, 124))
    for dx in (-30, -12, 8, 28):                                 # leafy top
        d.polygon(pts([(168, 836), (168 + dx, 812), (168 + dx + 16, 838)]),
                  fill=(70, 158, 74))
    line(d, [(168, 834), (176, 806)], (54, 128, 58), 8)
    eyes(d, 168, 884, 25, 16, look_x=7, look_y=-5, brow="angry")
    line(d, [(150, 916), (186, 916)], (110, 26, 24), 7)


def draw_egg(d):
    shadow(d, 862, 938, 64)
    d.ellipse(box(806, 800, 918, 940), fill=(250, 246, 238),
              outline=(205, 192, 168), width=4 * S)
    ellipse(d, 838, 838, 15, 22, fill=(255, 255, 255))
    eyes(d, 862, 874, 24, 15, look_x=-7, look_y=-5, brow="angry")
    line(d, [(844, 904), (880, 904)], (120, 100, 76), 7)


def draw_accusing_arms(d):
    """Every witness points at the cake. Drawn last so the arms and
    fingers land on top of the slice and the plate."""
    pointing_arm(d, (298, 736), (384, 694), (214, 232, 244))   # milk
    pointing_arm(d, (728, 744), (642, 700), (140, 200, 120))   # pickles
    pointing_arm(d, (224, 876), (306, 818), (222, 90, 80))     # tomato
    pointing_arm(d, (814, 874), (732, 820), (240, 232, 214))   # egg


def main():
    img = Image.new("RGB", (W * S, H * S), (8, 12, 30))
    d = ImageDraw.Draw(img)
    draw_fridge(d, img)
    draw_clock(d)
    draw_bulb_and_glow(img)
    d = ImageDraw.Draw(img)
    draw_milk(d)
    draw_pickle_jar(d)
    draw_cake(img)
    d = ImageDraw.Draw(img)
    draw_tomato(d)
    draw_egg(d)
    draw_accusing_arms(d)
    # cold mist curling along the shelf
    mist = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    md = ImageDraw.Draw(mist)
    for cx, cy, rx in ((300, 928, 170), (560, 940, 210), (800, 928, 160)):
        ellipse(md, cx, cy, rx, 26, fill=(210, 235, 250, 46))
    img = Image.alpha_composite(img.convert("RGBA"), mist).convert("RGB")
    img = img.resize((W, H), Image.LANCZOS)

    out_dir = "/output" if os.path.isdir("/output") else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    img.save(out_path, "PNG", optimize=True)

    # read-back validation against the gate: whole PNG, <=1024x1024, <=1 MiB
    size = os.path.getsize(out_path)
    with Image.open(out_path) as check:
        check.verify()
    with Image.open(out_path) as check:
        assert check.format == "PNG", check.format
        assert check.width <= 1024 and check.height <= 1024, check.size
        dims = check.size
    assert size <= 1_048_576, size
    print(f"wrote {out_path} ({dims[0]}x{dims[1]}, {size} bytes)")


if __name__ == "__main__":
    main()
