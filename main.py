#!/usr/bin/env python3
"""Deny Everything: a golden retriever, one exploded sofa cushion, zero remorse.

Original editorial-cartoon renderer written from scratch using only the
Python standard library.  Shapes are rasterised into an RGB framebuffer
(scanline polygons, rotated ellipses, capsules) and encoded as a PNG
with zlib/struct -- no imaging libraries anywhere.
"""

import math
import os
import struct
import zlib

W = H = 1024

# ---------------------------------------------------------------- palette
INK      = (43, 32, 28)      # warm near-black outline
WALL     = (247, 231, 199)   # cream wall
WALL_SH  = (238, 214, 170)
FLOOR    = (176, 122, 79)    # warm wood
FLOOR_D  = (146, 96, 58)
RUG      = (196, 84, 66)     # terracotta rug
RUG_RING = (222, 128, 92)
SOFA     = (38, 122, 120)    # deep teal sofa (golden dog pops on it)
SOFA_L   = (58, 148, 144)
SOFA_D   = (26, 92, 92)
SOFA_XD  = (18, 64, 66)
CRATER   = (52, 40, 34)      # dark hole inside the burst cushion
FLUFF    = (255, 252, 244)
FLUFF_SH = (232, 222, 205)
DOG      = (232, 168, 76)    # golden
DOG_L    = (246, 196, 110)
DOG_D    = (196, 128, 48)
CREAM    = (252, 232, 192)   # chest / muzzle cream
NOSE     = (52, 36, 34)
PINK     = (238, 150, 140)   # paw pads / tongue hint
HALO     = (250, 205, 84)
BURST    = (250, 220, 146)   # pale burst backdrop

# ---------------------------------------------------------------- canvas
fb = bytearray(W * H * 3)


def _blend(x, y, color, alpha):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 255:
            fb[i], fb[i + 1], fb[i + 2] = color
        elif alpha > 0:
            a = alpha / 255.0
            fb[i]     = int(fb[i]     * (1 - a) + color[0] * a)
            fb[i + 1] = int(fb[i + 1] * (1 - a) + color[1] * a)
            fb[i + 2] = int(fb[i + 2] * (1 - a) + color[2] * a)


def rect(x0, y0, x1, y1, color, alpha=255):
    x0, x1 = max(0, int(x0)), min(W - 1, int(x1))
    y0, y1 = max(0, int(y0)), min(H - 1, int(y1))
    if alpha >= 255:
        row = bytes(color) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            i = (y * W + x0) * 3
            fb[i:i + len(row)] = row
    else:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                _blend(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=255, angle=0.0):
    """Filled (optionally rotated) ellipse, 1px anti-aliased edge."""
    if angle == 0.0 and alpha >= 255:
        rowc = bytes(color)
        for y in range(max(0, int(cy - ry)), min(H - 1, int(cy + ry)) + 1):
            t = (y - cy) / ry
            if abs(t) >= 1.0:
                continue
            half = rx * math.sqrt(1.0 - t * t)
            xa, xb = max(0, int(cx - half)), min(W - 1, int(cx + half))
            i = (y * W + xa) * 3
            fb[i:i + (xb - xa + 1) * 3] = rowc * (xb - xa + 1)
        return
    ca, sa = math.cos(angle), math.sin(angle)
    ext = math.sqrt((rx * ca) ** 2 + (ry * sa) ** 2) + 2
    ext_y = math.sqrt((rx * sa) ** 2 + (ry * ca) ** 2) + 2
    for y in range(int(cy - ext_y), int(cy + ext_y) + 1):
        for x in range(int(cx - ext), int(cx + ext) + 1):
            dx, dy = x - cx, y - cy
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            d = u * u + v * v
            if d <= 1.0:
                # soften the outermost rim
                edge = 1.0 - d
                a = alpha if edge > 0.04 else int(alpha * (0.35 + edge * 16))
                _blend(x, y, color, max(0, min(255, a)))


def oellipse(cx, cy, rx, ry, color, ow=5, angle=0.0, alpha=255):
    """Ellipse with an ink outline (drawn as a slightly larger dark copy)."""
    ellipse(cx, cy, rx + ow, ry + ow, INK, alpha, angle)
    ellipse(cx, cy, rx, ry, color, alpha, angle)


