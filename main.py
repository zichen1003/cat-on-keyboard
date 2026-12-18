#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

One-frame gag, drawn entirely with the Python standard library:
an orange tabby sprawled across a keyboard, one paw still planted on
the keys, the other raised in denial, a crooked halo over its head,
while the monitor behind it shows the gibberish e-mail it just sent
to the boss.  Renders at 2x and box-downsamples to 1024x1024.
"""
import math
import os
import struct
import sys
import zlib

S = 2                      # supersample factor
W = H = 1024 * S

# palette
INK    = (38, 32, 48)      # outlines
NAVY   = (24, 30, 58)
NAVY2  = (44, 54, 96)
GLOW   = (255, 214, 130)
DESK   = (96, 62, 74)
DESK2  = (70, 44, 58)
SCREEN = (255, 248, 220)
SCREEN2 = (255, 233, 176)
MON    = (52, 56, 84)
KEY    = (238, 240, 248)
KEY2   = (196, 202, 224)
KEYHOT = (255, 120, 110)
CAT    = (246, 150, 60)
CAT2   = (222, 112, 38)    # stripes / shading
CREAM  = (255, 238, 210)
PINK   = (255, 150, 160)
RED    = (226, 62, 72)
TEAL   = (64, 196, 196)
WHITE  = (255, 255, 255)

canvas = bytearray(W * H * 3)


def _span(y, x0, x1, col):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0); x1 = min(W - 1, x1)
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    canvas[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def rect(x, y, w, h, col):
    x0, y0 = int(x * S), int(y * S)
    x1, y1 = int((x + w) * S) - 1, int((y + h) * S) - 1
    for yy in range(y0, y1 + 1):
        _span(yy, x0, x1, col)


def ellipse(cx, cy, rx, ry, col):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _span(yy, int(cx - dx), int(cx + dx), col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def polygon(pts, col):
    p = [(x * S, y * S) for x, y in pts]
    ys = [q[1] for q in p]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(p)):
            x1, y1 = p[i]; x2, y2 = p[(i + 1) % len(p)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(yy, int(xs[i]), int(xs[i + 1]), col)


def rrect(x, y, w, h, r, col):
    rect(x + r, y, w - 2 * r, h, col)
    rect(x, y + r, w, h - 2 * r, col)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        circle(cx, cy, r, col)


def capsule(x1, y1, x2, y2, r, col):
    """Thick line with round caps."""
    x1, y1, x2, y2, r = x1 * S, y1 * S, x2 * S, y2 * S, r * S
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy or 1.0
    for yy in range(int(min(y1, y2) - r), int(max(y1, y2) + r) + 1):
        # find x-range of the capsule on this scanline by sampling ends
        lo = hi = None
        # analytic: distance to segment <= r ; solve by scanning candidate
        # intervals from the two end circles and the swept rectangle.
        cand = []
        for cx, cy in ((x1, y1), (x2, y2)):
            d = yy - cy
            if abs(d) <= r:
                e = math.sqrt(r * r - d * d)
                cand.append((cx - e, cx + e))
        if L2 > 0:
            # points whose projection falls on the segment
            # x = x1 + t*dx, perpendicular distance <= r
            # brute over t is avoided: use line offset bounds
            n = math.sqrt(L2)
            ox, oy = -dy / n * r, dx / n * r
            quad = [(x1 + ox, y1 + oy), (x2 + ox, y2 + oy),
                    (x2 - ox, y2 - oy), (x1 - ox, y1 - oy)]
            xs = []
            for i in range(4):
                ax, ay = quad[i]; bx, by = quad[(i + 1) % 4]
                if (ay <= yy < by) or (by <= yy < ay):
                    xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
            if len(xs) >= 2:
                cand.append((min(xs), max(xs)))
        for a, b in cand:
            lo = a if lo is None else min(lo, a)
            hi = b if hi is None else max(hi, b)
        if lo is not None:
            _span(yy, int(lo), int(hi), col)


def polyline(pts, r, col):
    for i in range(len(pts) - 1):
        capsule(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], r, col)


def arc(cx, cy, rx, ry, a0, a1, r, col, rot=0.0):
    steps = max(8, int(abs(a1 - a0) * 40))
    pts = []
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        x, y = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + x * math.cos(rot) - y * math.sin(rot),
                    cy + x * math.sin(rot) + y * math.cos(rot)))
    polyline(pts, r, col)


# ---------------------------------------------------------------- font
FONT = {
 'A': ".#./#.#/###/#.#/#.#", 'B': "##./#.#/##./#.#/##.",
 'C': ".##/#../#../#../.##", 'D': "##./#.#/#.#/#.#/##.",
 'E': "###/#../##./#../###", 'F': "###/#../##./#../#..",
 'G': ".##/#../#.#/#.#/.#.", 'H': "#.#/#.#/###/#.#/#.#",
 'I': "###/.#./.#./.#./###", 'J': "..#/..#/..#/#.#/.#.",
 'K': "#.#/#.#/##./#.#/#.#", 'L': "#../#../#../#../###",
 'M': "#...#/##.##/#.#.#/#...#/#...#", 'N': "#..#/##.#/#.##/#..#/#..#",
 'O': ".#./#.#/#.#/#.#/.#.", 'P': "##./#.#/##./#../#..",
 'Q': ".#./#.#/#.#/##./.##", 'R': "##./#.#/##./#.#/#.#",
 'S': ".##/#../.#./..#/##.", 'T': "###/.#./.#./.#./.#.",
 'U': "#.#/#.#/#.#/#.#/###", 'V': "#.#/#.#/#.#/#.#/.#.",
 'W': "#...#/#...#/#.#.#/##.##/#...#", 'X': "#.#/#.#/.#./#.#/#.#",
 'Y': "#.#/#.#/.#./.#./.#.", 'Z': "###/..#/.#./#../###",
 '0': "###/#.#/#.#/#.#/###", '1': ".#./##./.#./.#./###",
 '2': "##./..#/.#./#../###", '3': "##./..#/.#./..#/##.",
 '4': "#.#/#.#/###/..#/..#", '5': "###/#../##./..#/##.",
 '6': ".##/#../##./#.#/.#.", '7': "###/..#/.#./.#./.#.",
 '8': ".#./#.#/.#./#.#/.#.", '9': ".#./#.#/.##/..#/##.",
 '!': ".#./.#./.#./.../.#.", '?': "##./..#/.#./.../.#.",
 '.': ".../.../.../.../.#.", ',': ".../.../.../.#./#..",
 ':': ".../.#./.../.#./...", ';': ".../.#./.../.#./#..",
 "'": ".#./.#./.../.../...", '-': ".../.../###/.../...",
 '@': ".#./#.#/###/#../.##", '#': "#.#/###/#.#/###/#.#",
 '/': "..#/..#/.#./#../#..", '+': ".../.#./###/.#./...",
 '=': ".../###/.../###/...", ' ': ".../.../.../.../...",
}


def glyph_w(ch, scale, bold=False):
    return max(len(r) for r in FONT.get(ch, FONT[' ']).split('/')) * scale \
        + (scale * 0.4 if bold else 0)


def text_w(s, scale, bold=False):
    return sum(glyph_w(c, scale, bold) + scale for c in s.upper()) - scale


def text(x, y, s, scale, col, bold=False):
    """3x5 pixel font; (x, y) is top-left. scale = pixel size in image px."""
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[' ']).split('/')
        for gy, row in enumerate(glyph):
            for gx, px in enumerate(row):
                if px == '#':
                    rect(cx + gx * scale, y + gy * scale, scale, scale, col)
                    if bold:
                        rect(cx + gx * scale + scale * 0.4, y + gy * scale,
                             scale, scale, col)
        cx += glyph_w(ch, scale, bold) + scale


def text_c(cx, y, s, scale, col, bold=False):
    w = text_w(s, scale) + (len(s) * scale * 0.4 if bold else 0)
    text(cx - w / 2, y, s, scale, col, bold)


# ---------------------------------------------------------------- scene
def background():
    for yy in range(1024):
        t = yy / 1024
        col = tuple(int(NAVY[i] + (NAVY2[i] - NAVY[i]) * t) for i in range(3))
        _span(yy * S, 0, W - 1, col)
        _span(yy * S + 1, 0, W - 1, col)
    # warm spotlight glow behind the cat / monitor
    for r, col in ((520, (54, 58, 96)), (440, (70, 70, 108)),
                   (360, (90, 82, 116))):
        ellipse(500, 430, r, r * 0.82, col)
    # desk
    polygon([(0, 800), (1024, 760), (1024, 1024), (0, 1024)], DESK)
    polygon([(0, 800), (1024, 760), (1024, 786), (0, 828)], DESK2)


def monitor():
    # stand
    polygon([(300, 540), (380, 540), (410, 640), (270, 640)], MON)
    # bezel + glowing screen
    rrect(38, 52, 648, 500, 26, INK)
    rrect(52, 66, 620, 472, 18, SCREEN)
    polygon([(120, 538), (330, 128), (392, 128), (182, 538)], (255, 252, 240))
    # title bar
    rrect(52, 66, 620, 62, 18, TEAL)
    rect(52, 104, 620, 24, TEAL)
    for i, c in enumerate((RED, GLOW, (120, 220, 140))):
        circle(92 + i * 44, 97, 14, c)
    text(240, 78, "MAIL", 9, INK, bold=True)
    # the crime, in big legible type
    text(84, 152, "TO: BOSS", 11, INK, bold=True)
    text(84, 232, "DEAR BOSS,", 9, (90, 84, 110))
    text(84, 292, "ASDFGH;", 10, INK, bold=True)
    text(84, 356, "QWERTY!", 10, RED, bold=True)
    # sent stamp, tilted, bottom-right of screen
    stamp = [(62, 458), (356, 428), (368, 504), (74, 534)]
    polygon([(x, y + 7) for x, y in stamp], INK)
    polygon(stamp, RED)
    text(96, 454, "SENT!", 12, WHITE, bold=True)


def keyboard():
    # slab in perspective
    polygon([(70, 760), (954, 724), (1000, 972), (24, 1006)], INK)
    polygon([(86, 772), (938, 738), (980, 958), (44, 990)], (74, 78, 112))
    rows = ["1234567890", "QWERTYUIOP", "ASDFGHJKL;", "ZXCVBNM,./"]
    for ri, row in enumerate(rows):
        t0, t1 = ri / 4.6, (ri + 0.82) / 4.6
        y_t = 786 + t0 * 168
        y_b = 786 + t1 * 168
        xl_t, xr_t = 108 - t0 * 26, 916 + t0 * 22
        xl_b, xr_b = 108 - t1 * 26, 916 + t1 * 22
        n = len(row)
        for ki, ch in enumerate(row):
            u0, u1 = ki / n, (ki + 1) / n
            pad = 0.10 / n
            pts = [(xl_t + (xr_t - xl_t) * (u0 + pad), y_t),
                   (xl_t + (xr_t - xl_t) * (u1 - pad), y_t),
                   (xl_b + (xr_b - xl_b) * (u1 - pad), y_b),
                   (xl_b + (xr_b - xl_b) * (u0 + pad), y_b)]
            hot = ch in "ASDFJKL;" and ri == 2
            polygon(pts, KEYHOT if hot else KEY)
            cx = sum(p[0] for p in pts) / 4
            cy = sum(p[1] for p in pts) / 4
            text_c(cx, cy - 11, ch, 4.4, INK, bold=True)
    # space bar
    polygon([(300, 948), (724, 940), (732, 976), (292, 984)], KEY2)
    # a few keys popped loose, flying
    for (x, y, a) in ((150, 700, -0.4), (938, 628, 0.5), (790, 716, -0.2)):
        pts = []
        for dx, dy in ((-26, -20), (26, -20), (26, 20), (-26, 20)):
            pts.append((x + dx * math.cos(a) - dy * math.sin(a),
                        y + dx * math.sin(a) + dy * math.cos(a)))
        polygon([(p[0], p[1] + 6) for p in pts], INK)
        polygon(pts, KEY)
    text_c(150, 688, "A", 5, INK, bold=True)
    text_c(938, 616, "!", 5, RED, bold=True)


def cat():
    # tail curling up round the left, tip flicking defiantly in the air
    polyline([(330, 730), (196, 756), (132, 700), (146, 612), (196, 574)],
             34, INK)
    polyline([(330, 730), (196, 756), (132, 700), (146, 612), (196, 574)],
             26, CAT)
    capsule(212, 716, 240, 758, 10, CAT2)
    capsule(132, 668, 172, 692, 10, CAT2)
    capsule(150, 600, 192, 616, 10, CAT2)
    circle(202, 570, 30, INK)
    circle(202, 570, 24, CREAM)          # pale tail tip, flicked high

    # sprawled body loaf across the keyboard (slim enough to show keys)
    ellipse(540, 726, 300, 108, INK)
    ellipse(540, 718, 292, 100, CAT)
    ellipse(548, 774, 150, 44, CREAM)     # belly
    # chest fluff where head meets body
    for dx in (-72, -36, 0, 36, 72):
        polygon([(540 + dx - 24, 644), (540 + dx + 24, 644),
                 (540 + dx, 676)], CREAM)
    for x, y in ((330, 676), (408, 650), (668, 650), (744, 682)):
        capsule(x, y, x - 14, y + 44, 12, CAT2)   # back stripes

    # hind paw dangling off the front edge
    capsule(742, 800, 772, 902, 40, INK)
    capsule(742, 800, 772, 902, 32, CAT)
    ellipse(776, 916, 46, 34, INK)
    ellipse(776, 912, 40, 29, CREAM)
    for dx in (-18, 0, 18):
        capsule(776 + dx, 896, 776 + dx, 914, 4, INK)

    # planted foreleg: paw flat on the home row, keys glowing under it
    capsule(452, 692, 398, 838, 46, INK)
    capsule(452, 692, 398, 838, 38, CAT)
    ellipse(388, 856, 64, 36, INK)
    ellipse(388, 850, 58, 31, CREAM)
    for dx in (-32, -11, 11, 32):
        capsule(388 + dx, 832, 388 + dx, 852, 4.5, INK)

    # raised foreleg: the universal "wasn't me" wave
    capsule(688, 668, 838, 540, 46, INK)
    capsule(688, 668, 838, 540, 38, CAT)
    ellipse(862, 512, 52, 62, INK)
    ellipse(862, 508, 45, 55, CREAM)
    for dx, dy in ((-30, -44), (-10, -56), (12, -56), (32, -42)):
        capsule(862 + dx * 0.6, 508 + dy * 0.6, 862 + dx, 508 + dy, 13, INK)
        capsule(862 + dx * 0.6, 508 + dy * 0.6, 862 + dx, 508 + dy, 9, CREAM)
    ellipse(862, 522, 20, 15, PINK)       # paw pad
    for dx in (-26, -9, 9, 26):
        circle(862 + dx, 486, 8, PINK)
    # wave motion arcs
    arc(862, 512, 92, 92, -2.5, -1.2, 7, WHITE)
    arc(862, 512, 122, 122, -2.45, -1.35, 7, GLOW)

    # ---- head, big and front-facing
    hx, hy = 578, 468
    # ears
    for sgn in (-1, 1):
        ex = hx + sgn * 138
        polygon([(ex - 78, hy - 96), (ex + sgn * 34, hy - 238),
                 (ex + 84, hy - 70)], INK)
        polygon([(ex - 62, hy - 100), (ex + sgn * 28, hy - 212),
                 (ex + 66, hy - 78)], CAT)
        polygon([(ex - 34, hy - 104), (ex + sgn * 20, hy - 180),
                 (ex + 40, hy - 88)], PINK)
    ellipse(hx, hy, 196, 172, INK)
    ellipse(hx, hy - 6, 188, 164, CAT)
    # forehead stripes
    for dx in (-64, 0, 64):
        capsule(hx + dx, hy - 158, hx + dx, hy - 104, 13, CAT2)
    # muzzle
    ellipse(hx, hy + 84, 104, 66, CREAM)
    # huge innocent eyes, pupils slid sideways away from the crime
    for sgn in (-1, 1):
        ex = hx + sgn * 82
        ellipse(ex, hy - 18, 52, 64, INK)
        ellipse(ex, hy - 20, 46, 58, WHITE)
        circle(ex + 26, hy - 38, 25, INK)          # pupil: looking away
        circle(ex + 34, hy - 48, 9, WHITE)
        circle(ex + 16, hy - 24, 5, WHITE)
    # brows: left raised in innocence, right slanted in pure defiance
    arc(hx - 82, hy - 84, 48, 30, math.pi * 1.12, math.pi * 1.88, 9, INK)
    capsule(hx + 38, hy - 92, hx + 128, hy - 70, 9, INK)
    # cheek stripes
    for sgn in (-1, 1):
        capsule(hx + sgn * 150, hy + 6, hx + sgn * 182, hy + 22, 9, CAT2)
        capsule(hx + sgn * 146, hy + 40, hx + sgn * 176, hy + 58, 9, CAT2)
    # nose + tiny "o" mouth of denial, nudged sideways
    polygon([(hx - 20, hy + 52), (hx + 20, hy + 52), (hx, hy + 76)], PINK)
    ellipse(hx + 14, hy + 108, 17, 21, INK)
    ellipse(hx + 14, hy + 110, 10, 14, (120, 50, 60))
    # red collar with a gold bell, sitting under the chin
    arc(hx, hy + 118, 128, 62, math.pi * 0.18, math.pi * 0.82, 13, INK)
    arc(hx, hy + 118, 128, 62, math.pi * 0.18, math.pi * 0.82, 9, RED)
    circle(hx, hy + 184, 21, INK)
    circle(hx, hy + 182, 16, GLOW)
    capsule(hx - 10, hy + 188, hx + 10, hy + 188, 4, INK)
    circle(hx, hy + 196, 4, INK)
    # whiskers
    for sgn in (-1, 1):
        for dy, tilt in ((-6, -16), (16, 2), (38, 20)):
            capsule(hx + sgn * 92, hy + 62 + dy,
                    hx + sgn * 212, hy + 62 + dy + tilt, 4, WHITE)
    # blush
    ellipse(hx - 142, hy + 58, 30, 16, PINK)
    ellipse(hx + 142, hy + 58, 30, 16, PINK)
    # sweat drop of guilt, clear of the waving paw's motion arcs
    polygon([(hx + 232, hy - 168), (hx + 254, hy - 116),
             (hx + 210, hy - 116)], TEAL)
    circle(hx + 232, hy - 118, 22, TEAL)
    circle(hx + 224, hy - 126, 7, WHITE)
    # crooked halo
    arc(hx - 6, hy - 216, 96, 26, 0, math.tau, 11, INK, rot=-0.16)
    arc(hx - 6, hy - 216, 96, 26, 0, math.tau, 7, GLOW, rot=-0.16)


def speech():
    # bubble, top right
    polygon([(742, 196), (700, 262), (796, 216)], INK)
    polygon([(748, 192), (716, 244), (792, 208)], WHITE)
    rrect(672, 44, 328, 168, 44, INK)
    rrect(680, 52, 312, 152, 38, WHITE)
    text_c(842, 86, "WASN'T", 10, INK, bold=True)
    text_c(842, 148, "ME!", 10, RED, bold=True)


def draw():
    background()
    monitor()
    keyboard()
    cat()
    for a in (-2.6, -2.0, -1.4, -0.7):
        capsule(388 + 84 * math.cos(a), 842 + 52 * math.sin(a),
                388 + 118 * math.cos(a), 842 + 74 * math.sin(a), 7, GLOW)
    text(238, 724, "!!", 9, GLOW, bold=True)
    speech()


# ---------------------------------------------------------------- output
def to_png():
    """Box-downsample 2x and encode a 1024x1024 RGB PNG (stdlib only)."""
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        o = y * 1024 * 3
        for x in range(1024):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            for c in range(3):
                out[o + 3 * x + c] = (canvas[i0 + c] + canvas[i0 + 3 + c] +
                                      canvas[i1 + c] + canvas[i1 + 3 + c]) // 4
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        raw += out[y * 3072:(y + 1) * 3072]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    draw()
    png = to_png()
    if len(sys.argv) > 1:
        path = sys.argv[1]
    elif os.path.isdir("/output"):
        path = "/output/entry.png"
    else:
        path = "entry.png"
    with open(path, "wb") as f:
        f.write(png)
    print("wrote", path, len(png), "bytes")


if __name__ == "__main__":
    main()
