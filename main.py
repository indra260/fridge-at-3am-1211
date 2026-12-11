#!/usr/bin/env python3
"""The Fridge at 3 A.M. -- "Who ate the cake?"

One frame, no words: the fridge bulb spotlights a cake with a fresh bite
taken out of it. The cheese, the egg and the milk all point at the pickle,
who stands there with pink frosting round his mouth, crumbs at his feet
and a fork hidden behind his back. The clock says 3:00.

Standard library only, fully deterministic. Drawn with flat scanline
primitives at 2x and box-downsampled to a 1024x1024 PNG written to
/output/entry.png (falling back to entry.png beside this script).
"""

import math
import os
import struct
import zlib

S = 1024          # final size
SS = 2            # supersample factor
W = S * SS

# palette
NAVY = (9, 20, 36)
FRAME = (128, 155, 171)
FRAME_D = (82, 108, 127)
INNER = (22, 61, 72)
INNER2 = (30, 82, 93)
GLOW1 = (47, 104, 106)
GLOW2 = (83, 139, 127)
SHELF = (196, 222, 226)
INK = (17, 27, 37)
CREAM = (255, 243, 214)
WHITE = (255, 252, 246)
PINK = (244, 114, 160)
PINK_D = (214, 74, 128)
SPONGE = (255, 213, 160)
SPONGE_D = (240, 178, 110)
CHEESE = (247, 183, 49)
CHEESE_D = (222, 143, 28)
PICKLE = (84, 186, 82)
PICKLE_D = (52, 146, 62)
PICKLE_L = (150, 219, 130)
MILK_BLUE = (74, 144, 217)
RED = (224, 49, 72)
CRISPER = (116, 183, 198)
LETTUCE = (96, 196, 110)
SWEAT = (140, 216, 255)

px = bytearray(W * W * 3)


def _span(y, x0, x1, col):
    if y < 0 or y >= W:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    px[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, col):
    for y in range(int(y0 * SS), int(y1 * SS) + 1):
        _span(y, int(x0 * SS), int(x1 * SS), col)


def ellipse(cx, cy, rx, ry, col):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _span(y, int(cx - dx), int(cx + dx), col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def rrect(x0, y0, x1, y1, r, col):
    rect(x0 + r, y0, x1 - r, y1, col)
    rect(x0, y0 + r, x1, y1 - r, col)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, col)


def poly(points, col):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            _span(y, int(nodes[i]), int(nodes[i + 1]), col)


def line(x0, y0, x1, y1, width, col):
    """Thick line with round caps (capsule)."""
    x0, y0, x1, y1 = x0 * SS, y0 * SS, x1 * SS, y1 * SS
    r = width * SS / 2
    dx, dy = x1 - x0, y1 - y0
    length2 = dx * dx + dy * dy or 1
    for y in range(int(min(y0, y1) - r), int(max(y0, y1) + r) + 1):
        if y < 0 or y >= W:
            continue
        for x in range(int(min(x0, x1) - r), int(max(x0, x1) + r) + 1):
            if x < 0 or x >= W:
                continue
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / length2))
            ex, ey = x0 + t * dx - x, y0 + t * dy - y
            if ex * ex + ey * ey <= r * r:
                i = (y * W + x) * 3
                px[i:i + 3] = bytes(col)


def eye(cx, cy, r, look_x, look_y=0):
    ellipse(cx, cy, r + 2.5, r * 1.18 + 2.5, INK)
    ellipse(cx, cy, r, r * 1.18, WHITE)
    circle(cx + look_x, cy + look_y, r * 0.48, INK)
    circle(cx + look_x + r * 0.16, cy + look_y - r * 0.16, r * 0.15, WHITE)


def brow(x0, y0, x1, y1):
    line(x0, y0, x1, y1, 9, INK)


def pointing_arm(x0, y0, x1, y1, col, finger_dx=34, finger_dy=-6):
    """Arm ending in a hand with one accusing finger."""
    line(x0, y0, x1, y1, 26, INK)
    line(x0, y0, x1, y1, 17, col)
    line(x1, y1, x1 + finger_dx, y1 + finger_dy, 14, INK)
    line(x1, y1, x1 + finger_dx, y1 + finger_dy, 9, col)
    circle(x1, y1, 17, INK)
    circle(x1, y1, 13, col)