def circle(cx, cy, r, color, alpha=255):
    ellipse(cx, cy, r, r, color, alpha)


def ocircle(cx, cy, r, color, ow=5):
    oellipse(cx, cy, r, r, color, ow)


def polygon(points, color, alpha=255):
    """Scanline polygon fill."""
    ys = [p[1] for p in points]
    y0, y1 = max(0, int(min(ys))), min(H - 1, int(max(ys)))
    n = len(points)
    for y in range(y0, y1 + 1):
        nodes = []
        for i in range(n):
            x1, yy1 = points[i]
            x2, yy2 = points[(i + 1) % n]
            if (yy1 <= y < yy2) or (yy2 <= y < yy1):
                nodes.append(x1 + (y - yy1) / (yy2 - yy1) * (x2 - x1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            xa, xb = int(nodes[i]), int(nodes[i + 1])
            if alpha >= 255:
                xa, xb = max(0, xa), min(W - 1, xb)
                if xb >= xa:
                    row = bytes(color) * (xb - xa + 1)
                    j = (y * W + xa) * 3
                    fb[j:j + len(row)] = row
            else:
                for x in range(xa, xb + 1):
                    _blend(x, y, color, alpha)


def capsule(x1, y1, x2, y2, r, color, alpha=255):
    """Thick line segment with round caps."""
    minx, maxx = int(min(x1, x2) - r - 1), int(max(x1, x2) + r + 1)
    miny, maxy = int(min(y1, y2) - r - 1), int(max(y1, y2) + r + 1)
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy or 1.0
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length2))
            px, py = x1 + t * dx, y1 + t * dy
            if (x - px) ** 2 + (y - py) ** 2 <= r * r:
                _blend(x, y, color, alpha)


def polyline(points, r, color, alpha=255, closed=False):
    pts = list(points) + ([points[0]] if closed else [])
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        capsule(x1, y1, x2, y2, r, color, alpha)


def arc(cx, cy, rx, ry, a0, a1, r, color, alpha=255):
    steps = max(8, int(abs(a1 - a0) * 14))
    pts = [(cx + rx * math.cos(a0 + (a1 - a0) * i / steps),
            cy + ry * math.sin(a0 + (a1 - a0) * i / steps))
           for i in range(steps + 1)]
    polyline(pts, r, color, alpha)


def rrect(x0, y0, x1, y1, rad, color, alpha=255):
    """Rounded rectangle (scanline spans)."""
    for y in range(int(y0), int(y1) + 1):
        if y < y0 + rad:
            dy = y0 + rad - y
        elif y > y1 - rad:
            dy = y - (y1 - rad)
        else:
            dy = 0
        inset = rad - math.sqrt(max(0.0, rad * rad - dy * dy)) if dy else 0
        xa, xb = int(x0 + inset), int(x1 - inset)
        if alpha >= 255:
            xa, xb = max(0, xa), min(W - 1, xb)
            if 0 <= y < H and xb >= xa:
                i = (y * W + xa) * 3
                fb[i:i + (xb - xa + 1) * 3] = bytes(color) * (xb - xa + 1)
        else:
            for x in range(xa, xb + 1):
                _blend(x, y, color, alpha)


def orrect(x0, y0, x1, y1, rad, color, ow=6):
    rrect(x0 - ow, y0 - ow, x1 + ow, y1 + ow, rad + ow, INK)
    rrect(x0, y0, x1, y1, rad, color)


