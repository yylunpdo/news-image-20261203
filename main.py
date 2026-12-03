#!/usr/bin/env python3
"""news-image-20261203: sum up Thursday 3 December 2026 in one image.

Pure Python stdlib (zlib + struct). No network, no fonts, no image files.
Draws a 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png (default /output).

Scene: a giant gold coin stamped "96" rolls down a street in Omaha at
sunset -- Warren Buffett died aged 96 -- while a small crowd of investors
looks up in awe. Masthead names the day; a ticker strip names the rest of
the day's news: Kim in Beijing, India's Delimitation Bill, Michael Caine
93, Oxford word of the year "slopaganda", Brent above $96, the LA storm,
the Epstein files vote, Kyiv strikes, Estonia closing its border.
Deterministic: same bytes on every run.
"""

import os
import struct
import zlib

# Entry canvas: the bounty requires a 1024x1024 PNG of at most 1 MiB.
CANVAS_SIZE = 1024
MAX_ENTRY_BYTES = 1_048_576

W, H = CANVAS_SIZE, CANVAS_SIZE

# ---------------------------------------------------------------- palette
SKY_TOP = (232, 90, 20)
SKY_HORIZON = (255, 205, 70)
SUN = (255, 243, 196)
SKYLINE = (96, 52, 74)
STREET = (42, 42, 52)
STREET_EDGE = (28, 28, 36)
LANE = (255, 208, 60)
COIN_FACE = (216, 178, 58)
COIN_HI = (255, 226, 138)
COIN_RIM = (158, 118, 18)
COIN_DARK = (96, 62, 8)
CROWD = (32, 26, 38)
RED = (206, 32, 32)
MASTHEAD_BG = (18, 18, 38)
GOLD = (255, 210, 63)
TICKER_BG = (14, 14, 20)
WHITE = (242, 242, 242)
CLOUD = (255, 226, 170)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 strings of 5 chars, '#' = ink.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    chr(8226): ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),  # bullet
    chr(8211): ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),  # en dash
    chr(8212): ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),  # em dash
    chr(8217): ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),  # right quote
    chr(8220): ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    chr(8221): ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    chr(8364): ("00100", "01111", "10000", "11110", "10000", "01111", "00100"),
}

BULLET = chr(8226)


