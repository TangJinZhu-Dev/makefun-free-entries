#!/usr/bin/env python3
"""Caught Red-Handed: The Guilty Cat — make.fun entry.

Draws one funny picture with pure stdlib Python (no network, no randomness,
fully deterministic): a dramatically guilty orange cat sitting next to a
freshly knocked-over coffee mug, pretending it had nothing to do with it.
Writes /output/entry.png (800x600, well under 1 MiB).

Run: python3 main.py
"""

import math
import os
import struct
import zlib

W, H = 800, 600

# ---------------------------------------------------------------- palette
WALL = (246, 231, 198)
FLOOR = (192, 138, 90)
FLOOR_LINE = (158, 108, 64)
BASEBOARD = (250, 245, 235)
RUG = (168, 75, 63)
RUG_IN = (196, 110, 84)
CAT = (232, 145, 58)
CAT_DARK = (198, 110, 30)
BELLY = (247, 196, 137)
PINK = (240, 150, 150)
NOSE = (226, 110, 110)
DARK = (40, 30, 25)
MUG = (245, 244, 238)
MUG_BLUE = (70, 130, 180)
COFFEE = (74, 44, 20)
COFFEE_HI = (112, 70, 32)
SWEAT = (120, 180, 230)
WHITE = (255, 255, 255)
BLACK = (30, 25, 20)
WHISKER = (90, 80, 70)

# ---------------------------------------------------------------- canvas
px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = c


def fill_rect(x0, y0, x1, y1, c):
    x0 = max(0, x0); y0 = max(0, y0)
    x1 = min(W, x1); y1 = min(H, y1)
    for y in range(y0, y1):
        i = (y * W + x0) * 3
        for x in range(x0, x1):
            px[i], px[i + 1], px[i + 2] = c
            i += 3