def fluff_blob(cx, cy, scale=1.0, seed=0):
    """A cluster of overlapping white puffs with a soft shadow underside."""
    # deterministic pseudo-random offsets from the seed
    puffs = []
    s = seed * 2654435761 % (2 ** 32)
    for _ in range(7):
        s = (s * 1103515245 + 12345) % (2 ** 31)
        ang = (s % 628) / 100.0
        s = (s * 1103515245 + 12345) % (2 ** 31)
        dist = (s % 100) / 100.0
        s = (s * 1103515245 + 12345) % (2 ** 31)
        rr = 0.45 + (s % 100) / 100.0 * 0.55
        puffs.append((math.cos(ang) * dist * 34 * scale,
                      math.sin(ang) * dist * 20 * scale, rr * 26 * scale))
    for dx, dy, r in puffs:                       # shadow pass
        circle(cx + dx, cy + dy + 5 * scale, r, FLUFF_SH)
    for dx, dy, r in puffs:                       # lit pass
        circle(cx + dx, cy + dy, r, FLUFF)


# ---------------------------------------------------------------- scene
def draw_room():
    rect(0, 0, W - 1, 668, WALL)
    rect(0, 620, W - 1, 668, WALL_SH)                    # skirting shadow band
    rect(0, 668, W - 1, H - 1, FLOOR)
    for i, y in enumerate(range(712, H, 58)):            # floorboards
        rect(0, y, W - 1, y + 4, FLOOR_D)
        for x in range((i * 173) % 340, W, 340):         # plank joints
            rect(x, y - 54, x + 4, y, FLOOR_D)
    rect(0, 660, W - 1, 672, INK)                       # skirting line
    # rug
    ellipse(512, 948, 470, 96, INK)
    ellipse(512, 944, 462, 90, RUG)
    ellipse(512, 944, 396, 70, RUG_RING)
    ellipse(512, 944, 330, 52, RUG)
    # crooked picture frame (knocked askew by the blast): a tidy sofa, before
    cx, cy, ang = 178, 168, -0.14
    ca, sa = math.cos(ang), math.sin(ang)

    def rot(dx, dy):
        return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)
    polygon([rot(-96, -76), rot(96, -76), rot(96, 76), rot(-96, 76)], INK)
    polygon([rot(-84, -64), rot(84, -64), rot(84, 64), rot(-84, 64)], (250, 244, 224))
    # tiny pristine sofa inside the picture
    polygon([rot(-58, 6), rot(58, 6), rot(58, 40), rot(-58, 40)], SOFA)
    polygon([rot(-58, -26), rot(58, -26), rot(58, 8), rot(-58, 8)], SOFA_L)
    polygon([rot(-70, -8), rot(-52, -8), rot(-52, 42), rot(-70, 42)], SOFA_D)
    polygon([rot(52, -8), rot(70, -8), rot(70, 42), rot(52, 42)], SOFA_D)
    # wall clock, also crooked, hands at the moment of the crime
    ocircle(852, 158, 62, (250, 244, 224), 7)
    for a in range(12):
        t = a * math.pi / 6
        capsule(852 + 48 * math.sin(t), 158 - 48 * math.cos(t),
                852 + 56 * math.sin(t), 158 - 56 * math.cos(t), 3, INK)
    capsule(852, 158, 852 + 34, 158 - 20, 5, INK)        # hour hand
    capsule(852, 158, 852 - 8, 158 - 48, 4, INK)         # minute hand
    circle(852, 158, 6, RUG)


