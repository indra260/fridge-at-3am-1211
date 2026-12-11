#!/usr/bin/env python3
"""The Fridge at 3 A.M. -- one deterministic PNG, stdlib only.

Thesis: at 3 a.m. the food gathers round the fridge bulb like a campfire
while a cheese wedge tells a ghost story, its shadow looming huge on the
back wall and the audience clutching their cheeks. No words: the clock
hands, the bulb-fire, the marshmallow sticks and the shadow tell it.

Rendered at 2x with hand-rolled flat-vector primitives, box-downsampled
to 1024x1024, written as a PNG via zlib/struct. No fonts, no network,
no randomness: two runs are byte-identical.
"""
import math
import struct
import zlib
from pathlib import Path

W = H = 1024
SS = 2                      # supersample factor for clean edges
CW, CH = W * SS, H * SS
px = bytearray(CW * CH * 3)

# palette (flat, high-contrast for thumbnail reading)
INK    = (16, 38, 54)
NIGHT  = (7, 18, 38)
FRAME  = (148, 178, 192)
FRAME_D = (94, 128, 146)
GASKET = (52, 84, 102)
WALL_T = (138, 196, 198)
WALL_B = (58, 112, 130)
SHELF  = (214, 240, 238)
SHELF_D = (96, 150, 160)
SHADOW = (18, 62, 84)
CHEESE = (255, 201, 60)
CHEESE_D = (232, 164, 28)
RIND   = (255, 138, 61)
PICKLE = (88, 179, 104)
PICKLE_D = (43, 122, 78)
PICKLE_L = (150, 220, 160)
EGG_W  = (255, 246, 232)
YOLK   = (255, 176, 46)
TOMATO = (230, 57, 70)
TOMATO_D = (178, 34, 52)
LEAF   = (64, 160, 90)
CARROT = (245, 124, 42)
MILK   = (244, 247, 251)
MILK_B = (66, 135, 245)
JAM    = (201, 24, 74)
CREAM  = (255, 240, 200)
GLOW   = (255, 214, 110)
FLAME  = (255, 150, 50)
FLAME_Y = (255, 220, 120)
WHITE  = (255, 255, 255)
PINK   = (255, 150, 160)


def _set(x, y, c, a=255):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        if a >= 255:
            px[i], px[i + 1], px[i + 2] = c
        else:
            t = a / 255.0
            px[i]     = int(px[i]     * (1 - t) + c[0] * t)
            px[i + 1] = int(px[i + 1] * (1 - t) + c[1] * t)
            px[i + 2] = int(px[i + 2] * (1 - t) + c[2] * t)


def _span(y, x0, x1, c, a=255):
    if y < 0 or y >= CH:
        return
    x0 = max(0, int(x0)); x1 = min(CW - 1, int(x1))
    if x1 < x0:
        return
    if a >= 255:
        row = bytes(c) * (x1 - x0 + 1)
        i = (y * CW + x0) * 3
        px[i:i + len(row)] = row
    else:
        for x in range(x0, x1 + 1):
            _set(x, y, c, a)


def rect(x, y, w, h, c, a=255):
    for yy in range(int(y * SS), int((y + h) * SS)):
        _span(yy, x * SS, (x + w) * SS - 1, c, a)


def rrect(x, y, w, h, r, c, a=255):
    for yy in range(int(y * SS), int((y + h) * SS)):
        v = yy / SS
        dy = min(v - y, y + h - v)
        inset = 0.0
        if dy < r:
            inset = r - math.sqrt(max(0.0, r * r - (r - dy) ** 2))
        _span(yy, (x + inset) * SS, (x + w - inset) * SS - 1, c, a)


def ellipse(cx, cy, rx, ry, c, a=255):
    y0, y1 = int((cy - ry) * SS), int((cy + ry) * SS)
    for yy in range(y0, y1 + 1):
        v = (yy / SS - cy) / ry
        if abs(v) > 1:
            continue
        dx = rx * math.sqrt(1 - v * v)
        _span(yy, (cx - dx) * SS, (cx + dx) * SS, c, a)


def polygon(pts, c, a=255):
    ys = [p[1] for p in pts]
    y0, y1 = int(min(ys) * SS), int(max(ys) * SS)
    n = len(pts)
    for yy in range(y0, y1 + 1):
        v = yy / SS
        xs = []
        for i in range(n):
            x1, y1p = pts[i]
            x2, y2p = pts[(i + 1) % n]
            if (y1p <= v < y2p) or (y2p <= v < y1p):
                xs.append(x1 + (v - y1p) * (x2 - x1) / (y2p - y1p))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(yy, xs[i] * SS, xs[i + 1] * SS, c, a)