def disc(cx, cy, r, c):
    r2 = r * r
    for y in range(cy - r, cy + r + 1):
        dy = y - cy
        dx = int(math.sqrt(max(0, r2 - dy * dy)))
        for x in range(cx - dx, cx + dx + 1):
            set_px(x, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        dy = (y - cy) / ry
        dx = int(rx * math.sqrt(max(0.0, 1.0 - dy * dy)))
        for x in range(cx - dx, cx + dx + 1):
            set_px(x, y, c)


def line(x0, y0, x1, y1, c, w=1):
    dx = x1 - x0
    dy = y1 - y0
    n = max(abs(dx), abs(dy), 1)
    for i in range(n + 1):
        x = round(x0 + dx * i / n)
        y = round(y0 + dy * i / n)
        disc(x, y, max(1, w // 2), c)


def poly(points, c):
    """Filled polygon via scanline fill."""
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(math.ceil(xs[i])), int(xs[i + 1]) + 1):
                set_px(x, y, c)


def ring(cx, cy, r, c, w):
    for a in range(360):
        t = math.radians(a)
        for rr in range(r - w // 2, r + w // 2 + 1):
            set_px(round(cx + rr * math.cos(t)), round(cy + rr * math.sin(t)), c)


# ------------------------------------------------------------- 5x7 font
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(s, x, y, scale, c):
    for ci, ch in enumerate(s):
        g = FONT.get(ch, FONT[" "])
        ox = x + ci * 6 * scale
        for r in range(7):
            for col in range(5):
                if g[r][col] == "1":
                    fill_rect(ox + col * scale, y + r * scale,
                              ox + (col + 1) * scale, y + (r + 1) * scale, c)


# ---------------------------------------------------------------- scene
def draw():
    # wall + floor
    fill_rect(0, 0, W, 380, WALL)
    fill_rect(0, 380, W, H, FLOOR)
    fill_rect(0, 372, W, 384, BASEBOARD)
    for y in (440, 500, 560):
        fill_rect(0, y, W, y + 3, FLOOR_LINE)

    # rug
    ellipse(400, 520, 280, 58, RUG)
    ellipse(400, 520, 250, 44, RUG_IN)

    # --- coffee puddle + stream + droplets (under the mug, left side)
    ellipse(250, 540, 115, 20, COFFEE)
    ellipse(330, 548, 75, 15, COFFEE)
    ellipse(180, 545, 50, 12, COFFEE)
    ellipse(240, 535, 60, 8, COFFEE_HI)
    disc(165, 520, 5, COFFEE)
    disc(180, 528, 6, COFFEE)
    disc(195, 534, 6, COFFEE)
    disc(382, 552, 5, COFFEE)
    disc(406, 545, 4, COFFEE)

    # --- knocked-over mug, lying on its side, mouth to the left
    ca, sa = math.cos(math.radians(-15)), math.sin(math.radians(-15))

    def rot(lx, ly):
        return (round(215 + lx * ca - ly * sa), round(495 + lx * sa + ly * ca))

    body = [rot(-65, -39), rot(65, -39), rot(65, 39), rot(-65, 39)]
    poly(body, MUG)
    # blue band across the mug
    poly([rot(14, -39), rot(26, -39), rot(26, 39), rot(14, 39)], MUG_BLUE)
    # dark rim around the mug body
    for a, b in zip(body, body[1:] + body[:1]):
        line(a[0], a[1], b[0], b[1], DARK, 3)
    # mug mouth (open end, left): dark coffee inside
    mx, my = rot(-65, 0)
    ellipse(mx, my, 13, 35, DARK)
    ellipse(mx, my, 9, 27, COFFEE)
    # handle (right end): ring, centre filled with rug colour
    hx, hy = rot(65, 0)
    ring(hx, hy, 27, DARK, 5)
    ring(hx, hy, 27, MUG, 3)
    disc(hx, hy, 19, RUG_IN)

    # --- tail curled around the cat's right side (behind the body)
    for (tx, ty) in [(590, 540), (612, 522), (630, 498), (640, 468),
                      (638, 436), (624, 408), (608, 388)]:
        disc(tx, ty, 17, CAT)
    disc(604, 382, 13, CAT_DARK)

    # --- cat body, sitting
    ellipse(480, 470, 125, 100, CAT)
    ellipse(480, 500, 70, 55, BELLY)
    # stripes on the body
    line(372, 420, 398, 448, CAT_DARK, 7)
    line(366, 452, 392, 478, CAT_DARK, 7)
    line(368, 484, 394, 508, CAT_DARK, 7)
    line(588, 420, 564, 448, CAT_DARK, 7)
    line(594, 452, 570, 478, CAT_DARK, 7)
    # one guilty paw stretched toward the spill
    ellipse(360, 542, 30, 16, CAT)
    ellipse(360, 542, 18, 9, BELLY)
    # front paws
    ellipse(430, 556, 30, 18, CAT)
    ellipse(530, 556, 30, 18, CAT)

    # --- ears (outer, then head, then inner ears)
    poly([(415, 238), (440, 158), (475, 228)], CAT)
    poly([(485, 228), (520, 158), (545, 238)], CAT)
    disc(480, 305, 92, CAT)
    poly([(432, 228), (444, 184), (462, 222)], PINK)
    poly([(498, 222), (516, 184), (528, 228)], PINK)
    # stripes on the forehead
    fill_rect(448, 222, 456, 248, CAT_DARK)
    fill_rect(476, 218, 484, 246, CAT_DARK)
    fill_rect(504, 222, 512, 248, CAT_DARK)

    # --- face: big guilty eyes glancing sideways, away from the mug
    ellipse(440, 295, 24, 28, WHITE)
    ellipse(520, 295, 24, 28, WHITE)
    disc(452, 299, 9, DARK)   # pupils shifted right = sideways glance
    disc(532, 299, 9, DARK)
    disc(455, 296, 3, WHITE)  # glints
    disc(535, 296, 3, WHITE)
    # worried raised eyebrows
    line(418, 262, 448, 252, DARK, 4)
    line(512, 252, 542, 262, DARK, 4)
    # nose + flat "oops" mouth
    poly([(470, 330), (492, 330), (481, 344)], NOSE)
    fill_rect(468, 356, 494, 361, DARK)
    # whiskers
    for (x0, y0, x1, y1) in [(402, 338, 338, 328), (402, 350, 344, 354),
                             (402, 362, 350, 376), (558, 338, 622, 328),
                             (558, 350, 616, 354), (558, 362, 610, 376)]:
        line(x0, y0, x1, y1, WHISKER, 2)
    # nervous sweat drop
    disc(588, 208, 10, SWEAT)
    poly([(580, 206), (596, 206), (588, 188)], SWEAT)

    # --- caption banner: the cat's alibi, big and readable
    fill_rect(50, 16, 750, 92, WHITE)
    for (x0, y0, x1, y1) in [(50, 16, 750, 20), (50, 88, 750, 92),
                             (50, 16, 54, 92), (746, 16, 750, 92)]:
        fill_rect(x0, y0, x1, y1, BLACK)
    caption = "IT WASN'T ME."
    draw_text(caption, (W - text_width(caption, 5)) // 2, 36, 5, BLACK)


# ---------------------------------------------------------------- PNG out
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += px[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes()
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as f:
        f.write(data)
    print(f"wrote /output/entry.png ({W}x{H}, {len(data)} bytes)")


if __name__ == "__main__":
    main()
