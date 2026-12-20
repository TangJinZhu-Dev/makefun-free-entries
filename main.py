#!/usr/bin/env python3
"""One Image: Santa's Reindeer Caught Napping on the Job.

Draws a wordless Christmas Eve scene with pure stdlib Python:
a reindeer fast asleep in the snow, harness half on (one strap
still buckled, the other slipped off onto the snow), the loaded
sleigh waiting beside it under a moonlit sky. Writes one PNG to
/output/entry.png. Fully deterministic: running it twice produces
byte-identical output.
"""

import os
import struct
import zlib

W, H = 1024, 768
OUT = "/output/entry.png"


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def blend(self, x, y, c, a):
        """Blend colour c over the pixel with alpha a (0..1)."""
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            for k in range(3):
                self.px[i + k] = int(self.px[i + k] * (1 - a) + c[k] * a)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.set(x, y, c)

    def circle(self, cx, cy, r, c):
        r2 = r * r
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.set(x, y, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, c)

    def ellipse_blend(self, cx, cy, rx, ry, c, a):
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.blend(x, y, c, a)

    def poly(self, pts, c):
        """Scanline fill of a simple polygon."""
        if not pts:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h - 1, max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                    self.set(x, y, c)

    def thick_line(self, x0, y0, x1, y1, wd, c):
        """A line drawn as a chain of filled circles."""
        dx, dy = x1 - x0, y1 - y0
        steps = max(abs(dx), abs(dy), 1) * 2
        r = max(1, wd // 2)
        for s in range(steps + 1):
            t = s / steps
            self.circle(int(x0 + dx * t), int(y0 + dy * t), r, c)

    def polyline(self, pts, wd, c):
        for a, b in zip(pts, pts[1:]):
            self.thick_line(a[0], a[1], b[0], b[1], wd, c)

    def bezier(self, p0, p1, p2, wd, c, steps=40):
        pts = []
        for s in range(steps + 1):
            t = s / steps
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
            pts.append((int(x), int(y)))
        self.polyline(pts, wd, c)


def lerp(a, b, t):
    return tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3))


# ---------------------------------------------------------------- png out
def write_png(path, cv):
    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)


# ---------------------------------------------------------------- scene
def draw_z(cv, x, y, s, c):
    """Draw a 'Z' (sleep symbol) with thick strokes."""
    w = 6 if s < 30 else 8
    cv.thick_line(x, y, x + s, y, w, c)
    cv.thick_line(x + s, y, x, y + s, w, c)
    cv.thick_line(x, y + s, x + s, y + s, w, c)


def draw_antler(cv, bx, by, mirror):
    """Branching antler growing up from the reindeer's head."""
    d = -1 if mirror else 1
    main = [(bx, by), (bx + 14 * d, by - 42), (bx + 26 * d, by - 78),
            (bx + 30 * d, by - 104)]
    cv.polyline(main, 9, (107, 68, 35))
    cv.polyline([(bx + 14 * d, by - 42), (bx - 6 * d, by - 58)], 7, (107, 68, 35))
    cv.polyline([(bx + 26 * d, by - 78), (bx + 44 * d, by - 92)], 7, (107, 68, 35))
    cv.polyline([(bx + 30 * d, by - 104), (bx + 48 * d, by - 112)], 6, (107, 68, 35))
    cv.polyline([(bx + 30 * d, by - 104), (bx + 18 * d, by - 118)], 6, (107, 68, 35))


