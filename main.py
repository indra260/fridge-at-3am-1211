#!/usr/bin/env python3
"""The Fridge at 3 A.M. -- "He Did It!" / "No, SHE Did!"

One frame, no words. The fridge bulb spotlights a cake with a third of
its corner bitten clean off. The cheese points at the pickle. The cake
points at the pickle. The pickle -- pink frosting bearded round his
mouth, fork hidden behind his back, sweating -- points right back at
the cake. The clock says 3:00. Lettuce eyes watch from the crisper.

Standard library only, fully deterministic. The scene is drawn with
flat scanline primitives at 2x and box-downsampled, then encoded as a
1024x1024 PNG with zlib/struct. No fonts, no network, no randomness.
"""

import math
import os
import struct
import zlib

SS = 2                 # supersampling factor
W = H = 1024 * SS      # internal canvas
OUT = 1024

# ---- palette -------------------------------------------------------------
INK = (16, 32, 43)
OUTER = (9, 20, 30)
FRAME = (125, 153, 173)
FRAME_D = (84, 112, 132)
INNER_T = (20, 66, 72)
INNER_B = (11, 43, 50)
CONE_1 = (38, 108, 100)
CONE_2 = (56, 130, 112)
CONE_3 = (80, 155, 128)
SHELF = (207, 227, 232)
CRISPER = (110, 182, 196)
LETTUCE = (88, 186, 110)
CREAM = (255, 227, 179)
SPONGE = (255, 205, 140)
LAYER = (242, 123, 167)
FROST = (255, 240, 243)
CHERRY = (230, 51, 79)
CHEESE = (255, 182, 39)
CHEESE_D = (232, 145, 20)
PICKLE = (79, 178, 96)
PICKLE_L = (158, 212, 138)
PICKLE_D = (43, 130, 66)
BEARD = (255, 127, 176)
BULB = (255, 217, 122)
CLOCK = (255, 244, 214)
RED = (230, 60, 60)
SWEAT = (126, 200, 240)
WHITE = (255, 255, 255)
JAR = (36, 94, 100)

buf = bytearray(W * H * 3)


def _set(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = (int(v * SS) for v in (x0, y0, x1, y1))
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + max(0, x0)) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if not 0 <= y < H:
            continue
        t = (y - cy) / ry
        if abs(t) >= 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        x0, x1 = max(0, int(cx - dx)), min(W, int(cx + dx))
        i = (y * W + x0) * 3
        buf[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c)


def poly(points, c):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
            if (ay <= y < by) or (by <= y < ay):
                nodes.append(ax + (y - ay) * (bx - ax) / (by - ay))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            x0, x1 = max(0, int(a)), min(W, int(b))
            i = (y * W + x0) * 3
            buf[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)


def line(x0, y0, x1, y1, w, c):
    """Thick round-capped line, stamped as a chain of discs."""
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(2, int(dist * SS / 3))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, c)


def eye(cx, cy, r, look_x, look_y):
    circle(cx, cy, r + 4, INK)
    circle(cx, cy, r, WHITE)
    circle(cx + look_x, cy + look_y, r * 0.42, INK)
    circle(cx + look_x + r * 0.16, cy + look_y - r * 0.16, r * 0.13, WHITE)


def brow(x0, y0, x1, y1):
    line(x0, y0, x1, y1, 11, INK)


def sweat(cx, cy, s):
    poly([(cx, cy - s), (cx - s * 0.62, cy + s * 0.45),
          (cx + s * 0.62, cy + s * 0.45)], SWEAT)
    circle(cx, cy + s * 0.45, s * 0.62, SWEAT)


# ---- backdrop: fridge shell, spotlight, clock ----------------------------
def backdrop():
    rect(0, 0, 1024, 1024, OUTER)
    for sx, sy in ((28, 210), (995, 300), (22, 700), (1000, 760), (60, 60)):
        circle(sx, sy, 3, (70, 110, 130))
    rrect(36, 36, 988, 988, 72, FRAME)
    rrect(58, 58, 966, 966, 58, FRAME_D)
    # interior, two-tone so the top glows a little warmer
    rrect(88, 88, 936, 936, 48, INNER_B)
    rect(88, 88, 936, 520, INNER_T)
    circle(136, 136, 48, INNER_T)
    circle(888, 136, 48, INNER_T)
    # hinges on the left edge
    for hy in (250, 730):
        rrect(20, hy, 66, hy + 84, 12, FRAME_D)
        circle(43, hy + 42, 8, INK)
    # stepped spotlight cone from the bulb
    poly([(512, 168), (196, 852), (848, 852)], CONE_1)
    poly([(512, 168), (282, 852), (762, 852)], CONE_2)
    poly([(512, 168), (368, 852), (676, 852)], CONE_3)
    # bulb and cord
    line(512, 88, 512, 128, 6, INK)
    circle(512, 178, 58, (255, 226, 150))
    circle(512, 178, 44, BULB)
    rect(494, 122, 530, 146, (140, 160, 175))
    line(496, 196, 512, 168, 6, (240, 150, 30))
    line(512, 168, 528, 196, 6, (240, 150, 30))
    # clock: exactly 3:00
    circle(198, 218, 82, INK)
    circle(198, 218, 74, CLOCK)
    for k in range(12):
        a = k * math.pi / 6
        line(198 + 58 * math.sin(a), 218 - 58 * math.cos(a),
             198 + 68 * math.sin(a), 218 - 68 * math.cos(a), 6, INK)
    line(198, 218, 198, 162, 10, INK)          # minute hand up
    line(198, 218, 244, 218, 12, RED)          # hour hand on 3
    circle(198, 218, 9, INK)


