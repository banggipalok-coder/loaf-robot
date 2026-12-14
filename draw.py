#!/usr/bin/env python3
"""Render entry.png: a flour-dusted kitchen robot hoisting a lopsided sourdough.

Build tool only (Pillow). main.py does not import this file.
Canvas is drawn at 4x (4096x4096) and downscaled to 1024x1024 with LANCZOS.
Deterministic: fixed seed.
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

S = 4
W = 1024 * S
rng = random.Random(42)

OUT = Path(__file__).resolve().parent / "entry.png"


def x(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [x(x0), x(y0), x(x1), x(y1)]


def pts(seq):
    return [(x(a), x(b)) for a, b in seq]


def lerp(c1, c2, t):
    return tuple(int(round(a + (b - a) * t)) for a, b in zip(c1, c2))


# palette (warm)
CREAM_TOP = (255, 243, 214)
CREAM_BOT = (247, 214, 160)
WALL_DARK = (232, 190, 132)
WOOD = (166, 106, 58)
WOOD_DARK = (128, 76, 38)
WOOD_LIGHT = (199, 142, 82)
ENAMEL = (255, 248, 235)
ENAMEL_SH = (236, 214, 180)
SAGE = (116, 158, 140)
SAGE_DARK = (84, 124, 106)
COPPER = (196, 116, 62)
INK = (74, 48, 32)
AMBER = (255, 176, 32)
AMBER_HI = (255, 214, 110)
CRUST = (196, 124, 52)
CRUST_DARK = (150, 84, 30)
CRUST_LIGHT = (232, 168, 92)
SCORE = (250, 226, 170)
APRON = (255, 252, 244)
APRON_SH = (238, 224, 198)
TERRA = (206, 102, 70)
FLOUR = (255, 255, 255)
CHEEK = (250, 160, 140)


def vertical_gradient(top, bottom):
    grad = Image.new("RGB", (1, 1024))
    for yy in range(1024):
        grad.putpixel((0, yy), lerp(top, bottom, yy / 1023))
    return grad.resize((W, W))


def soft_ellipse(img, b, color, blur, alpha=255):
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box(*b), fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(x(blur)))
    img.alpha_composite(layer)


def blob(d, cx, cy, r, fill, wobble=0.35, n=14):
    """Smooth flour blob: a soft central ellipse plus overlapping puffs."""
    d.ellipse(box(cx - r, cy - r * 0.62, cx + r, cy + r * 0.62), fill=fill)
    for _ in range(7):
        ang = rng.uniform(0, 2 * math.pi)
        dist = r * rng.uniform(0.35, 0.8)
        pr = r * rng.uniform(0.32, 0.55)
        px = cx + dist * math.cos(ang)
        py = cy + dist * 0.62 * math.sin(ang)
        d.ellipse(box(px - pr, py - pr * 0.7, px + pr, py + pr * 0.7), fill=fill)


def speckles(d, cx, cy, rx, ry, count, rmin=2, rmax=7, alpha=230):
    for _ in range(count):
        px = cx + rng.uniform(-rx, rx)
        py = cy + rng.uniform(-ry, ry)
        r = rng.uniform(rmin, rmax)
        d.ellipse(box(px - r, py - r, px + r, py + r), fill=FLOUR + (alpha,))


def thick_line(d, p0, p1, width, fill):
    d.line([ (x(p0[0]), x(p0[1])), (x(p1[0]), x(p1[1])) ], fill=fill, width=x(width))
    for p in (p0, p1):
        r = width / 2
        d.ellipse(box(p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=fill)


def rotated_layer(w, h, draw_fn, angle_deg, cx, cy):
    """Draw on a small layer (1024-space w,h), rotate, paste centred at cx,cy."""
    layer = Image.new("RGBA", (x(w), x(h)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    draw_fn(d, w, h)
    rot = layer.rotate(angle_deg, resample=Image.BICUBIC, expand=True)
    img_holder.alpha_composite(rot, (x(cx) - rot.width // 2, x(cy) - rot.height // 2))


img = vertical_gradient(CREAM_TOP, CREAM_BOT).convert("RGBA")
img_holder = img
d = ImageDraw.Draw(img)

# ---- background: warm kitchen, kept minimal -------------------------------
# soft radial glow behind the robot
soft_ellipse(img, (180, 60, 860, 760), (255, 232, 170), blur=70, alpha=170)
soft_ellipse(img, (300, 140, 740, 600), (255, 244, 200), blur=55, alpha=150)
d = ImageDraw.Draw(img)

# window light, top-left (soft pale shape + light shaft)
d.rounded_rectangle(box(56, 62, 252, 300), radius=x(18), fill=(255, 250, 230, 255))
d.rounded_rectangle(box(56, 62, 252, 300), radius=x(18), outline=(214, 168, 108, 255), width=x(8))
d.line([ (x(154), x(66)), (x(154), x(296)) ], fill=(214, 168, 108, 255), width=x(7))
d.line([ (x(60), x(182)), (x(248), x(182)) ], fill=(214, 168, 108, 255), width=x(7))
shaft = Image.new("RGBA", (W, W), (0, 0, 0, 0))
sd = ImageDraw.Draw(shaft)
sd.polygon(pts([(80, 310), (260, 310), (470, 780), (250, 780)]), fill=(255, 246, 205, 70))
img.alpha_composite(shaft.filter(ImageFilter.GaussianBlur(x(18))))
d = ImageDraw.Draw(img)

# shelf silhouette, top-right corner clear of the loaf (low contrast jars)
d.rounded_rectangle(box(812, 252, 976, 268), radius=x(8), fill=(214, 168, 108, 255))
for jx, jw, jh in [(828, 38, 62), (878, 46, 80), (934, 34, 54)]:
    d.rounded_rectangle(box(jx, 252 - jh, jx + jw, 254), radius=x(10), fill=(230, 194, 140, 255))
    d.rounded_rectangle(box(jx + 5, 252 - jh - 10, jx + jw - 5, 252 - jh + 3), radius=x(6), fill=(206, 158, 98, 255))
# hanging lamp glow top centre-right
soft_ellipse(img, (700, 30, 900, 210), (255, 226, 150), blur=34, alpha=120)
d = ImageDraw.Draw(img)

# floor / counter band
d.rectangle(box(0, 812, 1024, 1024), fill=(222, 168, 104, 255))
d.rectangle(box(0, 812, 1024, 826), fill=(196, 140, 80, 255))
for fx in range(40, 1024, 150):
    d.line([ (x(fx), x(828)), (x(fx - 24), x(1024)) ], fill=(206, 150, 88, 255), width=x(5))
# big soft ground shadow under robot
soft_ellipse(img, (250, 800, 790, 920), (150, 96, 48), blur=26, alpha=110)
d = ImageDraw.Draw(img)

# ---- robot body ------------------------------------------------------------
# legs / feet
for fx in (440, 584):
    d.rounded_rectangle(box(fx - 34, 792, fx + 34, 856), radius=x(20), fill=SAGE_DARK + (255,))
    d.ellipse(box(fx - 58, 842, fx + 58, 884), fill=COPPER + (255,))
    d.ellipse(box(fx - 58, 842, fx + 58, 866), fill=(222, 148, 92, 255))

# body (rounded, sage)
d.rounded_rectangle(box(358, 578, 666, 818), radius=x(88), fill=SAGE + (255,))
d.rounded_rectangle(box(358, 578, 666, 818), radius=x(88), outline=SAGE_DARK + (255,), width=x(7))
# body shading crescent (right)
soft_ellipse(img, (545, 570, 710, 825), SAGE_DARK, blur=30, alpha=70)
d = ImageDraw.Draw(img)

# apron
d.rounded_rectangle(box(392, 606, 632, 802), radius=x(56), fill=APRON + (255,))
d.rounded_rectangle(box(392, 606, 632, 802), radius=x(56), outline=APRON_SH + (255,), width=x(6))
# apron bib + straps
d.polygon(pts([(452, 606), (572, 606), (596, 668), (428, 668)]), fill=APRON + (255,))
d.line([ (x(452), x(606)), (x(420), x(566)) ], fill=TERRA + (255,), width=x(13))
d.line([ (x(572), x(606)), (x(604), x(566)) ], fill=TERRA + (255,), width=x(13))
# apron pocket with terracotta trim
d.rounded_rectangle(box(462, 706, 562, 778), radius=x(16), fill=(255, 246, 226, 255), outline=TERRA + (255,), width=x(6))
# flour dusted all over apron
for (fx, fy, fr) in [(452, 640, 34), (566, 688, 28), (512, 762, 30), (430, 730, 20), (596, 630, 18)]:
    blob(d, fx, fy, fr, FLOUR + (215,))
speckles(d, 512, 700, 105, 95, 60, 2, 6, 220)
# a flour handprint smudge on apron
blob(d, 548, 648, 16, FLOUR + (235,), wobble=0.2)

# ---- arms raised OUTSIDE the head silhouette so both read clearly ---------
# left arm: shoulder -> elbow out -> up to board left end (higher side)
thick_line(d, (384, 620), (272, 478), 52, SAGE_DARK + (255,))
thick_line(d, (272, 478), (240, 268), 46, SAGE + (255,))
# right arm: shoulder -> elbow out -> up to board right end (lower, sagging side)
thick_line(d, (640, 620), (758, 500), 52, SAGE_DARK + (255,))
thick_line(d, (758, 500), (792, 378), 46, SAGE + (255,))
# hands (mitts) gripping the board ends, clear of the loaf
d.ellipse(box(196, 222, 282, 304), fill=COPPER + (255,))
d.ellipse(box(196, 222, 282, 304), outline=(160, 88, 44, 255), width=x(6))
d.ellipse(box(752, 336, 836, 418), fill=COPPER + (255,))
d.ellipse(box(752, 336, 836, 418), outline=(160, 88, 44, 255), width=x(6))
# flour on hands/arms
blob(d, 239, 262, 20, FLOUR + (220,))
blob(d, 794, 376, 18, FLOUR + (220,))
speckles(d, 272, 470, 20, 80, 10, 2, 5, 200)
speckles(d, 758, 500, 20, 70, 10, 2, 5, 200)

# ---- head ------------------------------------------------------------------
# soft shadow of loaf/board onto head top
soft_ellipse(img, (340, 300, 700, 430), (170, 120, 66), blur=22, alpha=70)
d = ImageDraw.Draw(img)

# ear caps
d.ellipse(box(306, 452, 362, 538), fill=COPPER + (255,))
d.ellipse(box(662, 452, 718, 538), fill=COPPER + (255,))
d.ellipse(box(320, 472, 348, 518), fill=(222, 148, 92, 255))
d.ellipse(box(676, 472, 704, 518), fill=(222, 148, 92, 255))

# head dome (near-round)
d.ellipse(box(338, 318, 686, 624), fill=ENAMEL + (255,))
d.ellipse(box(338, 318, 686, 624), outline=ENAMEL_SH + (255,), width=x(7))
# face shading bottom
soft_ellipse(img, (368, 510, 660, 635), ENAMEL_SH, blur=26, alpha=80)
d = ImageDraw.Draw(img)
# rim light, top-left of dome (subtle)
d.arc(box(354, 330, 672, 612), start=168, end=242, fill=(255, 255, 255, 150), width=x(8))

# ONE large glowing amber eye, squinting proudly: a narrow amber almond
# with a single thick upper-lid line. Narrow = squint, amber = glowing.
soft_ellipse(img, (398, 404, 626, 540), AMBER, blur=30, alpha=110)  # glow
d = ImageDraw.Draw(img)
d.ellipse(box(422, 440, 602, 522), fill=AMBER + (255,))
d.ellipse(box(422, 440, 602, 522), outline=(196, 116, 10, 255), width=x(6))
# glowing core + glint
d.ellipse(box(458, 462, 536, 504), fill=AMBER_HI + (255,))
d.ellipse(box(470, 468, 502, 488), fill=(255, 244, 200, 255))
# thick upper eyelid line following the almond top (the squint)
d.arc(box(420, 436, 604, 526), start=182, end=358, fill=INK + (255,), width=x(15))

# small proud smile
d.arc(box(470, 532, 554, 592), start=20, end=160, fill=INK + (255,), width=x(11))
# rosy cheeks
soft_ellipse(img, (374, 508, 448, 560), CHEEK, blur=12, alpha=170)
soft_ellipse(img, (576, 508, 650, 560), CHEEK, blur=12, alpha=170)
d = ImageDraw.Draw(img)

# flour dusted across face: forehead patch, side smudge, cheek dust (soft, sparse)
blob(d, 424, 366, 23, FLOUR + (215,))
blob(d, 602, 404, 18, FLOUR + (195,))
blob(d, 408, 538, 13, FLOUR + (175,))
speckles(d, 512, 440, 150, 105, 24, 2, 5, 195)
speckles(d, 512, 342, 105, 20, 10, 2, 4, 200)

# ---- board + lopsided loaf (the joke, centre-top) --------------------------
def draw_board(dd, w, h):
    dd.rounded_rectangle([x(6), x(h / 2 - 22), x(w - 6), x(h / 2 + 22)], radius=x(20), fill=WOOD + (255,))
    dd.rounded_rectangle([x(6), x(h / 2 - 22), x(w - 6), x(h / 2 + 2)], radius=x(18), fill=WOOD_LIGHT + (255,))
    for gy in (-10, 6):
        dd.line([ (x(30), x(h / 2 + gy)), (x(w - 70), x(h / 2 + gy)) ], fill=WOOD_DARK + (110,), width=x(4))

# board tilts down to the right (about to slide); hands grip its ends,
# held clear above the head
rotated_layer(580, 90, draw_board, -12, 512, 302)
d = ImageDraw.Draw(img)


def draw_loaf(dd, w, h):
    # Loaf PROFILE (not a full ellipse): a tall dome with a flat base on the
    # left, and a much lower, flatter slumped shoulder on the right, so the
    # boule clearly sags to one side. Sag drawn first; main dome covers the
    # join.
    base = 300
    # slumped right shoulder: low wide dome, flat base
    dd.pieslice([x(290), x(178), x(546), x(352)], start=180, end=360, fill=CRUST + (255,))
    dd.rectangle([x(290), x(265), x(546), x(base)], fill=CRUST + (255,))
    # main tall dome
    dd.pieslice([x(26), x(20), x(428), x(320)], start=180, end=360, fill=CRUST + (255,))
    dd.rectangle([x(26), x(170), x(428), x(base)], fill=CRUST + (255,))
    # gentle side bulges so the loaf is not a straight-sided tin shape
    dd.pieslice([x(2), x(150), x(86), x(base)], start=90, end=270, fill=CRUST + (255,))
    dd.pieslice([x(502), x(230), x(570), x(base)], start=270, end=90, fill=CRUST + (255,))
    # baked-base shading: soft gradient strips deepening toward the base
    for i in range(5):
        yy = 262 + i * 7
        dd.rectangle([x(30), x(yy), x(542), x(yy + 7)], fill=CRUST_DARK + (26 + i * 24,))
    # warm highlight on the dome (soft, small)
    dd.ellipse([x(96), x(58), x(222), x(108)], fill=CRUST_LIGHT + (95,))
    # crust speckle texture (kept inside the silhouette)
    placed = 0
    while placed < 36:
        px = rng.uniform(48, w - 48)
        py = rng.uniform(56, base - 24)
        if py < 150 and not (110 < px < 350):
            continue
        r = rng.uniform(2, 4)
        dd.ellipse([x(px - r), x(py - r), x(px + r), x(py + r)], fill=CRUST_DARK + (85,))
        placed += 1
    # flour dusting on crust
    for (fx, fy, fr) in [(150, 92, 24), (292, 78, 18), (472, 208, 15)]:
        dd.ellipse([x(fx - fr), x(fy - fr * 0.55), x(fx + fr), x(fy + fr * 0.55)], fill=(250, 238, 210, 170))
    # score marks: bold pale arcs bowing with the dome curve across the
    # upper loaf, the last drooping onto the slumped shoulder
    for (sx0, sy0, sx1, sy1) in [(102, 104, 246, 196), (228, 88, 372, 180), (398, 196, 516, 262)]:
        dd.arc([x(sx0), x(sy0 + 7), x(sx1), x(sy1 + 7)], start=202, end=338, fill=CRUST_DARK + (140,), width=x(8))
        dd.arc([x(sx0), x(sy0), x(sx1), x(sy1)], start=202, end=338, fill=SCORE + (255,), width=x(13))
    # outlines: main dome, slumped shoulder, bulged sides and flat base
    dd.arc([x(26), x(20), x(428), x(320)], start=180, end=360, fill=CRUST_DARK + (255,), width=x(7))
    dd.arc([x(290), x(178), x(546), x(352)], start=272, end=360, fill=CRUST_DARK + (255,), width=x(7))
    dd.arc([x(2), x(150), x(86), x(base)], start=90, end=270, fill=CRUST_DARK + (255,), width=x(7))
    dd.arc([x(502), x(230), x(570), x(base)], start=270, end=90, fill=CRUST_DARK + (255,), width=x(7))
    dd.line([ (x(26), x(base)), (x(546), x(base)) ], fill=CRUST_DARK + (255,), width=x(7))

# loaf leans 12 degrees with the board, sliding toward the low (right) end
rotated_layer(560, 320, draw_loaf, -12, 498, 168)
d = ImageDraw.Draw(img)

# a few crumbs tumbling off the sliding edge
for (cx0, cy0, cr) in [(800, 330, 9), (830, 388, 7), (788, 424, 6)]:
    d.ellipse(box(cx0 - cr, cy0 - cr, cx0 + cr, cy0 + cr), fill=CRUST + (255,))

# ---- tipped flour bag + spill at its feet ----------------------------------
def draw_bag(dd, w, h):
    # soft sack lying on its side: plump rounded body, folded cuff, open mouth
    dd.rounded_rectangle([x(14), x(44), x(w - 52), x(h - 14)], radius=x(62), fill=(232, 214, 182, 255))
    dd.rounded_rectangle([x(14), x(44), x(w - 52), x(h - 14)], radius=x(62), outline=(198, 168, 120, 255), width=x(7))
    dd.ellipse([x(30), x(58), x(150), x(120)], fill=(244, 230, 200, 255))  # plump highlight
    # folded cuff band near the mouth
    dd.polygon([(x(w - 78), x(50)), (x(w - 44), x(62)), (x(w - 44), x(h - 40)), (x(w - 78), x(h - 26))], fill=(220, 196, 154, 255))
    # open mouth with flour inside (kept low so the spill covers its rim)
    dd.ellipse([x(w - 50), x(112), x(w - 10), x(h - 34)], fill=(120, 96, 64, 255))
    dd.ellipse([x(w - 43), x(124), x(w - 17), x(h - 50)], fill=FLOUR + (255,))
    # small stitched label with a wheat sprig (no text)
    dd.rounded_rectangle([x(58), x(96), x(138), x(156)], radius=x(10), fill=(250, 242, 220, 255), outline=TERRA + (255,), width=x(5))
    dd.line([ (x(98), x(146)), (x(98), x(108)) ], fill=(196, 140, 62, 255), width=x(5))
    for wy in (116, 128, 140):
        dd.line([ (x(98), x(wy)), (x(84), x(wy - 8)) ], fill=(196, 140, 62, 255), width=x(4))
        dd.line([ (x(98), x(wy)), (x(112), x(wy - 8)) ], fill=(196, 140, 62, 255), width=x(4))
    for (fx, fy, fr) in [(86, 70, 18), (176, 158, 15)]:
        dd.ellipse([x(fx - fr), x(fy - fr * 0.6), x(fx + fr), x(fy + fr * 0.6)], fill=FLOUR + (210,))

rotated_layer(290, 220, draw_bag, 10, 205, 852)
d = ImageDraw.Draw(img)
# spill spreading from the bag mouth across the floor (flat puddle)
d.ellipse(box(268, 858, 540, 922), fill=FLOUR + (235,))
blob(d, 368, 884, 52, FLOUR + (240,))
blob(d, 458, 898, 34, FLOUR + (220,))
speckles(d, 420, 896, 140, 22, 26, 2, 5, 225)
# small flour pile + footprints of dust near robot feet
blob(d, 512, 872, 30, FLOUR + (200,))
speckles(d, 560, 880, 90, 18, 22, 2, 5, 210)

# ---- flour dust motes in the light -----------------------------------------
motes = Image.new("RGBA", (W, W), (0, 0, 0, 0))
md = ImageDraw.Draw(motes)
for _ in range(22):
    px = rng.uniform(90, 940)
    py = rng.uniform(80, 820)
    r = rng.uniform(3, 6)
    md.ellipse(box(px - r, py - r, px + r, py + r), fill=(255, 252, 240, rng.randint(55, 110)))
img.alpha_composite(motes.filter(ImageFilter.GaussianBlur(x(1.6))))
d = ImageDraw.Draw(img)
# a few crisp foreground motes near the loaf
for _ in range(10):
    px = rng.uniform(260, 780)
    py = rng.uniform(120, 440)
    r = rng.uniform(2, 4)
    d.ellipse(box(px - r, py - r, px + r, py + r), fill=(255, 255, 255, 215))

# ---- gentle warm vignette ---------------------------------------------------
vig = Image.new("RGBA", (W, W), (0, 0, 0, 0))
vd = ImageDraw.Draw(vig)
vd.ellipse(box(-260, -200, 1284, 1224), outline=(150, 96, 40, 90), width=x(180))
img.alpha_composite(vig.filter(ImageFilter.GaussianBlur(x(90))))

final = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
final.save(OUT, format="PNG", optimize=True)
print(f"wrote {OUT} {final.size} {OUT.stat().st_size} bytes")