def draw_sofa():
    ellipse(512, 884, 448, 46, (0, 0, 0), alpha=70)      # ground shadow
    # backrest shell + three back cushions
    orrect(128, 300, 896, 640, 56, SOFA_D, 7)
    orrect(158, 326, 372, 596, 42, SOFA, 6)              # left back cushion
    orrect(652, 326, 866, 596, 42, SOFA, 6)              # right back cushion
    # centre back cushion: burst open -- dark tear with fluff spilling out
    orrect(392, 326, 632, 596, 42, SOFA_L, 6)
    ellipse(512, 452, 192, 134, CRATER)
    # torn fabric flaps peeling back from the tear
    for pts in (
        [(352, 362), (452, 436), (372, 528), (330, 452)],
        [(672, 362), (572, 436), (652, 528), (694, 452)],
        [(430, 334), (512, 424), (594, 334), (512, 326)],
        [(424, 574), (512, 496), (600, 574), (512, 596)],
    ):
        polygon(pts, (240, 226, 196))   # pale fabric underside = torn open
        polyline(pts, 4, INK, closed=True)
    # zig-zag burst seam around the tear
    seam = []
    for i in range(25):
        t = i / 24 * 2 * math.pi
        rr = 1.0 if i % 2 == 0 else 0.86
        seam.append((512 + 190 * rr * math.cos(t), 452 + 132 * rr * math.sin(t)))
    polyline(seam, 4, FLUFF, closed=True)
    # seat base + intact side seat cushions
    orrect(128, 596, 896, 824, 40, SOFA_D, 7)
    orrect(156, 580, 368, 712, 34, SOFA_L, 6)
    orrect(656, 580, 868, 712, 34, SOFA_L, 6)
    # cushion button tufts + piping on the survivors
    for bx in (262, 762):
        for by in (430, 520):
            circle(bx, by, 9, SOFA_XD)
    for bx in (262, 762):
        circle(bx, 646, 8, SOFA_D)
    # arms (drawn over cushion edges)
    orrect(96, 452, 216, 796, 52, SOFA, 7)
    orrect(808, 452, 928, 796, 52, SOFA, 7)
    ellipse(156, 478, 52, 30, SOFA_L)                    # arm top highlight
    ellipse(868, 478, 52, 30, SOFA_L)
    # little wooden legs
    for lx in (168, 820):
        polygon([(lx, 824), (lx + 36, 824), (lx + 28, 884), (lx + 8, 884)], FLOOR_D)
        polyline([(lx, 824), (lx + 36, 824), (lx + 28, 884), (lx + 8, 884)],
                 4, INK, closed=True)
    # the crater in the centre seat cushion
    ellipse(512, 696, 258, 88, INK)
    ellipse(512, 692, 250, 82, CRATER)
    ellipse(512, 700, 196, 58, (74, 56, 44))
    # torn seat fabric flaps hanging over the front edge
    for pts in (
        [(232, 684), (368, 722), (330, 816), (262, 772), (238, 806)],
        [(792, 684), (656, 722), (694, 816), (762, 772), (786, 806)],
        [(452, 728), (512, 756), (572, 728), (548, 800), (512, 776), (476, 800)],
    ):
        polygon(pts, (240, 226, 196))
        polyline(pts, 4, INK, closed=True)
    # white zig-zag burst seam across the front of the ruined cushion
    for x_start in (206, 690):
        seam = [(x_start + i * 22, 716 + (13 if i % 2 else -5)) for i in range(7)]
        polyline(seam, 5, FLUFF)


