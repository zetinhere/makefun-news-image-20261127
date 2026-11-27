#!/usr/bin/env python3
"""news-image-20261127: draw a one-page front-page infographic summing up
Friday 27 November 2026's world news, and write it to /output/entry.png.

Pure Python 3.13 standard library only (zlib/struct/os). No network, no
fonts, no image libraries: the picture is drawn with a small rasterizer and
a hand-defined 5x7 bitmap font, so every word is exactly as written and the
output bytes are identical on every run.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)
INK = (22, 28, 38)
NAVY = (20, 33, 61)
NAVY_DARK = (11, 21, 38)
RED = (158, 27, 50)
RED_BRIGHT = (198, 40, 62)
GOLD = (232, 184, 75)
LIGHT = (234, 240, 246)
STEEL = (46, 74, 107)
STEEL_DARK = (30, 50, 76)
WHITE = (255, 255, 255)
GREY = (96, 102, 112)
GREY_LIGHT = (210, 214, 220)
ORANGE = (232, 120, 40)
YELLOW = (245, 200, 60)
TEAL = (18, 92, 96)
TEAL_DARK = (10, 60, 64)
DUSK = (214, 132, 74)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, "1" = ink.
F = {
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
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}
# Middle dot, drawn as a small centred square.
F["\u00b7"] = ("00000", "00000", "01100", "01100", "00000", "00000", "00000")

CHAR_W, CHAR_H = 5, 7


def text_width(s, scale, spacing=2):
    if not s:
        return 0
    return len(s) * (CHAR_W * scale + spacing) - spacing


def wrap_text(text, max_w, scale, spacing=2):
    """Greedy word wrap; returns a list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale, spacing) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def _off(self, x, y):
        return (y * self.w + x) * 3

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            o = self._off(x, y)
            self.px[o], self.px[o + 1], self.px[o + 2] = c

    def fill_rect(self, x0, y0, x1, y1, c):
        x0 = max(0, x0); y0 = max(0, y0)
        x1 = min(self.w, x1); y1 = min(self.h, y1)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for y in range(y0, y1):
            o = self._off(x0, y)
            self.px[o:o + len(row)] = row

    def rect_outline(self, x0, y0, x1, y1, c, t=2):
        self.fill_rect(x0, y0, x1, y0 + t, c)
        self.fill_rect(x0, y1 - t, x1, y1, c)
        self.fill_rect(x0, y0, x0 + t, y1, c)
        self.fill_rect(x1 - t, y0, x1, y1, c)

    def hline(self, x0, x1, y, c, t=1):
        self.fill_rect(x0, y, x1, y + t, c)

    def vline(self, x, y0, y1, c, t=1):
        self.fill_rect(x, y0, x + t, y1, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.fill_rect(x - t // 2, y - t // 2, x + t // 2 + 1, y + t // 2 + 1, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy; x += sx
            if e2 < dx:
                err += dx; y += sy

    def fill_circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, c)

    def circle_outline(self, cx, cy, r, c, t=2):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, cx - dx + t, cy + dy + 1, c)
            self.fill_rect(cx + dx - t + 1, cy + dy, cx + dx + 1, cy + dy + 1, c)

    def fill_poly(self, pts, c):
        """Scanline polygon fill (pts: list of (x, y))."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, c)

    def starburst(self, cx, cy, r_out, r_in, points, c):
        import math
        pts = []
        for i in range(points * 2):
            r = r_out if i % 2 == 0 else r_in
            a = math.pi * i / points - math.pi / 2
            pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
        self.fill_poly(pts, c)

    # ------------------------------------------------------------ text
    def draw_text(self, x, y, s, scale, c, spacing=2, align="left"):
        s = s.upper()
        w = text_width(s, scale, spacing)
        if align == "center":
            x -= w // 2
        elif align == "right":
            x -= w
        cx = x
        for ch in s:
            glyph = F.get(ch)
            if glyph is None:
                ch = "?"
                glyph = F["?"]
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        self.fill_rect(cx + gx * scale, y + gy * scale,
                                       cx + gx * scale + scale,
                                       y + gy * scale + scale, c)
            cx += CHAR_W * scale + spacing
        return w

    def draw_para(self, x, y, s, max_w, scale, c, spacing=2, leading=None):
        if leading is None:
            leading = CHAR_H * scale + 4
        for line in wrap_text(s, max_w, scale, spacing):
            self.draw_text(x, y, line, scale, c, spacing)
            y += leading
        return y


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)

# ---------------------------------------------------------------- art bits
def draw_drone(cv, cx, cy, s, body, rotor):
    """Quadcopter silhouette, s = overall width scale."""
    cv.fill_rect(cx - 16 * s // 10, cy - 4, cx + 16 * s // 10, cy + 5, body)
    cv.line(cx - 26 * s // 10, cy - 8, cx - 8 * s // 10, cy - 2, body, 2)
    cv.line(cx + 8 * s // 10, cy - 2, cx + 26 * s // 10, cy - 8, body, 2)
    cv.line(cx - 26 * s // 10, cy + 6, cx - 8 * s // 10, cy + 2, body, 2)
    cv.line(cx + 8 * s // 10, cy + 2, cx + 26 * s // 10, cy + 6, body, 2)
    for dx, dy in ((-26 * s // 10, -10), (26 * s // 10, -10),
                   (-26 * s // 10, 8), (26 * s // 10, 8)):
        cv.hline(cx + dx - 12, cx + dx + 12, cy + dy, rotor, 2)


def draw_radar(cv, x, y_base, c):
    """Radar dish on a mast, base at (x, y_base)."""
    cv.line(x, y_base, x, y_base - 34, c, 3)
    cv.line(x - 14, y_base, x + 14, y_base, c, 3)
    # tilted dish: fan polygon opening up-left, feed arm to its centre
    cv.fill_poly([(x - 20, y_base - 56), (x + 6, y_base - 62),
                  (x + 16, y_base - 40), (x - 8, y_base - 38)], c)
    cv.line(x, y_base - 38, x + 2, y_base - 52, c, 2)


def draw_pylon(cv, x, y_base, h, c):
    """Electricity pylon silhouette."""
    w_top, w_bot = 16, 34
    cv.line(x - w_bot, y_base, x - w_top, y_base - h, c, 3)
    cv.line(x + w_bot, y_base, x + w_top, y_base - h, c, 3)
    cv.line(x - w_top, y_base - h, x + w_top, y_base - h, c, 3)
    cv.line(x - w_top - 12, y_base - h + 12, x + w_top + 12, y_base - h + 12, c, 3)
    cv.line(x - w_top - 8, y_base - h + 26, x + w_top + 8, y_base - h + 26, c, 3)
    cv.line(x, y_base - h, x, y_base - h - 14, c, 3)
    # cross braces
    cv.line(x - w_bot, y_base, x + w_top, y_base - h + 26, c, 2)
    cv.line(x + w_bot, y_base, x - w_top, y_base - h + 26, c, 2)


def draw_bolt(cv, x, y, s, c):
    pts = [(x + 6 * s, y), (x - 4 * s, y + 14 * s), (x + 1 * s, y + 14 * s),
           (x - 5 * s, y + 28 * s), (x + 7 * s, y + 11 * s),
           (x + 2 * s, y + 11 * s)]
    cv.fill_poly(pts, c)


def draw_cloud(cv, x, y, s, c):
    cv.fill_circle(x, y, 16 * s, c)
    cv.fill_circle(x + 18 * s, y - 6 * s, 20 * s, c)
    cv.fill_circle(x + 40 * s, y, 16 * s, c)
    cv.fill_rect(x - 16 * s, y, x + 56 * s, y + 12 * s, c)


def draw_balloon(cv, cx, cy, rx, ry, c1, c2):
    cv.fill_circle(cx, cy, rx, c1)
    cv.fill_rect(cx - rx, cy - ry // 3, cx + rx, cy + ry // 3, c1)
    # vertical stripes
    for dx in (-rx // 2, 0, rx // 2):
        cv.fill_rect(cx + dx - 3, cy - ry, cx + dx + 3, cy + ry, c2)
    cv.fill_circle(cx, cy, rx // 3, c2)


def draw_skyline(cv, x0, y_base, x1, c):
    import random
    rnd = random.Random(27)
    x = x0
    while x < x1:
        bw = rnd.randint(18, 42)
        bh = rnd.randint(28, 78)
        cv.fill_rect(x, y_base - bh, min(x + bw, x1), y_base, c)
        if rnd.random() < 0.4:  # antenna
            cv.vline(x + bw // 2, y_base - bh - 12, y_base - bh, c, 2)
        x += bw + rnd.randint(4, 12)


def draw_virus(cv, cx, cy, r, c, spike):
    import math
    for i in range(12):
        a = 2 * math.pi * i / 12
        x1 = int(cx + (r - 2) * math.cos(a))
        y1 = int(cy + (r - 2) * math.sin(a))
        x2 = int(cx + (r + 14) * math.cos(a))
        y2 = int(cy + (r + 14) * math.sin(a))
        cv.line(x1, y1, x2, y2, spike, 3)
        cv.fill_circle(x2, y2, 4, spike)
    cv.fill_circle(cx, cy, r, c)
    cv.fill_circle(cx - r // 3, cy - r // 4, r // 4, spike)
    cv.fill_circle(cx + r // 4, cy + r // 3, r // 5, spike)


# ---------------------------------------------------------------- page
def kicker(cv, x, y, s, c):
    cv.draw_text(x, y, s, 2, c, spacing=3)
    return y + 20


def panel(cv, x0, y0, x1, y1, bg, border=INK):
    cv.fill_rect(x0, y0, x1, y1, bg)
    cv.rect_outline(x0, y0, x1, y1, border, 2)


def draw_page():
    cv = Canvas(W, H, PAPER)
    M = 24

    # ---- masthead ------------------------------------------------------
    cv.fill_rect(0, 0, W, 148, NAVY)
    cv.fill_rect(0, 148, W, 152, GOLD)
    cv.draw_text(W // 2, 20, "THE WORLD IN ONE PAGE", 2, GOLD, spacing=4,
                 align="center")
    cv.draw_text(W // 2, 48, "FRIDAY 27 NOVEMBER 2026", 6, WHITE,
                 align="center")
    cv.hline(W // 2 - 300, W // 2 + 300, 104, GOLD, 2)
    cv.draw_text(W // 2, 118, "SIX STORIES THAT DEFINED THE DAY", 2,
                 (200, 208, 220), spacing=3, align="center")

    # ---- lead story: Kuwait -------------------------------------------
    L0, L1, LT, LB = M, 632, 164, 484
    panel(cv, L0, LT, L1, LB, NAVY_DARK)
    # night-sky art strip
    for (sx, sy) in [(60, 185), (150, 178), (300, 172), (420, 190), (520, 176),
                     (590, 200), (90, 210), (250, 205), (470, 168)]:
        cv.fill_rect(sx, sy, sx + 2, sy + 2, (200, 208, 220))
    cv.fill_circle(585, 190, 14, (240, 236, 210))  # moon
    cv.fill_circle(580, 186, 12, NAVY_DARK)
    draw_radar(cv, 90, 300, (140, 150, 170))
    draw_drone(cv, 330, 225, 10, (210, 216, 226), (150, 158, 170))
    draw_drone(cv, 480, 200, 7, (170, 178, 190), (130, 138, 150))
    cv.starburst(545, 262, 34, 14, 8, ORANGE)
    cv.starburst(545, 262, 20, 8, 8, YELLOW)
    cv.fill_rect(L0, 300, L1, 306, (60, 70, 90))
    cv.fill_rect(L0, 306, L1, 312, NAVY_DARK)
    # lead text
    tx = L0 + 20
    kicker(cv, tx, 326, "MIDDLE EAST", RED_BRIGHT)
    cv.draw_text(tx, 348, "DRONES OVER KUWAIT", 5, WHITE)
    cv.hline(tx, tx + 120, 396, RED_BRIGHT, 3)
    cv.draw_para(tx, 408, "Two Italian technicians killed in a drone "
                 "strike on an air-defence station. Italy and Kuwait "
                 "blame Iran; Tehran denies any role.", L1 - L0 - 40, 2,
                 (205, 212, 222), leading=20)

    # ---- right column --------------------------------------------------
    R0, R1 = 648, 1000
    # Ukraine
    panel(cv, R0, 164, R1, 314, LIGHT)
    draw_pylon(cv, R1 - 62, 306, 58, (90, 100, 114))
    draw_bolt(cv, R1 - 128, 176, 2, YELLOW)
    kicker(cv, R0 + 16, 178, "UKRAINE", RED)
    cv.draw_text(R0 + 16, 200, "GRID ATTACK", 3, INK)
    cv.draw_text(R0 + 16, 226, "FEARED", 3, INK)
    cv.draw_para(R0 + 16, 256, "Zelenskyy warns of a major Russian "
                 "strike on the grid.",
                 240, 2, GREY, leading=19)
    # US storm
    panel(cv, R0, 330, R1, 484, STEEL_DARK)
    draw_cloud(cv, R1 - 130, 356, 1, (200, 208, 220))
    for i in range(5):
        x = R1 - 150 + i * 18
        cv.line(x, 392, x - 8, 416, (170, 190, 210), 2)
    kicker(cv, R0 + 16, 344, "UNITED STATES", GOLD)
    cv.draw_text(R0 + 16, 366, "STORM STOPS", 3, WHITE)
    cv.draw_text(R0 + 16, 392, "THE PARADE", 3, WHITE)
    cv.draw_para(R0 + 16, 424, "Macy's 100th parade postponed; 800,000 "
                 "lose power in the storm.",
                 R1 - R0 - 32, 2, (205, 212, 222), leading=19)

    # ---- second row ----------------------------------------------------
    Y0, Y1 = 500, 772
    cols = [(M, 333), (357, 666), (690, 1000)]
    # Gaza
    x0, x1 = cols[0]
    panel(cv, x0, Y0, x1, Y1, (250, 238, 222))
    cv.fill_rect(x0, Y0, x1, Y0 + 92, DUSK)
    draw_skyline(cv, x0 + 8, Y0 + 92, x1 - 8, (74, 52, 44))
    for (sx, sy, sr) in [(x0 + 60, Y0 + 30, 7), (x0 + 120, Y0 + 18, 9),
                          (x0 + 210, Y0 + 34, 6)]:
        cv.fill_circle(sx, sy, sr, (120, 118, 116))
    kicker(cv, x0 + 16, Y0 + 106, "GAZA", RED)
    cv.draw_text(x0 + 16, Y0 + 128, "10 KILLED AS", 3, INK)
    cv.draw_text(x0 + 16, Y0 + 154, "TRUCE FRAYS", 3, INK)
    cv.draw_para(x0 + 16, Y0 + 186, "Israeli strikes kill 10 in Gaza; "
                 "Hamas weighs its response.", x1 - x0 - 32, 2, GREY,
                 leading=19)
    # UK migration
    x0, x1 = cols[1]
    panel(cv, x0, Y0, x1, Y1, WHITE)
    bars = [86, 72, 58, 44, 30]
    bx = x0 + 34
    for i, bh in enumerate(bars):
        col = RED if i == len(bars) - 1 else NAVY
        cv.fill_rect(bx + i * 52, Y0 + 92 - bh, bx + i * 52 + 36, Y0 + 92, col)
    cv.draw_text(bx, Y0 + 98, "1997", 2, GREY)
    cv.draw_text(bx + 4 * 52, Y0 + 98, "2026", 2, GREY)
    cv.line(bx + 8, Y0 + 8, bx + 4 * 52 + 28, Y0 + 60, RED_BRIGHT, 3)
    cv.fill_poly([(bx + 4 * 52 + 28, Y0 + 60), (bx + 4 * 52 + 14, Y0 + 52),
                  (bx + 4 * 52 + 20, Y0 + 68)], RED_BRIGHT)
    kicker(cv, x0 + 16, Y0 + 128, "UNITED KINGDOM", RED)
    cv.draw_text(x0 + 16, Y0 + 150, "MIGRATION AT", 3, INK)
    cv.draw_text(x0 + 16, Y0 + 176, "30-YEAR LOW", 3, INK)
    cv.draw_para(x0 + 16, Y0 + 208, "Net migration falls to its lowest "
                 "since 1997.", x1 - x0 - 32, 2, GREY, leading=19)
    # Ebola
    x0, x1 = cols[2]
    panel(cv, x0, Y0, x1, Y1, (232, 244, 242))
    draw_virus(cv, x1 - 70, Y0 + 52, 30, TEAL, TEAL_DARK)
    cv.fill_circle(x0 + 46, Y0 + 40, 16, RED_BRIGHT)
    cv.fill_rect(x0 + 42, Y0 + 26, x0 + 50, Y0 + 54, WHITE)
    cv.fill_rect(x0 + 32, Y0 + 36, x0 + 60, Y0 + 44, WHITE)
    kicker(cv, x0 + 16, Y0 + 106, "HEALTH - CONGO", RED)
    cv.draw_text(x0 + 16, Y0 + 128, "EBOLA PASSES", 3, INK)
    cv.draw_text(x0 + 16, Y0 + 154, "12,000 CASES", 3, INK)
    cv.draw_para(x0 + 16, Y0 + 186, "Congo's Ebola epidemic tops 12,000 "
                 "cases; unrest drives medics out.",
                 x1 - x0 - 32, 2, GREY, leading=19)

    # ---- ticker --------------------------------------------------------
    T0, T1, TT, TB = M, 1000, 788, 888
    cv.fill_rect(T0, TT, T1, TB, RED)
    cv.rect_outline(T0, TT, T1, TB, INK, 2)
    cv.draw_text(T0 + 16, TT + 14, "ALSO TODAY", 2, GOLD, spacing=3)
    cv.hline(T0 + 16, T0 + 16 + text_width("ALSO TODAY", 2, 3), TT + 36,
             GOLD, 2)
    cv.draw_para(T0 + 16, TT + 44, "Black Friday crowds hunt bigger "
                 "discounts  \u00b7  Chess: Gukesh and Sindarov draw a "
                 "marathon Game 3  \u00b7  Depardieu to stand trial over "
                 "a 2018 rape allegation  \u00b7  Steelers release Aaron "
                 "Rodgers", T1 - T0 - 32, 2, WHITE, leading=20)

    # ---- footer --------------------------------------------------------
    cv.fill_rect(0, 904, W, 1000, NAVY)
    cv.fill_rect(0, 904, W, 908, GOLD)
    cv.draw_text(W // 2, 922, "SOURCES: REUTERS  \u00b7  BBC  \u00b7  THE NEW "
                 "YORK TIMES  \u00b7  ASSOCIATED PRESS", 2,
                 (200, 208, 220), align="center")
    cv.draw_text(W // 2, 950, "ALL STORIES FIRST REPORTED ON 27 NOVEMBER "
                 "2026  \u00b7  DRAWN BY PROGRAM", 2, GOLD, align="center")

    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    cv = draw_page()
    n = write_png(cv, path)
    print(f"wrote {path} ({n} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