def shelf_and_crisper():
    rect(104, 838, 920, 856, SHELF)
    rect(104, 852, 920, 858, FRAME_D)
    for lx in (220, 320, 700, 800):
        ellipse(lx, 884, 52, 26, LETTUCE)
    rrect(140, 880, 884, 944, 26, CRISPER)
    rect(462, 902, 562, 916, (70, 140, 158))
    for ex in (252, 292, 732, 772):            # lettuce witnesses
        eye(ex, 914, 13, 3, -3)


# ---- the cake: a third of its corner is gone ------------------------------
def cake():
    # plate
    ellipse(478, 836, 212, 30, INK)
    ellipse(478, 830, 206, 27, WHITE)
    # body with two pink layers
    rrect(300, 400, 656, 832, 34, INK)
    rrect(308, 408, 648, 824, 28, SPONGE)
    rect(308, 556, 648, 612, LAYER)
    rect(308, 696, 648, 752, LAYER)
    rect(308, 612, 648, 696, CREAM)
    rect(308, 752, 648, 824, CREAM)
    # frosting cap with drips
    rrect(308, 408, 648, 492, 28, FROST)
    for dx, dr in ((340, 26), (402, 34), (468, 24), (532, 36), (596, 26)):
        circle(dx, 492, dr, FROST)
    # cherry, still on duty at the unbitten corner
    line(392, 386, 414, 348, 7, PICKLE_D)
    circle(388, 398, 40, INK)
    circle(388, 398, 34, CHERRY)
    circle(376, 386, 10, (255, 150, 165))
    # THE BITE: three scallops eat the whole top-right corner.
    # Each scallop is repainted pixel by pixel with the exact backdrop
    # (interior tone + spotlight cone) that lies behind the cake, so the
    # missing corner reads as a true silhouette, not a dark blob. An ink
    # disc underneath, offset toward the cake, leaves a dark crescent on
    # the inner edge of every scallop.
    bites = ((648, 408, 100), (600, 478, 72), (648, 542, 62))
    # A bite is a hole plus a rind: the middle of each scallop repaints
    # the exact backdrop behind the cake (interior tone + spotlight
    # cone), and a 30px band along the scallop's inner edge shows the
    # exposed crumb -- the cake's own layers a shade darker. Hole reads
    # as missing silhouette; rind reads as bitten surface.
    def crumb(yy):
        if yy < 492:
            return (246, 205, 216)      # frosting interior
        if yy < 556:
            return (242, 192, 122)      # sponge
        if yy < 612:
            return (222, 96, 146)       # pink layer
        return (246, 210, 160)

    def behind(xx, yy):
        c = INNER_T if yy < 520 else INNER_B
        half = max(0.0, (yy - 168) / 684.0)
        if abs(xx - 512) < 326 * half:
            c = CONE_1
        if abs(xx - 512) < 240 * half:
            c = CONE_2
        if abs(xx - 512) < 154 * half:
            c = CONE_3
        return c

    for bx, by, br in bites:
        x0, x1 = int((bx - br - 12) * SS), int((bx + br) * SS)
        y0, y1 = int((by - br) * SS), int((by + br + 12) * SS)
        for py in range(max(0, y0), min(H, y1)):
            yy = py / SS
            for px in range(max(0, x0), min(W, x1)):
                xx = px / SS
                if not (300 <= xx <= 656 and 400 <= yy <= 832):
                    continue
                if (xx - bx + 9) ** 2 + (yy - by - 9) ** 2 <= br * br:
                    _set(px, py, INK)
                d2 = (xx - bx) ** 2 + (yy - by) ** 2
                if d2 <= br * br:
                    # crumb rind only on the scallop's inner (west) arc;
                    # the rest of the ring would frame the missing corner
                    if d2 > (br - 30) ** 2 and xx <= bx - 24:
                        c = crumb(yy)
                        if (int(xx) * 7 + int(yy) * 13) % 29 == 0:
                            c = (214, 160, 96)   # crumb speckle
                        _set(px, py, c)
                    else:
                        _set(px, py, behind(xx, yy))
    # crumbs tumbling from the wound
    for cx, cy, cr, cc in ((636, 612, 10, CREAM), (672, 668, 8, LAYER),
                           (622, 716, 7, SPONGE), (664, 756, 9, FROST),
                           (606, 796, 7, LAYER)):
        circle(cx, cy, cr, cc)
    # furious face, eyes locked on the pickle
    brow(386, 622, 448, 642)
    brow(566, 622, 504, 642)
    eye(420, 672, 30, 11, 2)
    eye(532, 672, 30, 11, 2)
    ellipse(476, 742, 20, 27, INK)             # shouting mouth
    ellipse(476, 754, 12, 13, RED)
    ellipse(362, 726, 20, 11, (255, 170, 170))
    ellipse(592, 726, 20, 11, (255, 170, 170))