def draw_dog():
    # tail thumping against the right cushion, with motion arcs
    capsule(618, 724, 768, 622, 36, INK)
    capsule(618, 724, 768, 622, 29, DOG_D)
    capsule(724, 648, 788, 606, 25, DOG_L)               # feathery tail tip
    # haunches + splayed hind paws planted in the crater
    oellipse(392, 712, 82, 96, DOG, 6, angle=0.35)
    oellipse(632, 712, 82, 96, DOG, 6, angle=-0.35)
    oellipse(316, 806, 68, 34, DOG_L, 6, angle=0.18)     # left hind paw
    oellipse(708, 806, 68, 34, DOG_L, 6, angle=-0.18)   # right hind paw
    for px, sgn in ((316, 1), (708, -1)):                # toe lines
        for k in (-1, 0, 1):
            capsule(px + sgn * (40 + k * 4), 792 + k * 12,
                    px + sgn * 60, 798 + k * 13, 4, INK)
    # upright, proud torso
    oellipse(512, 612, 148, 184, DOG, 7)
    ellipse(512, 640, 96, 138, CREAM)                    # cream chest bib
    # left front leg straight down, paw planted like a lawyer's
    capsule(440, 620, 428, 768, 40, INK)
    capsule(440, 620, 428, 768, 33, DOG)
    oellipse(428, 784, 50, 30, DOG_L, 6)
    for k in (-1, 0, 1):
        capsule(428 + k * 24, 800, 428 + k * 24, 812, 4, INK)
    # right front leg RAISED, paw up: swearing an oath of innocence
    capsule(596, 596, 706, 446, 40, INK)
    capsule(596, 596, 706, 446, 33, DOG)
    oellipse(728, 408, 54, 62, DOG_L, 6, angle=-0.25)    # oath paw facing us
    ellipse(728, 426, 25, 20, PINK)                      # main pad
    for dx, dy in ((-32, -34), (-11, -46), (11, -46), (32, -34)):
        ellipse(728 + dx, 408 + dy, 10, 13, PINK)        # toe beans
    # ears: long, floppy, darker gold, framing the face
    oellipse(392, 428, 52, 118, DOG_D, 6, angle=0.22)
    oellipse(632, 428, 52, 118, DOG_D, 6, angle=-0.22)
    ellipse(398, 452, 26, 84, DOG, angle=0.22)           # ear inner sheen
    ellipse(626, 452, 26, 84, DOG, angle=-0.22)
    # head, chin up
    oellipse(512, 392, 138, 122, DOG_L, 7)
    ellipse(512, 330, 96, 58, DOG)                       # forehead shading
    ellipse(512, 318, 70, 40, DOG_L)
    # muzzle pushed up and out, very dignified
    oellipse(512, 452, 78, 56, CREAM, 6)
    oellipse(512, 420, 34, 24, NOSE, 4)                  # nose
    ellipse(500, 412, 11, 7, (255, 255, 255), alpha=200) # nose shine
    capsule(512, 442, 512, 466, 5, INK)                  # philtrum
    # mouth: one flat, unbothered line, slightly off-centre
    arc(486, 458, 28, 15, 0.2, 1.65, 6, INK)
    arc(544, 452, 28, 19, 1.45, 2.95, 6, INK)   # one corner lifts: smug
    # eyes: huge, glossy, sliding sideways -- the side-eye of innocence
    for ex in (452, 572):
        oellipse(ex, 382, 30, 34, (255, 255, 255), 5)
        circle(ex - 13, 376, 15, INK)                    # pupil hard left
        circle(ex - 18, 368, 5, (255, 255, 255))         # catchlight
        arc(ex, 368, 32, 30, math.pi * 1.08, math.pi * 1.92, 7, INK)  # lid
    # raised brows: who, me?
    arc(452, 336, 36, 22, math.pi * 1.12, math.pi * 1.88, 8, DOG_D)
    arc(572, 336, 36, 22, math.pi * 1.12, math.pi * 1.88, 8, DOG_D)
    # cheek blush of pure conscience
    ellipse(418, 446, 26, 15, PINK, alpha=110)
    ellipse(606, 446, 26, 15, PINK, alpha=110)


def draw_spring():
    """A coil spring sprung clean out of the left side of the wreckage."""
    pts = []
    for i in range(61):
        t = i / 60
        pts.append((282 + 38 * math.sin(t * math.pi * 7) * (1 - t * 0.35),
                    706 - t * 200))
    polyline(pts, 7, (110, 114, 122))
    polyline(pts, 2, (205, 210, 217))
    circle(282, 500, 10, (110, 114, 122))


