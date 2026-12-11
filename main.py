#!/usr/bin/env python3
"""The Fridge at 3 A.M. - campfire ghost story, v2.

One frame, no words: the food has unscrewed the fridge bulb, built a
campfire out of it, and a cheese wedge is telling a ghost story. Its
shadow looms on the back wall as a clawed monster while the pickle and
the egg clutch each other and toast marshmallows. The clock says 3:00.

Stdlib only, deterministic. Drawn with flat scanline primitives at 2x,
box-downsampled, encoded as a 1024x1024 PNG with zlib/struct.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2
SW, SH = W * SS, H * SS
buf = bytearray(SW * SH * 3)


def C(hexs):
    return bytes((int(hexs[0:2], 16), int(hexs[2:4], 16), int(hexs[4:6], 16)))


# palette: cold fridge night vs warm bulb-fire
NAVY = C("0b1626")
FRAME = C("7e97a8")
FRAME_D = C("54707f")
WALL_T = C("2e5a66")
WALL_B = C("4d8894")
SHADOW = C("12283d")
SHADOW_EYE = C("bfe8dd")
GLOW1 = C("54857f")
GLOW2 = C("9c9668")
GLOW3 = C("e8cf8a")
CHEESE = C("f7b733")
CHEESE_D = C("e08e12")
CHEESE_HOLE = C("f9cf6b")
PICKLE = C("57b84c")
PICKLE_D = C("3d9440")
PICKLE_L = C("8fd97e")
EGG = C("fdf3e0")
YOLK = C("f59e1b")
BULB = C("fff3c4")
FLAME_O = C("f97316")
FLAME_Y = C("fbbf24")
LOG = C("8a5a33")
CELERY = C("4c9a52")
INK = C("1c2733")
WHITE = C("ffffff")
CREAM = C("f7ead0")
RED = C("e5484d")
PINK = C("f6a5a5")
MILK = C("f4f8fb")
MILK_BLUE = C("3b82c4")
SHELF = C("cfe6ea")
DRAWER = C("6fa8b4")


CLIP = None  # (x0, y0, x1, y1) in canvas units, or None


def span(y, x0, x1, col):
    if y < 0 or y >= SH:
        return
    if CLIP is not None:
        if y < CLIP[1] * SS or y > CLIP[3] * SS:
            return
        x0 = max(x0, CLIP[0] * SS)
        x1 = min(x1, CLIP[2] * SS)
    x0 = max(0, x0)
    x1 = min(SW - 1, x1)
    if x1 < x0:
        return
    i = (y * SW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = col * (x1 - x0 + 1)


def rect(x, y, w, h, col):
    x, y, w, h = int(x * SS), int(y * SS), int(w * SS), int(h * SS)
    for yy in range(y, y + h):
        span(yy, x, x + w - 1, col)


def ellipse(cx, cy, rx, ry, col):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    y0, y1 = int(cy - ry), int(cy + ry)
    for yy in range(y0, y1 + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(yy, int(cx - dx), int(cx + dx), col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def polygon(pts, col):
    p = [(x * SS, y * SS) for x, y in pts]
    ys = [q[1] for q in p]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(p)):
            x1, y1 = p[i]
            x2, y2 = p[(i + 1) % len(p)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, int(xs[i]), int(xs[i + 1]), col)


def thick_line(x1, y1, x2, y2, w, col):
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(2, int(dist / max(2.0, w * 0.35)))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, col)


def polyline(pts, w, col):
    for i in range(len(pts) - 1):
        thick_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], w, col)


def rrect(x, y, w, h, r, col):
    rect(x + r, y, w - 2 * r, h, col)
    rect(x, y + r, w, h - 2 * r, col)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        circle(cx, cy, r, col)


def claw_hand(cx, cy, r, col, flip=1):
    circle(cx, cy, r, col)
    for dx, dy in ((-0.95, -0.75), (-0.3, -1.15), (0.45, -1.1), (1.0, -0.55)):
        thick_line(cx, cy, cx + flip * dx * r * 1.25, cy + dy * r * 1.25,
                   r * 0.52, col)


def eye(cx, cy, r, look_x=0, look_y=0):
    circle(cx, cy, r, WHITE)
    circle(cx + look_x, cy + look_y, r * 0.48, INK)
    circle(cx + look_x - r * 0.16, cy + look_y - r * 0.18, r * 0.16, WHITE)


def scared_mouth(cx, cy, rx, ry):
    ellipse(cx, cy, rx, ry, C("5b2a20"))
    ellipse(cx, cy + ry * 0.45, rx * 0.55, ry * 0.42, RED)


def draw():
    # ---- room + fridge shell -------------------------------------------
    rect(0, 0, W, H, NAVY)
    for sx, sy in ((36, 180), (988, 260), (30, 640), (992, 700), (60, 920)):
        circle(sx, sy, 3, C("33506e"))
    rrect(52, 36, 920, 952, 56, FRAME_D)
    rrect(66, 50, 892, 924, 48, FRAME)
    # interior wall, banded gradient (dark top = 3 a.m.)
    for i in range(24):
        t = i / 23
        col = bytes(int(WALL_T[k] + (WALL_B[k] - WALL_T[k]) * t)
                    for k in range(3))
        rect(96, 84 + i * 34, 832, 35, col)
    # side walls for depth
    polygon([(96, 84), (150, 140), (150, 850), (96, 906)], C("3a6b76"))
    polygon([(928, 84), (874, 140), (874, 850), (928, 906)], C("3a6b76"))
    rect(96, 84, 832, 14, C("22454f"))
    # door hinges
    for hy in (210, 790):
        rrect(38, hy, 34, 74, 10, FRAME_D)
        circle(55, hy + 37, 7, NAVY)

    # ---- monster shadow on the back wall -------------------------------
    # deliberately NOT a triangle: a hunched blob with raised claw arms,
    # so it never reads as a second cheese.
    ellipse(560, 322, 198, 192, SHADOW)                 # hunched body
    ellipse(560, 212, 118, 102, SHADOW)                 # head hump
    polygon([(478, 152), (448, 78), (522, 122)], SHADOW)   # horns
    polygon([(642, 152), (672, 78), (598, 122)], SHADOW)
    polyline([(420, 350), (338, 288), (308, 196)], 54, SHADOW)   # left arm
    polyline([(700, 350), (782, 288), (812, 196)], 54, SHADOW)   # right arm
    claw_hand(306, 184, 32, SHADOW, flip=-1)
    claw_hand(814, 184, 32, SHADOW, flip=1)
    ellipse(514, 258, 21, 30, SHADOW_EYE)
    ellipse(606, 258, 21, 30, SHADOW_EYE)
    # jagged grin
    grin = []
    for i in range(9):
        grin.append((478 + i * 20.5, 352 + (26 if i % 2 else 0)))
    polyline(grin, 13, SHADOW_EYE)

    # ---- clock: exactly 3:00 -------------------------------------------
    circle(178, 182, 62, INK)
    circle(178, 182, 53, CREAM)
    for k in range(12):
        a = k * math.pi / 6
        thick_line(178 + 42 * math.sin(a), 182 - 42 * math.cos(a),
                   178 + 49 * math.sin(a), 182 - 49 * math.cos(a), 5, INK)
    thick_line(178, 182, 178, 144, 9, INK)               # minute hand up
    thick_line(178, 182, 216, 182, 11, RED)              # hour hand at 3
    circle(178, 182, 8, INK)

    # ---- empty bulb socket: the bulb is down at the campfire -----------
    thick_line(372, 84, 372, 122, 7, INK)
    rrect(352, 120, 40, 26, 6, C("9fb6c0"))
    rect(352, 130, 40, 5, FRAME_D)
    rect(352, 139, 40, 5, FRAME_D)

    # ---- sleeping milk on the top shelf (small, one gag only) ----------
    rect(742, 330, 150, 12, SHELF)
    polygon([(770, 330), (770, 252), (796, 224), (838, 224), (864, 252),
             (864, 330)], MILK)
    polygon([(770, 252), (796, 224), (838, 224), (864, 252)], MILK_BLUE)
    rect(770, 292, 94, 16, MILK_BLUE)
    polyline([(792, 278), (802, 286), (812, 278)], 6, INK)   # closed eye
    polyline([(824, 278), (834, 286), (844, 278)], 6, INK)
    ellipse(817, 318, 10, 6, PINK)
    polygon([(838, 224), (884, 196), (892, 232)], C("5b4bc4"))  # nightcap
    circle(888, 194, 11, CREAM)

    # ---- warm glow from the campfire (clipped to the interior) ----------
    global CLIP
    CLIP = (100, 88, 924, 902)
    ellipse(470, 790, 385, 255, GLOW1)
    ellipse(470, 800, 290, 190, GLOW2)
    ellipse(470, 810, 195, 128, GLOW3)
    CLIP = None

    # ---- floor shelf + crisper drawer with peeking peas ----------------
    rect(130, 824, 764, 16, SHELF)
    rrect(180, 852, 664, 104, 26, DRAWER)
    rrect(196, 866, 632, 76, 20, C("87bcc6"))
    rect(440, 852, 144, 14, FRAME_D)
    for px in (300, 724):
        for dx in (-34, 0, 34):
            circle(px + dx, 912, 24, PICKLE)
        eye(px - 13, 924, 11)
        eye(px + 13, 924, 11)

    # ---- cheese storyteller (centre-left, big) --------------------------
    # raised arms first, behind the wedge
    polyline([(318, 630), (248, 532), (226, 446)], 34, CHEESE_D)
    polyline([(512, 630), (584, 532), (610, 446)], 34, CHEESE_D)
    claw_hand(224, 434, 25, CHEESE, flip=-1)
    claw_hand(612, 434, 25, CHEESE, flip=1)
    # wedge with ink outline (offset copies)
    wedge = [(415, 424), (262, 818), (568, 818)]
    polygon([(415, 412), (250, 826), (580, 826)], INK)
    polygon(wedge, CHEESE)
    polygon([(415, 424), (568, 818), (500, 818)], CHEESE_D)  # shaded side
    for hx, hy, hr in ((415, 522, 25), (338, 716, 30), (492, 724, 21)):
        circle(hx, hy, hr, CHEESE_HOLE)
    # face: storytelling, mid-roar (kept clear of the bulb below)
    polyline([(340, 572), (390, 556)], 13, INK)          # brows
    polyline([(440, 556), (490, 572)], 13, INK)
    eye(368, 602, 27, look_x=6)
    eye(462, 602, 27, look_x=6)
    ellipse(415, 672, 40, 46, C("5b2a20"))               # open mouth
    ellipse(415, 698, 23, 17, RED)
    polygon([(386, 638), (405, 638), (395, 666)], WHITE)  # fangs
    polygon([(425, 638), (444, 638), (434, 666)], WHITE)
    ellipse(316, 656, 18, 11, PINK)
    ellipse(514, 656, 18, 11, PINK)

    # ---- pickle + egg huddled right, clutching cheeks -------------------
    # pickle
    ellipse(700, 648, 82, 178, INK)
    ellipse(700, 648, 74, 170, PICKLE)
    for bx, by in ((664, 540), (724, 586), (656, 660), (736, 720),
                   (678, 766)):
        ellipse(bx, by, 13, 19, PICKLE_L)
    eye(672, 596, 25, look_x=-7)
    eye(722, 596, 25, look_x=-7)
    scared_mouth(697, 662, 19, 26)
    ellipse(700, 516, 17, 11, PICKLE_D)
    circle(632, 676, 25, PICKLE_D)                       # hands on cheeks
    circle(764, 676, 25, PICKLE_D)
    for tx in (606, 794):                                # tremble marks
        polyline([(tx, 560), (tx + 12, 592), (tx, 624)], 7, CREAM)

    # egg (plain shell, tiny yolk bow of fright - no belly yolk)
    ellipse(856, 678, 80, 146, INK)
    ellipse(856, 678, 72, 138, EGG)
    eye(828, 632, 23, look_x=-6)
    eye(882, 632, 23, look_x=-6)
    scared_mouth(855, 700, 17, 24)
    ellipse(800, 688, 15, 10, PINK)
    ellipse(910, 688, 15, 10, PINK)
    circle(792, 714, 21, C("f3ddba"))                    # hands on cheeks
    circle(920, 714, 21, C("f3ddba"))

    # ---- campfire: the unscrewed bulb, BIG, foreground ------------------
    # rounded flame tongues licking up both sides of the bulb
    for fx, fy, frx, fry, col in ((398, 768, 36, 86, FLAME_O),
                                  (542, 768, 36, 86, FLAME_O),
                                  (416, 786, 22, 56, FLAME_Y),
                                  (524, 786, 22, 56, FLAME_Y)):
        ellipse(fx, fy, frx, fry, col)
        polygon([(fx - frx, fy), (fx, fy - fry - 34), (fx + frx, fy)], col)
    # crossed logs + celery
    thick_line(352, 850, 588, 812, 30, LOG)
    thick_line(588, 850, 352, 812, 30, C("6f4525"))
    thick_line(376, 866, 564, 866, 22, CELERY)
    circle(352, 850, 15, C("c99a63"))
    circle(588, 850, 15, C("c99a63"))
    # the bulb itself, low and in front of the cheese's base only
    circle(470, 766, 74, INK)
    circle(470, 766, 66, BULB)
    ellipse(444, 740, 22, 30, WHITE)                     # glass highlight
    polyline([(442, 792), (456, 760), (470, 784), (484, 760), (498, 792)],
             9, FLAME_O)                                 # filament
    rrect(448, 824, 44, 24, 5, C("9fb6c0"))              # screw base
    rect(448, 831, 44, 5, FRAME_D)
    rect(448, 840, 44, 5, FRAME_D)

    # ---- one marshmallow on the pickle's stick, into the fire -----------
    thick_line(648, 786, 566, 740, 9, LOG)
    rrect(526, 716, 64, 46, 17, INK)
    rrect(531, 721, 54, 36, 14, WHITE)
    ellipse(570, 739, 11, 9, C("e8b06a"))                # toasted spot
    # sparks
    for sx, sy, sr in ((372, 626, 6), (574, 610, 7), (470, 664, 5),
                       (610, 676, 5), (336, 700, 5)):
        circle(sx, sy, sr, FLAME_Y)


def encode_png():
    # box downsample 2x -> 1024
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        row0 = (2 * y) * SW * 3
        row1 = (2 * y + 1) * SW * 3
        out = bytearray(W * 3)
        for x in range(W):
            i0 = row0 + 6 * x
            i1 = row1 + 6 * x
            for k in range(3):
                out[3 * x + k] = (buf[i0 + k] + buf[i0 + 3 + k] +
                                  buf[i1 + k] + buf[i1 + 3 + k]) // 4
        raw += out

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    draw()
    png = encode_png()
    out = "/output/entry.png"
    if not os.path.isdir("/output"):
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "entry.png")
    with open(out, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    main()