# ---- the cheese: first to point, last to be believed ----------------------
def cheese():
    poly([(196, 512), (78, 840), (348, 840)], INK)
    poly([(196, 528), (94, 832), (332, 832)], CHEESE)
    for hx, hy, hr in ((196, 600, 17), (150, 770, 24), (272, 786, 19),
                       (238, 690, 13)):
        circle(hx, hy, hr, CHEESE_D)
    brow(140, 664, 178, 650)                   # brows up: scandalised
    brow(234, 650, 272, 664)
    eye(162, 706, 27, 10, -2)
    eye(248, 706, 27, 10, -2)
    ellipse(206, 778, 17, 23, INK)             # gasp
    ellipse(206, 788, 10, 11, RED)
    ellipse(118, 752, 17, 10, (255, 170, 150))


# ---- the pickle: frosting beard, hidden fork, pointing back ---------------
def pickle():
    # fork behind his back -- drawn first so his body hides the handle
    line(884, 706, 942, 556, 15, (190, 205, 215))
    rect(918, 512, 968, 566, (190, 205, 215))
    for tx in (922, 936, 950, 962):
        rect(tx, 448, tx + 8, 520, (190, 205, 215))
    # body
    ellipse(798, 566, 132, 282, INK)
    ellipse(798, 566, 124, 274, PICKLE)
    ellipse(798, 676, 80, 168, PICKLE_L)
    for bx, by, br in ((716, 420, 13), (884, 486, 15), (706, 724, 14),
                       (888, 756, 13), (842, 356, 11)):
        circle(bx, by, br, PICKLE_D)
    # guilty eyes, looking anywhere but at the cake
    brow(706, 404, 766, 388)
    brow(890, 404, 830, 388)
    eye(748, 452, 31, -12, 6)
    eye(848, 452, 31, -12, 6)
    # the frosting beard: pink, dripping, undeniable
    ellipse(798, 556, 92, 64, BEARD)
    for dx, dr in ((728, 24), (776, 32), (826, 27), (866, 20)):
        circle(dx, 606, dr, BEARD)
    circle(798, 500, 26, BEARD)
    # wobbly innocent mouth inside the evidence
    line(758, 560, 782, 544, 10, INK)
    line(782, 544, 806, 560, 10, INK)
    line(806, 560, 832, 546, 10, INK)
    for sx, sy in ((748, 640), (842, 664), (790, 716), (856, 770)):
        circle(sx, sy, 8, BEARD)               # frosting splatters
    # deflecting arm: points up at the bite -- "the cake did it!"
    line(700, 616, 584, 540, 30, INK)
    line(700, 616, 584, 540, 20, PICKLE)
    circle(578, 536, 21, INK)
    circle(578, 536, 15, PICKLE)
    circle(578, 536, 9, BEARD)                 # frosting on the palm
    line(566, 526, 532, 504, 13, INK)
    line(566, 526, 534, 506, 8, PICKLE)
    # gripping hand on the fork handle
    circle(902, 668, 22, INK)
    circle(902, 668, 16, PICKLE)
    sweat(656, 322, 26)
    sweat(942, 392, 22)


def accusing_arms():
    """Drawn last so both pointing hands stay visible on top."""
    # cheese does not point -- both hands fly to its cheeks in horror,
    # leaving the pointing duel to the cake and the pickle
    for hx, hy in ((112, 748), (300, 748)):
        circle(hx, hy, 24, INK)
        circle(hx, hy, 17, CHEESE)
    # cake arm lands its hand flat on the pickle's belly
    line(624, 656, 726, 626, 30, INK)
    line(624, 656, 726, 626, 20, CREAM)
    circle(732, 624, 21, INK)
    circle(732, 624, 15, CREAM)
    line(742, 618, 778, 606, 13, INK)
    line(742, 618, 776, 607, 8, CREAM)


def render():
    backdrop()
    cake()
    cheese()
    pickle()
    accusing_arms()
    shelf_and_crisper()
    # box-downsample 2x -> 1024x1024
    out = bytearray(OUT * OUT * 3)
    for y in range(OUT):
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        o = y * OUT * 3
        for x in range(OUT):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            for ch in range(3):
                out[o + 3 * x + ch] = (
                    buf[i0 + ch] + buf[i0 + 3 + ch] +
                    buf[i1 + ch] + buf[i1 + 3 + ch]) // 4
    return bytes(out)


def png(rgb):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    raw = b"".join(b"\x00" + rgb[y * OUT * 3:(y + 1) * OUT * 3]
                   for y in range(OUT))
    return (b"\x89PNG\r\n\x1a\n" +
            chunk(b"IHDR", struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress(raw, 9)) +
            chunk(b"IEND", b""))


def main():
    data = png(render())
    target = "/output/entry.png"
    if not os.path.isdir("/output"):
        target = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "entry.png")
    with open(target, "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