def draw_fluff_everywhere():
    # dark crater crescents at the dog's hips: he is sitting IN the hole
    ellipse(332, 720, 72, 38, (70, 53, 42))
    ellipse(692, 720, 72, 38, (70, 53, 42))
    # torn seat-fabric flaps hanging over the sofa front, flanking the paws
    for pts in (
        [(224, 696), (348, 730), (312, 814), (254, 766), (230, 802)],
        [(800, 696), (676, 730), (712, 814), (770, 766), (794, 802)],
    ):
        polygon(pts, (240, 226, 196))
        polyline(pts, 4, INK, closed=True)
    for x_start in (222, 692):            # burst seam stitching on the flaps
        seam = [(x_start + i * 20, 724 + (11 if i % 2 else -4)) for i in range(6)]
        polyline(seam, 4, SOFA_D)
    # burst mound behind/around the dog in the crater
    for cx, cy, s, seed in (
        (330, 652, 1.2, 11), (694, 652, 1.2, 23),
        (372, 726, 0.95, 41), (652, 726, 0.95, 53),
    ):
        fluff_blob(cx, cy, s, seed)
    # drifts on the surviving cushions and arms
    for cx, cy, s, seed in (
        (238, 612, 0.95, 71), (786, 612, 0.95, 83), (156, 462, 0.8, 97),
        (868, 462, 0.8, 103), (724, 520, 0.7, 113),
        (238, 392, 0.65, 127), (786, 392, 0.65, 131),
    ):
        fluff_blob(cx, cy, s, seed)
    # floor drifts and rug piles
    for cx, cy, s, seed in (
        (150, 884, 1.15, 139), (874, 884, 1.15, 149), (512, 906, 1.3, 151),
        (300, 940, 1.0, 157), (724, 940, 1.0, 163), (96, 782, 0.85, 167),
        (928, 782, 0.85, 173), (412, 862, 0.8, 179), (612, 862, 0.8, 181),
    ):
        fluff_blob(cx, cy, s, seed)
    # airborne puffs still settling
    for cx, cy, s, seed in (
        (250, 250, 0.62, 191), (774, 238, 0.62, 197), (356, 150, 0.5, 199),
        (668, 142, 0.5, 211), (512, 108, 0.55, 223), (140, 420, 0.55, 227),
        (884, 420, 0.55, 229), (300, 330, 0.45, 233), (724, 330, 0.45, 239),
    ):
        fluff_blob(cx, cy, s, seed)
    # single drifting tufts (small three-puff wisps)
    for cx, cy, seed in ((196, 560, 241), (828, 560, 251), (430, 210, 257),
                         (594, 206, 263), (512, 856, 269), (216, 716, 271),
                         (808, 716, 277)):
        fluff_blob(cx, cy, 0.38, seed)


def draw_dog_fluff():
    # the wig: a proud tuft of cushion stuffing worn like a barrister's wig
    fluff_blob(452, 270, 0.95, 281)
    fluff_blob(572, 270, 0.95, 283)
    fluff_blob(512, 246, 1.05, 293)
    fluff_blob(404, 330, 0.62, 307)                      # side curls
    fluff_blob(620, 330, 0.62, 311)
    # one incriminating tuft stuck to the nose -- never noticed, never will be
    fluff_blob(548, 408, 0.42, 313)
    # tuft on the raised oath paw and one on the chest
    fluff_blob(664, 470, 0.45, 317)
    fluff_blob(470, 580, 0.5, 331)
    # a perfect little halo of fluff, tilted, because he is an angel
    arc(512, 196, 92, 26, 0, 2 * math.pi, 13, INK)
    arc(512, 196, 92, 26, 0, 2 * math.pi, 8, HALO)


def draw_burst_backdrop():
    # pale starburst behind the dog so the silhouette reads at thumbnail size
    pts = []
    for i in range(28):
        t = i / 28 * 2 * math.pi
        r = 352 if i % 2 == 0 else 272
        pts.append((512 + r * math.cos(t), 500 + r * 0.92 * math.sin(t)))
    polygon(pts, BURST, alpha=185)


def render():
    draw_room()
    draw_burst_backdrop()
    draw_sofa()
    for cx, sgn in ((334, 1), (690, -1)):
        ellipse(cx, 458, 46, 104, CRATER)
        flap = [(cx - sgn * 6, 372), (cx + sgn * 58, 452),
                (cx - sgn * 2, 540), (cx - sgn * 34, 458)]
        polygon(flap, (240, 226, 196))
        polyline(flap, 4, INK, closed=True)
        zig = [(cx - sgn * (30 + (16 if i % 2 else 0)), 384 + i * 18)
               for i in range(9)]
        polyline(zig, 4, FLUFF)
    # back layer of crater fluff, then the dog sitting in it, then the rest
    for cx, cy, s, seed in ((372, 596, 1.2, 337), (652, 596, 1.2, 347),
                            (512, 560, 1.1, 349)):
        fluff_blob(cx, cy, s, seed)
    draw_dog()
    draw_spring()
    draw_fluff_everywhere()
    draw_dog_fluff()


# ---------------------------------------------------------------- PNG out
def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)                                    # filter: none
        raw += fb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    render()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    write_png(path)
    print(f"wrote {path} ({W}x{H})")


if __name__ == "__main__":
    main()