def line(x1, y1, x2, y2, w, c, a=255):
    dx, dy = x2 - x1, y2 - y1
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * w / 2, dx / ln * w / 2
    polygon([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
             (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], c, a)
    ellipse(x1, y1, w / 2, w / 2, c, a)
    ellipse(x2, y2, w / 2, w / 2, c, a)


def polyline(pts, w, c, a=255):
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], w, c, a)


def ring(cx, cy, r, w, c, a=255, a0=0.0, a1=360.0):
    steps = max(12, int(abs(a1 - a0) / 6))
    pts = []
    for i in range(steps + 1):
        t = math.radians(a0 + (a1 - a0) * i / steps)
        pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    polyline(pts, w, c, a)


def glow(cx, cy, r, c, peak=110):
    """Soft radial light, drawn per-pixel inside its bounding box."""
    y0, y1 = int((cy - r) * SS), int((cy + r) * SS)
    x0, x1 = int((cx - r) * SS), int((cx + r) * SS)
    for yy in range(max(0, y0), min(CH, y1 + 1)):
        v = yy / SS - cy
        for xx in range(max(0, x0), min(CW, x1 + 1)):
            u = xx / SS - cx
            d = math.hypot(u, v) / r
            if d < 1:
                _set(xx, yy, c, int(peak * (1 - d) ** 2))


def eye(cx, cy, r, look_x=0, look_y=0, scared=False):
    ellipse(cx, cy, r, r * (1.25 if scared else 1.1), WHITE)
    ellipse(cx + look_x, cy + look_y, r * 0.45, r * 0.5, INK)
    ellipse(cx + look_x + r * 0.16, cy + look_y - r * 0.18, r * 0.14, r * 0.14, WHITE)


def hand(cx, cy, r, c):
    """Little three-finger claw/hand."""
    ellipse(cx, cy, r, r, c)
    for dx, dy in ((-r, -r * 0.7), (0, -r * 1.15), (r, -r * 0.7)):
        line(cx, cy, cx + dx, cy + dy, r * 0.62, c)