def text_width(s, scale):
    return len(s) * 6 * scale - scale


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                self.buf[i], self.buf[i + 1], self.buf[i + 2] = c
                i += 3

    def hline(self, x0, x1, y, c):
        for x in range(max(0, x0), min(self.w, x1)):
            self.px(x, y, c)

    def vline(self, x, y0, y1, c):
        for y in range(max(0, y0), min(self.h, y1)):
            self.px(x, y, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.px(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, c):
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            dx = int((r * r - dy * dy) ** 0.5) if r * r - dy * dy >= 0 else 0
            self.hline(cx - dx, cx + dx + 1, y, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(cy - ry, cy + ry + 1):
            dy = (y - cy) / ry
            dx = int(rx * (1 - dy * dy) ** 0.5) if 1 - dy * dy >= 0 else 0
            self.hline(cx - dx, cx + dx + 1, y, c)

    def ring(self, cx, cy, r0, r1, c):
        for y in range(cy - r1, cy + r1 + 1):
            dy = y - cy
            outer = (r1 * r1 - dy * dy) ** 0.5 if r1 * r1 - dy * dy >= 0 else 0
            inner = (r0 * r0 - dy * dy) ** 0.5 if r0 * r0 - dy * dy >= 0 else 0
            self.hline(int(cx - outer), int(cx - inner) + 1, y, c)
            self.hline(int(cx + inner), int(cx + outer) + 1, y, c)

    def text(self, s, x, y, scale, c):
        cx = x
        for ch in s:
            g = FONT.get(ch.upper(), FONT[' '])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, s, cx, y, scale, c):
        self.text(s, cx - text_width(s, scale) // 2, y, scale, c)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw():
    cv = Canvas(W, H)

    # --- sunset sky (masthead band is drawn over the top) ---
    for y in range(64, 650):
        t = (y - 64) / (650 - 64)
        cv.hline(0, W, y, lerp(SKY_TOP, SKY_HORIZON, t))

    # --- clouds ---
    for (cx, cy, rx, ry) in ((180, 180, 150, 26), (240, 210, 110, 20),
                             (820, 150, 130, 22), (880, 185, 90, 18),
                             (420, 130, 100, 16), (120, 300, 90, 16)):
        cv.ellipse(cx, cy, rx, ry, CLOUD)

    # --- low sun ---
    cv.disc(806, 330, 92, SUN)
    cv.disc(806, 330, 78, (255, 247, 214))

    # --- Omaha skyline silhouette ---
    skyline = [(0, 540, 90, 110), (80, 570, 70, 80), (150, 520, 60, 130),
               (210, 580, 80, 70), (290, 545, 55, 105), (700, 560, 70, 90),
               (770, 530, 60, 120), (830, 575, 80, 75), (910, 545, 60, 105),
               (960, 580, 64, 70)]
    for (x, y, w, h) in skyline:
        cv.rect(x, y, w, h, SKYLINE)
    # red Coca-Cola billboard on the left tower
    cv.rect(150, 500, 60, 22, RED)
    cv.text("COLA", 156, 505, 1, WHITE)

    # --- street ---
    cv.rect(0, 650, W, 250, STREET)
    cv.rect(0, 650, W, 6, STREET_EDGE)
    # perspective kerb lines converging on the coin
    cv.line(0, 900, 512, 640, (70, 70, 84))
    cv.line(1024, 900, 512, 640, (70, 70, 84))
    # lane dashes
    for i, y in enumerate((700, 760, 830)):
        w = 26 + i * 14
        cv.rect(512 - w // 2, y, w, 8, LANE)

    # --- coin shadow on the street ---
    cv.ellipse(512, 700, 250, 34, (24, 24, 30))

    # --- the giant gold coin ---
    cx, cy, r = 512, 470, 212
    cv.disc(cx, cy, r, COIN_RIM)
    cv.disc(cx, cy, r - 12, COIN_FACE)
    # radial highlight: brighter toward upper-left
    for y in range(cy - r + 12, cy + r - 12):
        dy = y - cy
        for x in range(cx - r + 12, cx + r - 12):
            dx = x - cx
            d2 = dx * dx + dy * dy
            rr = r - 12
            if d2 > rr * rr:
                continue
            # distance from the highlight point (-70,-80)
            hd = ((x - (cx - 70)) ** 2 + (y - (cy - 80)) ** 2) ** 0.5
            t = max(0.0, 1.0 - hd / 420.0)
            base = COIN_FACE
            col = tuple(int(base[i] + (COIN_HI[i] - base[i]) * t * t)
                        for i in range(3))
            cv.px(x, y, col)
    cv.ring(cx, cy, r - 34, r - 26, COIN_RIM)
    cv.ring(cx, cy, r - 40, r - 38, COIN_DARK)
    # "96" stamped on the coin
    cv.text_center("96", cx, cy - 78, 15, COIN_DARK)
    cv.text_center("1930 " + chr(8211) + " 2026", cx, cy + 42, 3, COIN_DARK)
    cv.text_center("BUFFETT", cx, cy + 78, 3, COIN_DARK)

    # --- crowd of small investors looking up ---
    figures = [
        (120, 66, False), (190, 74, True), (255, 60, False),
        (320, 70, True), (380, 62, False), (640, 68, True),
        (700, 60, False), (760, 72, True), (830, 64, False),
        (895, 70, True), (950, 58, False), (60, 58, True),
    ]
    base_y = 872
    for (fx, fh, raised) in figures:
        head_r = 9
        head_y = base_y - fh
        cv.disc(fx, head_y, head_r, CROWD)
        # body: shoulders to feet
        cv.rect(fx - 13, head_y + head_r, 26, fh - head_r - 8, CROWD)
        cv.rect(fx - 15, head_y + head_r + 2, 30, 10, CROWD)
        # legs
        cv.rect(fx - 11, base_y - 10, 9, 10, CROWD)
        cv.rect(fx + 2, base_y - 10, 9, 10, CROWD)
        # arms: raised toward the coin or at sides
        if raised:
            cv.line(fx - 12, head_y + head_r + 8, fx - 26, head_y - 14, CROWD)
            cv.line(fx + 12, head_y + head_r + 8, fx + 26, head_y - 14, CROWD)
        else:
            cv.line(fx - 12, head_y + head_r + 8, fx - 20, head_y + 34, CROWD)
            cv.line(fx + 12, head_y + head_r + 8, fx + 20, head_y + 34, CROWD)
    # red balloons / flags in the crowd (Coca-Cola accent)
    for (bx, by, s) in ((190, 740, 16), (700, 742, 14), (895, 738, 15)):
        cv.line(bx, by + s, bx, by + 62, CROWD)
        cv.disc(bx, by, s, RED)
        cv.disc(bx - 4, by - 5, 5, (255, 90, 90))

    # --- masthead ---
    cv.rect(0, 0, W, 64, MASTHEAD_BG)
    cv.text_center("THURSDAY 3 DECEMBER 2026", 512, 14, 4, GOLD)
    cv.rect(0, 64, W, 4, GOLD)

    # --- ticker strip ---
    cv.rect(0, 900, W, 124, TICKER_BG)
    cv.rect(0, 900, W, 4, GOLD)
    line1 = ("BUFFETT 96 " + BULLET + " KIM IN BEIJING " + BULLET +
             " INDIA VOTES 363 " + BULLET + " CAINE 93 " + BULLET +
             " SLOPAGANDA")
    line2 = ("BRENT $96 " + BULLET + " LA STORM " + BULLET +
             " EPSTEIN FILES " + BULLET + " KYIV STRIKES " + BULLET +
             " ESTONIA CLOSES BORDER")
    cv.text_center(line1, 512, 922, 2, WHITE)
    cv.text_center(line2, 512, 962, 2, GOLD)

    return cv


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.buf[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
           chunk(b"IDAT", comp) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    cv = draw()
    size = write_png(cv, os.path.join(outdir, "entry.png"))
    # Fail hard if the entry ever drifts off the required format.
    assert cv.w == CANVAS_SIZE and cv.h == CANVAS_SIZE, \
        "entry must be 1024x1024"
    assert size <= MAX_ENTRY_BYTES, "entry.png exceeds 1 MiB"
    print("wrote %s/entry.png (%d bytes)" % (outdir, size))


if __name__ == "__main__":
    main()
