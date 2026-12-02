#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown - procedural kitten in a giant teacup.
100% stdlib, fully deterministic: no random, no time, no network, no files.
Draws 1024x1024 PNG (own zlib encoder) to MAKEFUN_OUTPUT_DIR/entry.png."""
import math
import os
import struct
import zlib

W = 1024
H = 1024
buf = bytearray(W * H * 3)


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = c[0]
        buf[i + 1] = c[1]
        buf[i + 2] = c[2]


def blend(c1, c2, t):
    return (int(c1[0] + (c2[0] - c1[0]) * t),
            int(c1[1] + (c2[1] - c1[1]) * t),
            int(c1[2] + (c2[2] - c1[2]) * t))


def circle(cx, cy, r, c):
    r2 = r * r
    for y in range(int(cy - r), int(cy + r) + 1):
        dy = y - cy
        dx = int(math.sqrt(max(0, r2 - dy * dy)))
        for x in range(int(cx - dx), int(cx + dx) + 1):
            set_px(x, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        dy = (y - cy) / ry
        if abs(dy) > 1:
            continue
        dx = int(rx * math.sqrt(max(0.0, 1.0 - dy * dy)))
        for x in range(int(cx - dx), int(cx + dx) + 1):
            set_px(x, y, c)


def shade_ellipse(cx, cy, rx, ry, c_top, c_bot):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = clamp((y - (cy - ry)) / (2 * ry), 0.0, 1.0)
        c = blend(c_top, c_bot, t)
        dy = (y - cy) / ry
        if abs(dy) > 1:
            continue
        dx = int(rx * math.sqrt(max(0.0, 1.0 - dy * dy)))
        for x in range(int(cx - dx), int(cx + dx) + 1):
            set_px(x, y, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        if len(xs) >= 2:
            xs.sort()
            for x in range(int(xs[0]), int(xs[-1]) + 1):
                set_px(x, y, c)


def line(x1, y1, x2, y2, c, w=1):
    steps = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
    for i in range(steps + 1):
        t = i / max(1, steps)
        x = int(x1 + (x2 - x1) * t)
        y = int(y1 + (y2 - y1) * t)
        for dy in range(-w, w + 1):
            for dx in range(-w, w + 1):
                set_px(x + dx, y + dy, c)


def ring(cx, cy, rx, ry, c, thick=10):
    for a in range(0, 360):
        rad = math.radians(a)
        for d in range(-thick, thick + 1):
            x = int(cx + (rx + d) * math.cos(rad))
            y = int(cy + (ry + d * 0.7) * math.sin(rad))
            set_px(x, y, c)


# Palette
CREAM = (255, 232, 196)
PEACH = (255, 205, 150)
GOLD = (247, 183, 90)
ORANGE = (242, 158, 74)
FUR = (245, 166, 91)
FUR_DARK = (224, 130, 55)
FUR_LIGHT = (255, 214, 160)
WHITE = (255, 255, 255)
PINK = (244, 143, 152)
PINK_DARK = (228, 105, 120)
BROWN = (122, 74, 40)
DARK = (58, 38, 28)
AMBER = (232, 150, 40)
GREEN = (120, 170, 90)

# --- background: warm golden-hour gradient + soft sun glow + bokeh ---
for y in range(H):
    t = y / (H - 1)
    top = (255, 226, 178)
    bot = (255, 196, 138)
    c = blend(top, bot, t)
    for x in range(W):
        set_px(x, y, c)
# sun glow top-right (small, soft)
for r in range(210, 0, -1):
    a = 1.0 - r / 210.0
    c = blend((255, 226, 178), (255, 244, 200), a * 0.55)
    circle(860, 120, r, c)
circle(860, 120, 48, (255, 248, 214))
# soft bokeh dots (fixed positions)
for (bx, by, br, bc) in [
        (120, 180, 26, (255, 240, 200)), (880, 420, 20, (255, 235, 190)),
        (90, 480, 18, (255, 238, 205)), (940, 700, 24, (255, 230, 180)),
        (160, 820, 16, (255, 240, 210)), (700, 90, 14, (255, 245, 215))]:
    circle(bx, by, br, bc)
# distant soft hills / table line
ellipse(512, 1080, 700, 190, (238, 164, 110))
ellipse(512, 1100, 700, 170, (226, 148, 96))

# --- saucer ---
shade_ellipse(512, 880, 380, 62, (255, 246, 225), (232, 190, 150))
ellipse(512, 872, 380, 52, (255, 250, 235))
ellipse(512, 872, 300, 40, (250, 214, 170))

# --- teacup back rim + body (lower, so the kitten sits IN it) ---
shade_ellipse(512, 720, 300, 230, (255, 250, 238), (245, 200, 150))
# cup pattern: peach band + dots
ellipse(512, 780, 292, 140, (250, 190, 140))
for (dx, dy) in [(-180, 780), (-90, 810), (0, 780), (90, 810), (180, 780),
                 (-135, 730), (135, 730), (-45, 750), (45, 750)]:
    circle(512 + dx, dy, 16, (255, 246, 228))
# cup handle (right): thick, close to the cup
ring(792, 740, 52, 66, (250, 205, 155), 20)
ring(792, 740, 52, 66, (255, 250, 238), 6)
# steam curls: drawn BEFORE the kitten so the head occludes them
for (sx0, amp, ph) in [(400, 16, 0.0), (512, 20, 1.3), (624, 16, 2.6)]:
    for i in range(0, 80):
        t = i / 79.0
        x = int(sx0 + amp * math.sin(t * 5.0 + ph))
        y = int(640 - 170 * t)
        circle(x, y, 6, (255, 250, 240))

# --- kitten tail curling over left rim ---
for i in range(0, 60):
    t = i / 59.0
    x = int(240 - 60 * math.sin(t * 2.2))
    y = int(640 + 130 * t)
    circle(x, y, 26 - int(8 * t), FUR)
    circle(x, y, 26 - int(8 * t), FUR)
for i in range(4, 40, 10):
    t = i / 39.0
    x = int(240 - 60 * math.sin(t * 2.2))
    y = int(640 + 130 * t)
    ellipse(x, y, 17, 7, FUR_DARK)

# --- kitten chest / body inside cup ---
shade_ellipse(512, 720, 190, 140, FUR, FUR_LIGHT)
ellipse(512, 750, 120, 100, (255, 232, 200))  # cream chest patch

# --- ears ---
poly([(330, 330), (390, 190), (470, 300)], FUR)
poly([(694, 330), (634, 190), (554, 300)], FUR)
poly([(362, 310), (396, 224), (448, 288)], PINK)
poly([(662, 310), (628, 224), (576, 288)], PINK)
# ear fur tufts
line(390, 210, 380, 250, FUR_LIGHT, 2)
line(634, 210, 644, 250, FUR_LIGHT, 2)

# --- head ---
shade_ellipse(512, 430, 215, 200, FUR, FUR_LIGHT)
# forehead stripes: short, soft, low on the forehead
for (sx, sy, sw, sh) in [(-58, 292, 10, 26), (0, 282, 10, 30),
                          (58, 292, 10, 26), (-108, 312, 9, 22),
                          (108, 312, 9, 22)]:
    ellipse(512 + sx, sy, sw, sh, FUR_DARK)
# cheek fur tufts
for (tx, ty) in [(310, 480), (714, 480), (330, 530), (694, 530)]:
    line(tx, ty, tx + (14 if tx < 512 else -14), ty + 22, FUR_LIGHT, 2)

# --- eyes: big, amber, glossy ---
for (ex, ey) in [(428, 420), (596, 420)]:
    ellipse(ex, ey, 66, 72, WHITE)
    circle(ex, ey + 4, 52, AMBER)
    circle(ex, ey + 4, 52, (240, 170, 60))
    # radial shading: darker rim
    ring(ex, ey + 4, 52, 52, (190, 120, 30), 4)
    ellipse(ex, ey + 4, 17, 46, DARK)  # vertical pupil
    circle(ex - 18, ey - 20, 17, WHITE)  # big highlight
    circle(ex + 20, ey + 22, 8, WHITE)   # small highlight
    # upper lash line
    for a in range(200, 341):
        rad = math.radians(a)
        set_px(int(ex + 66 * math.cos(rad)), int(ey + 72 * math.sin(rad)), DARK)
# tiny blush
ellipse(372, 520, 30, 18, (250, 170, 150))
ellipse(652, 520, 30, 18, (250, 170, 150))

# --- muzzle, nose, mouth ---
ellipse(512, 540, 105, 62, (255, 236, 205))
poly([(486, 500), (538, 500), (512, 528)], PINK_DARK)  # nose
circle(500, 502, 6, (255, 255, 255))
line(512, 528, 512, 552, BROWN, 2)
line(512, 552, 478, 570, BROWN, 2)
line(512, 552, 546, 570, BROWN, 2)
# whiskers
for (wx1, wy1, wx2, wy2) in [(400, 520, 300, 500), (400, 540, 302, 540),
                             (400, 560, 306, 580), (624, 520, 724, 500),
                             (624, 540, 722, 540), (624, 560, 718, 580)]:
    line(wx1, wy1, wx2, wy2, (255, 250, 240), 1)

# --- cup front rim, THEN paws resting on top of it ---
ellipse(512, 700, 300, 44, (255, 250, 238))
ellipse(512, 696, 300, 36, (255, 244, 222))
for (px, py) in [(430, 688), (594, 688)]:
    ellipse(px, py, 58, 40, FUR_LIGHT)
    ellipse(px, py - 6, 58, 32, FUR)
    for k in range(3):
        line(px - 20 + k * 20, py + 8, px - 20 + k * 20, py + 28, FUR_DARK, 1)

# --- butterfly (small, fresh idea) ---
bx, by = 760, 330
ellipse(bx - 22, by - 14, 24, 16, (255, 170, 190))
ellipse(bx - 22, by + 14, 18, 12, (255, 200, 210))
ellipse(bx + 22, by - 14, 24, 16, (255, 170, 190))
ellipse(bx + 22, by + 14, 18, 12, (255, 200, 210))
line(bx, by - 24, bx, by + 24, BROWN, 1)
line(bx, by - 24, bx - 10, by - 38, BROWN, 1)
line(bx, by - 24, bx + 10, by - 38, BROWN, 1)
circle(bx - 22, by - 14, 5, WHITE)
circle(bx + 22, by - 14, 5, WHITE)

# --- PNG encoder (own, zlib) ---
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    c += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return c


raw = bytearray()
for y in range(H):
    raw.append(0)
    raw.extend(buf[y * W * 3:(y + 1) * W * 3])
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
       + chunk(b"IEND", b""))
assert len(png) < 1048576, "PNG over 1 MiB: %d" % len(png)
out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
with open(os.path.join(out_dir, "entry.png"), "wb") as f:
    f.write(png)
print("wrote entry.png %d bytes" % len(png))