# ---------------------------------------------------------------- scene
def draw():
    # night kitchen around the fridge
    for yy in range(CH):
        t = yy / CH
        c = tuple(int(NIGHT[i] * (1 - t) + (16, 34, 58)[i] * t) for i in range(3))
        _span(yy, 0, CW - 1, c)
    # faint stars / window specks in the dark margins
    for sx, sy in ((28, 120), (990, 90), (36, 430), (992, 520), (24, 760), (996, 820)):
        ellipse(sx, sy, 3, 3, (120, 160, 200))

    # fridge body + open interior
    rrect(52, 26, 920, 972, 46, FRAME_D)
    rrect(66, 40, 892, 944, 38, FRAME)
    rrect(92, 66, 840, 892, 30, GASKET)
    # interior back wall, vertical gradient
    for yy in range(int(82 * SS), int(942 * SS)):
        t = (yy / SS - 82) / 860
        c = tuple(int(WALL_T[i] * (1 - t) + WALL_B[i] * t) for i in range(3))
        # clip to rounded interior roughly with side insets
        v = yy / SS
        inset = 0
        if v < 112:
            inset = 30 - math.sqrt(max(0.0, 900 - (112 - v) ** 2))
        if v > 912:
            inset = 30 - math.sqrt(max(0.0, 900 - (v - 912) ** 2))
        _span(yy, (108 + inset) * SS, (916 - inset) * SS, c)
    # side walls in perspective
    polygon([(108, 82), (168, 130), (168, 900), (108, 942)], (120, 175, 182))
    polygon([(916, 82), (856, 130), (856, 900), (916, 942)], (120, 175, 182))
    # ceiling + vent + thermostat dial
    polygon([(108, 82), (916, 82), (856, 130), (168, 130)], (150, 200, 200))
    for i in range(5):
        rrect(196 + i * 26, 96, 16, 8, 4, GASKET)
    ellipse(812, 108, 17, 17, CREAM)
    line(812, 108, 824, 98, 5, INK)

    # wall clock, hands at exactly 3:00 (no words needed)
    ellipse(852, 212, 52, 52, INK)
    ellipse(852, 212, 44, 44, CREAM)
    for k in range(12):
        t = math.radians(k * 30)
        r1 = 34 if k % 3 == 0 else 38
        line(852 + r1 * math.sin(t), 212 - r1 * math.cos(t),
             852 + 41 * math.sin(t), 212 - 41 * math.cos(t), 4, INK)
    line(852, 212, 852, 182, 7, INK)          # minute hand up
    line(852, 212, 880, 212, 9, TOMATO)       # hour hand at 3
    ellipse(852, 212, 6, 6, INK)

    # top shelf segments (left/right, leaving the shadow its stage)
    for sx, sw in ((168, 238), (618, 238)):
        rrect(sx, 308, sw, 14, 7, SHELF)
        rect(sx, 320, sw, 6, SHELF_D)

    # sleeping milk carton, top-left, nightcap + snore bubbles
    polygon([(212, 308), (212, 218), (238, 186), (286, 186), (312, 218), (312, 308)], MILK)
    polygon([(212, 218), (238, 186), (286, 186), (312, 218)], MILK_B)
    rect(212, 252, 100, 16, MILK_B)
    polygon([(238, 186), (286, 186), (300, 150), (330, 168), (292, 176)], (90, 90, 200))
    ellipse(332, 170, 12, 12, CREAM)
    ring(246, 238, 9, 4, INK, a0=15, a1=165)   # closed eye
    ring(282, 238, 9, 4, INK, a0=15, a1=165)
    ellipse(264, 292, 10, 7, PINK)             # open snoring mouth
    for bx, by, br in ((338, 222, 9), (362, 196, 13), (392, 164, 18)):
        ring(bx, by, br, 4, (220, 245, 250), a=170)

    # jam jar top-right, one eye open, eavesdropping on the story
    rrect(676, 216, 84, 92, 16, JAM)
    rrect(668, 196, 100, 26, 10, (240, 200, 70))
    ellipse(718, 262, 30, 30, CREAM)
    eye(706, 258, 9, look_x=-3)
    ring(736, 258, 8, 4, INK, a0=15, a1=165)
    ellipse(718, 288, 8, 6, INK)

    # empty bulb socket dangling from the ceiling: the bulb is the campfire
    line(512, 96, 512, 150, 6, INK)
    rrect(496, 148, 32, 26, 6, (170, 180, 190))
    line(496, 158, 528, 158, 4, GASKET)
    line(496, 167, 528, 167, 4, GASKET)

    # ---- the storyteller's shadow: a monster wedge on the back wall
    sh = [(512, 196), (688, 556), (336, 556)]
    polygon(sh, SHADOW, a=215)
    # shadow arms, huge claws raised but clear of the top-shelf sleepers
    polyline([(428, 408), (352, 366), (322, 322)], 40, SHADOW, a=215)
    polyline([(596, 408), (672, 366), (702, 322)], 40, SHADOW, a=215)
    for hx, hy in ((322, 322), (702, 322)):
        for dx, dy in ((-34, -26), (0, -44), (34, -26)):
            line(hx, hy, hx + dx, hy + dy, 24, SHADOW, a=215)
    # shadow eyes: two pale slits + jagged grin (the story made visible)
    ellipse(468, 326, 16, 25, (190, 235, 230), a=240)
    ellipse(556, 326, 16, 25, (190, 235, 230), a=240)
    grin = [(448, 398), (476, 428), (500, 402), (524, 430), (548, 402), (574, 426), (582, 396)]
    polyline(grin, 12, (190, 235, 230), a=225)

    # stage shelf the party sits on
    rrect(140, 806, 744, 20, 10, SHELF)
    rect(140, 824, 744, 8, SHELF_D)
    # crisper drawer below, lettuce eyes peeking over the handle gap
    rrect(190, 848, 644, 92, 18, (140, 195, 198))
    rrect(206, 862, 612, 64, 14, (104, 168, 172))
    rrect(392, 848, 240, 16, 8, GASKET)
    for lx in (292, 330, 368, 656, 694, 732):
        ellipse(lx, 874, 26, 19, LEAF)
        ellipse(lx, 866, 18, 13, (96, 196, 120))
    eye(316, 888, 10, look_y=-4, scared=True)
    eye(344, 888, 10, look_y=-4, scared=True)
    eye(680, 888, 10, look_y=-4, scared=True)
    eye(708, 888, 10, look_y=-4, scared=True)

    # warm light pool on the stage
    ellipse(512, 812, 330, 34, GLOW, a=90)

    # ---- audience left: pickle, leaning back, hands on cheeks
    ellipse(252, 812, 86, 16, SHADOW, a=90)
    # body: tall capsule tilted by drawing offset ellipses
    for i in range(9):
        t = i / 8
        ellipse(238 + 34 * t, 782 - 150 * t, 62 - 8 * t, 62, PICKLE)
    for bx, by in ((222, 700), (262, 742), (216, 764), (286, 676), (240, 640)):
        ellipse(bx, by, 9, 13, PICKLE_L)
    ellipse(282, 612, 16, 10, PICKLE_D)        # stem nub
    eye(252, 664, 17, look_x=6, look_y=-5, scared=True)
    eye(300, 656, 17, look_x=6, look_y=-5, scared=True)
    ellipse(280, 712, 15, 20, INK)             # scream O
    ellipse(280, 722, 9, 9, TOMATO_D)
    ellipse(222, 706, 14, 10, PINK, a=180)
    ellipse(332, 696, 14, 10, PINK, a=180)
    hand(226, 712, 19, PICKLE_D)
    hand(334, 700, 19, PICKLE_D)

    # ---- audience right: egg, same scream, yolk belly wobbling
    ellipse(772, 812, 86, 16, SHADOW, a=90)
    ellipse(772, 700, 84, 112, EGG_W)
    ellipse(772, 742, 46, 42, YOLK)
    ellipse(756, 726, 14, 10, (255, 205, 110))
    eye(740, 648, 16, look_x=-6, look_y=-5, scared=True)
    eye(798, 648, 16, look_x=-6, look_y=-5, scared=True)
    ellipse(769, 696, 14, 19, INK)
    ellipse(769, 706, 8, 8, TOMATO_D)
    ellipse(712, 692, 13, 9, PINK, a=180)
    ellipse(826, 692, 13, 9, PINK, a=180)
    hand(698, 704, 18, (240, 220, 190))
    hand(842, 704, 18, (240, 220, 190))

    # little tomato in front-right, hiding behind its own leaf
    ellipse(884, 814, 52, 12, SHADOW, a=90)
    ellipse(884, 756, 56, 52, TOMATO)
    ellipse(862, 730, 16, 11, (255, 140, 140))
    for dx in (-30, -12, 8, 28):
        polygon([(884, 712), (884 + dx, 688), (896 + dx, 714)], LEAF)
    line(884, 712, 884, 692, 8, PICKLE_D)
    eye(866, 752, 12, look_x=-4, look_y=-4, scared=True)
    eye(902, 752, 12, look_x=-4, look_y=-4, scared=True)
    ellipse(884, 786, 10, 13, INK)

    # little carrot in front-left, greens standing on end with fright
    ellipse(140, 814, 44, 11, SHADOW, a=90)
    polygon([(104, 716), (176, 716), (140, 812)], CARROT)
    for dx, dy in ((-26, -44), (-6, -56), (16, -48)):
        polyline([(140, 716), (140 + dx, 716 + dy)], 11, LEAF)
    for ly in (748, 772):
        line(122, ly, 152, ly - 4, 6, (200, 90, 30))
    eye(126, 736, 10, look_x=4, look_y=-4, scared=True)
    eye(154, 736, 10, look_x=4, look_y=-4, scared=True)
    ellipse(140, 762, 8, 11, INK)

    # ---- storyteller: cheese wedge centre stage, arms up mid-roar
    ellipse(512, 812, 120, 18, SHADOW, a=100)
    # arms behind body
    polyline([(448, 640), (382, 586), (352, 512)], 30, CHEESE_D)
    polyline([(576, 640), (642, 586), (672, 512)], 30, CHEESE_D)
    hand(348, 498, 24, CHEESE_D)
    hand(676, 498, 24, CHEESE_D)
    # wedge body with rind base
    polygon([(512, 452), (640, 788), (384, 788)], CHEESE)
    polygon([(384, 788), (640, 788), (628, 806), (396, 806)], RIND)
    polyline([(512, 452), (640, 788)], 10, CHEESE_D)
    polyline([(512, 452), (384, 788)], 10, CHEESE_D)
    for hx, hy, hr in ((512, 540, 22), (452, 668, 28), (574, 700, 24),
                       (512, 742, 18), (470, 596, 14), (560, 610, 15)):
        ellipse(hx, hy, hr, hr * 0.85, CHEESE_D)
        ellipse(hx - hr * 0.3, hy - hr * 0.3, hr * 0.45, hr * 0.38, (246, 184, 44))
    # face: wild storyteller eyes, open roaring mouth, raised brows
    eye(478, 622, 19, look_y=3)
    eye(546, 622, 19, look_y=3)
    line(452, 588, 496, 576, 10, INK)
    line(572, 588, 528, 576, 10, INK)
    ellipse(512, 682, 34, 40, (120, 40, 30))
    ellipse(512, 704, 22, 15, TOMATO)
    polygon([(486, 652), (500, 652), (493, 670)], WHITE)   # fangs (story voice)
    polygon([(524, 652), (538, 652), (531, 670)], WHITE)
    ellipse(438, 680, 16, 11, PINK, a=170)
    ellipse(586, 680, 16, 11, PINK, a=170)
    # feet kicking out, seated storyteller style
    ellipse(420, 800, 30, 15, CHEESE_D)
    ellipse(604, 800, 30, 15, CHEESE_D)

    # ---- the campfire: the fridge bulb itself, on crossed celery logs
    glow(512, 764, 330, GLOW, peak=105)
    # tall flame petals behind/round the bulb, wide enough to read small
    for fx, fh, fw, fc in ((428, 118, 32, (244, 96, 28)), (512, 142, 38, (244, 96, 28)),
                           (596, 118, 32, (244, 96, 28)), (470, 96, 27, FLAME),
                           (554, 96, 27, FLAME)):
        polygon([(fx - fw, 806), (fx - fw * 0.3, 806 - fh * 0.55),
                 (fx, 806 - fh), (fx + fw * 0.45, 806 - fh * 0.5),
                 (fx + fw, 806)], fc, a=235)
    line(408, 810, 616, 784, 22, PICKLE_D)
    line(616, 810, 408, 784, 22, (120, 90, 50))
    line(440, 816, 584, 796, 17, (150, 105, 60))
    # bulb glass + filament + screw base tilted in the logs
    ellipse(512, 758, 42, 48, (255, 244, 190))
    ring(512, 758, 42, 5, (255, 255, 240))
    polyline([(495, 778), (503, 750), (512, 772), (521, 750), (529, 778)], 5, FLAME)
    rrect(495, 800, 34, 18, 5, (170, 180, 190))
    line(495, 806, 529, 806, 4, GASKET)
    line(495, 813, 529, 813, 4, GASKET)
    glow(512, 758, 165, GLOW, peak=85)
    # marshmallow sticks held in from both sides, toasting over the bulb
    line(312, 804, 424, 742, 8, (150, 105, 60))
    rrect(396, 716, 56, 44, 16, INK)
    rrect(400, 720, 48, 36, 14, WHITE)
    ellipse(444, 738, 10, 17, (240, 200, 160))
    line(712, 804, 600, 742, 8, (150, 105, 60))
    rrect(572, 716, 56, 44, 16, INK)
    rrect(576, 720, 48, 36, 14, WHITE)
    ellipse(580, 738, 10, 17, (222, 160, 100))
    # sparks / embers rising
    for sx, sy, sr in ((470, 668, 5), (548, 640, 6), (512, 600, 4),
                       (440, 612, 4), (584, 690, 5), (500, 556, 4)):
        ellipse(sx, sy, sr, sr, FLAME_Y)

    # door gasket highlights + hinges, so it reads as an open fridge
    rrect(92, 66, 16, 892, 8, (210, 232, 238), a=160)
    rrect(916, 66, 16, 892, 8, (210, 232, 238), a=160)
    for hy in (180, 820):
        rrect(38, hy, 34, 64, 10, FRAME_D)
        ellipse(55, hy + 32, 8, 8, GASKET)
    # cool vignette at the corners, warm centre stays the focus
    for cx, cy in ((108, 82), (916, 82), (108, 942), (916, 942)):
        glow(cx, cy, 330, (10, 40, 60), peak=70)


def png_bytes():
    # box downsample 2x2
    out = bytearray(W * H * 3)
    for y in range(H):
        src = (y * SS) * CW * 3
        dst = y * W * 3
        for x in range(W):
            i = src + x * SS * 3
            j = i + CW * 3
            o = dst + x * 3
            out[o]     = (px[i]     + px[i + 3]     + px[j]     + px[j + 3])     // 4
            out[o + 1] = (px[i + 1] + px[i + 4]     + px[j + 1] + px[j + 4])     // 4
            out[o + 2] = (px[i + 2] + px[i + 5]     + px[j + 2] + px[j + 5])     // 4
    raw = b"".join(b"\x00" + bytes(out[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes()
    target = Path("/output/entry.png")
    if not target.parent.is_dir():
        target = Path(__file__).resolve().parent / "entry.png"
    target.write_bytes(data)
    print(f"wrote {target} {len(data)} bytes {W}x{H}")


if __name__ == "__main__":
    main()