def backdrop(x, y):
    """Colour of the fridge interior + spotlight cone at a point, so a
    bite punched out of the cake shows exactly what is behind it."""
    def in_cone(top_half, bot_half):
        if y < 168 or y > 812:
            return False
        half = top_half + (bot_half - top_half) * (y - 168) / 644
        return abs(x - 512) <= half
    if in_cone(20, 188):
        return GLOW2
    if in_cone(42, 278):
        return GLOW1
    return INNER2 if y < 300 else INNER


def bite_punch(circles):
    """Erase scallop circles, repainting the true backdrop, with a dark
    crescent on the cake side of each scallop."""
    for cx, cy, r in circles:
        for yy in range(int((cy - r - 6) * SS), int((cy + r + 6) * SS) + 1):
            for xx in range(int((cx - r - 6) * SS),
                            int((cx + r + 6) * SS) + 1):
                x, y = xx / SS, yy / SS
                d = math.hypot(x - cx, y - cy)
                d_shift = math.hypot(x - (cx - 6), y - (cy + 2))
                if d <= r:
                    col = backdrop(x, y)
                elif d_shift <= r:
                    col = INK
                else:
                    continue
                i = (yy * W + xx) * 3
                px[i:i + 3] = bytes(col)


def draw():
    # ---- room + fridge shell -------------------------------------------
    rect(0, 0, S, S, NAVY)
    for x, y in ((18, 210), (1006, 300), (14, 700), (1010, 760), (500, 14)):
        circle(x, y, 3, (70, 100, 130))
    rrect(36, 36, 988, 988, 58, FRAME_D)
    rrect(48, 48, 976, 976, 50, FRAME)
    rrect(88, 88, 936, 936, 34, INNER)
    rect(88, 88, 936, 300, INNER2)
    # hinges
    for y in (250, 740):
        rrect(22, y, 66, y + 74, 10, FRAME_D)
        circle(44, y + 37, 7, INK)

    # ---- bulb + spotlight cone -----------------------------------------
    poly([(470, 168), (554, 168), (790, 812), (234, 812)], GLOW1)
    poly([(492, 168), (532, 168), (700, 812), (324, 812)], GLOW2)
    line(512, 88, 512, 128, 7, INK)
    circle(512, 158, 40, (255, 226, 140))
    circle(512, 158, 31, CREAM)
    line(498, 168, 508, 146, 6, (240, 160, 40))
    line(508, 146, 518, 168, 6, (240, 160, 40))
    line(518, 168, 528, 146, 6, (240, 160, 40))
    rrect(496, 112, 528, 132, 5, (150, 165, 175))

    # ---- clock: exactly 3:00 -------------------------------------------
    circle(178, 198, 68, INK)
    circle(178, 198, 59, CREAM)
    for k in range(12):
        a = k * math.pi / 6
        line(178 + 46 * math.sin(a), 198 - 46 * math.cos(a),
             178 + 54 * math.sin(a), 198 - 54 * math.cos(a), 5, INK)
    line(178, 198, 178, 152, 9, INK)          # minute hand up
    line(178, 198, 218, 198, 11, RED)         # hour hand on 3
    circle(178, 198, 8, INK)

    # vent slits, top right
    for i in range(4):
        rect(852, 116 + i * 16, 916, 124 + i * 16, INNER)

    # ---- shelves + background jars --------------------------------------
    for x, h, col in ((262, 74, (58, 108, 116)), (322, 56, (66, 118, 122))):
        rrect(x, 300 - h, x + 44, 300, 8, col)
        rect(x + 6, 300 - h - 12, x + 38, 300 - h, col)
    rect(104, 300, 920, 312, SHELF)
    rect(104, 806, 920, 824, SHELF)
    rect(104, 824, 920, 834, (140, 175, 185))

    # ---- crisper drawer with lettuce ------------------------------------
    rrect(150, 850, 874, 922, 22, CRISPER)
    for x in (240, 330, 700, 790):
        circle(x, 856, 30, LETTUCE)
        circle(x + 34, 862, 22, LETTUCE)
    rrect(150, 850, 874, 922, 22, CRISPER)
    rect(452, 878, 572, 892, (80, 140, 158))
    for x in (262, 738):                     # two lettuce eyes peek out
        circle(x - 14, 884, 11, WHITE)
        circle(x + 14, 884, 11, WHITE)
        circle(x - 12, 886, 5, INK)
        circle(x + 16, 886, 5, INK)

    # ---- egg on the top shelf, pointing down at the pickle --------------
    pointing_arm(492, 252, 548, 296, CREAM, finger_dx=30, finger_dy=12)
    ellipse(452, 238, 46, 62, INK)
    ellipse(452, 238, 40, 56, CREAM)
    eye(434, 234, 16, 7)
    eye(468, 234, 16, 7)
    brow(416, 204, 444, 215)
    brow(488, 204, 462, 215)
    ellipse(452, 272, 10, 13, INK)
    ellipse(452, 276, 6, 7, RED)

    # ---- milk carton top right, pointing down-left ----------------------
    pointing_arm(782, 262, 722, 348, WHITE, finger_dx=-12, finger_dy=30)
    poly([(768, 206), (796, 168), (844, 168), (872, 206)], INK)
    poly([(774, 204), (798, 176), (842, 176), (866, 204)], MILK_BLUE)
    rrect(768, 202, 872, 302, 6, INK)
    rrect(774, 208, 866, 296, 5, WHITE)
    rect(774, 258, 866, 282, MILK_BLUE)
    eye(800, 234, 15, -6, 5)
    eye(840, 234, 15, -6, 5)
    brow(784, 210, 808, 219)
    brow(854, 210, 832, 219)

    # ---- cheese wedge, left (its pointing arm is drawn over the cake) ---
    poly([(122, 812), (306, 812), (214, 512)], INK)
    poly([(134, 802), (294, 802), (214, 532)], CHEESE)
    for x, y, r in ((168, 756, 16), (256, 758, 13), (214, 566, 11)):
        circle(x, y, r, CHEESE_D)
    eye(186, 668, 17, 7)
    eye(240, 668, 17, 7)
    brow(164, 634, 202, 646)
    brow(262, 634, 226, 646)
    ellipse(214, 716, 13, 17, INK)
    ellipse(214, 722, 8, 9, RED)
    ellipse(158, 706, 12, 8, (255, 170, 150))
    ellipse(272, 706, 12, 8, (255, 170, 150))

    # ---- the cake: victim, centre stage ----------------------------------
    ellipse(430, 800, 196, 28, INK)
    ellipse(430, 796, 188, 24, WHITE)
    rrect(290, 548, 570, 786, 26, INK)
    rrect(298, 556, 562, 778, 22, SPONGE)
    rect(298, 636, 562, 664, PINK)
    rect(298, 706, 562, 734, PINK)
    # frosting cap with drips
    rrect(290, 522, 570, 600, 30, INK)
    rrect(298, 530, 562, 592, 26, (255, 240, 246))
    for x, r in ((330, 20), (392, 26), (458, 18), (516, 24)):
        circle(x, 594, r, (255, 240, 246))
    # cherries (one survivor)
    line(362, 514, 382, 484, 6, (70, 140, 70))
    circle(360, 520, 27, INK)
    circle(360, 520, 23, RED)
    circle(352, 512, 7, (255, 170, 180))
    # THE BITE: scallops eaten out of the top-right corner
    bite_punch([(574, 538, 36), (544, 512, 24), (580, 584, 30)])
    # cake face: shocked, staring at the pickle
    eye(384, 676, 19, 8, -3)
    eye(446, 676, 19, 8, -3)
    brow(360, 640, 398, 630)
    brow(470, 640, 434, 630)
    ellipse(415, 726, 14, 18, INK)
    ellipse(415, 732, 8, 9, RED)
    ellipse(340, 714, 14, 9, (255, 170, 180))
    ellipse(492, 714, 14, 9, (255, 170, 180))
    # cake's own accusing arm
    pointing_arm(548, 716, 622, 682, SPONGE, finger_dx=38, finger_dy=-8)
    # cheese's accusing arm, reaching across the cake's left edge
    pointing_arm(252, 728, 318, 706, CHEESE, finger_dx=32, finger_dy=-4)

    # ---- crumb trail from cake to pickle ---------------------------------
    for x, y, r, col in ((612, 800, 7, PINK), (640, 792, 6, SPONGE_D),
                         (664, 802, 8, PINK), (690, 790, 6, PINK_D),
                         (626, 776, 5, PINK_D), (676, 772, 5, PINK)):
        circle(x, y, r, col)

    # ---- the pickle: caught red-handed (pink-mouthed) --------------------
    # fork hidden behind his back, peeking out on the right
    line(828, 700, 868, 596, 11, (190, 205, 215))
    for dx in (-13, 0, 13):
        line(868 + dx, 596, 872 + dx, 552, 7, (210, 225, 235))
    rect(852, 588, 888, 606, (190, 205, 215))
    # raised surrender hand on the left
    line(662, 620, 612, 520, 26, INK)
    line(662, 620, 612, 520, 17, PICKLE)
    circle(608, 508, 19, INK)
    circle(608, 508, 15, PICKLE)
    circle(604, 512, 8, PINK)          # frosting on his raised palm too
    for dx, dy in ((-15, -24), (0, -30), (15, -24)):
        line(608, 500, 608 + dx, 500 + dy, 14, INK)
        line(608, 500, 608 + dx, 500 + dy, 9, PICKLE)
    # body
    ellipse(740, 612, 100, 202, INK)
    ellipse(740, 612, 92, 194, PICKLE)
    ellipse(740, 668, 58, 118, PICKLE_L)
    for x, y, r in ((684, 500, 13), (792, 452, 11), (806, 620, 14),
                    (676, 716, 12), (788, 742, 10)):
        circle(x, y, r, PICKLE_D)
    # frosting smeared round his mouth + drips
    ellipse(740, 580, 56, 40, PINK)
    for x, r in ((706, 15), (740, 19), (774, 14)):
        circle(x, 612, r, PINK)
    circle(716, 648, 8, PINK)
    circle(762, 656, 6, PINK_D)
    # guilty face above the frosting
    eye(706, 506, 21, -8, -2)
    eye(772, 506, 21, -8, -2)
    brow(678, 462, 712, 452)
    brow(800, 462, 766, 452)
    # wobbly mouth pressed through the frosting
    line(714, 584, 732, 574, 8, INK)
    line(732, 574, 748, 584, 8, INK)
    line(748, 584, 764, 574, 8, INK)
    # sweat drops
    for x, y in ((632, 452), (850, 470)):
        poly([(x, y - 24), (x - 13, y + 12), (x + 13, y + 12)], SWEAT)
        circle(x, y + 10, 13, SWEAT)
    # pink crumbs on his belly
    for x, y, r in ((718, 700, 6), (754, 726, 7), (736, 762, 5)):
        circle(x, y, r, PINK)

    # (no accusation rays: the four pointing fingers say it already)


def encode_png():
    raw = bytearray()
    for y in range(S):
        raw.append(0)
        top = (2 * y) * W * 3
        bot = (2 * y + 1) * W * 3
        row = bytearray(S * 3)
        for x in range(S):
            i = top + 6 * x
            j = bot + 6 * x
            o = 3 * x
            row[o] = (px[i] + px[i + 3] + px[j] + px[j + 3]) >> 2
            row[o + 1] = (px[i + 1] + px[i + 4] + px[j + 1] + px[j + 4]) >> 2
            row[o + 2] = (px[i + 2] + px[i + 5] + px[j + 2] + px[j + 5]) >> 2
        raw += row

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", S, S, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    data = encode_png()
    if os.path.isdir("/output"):
        out = "/output/entry.png"
    else:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "entry.png")
    with open(out, "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
