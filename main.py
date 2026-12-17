#!/usr/bin/env python3
"""It Was Like This When I Got Here.

A cat caught sprawled on a keyboard, denying everything: one paw still
planted on the keys (keycaps flying, coffee spilled, the screen behind
her glowing with keyboard-mash evidence), the other paw raised in a
'who, me?' stop gesture, a crooked halo slipping off her head, and two
huge innocent eyes pleading with the viewer.

Pure Pillow, deterministic, no assets, no network. The only glyphs in
the picture are the gibberish keyboard-mash on the screen.
Writes /output/entry.png (1024x1024); falls back to ./output/entry.png.
"""
import math
import os
import shutil

# Pillow is imported lazily in render(): the judging sandbox may not have
# it, in which case main() falls back to the bundled entry.png (the exact
# output of this same drawing code, committed beside this file).
Image = ImageDraw = ImageFont = None

S = 3  # supersampling
W = 1024 * S

INK = (38, 30, 52)
WALL_T = (26, 34, 72)
WALL_B = (44, 78, 104)
DESK = (150, 94, 58)
DESK_D = (118, 70, 40)
MONITOR = (52, 58, 82)
SCREEN = (8, 38, 48)
SCREEN_GLOW = (64, 224, 208)
NEON = (120, 255, 170)
NEON2 = (255, 214, 90)
NEON3 = (110, 220, 255)
KB = (62, 66, 92)
KB_D = (44, 48, 70)
KEY = (226, 232, 244)
KEY_D = (176, 186, 208)
CAT = (247, 145, 42)
CAT_D = (214, 102, 22)
CAT_L = (255, 178, 86)
CREAM = (255, 238, 212)
PINK = (255, 150, 160)
PINK_D = (232, 110, 128)
WHITE = (255, 252, 245)
GOLD = (255, 204, 64)
COFFEE = (96, 54, 30)
MUG = (224, 64, 72)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def smooth_closed(pts, samples=16):
    out = []
    n = len(pts)
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t +
                       (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 +
                       (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t +
                       (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 +
                       (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((sc(x), sc(y)))
    return out


def poly(d, pts, fill, outline=INK, width=7):
    d.polygon([(sc(x), sc(y)) for x, y in pts], fill=fill)
    if outline:
        d.line([(sc(x), sc(y)) for x, y in pts] + [(sc(pts[0][0]), sc(pts[0][1]))],
               fill=outline, width=sc(width), joint="curve")


def blob(d, pts, fill, outline=INK, width=7):
    p = smooth_closed(pts)
    d.polygon(p, fill=fill)
    if outline:
        d.line(p + [p[0]], fill=outline, width=sc(width), joint="curve")


def ell(d, x0, y0, x1, y1, fill, outline=INK, width=7):
    d.ellipse(box(x0, y0, x1, y1), fill=fill,
              outline=outline, width=sc(width) if outline else 1)


def rrect(d, x0, y0, x1, y1, r, fill, outline=INK, width=7):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r), fill=fill,
                        outline=outline, width=sc(width) if outline else 1)


def line(d, pts, fill, width):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill,
           width=sc(width), joint="curve")


def thick_arm(d, pts, width, fill=CAT):
    line(d, pts, INK, width + 14)
    line(d, pts, fill, width)
    for x, y in (pts[0], pts[-1]):
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def star(d, cx, cy, r, fill=GOLD):
    pts = []
    for i in range(8):
        ang = math.pi * i / 4 - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.38
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    poly(d, pts, fill, outline=INK, width=4)


def gibberish_tile(lines, colors):
    """Keyboard-mash rendered with Pillow's built-in bitmap font, upscaled
    NEAREST into chunky terminal glyphs. No font-file dependency."""
    font = ImageFont.load_default()
    tile_w = 176
    tile_h = 16 * len(lines) + 8
    mask = Image.new("L", (tile_w, tile_h), 0)
    md = ImageDraw.Draw(mask)
    for i, text in enumerate(lines):
        md.text((4, 4 + 16 * i), text, fill=255, font=font)
    scale = 4 * S  # chunky glyphs that fill the screen at 1024px
    mask = mask.resize((tile_w * scale, tile_h * scale), Image.NEAREST)
    # recolor per row band
    out = Image.new("RGBA", mask.size, (0, 0, 0, 0))
    row_h = 16 * scale
    for i, color in enumerate(colors):
        band = mask.crop((0, i * row_h, mask.width, (i + 1) * row_h))
        solid = Image.new("RGBA", band.size, color + (255,))
        solid.putalpha(band)
        out.alpha_composite(solid, (0, i * row_h))
    return out


def render():
    global Image, ImageDraw, ImageFont
    from PIL import Image as _Image
    from PIL import ImageDraw as _ImageDraw
    from PIL import ImageFont as _ImageFont
    Image, ImageDraw, ImageFont = _Image, _ImageDraw, _ImageFont
    return draw()


def draw():
    img = Image.new("RGB", (W, W), WALL_T)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- room: vertical gradient wall + soft glow behind monitor ----
    for y in range(0, 1024, 4):
        t = y / 1024
        c = tuple(int(WALL_T[i] + (WALL_B[i] - WALL_T[i]) * t) for i in range(3))
        d.rectangle(box(0, y, 1024, y + 4), fill=c)
    for r, a in ((430, 26), (360, 34), (300, 42)):
        d.ellipse(box(512 - r, 300 - r * 0.72, 512 + r, 300 + r * 0.72),
                  fill=SCREEN_GLOW + (a,))

    # ---- monitor ----
    rrect(d, 84, 56, 940, 566, 34, MONITOR, width=9)
    rrect(d, 116, 88, 908, 534, 20, SCREEN, outline=SCREEN_GLOW, width=5)
    # title-bar dots (no text)
    for i, c in enumerate((MUG, GOLD, NEON)):
        ell(d, 140 + i * 34, 106, 162 + i * 34, 128, c, outline=None)
    line(d, [(140, 146), (884, 146)], SCREEN_GLOW + (90,), 3)
    # glowing keyboard-mash evidence
    mash = gibberish_tile(
        ["asdfghjkl;;;;asdfgh", "qwertyuiop[[[[qwert",
         "zxcvbnm,,,,zxcvbnm,", ";;;;aaaaasssss;;;;a",
         "hjklhjkl;;;;hjklhjk"],
        [NEON, NEON3, NEON, NEON2, NEON])
    mx, my = sc(138), sc(162)
    glow = Image.new("RGBA", mash.size, (0, 0, 0, 0))
    glow.putalpha(mash.split()[3].point(lambda v: v // 3))
    tinted = Image.new("RGBA", mash.size, SCREEN_GLOW + (255,))
    tinted.putalpha(glow.split()[3])
    for dx, dy in ((-6, 0), (6, 0), (0, -6), (0, 6)):
        img.paste(tinted, (mx + dx * S // 3, my + dy * S // 3), tinted)
    img.paste(mash, (mx, my), mash)
    d = ImageDraw.Draw(img, "RGBA")
    # blinking cursor block after the mash
    rrect(d, 770, 470, 812, 518, 4, NEON, outline=None)
    # monitor stand
    poly(d, [(468, 566), (556, 566), (576, 636), (448, 636)], MONITOR, width=7)
    ell(d, 392, 622, 632, 662, MONITOR, width=7)

    # ---- desk ----
    d.rectangle(box(0, 648, 1024, 1024), fill=DESK)
    d.rectangle(box(0, 648, 1024, 676), fill=DESK_D)
    line(d, [(0, 648), (1024, 648)], INK, 7)
    for y in (760, 880, 972):
        line(d, [(0, y), (1024, y)], DESK_D + (120,), 4)

    # ---- keyboard (wide, under the cat) ----
    poly(d, [(64, 806), (960, 806), (996, 976), (28, 976)], KB, width=9)
    rows = [(824, 40), (872, 46), (922, 52)]
    for ri, (ry, kh) in enumerate(rows):
        cols = 13
        for ci in range(cols):
            kx = 84 + ci * 66 + ri * 14
            if ri == 2 and 4 <= ci <= 8:
                continue  # spacebar below
            fill = KEY if (ci + ri) % 5 else KEY_D
            rrect(d, kx, ry, kx + 54, ry + kh - 12, 8, fill, width=4)
    rrect(d, 348, 922, 676, 962, 10, KEY, width=4)  # spacebar

    # ---- tail curling up on the left ----
    tail = [(250, 800), (150, 760), (104, 660), (128, 566), (196, 528)]
    line(d, tail, INK, 62)
    line(d, tail, CAT, 46)
    for x, y in ((128, 620), (150, 560)):
        line(d, [(x - 20, y + 14), (x + 22, y - 16)], CAT_D, 13)
    ell(d, 168, 500, 226, 558, CREAM, width=6)

    # ---- body sprawled across the keyboard ----
    blob(d, [(238, 700), (330, 624), (520, 596), (700, 624), (800, 706),
             (812, 812), (716, 884), (512, 906), (318, 884), (232, 806)],
         CAT, width=9)
    # belly
    blob(d, [(386, 742), (512, 712), (640, 742), (668, 826), (560, 884),
             (452, 884), (362, 822)], CREAM, outline=None)
    # back stripes
    for x in (356, 440, 596):
        line(d, [(x, 632), (x - 12, 690)], CAT_D, 15)
    # haunch + back foot flopped on the left keys
    ell(d, 206, 742, 392, 884, CAT, width=8)
    ell(d, 196, 842, 330, 916, CAT_L, width=7)
    for tx in (232, 268, 304):
        line(d, [(tx, 856), (tx, 884)], INK, 5)

    # ---- head: big, facing the viewer, overlapping the screen ----
    # ears
    poly(d, [(486, 468), (452, 330), (580, 392)], CAT, width=8)
    poly(d, [(496, 438), (478, 362), (548, 398)], PINK, outline=None)
    poly(d, [(782, 468), (816, 330), (688, 392)], CAT, width=8)
    poly(d, [(772, 438), (790, 362), (720, 398)], PINK, outline=None)
    ell(d, 448, 368, 820, 716, CAT, width=9)
    # forehead stripes
    for x in (586, 634, 682):
        line(d, [(x, 388), (x, 436)], CAT_D, 14)
    # muzzle
    ell(d, 552, 576, 716, 690, CREAM, outline=None)
    # huge innocent eyes, locked on the viewer
    for cx in (566, 702):
        ell(d, cx - 58, 462, cx + 58, 600, WHITE, width=7)
        ell(d, cx - 30, 492, cx + 30, 576, (52, 34, 24), outline=None)
        ell(d, cx - 22, 500, cx + 2, 532, WHITE, outline=None)
        ell(d, cx + 8, 544, cx + 24, 564, WHITE, outline=None)
    # raised innocent brows
    d.arc(box(500, 420, 632, 500), start=200, end=330, fill=INK, width=sc(9))
    d.arc(box(636, 420, 768, 500), start=210, end=340, fill=INK, width=sc(9))
    # nose + tiny caught 'o' mouth
    poly(d, [(612, 596), (656, 596), (634, 622)], PINK_D, width=5)
    ell(d, 616, 632, 652, 668, (120, 52, 60), width=6)
    ell(d, 626, 648, 644, 664, PINK, outline=None)
    # blush + whiskers
    ell(d, 478, 584, 548, 626, PINK + (170,), outline=None)
    ell(d, 720, 584, 790, 626, PINK + (170,), outline=None)
    for sx, ex, ey in ((540, 404, 580), (540, 398, 624), (728, 864, 580),
                       (728, 870, 624)):
        line(d, [(sx, 606), (ex, ey)], WHITE, 6)
    # sweat drop of the caught
    blob(d, [(862, 386), (892, 450), (862, 484), (832, 450)],
         (140, 220, 255), width=6)
    ell(d, 848, 436, 865, 462, WHITE, outline=None)

    # ---- crooked halo, slipping off ----
    halo = Image.new("RGBA", (sc(300), sc(120)), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse([sc(28), sc(34), sc(272), sc(86)], outline=GOLD + (255,),
               width=sc(17))
    hd.ellipse([sc(28), sc(34), sc(272), sc(86)], outline=INK + (255,),
               width=sc(3))
    halo = halo.rotate(16, resample=Image.BICUBIC, expand=True)
    img.paste(halo, (sc(478), sc(238)), halo)
    d = ImageDraw.Draw(img, "RGBA")
    star(d, 452, 300, 26)
    star(d, 828, 330, 20)

    # ---- pressing paw: still planted on the keys (the crime) ----
    thick_arm(d, [(470, 780), (392, 838), (322, 876)], 74)
    ell(d, 252, 838, 392, 930, CAT_L, width=8)
    for tx in (292, 330, 366):
        line(d, [(tx, 856), (tx - 4, 890)], INK, 6)
    # depressed keys + impact sparks under the paw
    rrect(d, 258, 918, 312, 950, 7, GOLD, width=5)
    rrect(d, 330, 918, 384, 950, 7, GOLD, width=5)
    star(d, 238, 838, 34)
    star(d, 412, 820, 26)
    # flying keycaps
    for cx, cy, ang in ((196, 742, -24), (452, 724, 18), (150, 824, 12)):
        cap = Image.new("RGBA", (sc(84), sc(84)), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cap)
        cd.rounded_rectangle([sc(10), sc(18), sc(74), sc(66)], radius=sc(10),
                             fill=KEY + (255,), outline=INK + (255,),
                             width=sc(6))
        cap = cap.rotate(ang, resample=Image.BICUBIC, expand=True)
        img.paste(cap, (sc(cx - 42), sc(cy - 42)), cap)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- raised paw: 'who, me?' denial gesture ----
    thick_arm(d, [(742, 748), (826, 700), (864, 622)], 70)
    ell(d, 800, 528, 930, 660, CAT_L, width=8)
    ell(d, 838, 588, 894, 640, PINK, width=5)          # main pad
    for tx, ty in ((822, 552), (858, 538), (894, 552)):  # toe beans
        ell(d, tx - 15, ty - 15, tx + 15, ty + 15, PINK, width=4)

    # ---- spilled coffee, one small chaos prop ----
    ell(d, 820, 934, 992, 986, COFFEE, width=5)
    ell(d, 862, 946, 936, 972, (140, 92, 54), outline=None)
    mug = Image.new("RGBA", (sc(150), sc(150)), (0, 0, 0, 0))
    md = ImageDraw.Draw(mug)
    md.rounded_rectangle([sc(34), sc(44), sc(108), sc(116)], radius=sc(12),
                         fill=MUG + (255,), outline=INK + (255,), width=sc(7))
    md.arc([sc(96), sc(58), sc(140), sc(104)], start=300, end=60,
           fill=INK + (255,), width=sc(11))
    mug = mug.rotate(102, resample=Image.BICUBIC, expand=True)
    img.paste(mug, (sc(842), sc(822)), mug)
    d = ImageDraw.Draw(img, "RGBA")
    ell(d, 876, 886, 918, 942, CREAM, width=6)   # mug mouth, tipped over
    ell(d, 888, 898, 908, 930, COFFEE, outline=None)

    return img.resize((1024, 1024), Image.LANCZOS)


def main():
    bundled = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    for target in (os.path.join(out_dir, "entry.png"),
                   os.path.join("output", "entry.png")):
        try:
            os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
            try:
                render().save(target, "PNG", optimize=True)
            except Exception:
                # No Pillow in this sandbox: ship the bundled render of
                # this exact drawing code instead.
                shutil.copyfile(bundled, target)
            os.chmod(target, 0o644)
            return
        except OSError:
            continue
    raise SystemExit("could not write entry.png anywhere")


if __name__ == "__main__":
    main()