def draw_tree(cv, x, base, h, c):
    w = h // 2
    cv.poly([(x, base - h), (x - w, base), (x + w, base)], c)
    cv.poly([(x, base - h + h // 3), (x - w + 6, base - h // 4),
             (x + w - 6, base - h // 4)], c)
    cv.rect(x - 4, base, x + 4, base + 10, (90, 60, 35))


def main():
    cv = Canvas(W, H)

    # --- night sky gradient
    top, bot = (11, 22, 55), (62, 88, 146)
    for y in range(0, 472):
        cv.rect(0, y, W - 1, y, lerp(top, bot, y / 472))

    # --- deterministic stars (tiny LCG, fixed seed)
    state = 12345

    def rnd():
        nonlocal state
        state = (1103515245 * state + 12345) & 0x7FFFFFFF
        return state / 0x7FFFFFFF

    for _ in range(120):
        sx, sy = int(rnd() * W), int(rnd() * 420)
        if (sx - 860) ** 2 + (sy - 105) ** 2 < 70 * 70:
            continue
        b = 200 + int(rnd() * 55)
        r = 1 if rnd() < 0.8 else 2
        cv.circle(sx, sy, r, (b, b, min(255, b + 10)))

    # --- moon with craters
    cv.circle(860, 105, 54, (246, 238, 196))
    cv.circle(845, 90, 10, (228, 218, 172))
    cv.circle(875, 120, 13, (228, 218, 172))
    cv.circle(868, 82, 7, (232, 222, 178))
    cv.ellipse_blend(860, 105, 62, 62, (246, 238, 196), 0.12)

    # --- distant pines along the horizon
    for x, h in ((300, 62), (330, 84), (560, 70), (600, 92),
                 (985, 76), (1010, 58), (520, 56)):
        draw_tree(cv, x, 474, h, (18, 46, 38))

    # --- little house with warm windows (Christmas Eve, far left)
    cv.rect(70, 400, 250, 472, (24, 34, 66))
    cv.poly([(60, 402), (160, 348), (260, 402)], (16, 24, 48))
    cv.rect(215, 360, 232, 398, (24, 34, 66))
    cv.rect(96, 420, 126, 452, (255, 214, 122))
    cv.rect(160, 420, 190, 452, (255, 214, 122))
    cv.rect(110, 420, 112, 452, (24, 34, 66))
    cv.rect(174, 420, 176, 452, (24, 34, 66))
    cv.rect(96, 434, 126, 436, (24, 34, 66))
    cv.rect(160, 434, 190, 436, (24, 34, 66))
    for i, (sx, sy, sr) in enumerate(((232, 340, 9), (238, 318, 12), (246, 294, 15))):
        cv.ellipse_blend(sx, sy, sr, sr, (200, 205, 215), 0.55)

    # --- snowy ground
    for y in range(470, H):
        cv.rect(0, y, W - 1, y, lerp((238, 244, 252), (198, 214, 238), (y - 470) / 298))
    cv.ellipse(180, 740, 220, 26, (228, 236, 248))
    cv.ellipse(820, 750, 260, 24, (226, 234, 247))

    # --- soft shadows
    cv.ellipse_blend(400, 692, 200, 20, (150, 165, 200), 0.5)
    cv.ellipse_blend(810, 690, 180, 18, (150, 165, 200), 0.5)

    # ================= sleigh (right, waiting, loaded) =================
    # runners
    cv.polyline([(655, 660), (720, 676), (830, 678), (950, 662)], 10, (90, 40, 30))
    cv.polyline([(660, 640), (655, 660)], 10, (90, 40, 30))
    cv.polyline([(950, 640), (950, 662)], 10, (90, 40, 30))
    # body
    cv.poly([(668, 640), (948, 640), (938, 556), (906, 540),
             (700, 540), (668, 580)], (178, 44, 32))
    cv.poly([(668, 640), (948, 640), (946, 622), (670, 622)], (150, 34, 26))
    # gold trim along the top edge
    cv.polyline([(672, 578), (702, 542), (904, 542), (936, 556)], 5, (232, 184, 84))
    # curled front of the sleigh
    cv.circle(676, 556, 16, (178, 44, 32))
    cv.circle(676, 556, 9, (62, 88, 146))
    # gift boxes piled in the sleigh
    cv.rect(716, 498, 782, 542, (32, 140, 128))
    cv.rect(746, 498, 752, 542, (232, 184, 84))
    cv.rect(716, 518, 782, 524, (232, 184, 84))
    cv.rect(792, 508, 856, 542, (212, 160, 40))
    cv.rect(822, 508, 828, 542, (178, 44, 32))
    cv.rect(792, 522, 856, 528, (178, 44, 32))
    cv.rect(862, 496, 920, 542, (46, 130, 74))
    cv.rect(888, 496, 894, 542, (232, 184, 84))
    cv.rect(862, 516, 920, 522, (232, 184, 84))
    # Santa's hat draped over the back of the sleigh
    cv.poly([(912, 546), (952, 546), (946, 512), (928, 496), (914, 520)], (178, 44, 32))
    cv.rect(908, 540, 956, 552, (245, 245, 245))
    cv.circle(946, 510, 9, (245, 245, 245))

    # ================= reindeer (centre-left, fast asleep) =================
    # tail puff
    cv.ellipse(552, 566, 24, 15, (196, 152, 108))
    # folded back leg
    cv.ellipse(520, 668, 52, 15, (122, 82, 44))
    cv.ellipse(566, 668, 14, 12, (70, 46, 26))
    # body, lying down
    cv.ellipse(390, 600, 165, 72, (138, 90, 43))
    # haunch shading
    cv.ellipse(320, 588, 80, 52, (122, 80, 38))
    # pale belly
    cv.ellipse(400, 622, 128, 42, (172, 118, 64))
    # neck, stretched out low so the head can rest on the snow
    cv.poly([(300, 566), (236, 592), (222, 630), (268, 648),
             (312, 636), (330, 600)], (138, 90, 43))
    # folded front legs under the head
    cv.ellipse(286, 664, 56, 15, (122, 82, 44))
    cv.ellipse(334, 666, 14, 12, (70, 46, 26))
    cv.ellipse(238, 668, 14, 12, (70, 46, 26))
    # head, resting on its forelegs
    cv.ellipse(206, 620, 54, 40, (138, 90, 43))
    # muzzle
    cv.ellipse(166, 634, 32, 22, (198, 154, 106))
    # big red nose (Rudolph, clearly the lead reindeer)
    cv.circle(138, 630, 12, (214, 48, 38))
    cv.circle(134, 626, 4, (255, 130, 110))
    # closed eye: a peaceful downward curve
    cv.polyline([(188, 606), (198, 612), (210, 612), (220, 606)], 5, (60, 38, 20))
    # long sleepy eyelashes
    cv.polyline([(198, 612), (196, 620)], 3, (60, 38, 20))
    cv.polyline([(208, 612), (208, 620)], 3, (60, 38, 20))
    # ear, flopped down
    cv.poly([(228, 588), (252, 576), (258, 596), (238, 606)], (122, 82, 44))
    # antlers
    draw_antler(cv, 210, 588, mirror=True)
    draw_antler(cv, 238, 584, mirror=False)

    # ---- harness: one strap still on, the other slipped off ----
    # girth strap across the body, with a brass buckle and bell
    cv.poly([(428, 528), (452, 528), (452, 672), (428, 672)], (88, 56, 24))
    cv.rect(428, 592, 452, 600, (232, 184, 84))
    cv.circle(452, 640, 11, (232, 184, 84))
    cv.thick_line(446, 640, 458, 640, 3, (120, 84, 20))
    # the slipped strap: loose in the snow beside the reindeer
    cv.bezier((470, 560), (520, 640), (560, 700), 12, (88, 56, 24))
    cv.bezier((560, 700), (600, 712), (636, 700), 12, (88, 56, 24))
    cv.rect(626, 692, 646, 710, (232, 184, 84))
    # reins from the sleigh, slack, sagging to the snow
    cv.bezier((668, 580), (580, 600), (500, 585), 5, (88, 56, 24))
    cv.bezier((500, 585), (470, 580), (452, 590), 5, (88, 56, 24))

    # ---- Zzz floating up from the sleeping reindeer ----
    zc = (226, 236, 255)
    draw_z(cv, 268, 498, 24, zc)
    draw_z(cv, 306, 452, 32, zc)
    draw_z(cv, 348, 398, 44, zc)

    # ---- falling snowflakes
    state = 999
    for _ in range(70):
        state = (1103515245 * state + 12345) & 0x7FFFFFFF
        fx = state % W
        state = (1103515245 * state + 12345) & 0x7FFFFFFF
        fy = state % 740
        r = 2 if state % 5 else 3
        cv.circle(fx, fy, r, (255, 255, 255))

    write_png(OUT, cv)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
