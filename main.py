#!/usr/bin/env python3
"""news-image-20261129: draw a newspaper front page summing up the world news
of Sunday, 29 November 2026, as a 1024x1024 PNG.

Standard library only, no network, fully deterministic: the same bytes are
written on every run. Writes to $MAKEFUN_OUTPUT_DIR/entry.png (default
/output/entry.png) and, when the script directory is writable, a local
entry.png beside this file for verification.

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024

CREAM = (247, 242, 231)
INK = (18, 18, 18)
RED = (178, 34, 34)
DARKRED = (139, 0, 0)
GREY = (90, 86, 78)
LIGHTGREY = (210, 204, 190)
GOLD = (184, 134, 11)
BLUE = (31, 73, 125)
GREEN = (34, 100, 60)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, '#' = ink. Uppercase, digits and punctuation
# only; all image text is uppercase ASCII.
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
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    ':': ("00000", "01100", "00000", "00000", "00000", "01100", "00000"),
    ';': ("00000", "01100", "00000", "00000", "01100", "00100", "01000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap(text, max_width, scale):
    """Greedy word wrap; returns a list of lines fitting max_width."""
    words = text.split(' ')
    lines, cur = [], ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if text_width(trial, scale) <= max_width or not cur:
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
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.rect(x0 - t // 2, y0 - t // 2, t, t, color)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, fill=False):
        # Midpoint circle; fill by scanline spans when requested.
        x, y, d = r, 0, 1 - r
        pts = set()
        while x >= y:
            for sx, sy in ((x, y), (y, x), (-x, y), (-y, x),
                           (x, -y), (y, -x), (-x, -y), (-y, -x)):
                pts.add((cx + sx, cy + sy))
            y += 1
            if d <= 0:
                d += 2 * y + 1
            else:
                x -= 1
                d += 2 * (y - x) + 1
        if fill:
            rows = {}
            for px, py in pts:
                rows.setdefault(py, []).append(px)
            for py, xs in rows.items():
                for xx in range(min(xs), max(xs) + 1):
                    self.set(xx, py, color)
        else:
            for px, py in pts:
                self.set(px, py, color)

    def ellipse(self, cx, cy, rx, ry, color, fill=False):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                v = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
                if fill:
                    if v <= 1.0:
                        self.set(xx, yy, color)
                elif 0.85 <= v <= 1.15:
                    self.set(xx, yy, color)

    def text(self, x, y, s, scale, color, bold=False):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
                        if bold:
                            self.rect(cx + col * scale + max(1, scale // 3),
                                      y + row * scale, scale, scale, color)
            cx += 6 * scale
        return cx

    def text_center(self, y, s, scale, color, bold=False, x0=0, x1=None):
        x1 = self.w if x1 is None else x1
        x = x0 + (x1 - x0 - text_width(s, scale)) // 2
        self.text(x, y, s, scale, color, bold)
        return x


# ---------------------------------------------------------------- icons
def icon_ballot(cv, x, y, s, color=INK):
    # Ballot box with a tick.
    cv.rect(x + 4, y + 14, s - 8, s - 18, color)
    cv.rect(x + 7, y + 17, s - 14, s - 24, CREAM)
    cv.rect(x + s // 2 - 8, y + 14, 16, 3, color)
    cv.line(x + 8, y + 6, x + s // 2 - 2, y + 14, RED, 3)
    cv.line(x + s // 2 - 2, y + 14, x + s - 8, y - 2, RED, 3)


def icon_school(cv, x, y, s, color=INK):
    # Schoolhouse with a crack.
    cv.line(x + 2, y + s // 2, x + s // 2, y + 6, color, 3)
    cv.line(x + s // 2, y + 6, x + s - 2, y + s // 2, color, 3)
    cv.rect(x + 6, y + s // 2, s - 12, s // 2 - 4, color)
    cv.rect(x + 10, y + s // 2 + 4, s - 20, s // 2 - 8, CREAM)
    cv.line(x + s // 2 + 4, y + s // 2 + 6, x + s // 2 - 2,
            y + s - 6, RED, 2)
    cv.line(x + s // 2 - 2, y + s - 6, x + s // 2 + 6, y + s - 12, RED, 2)


def icon_quake(cv, x, y, s, color=INK):
    # Shaking ground: zigzag crack and wavy lines.
    pts = [(x + 2, y + s - 6), (x + s // 4, y + s // 2),
           (x + s // 2, y + s - 8), (x + 3 * s // 4, y + s // 4),
           (x + s - 2, y + s - 6)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], RED, 3)
    cv.hline(x + 2, y + 10, s - 4, color, 3)
    cv.hline(x + 6, y + 20, s - 12, color, 3)
    cv.hline(x + 2, y + 30, s - 4, GREY, 2)


def icon_unity(cv, x, y, s, color=INK):
    # Two overlapping circles: two leaders, one government.
    cv.circle(x + s // 3, y + s // 2, s // 4, BLUE)
    cv.circle(x + 2 * s // 3, y + s // 2, s // 4, RED)
    cv.circle(x + s // 2, y + s // 2, 3, INK, fill=True)


def icon_bank(cv, x, y, s, color=INK):
    # Bank front: pediment and columns.
    cv.line(x + 2, y + 16, x + s // 2, y + 4, color, 3)
    cv.line(x + s // 2, y + 4, x + s - 2, y + 16, color, 3)
    cv.hline(x + 2, y + 16, s - 4, color, 3)
    for cx in (x + 8, x + s // 2 - 2, x + s - 12):
        cv.vline(cx, y + 20, s - 26, color, 4)
    cv.hline(x + 2, y + s - 4, s - 4, color, 3)


def icon_tennis(cv, x, y, s, color=INK):
    # Tennis ball with curved seam.
    cv.circle(x + s // 2, y + s // 2, s // 2 - 3, GREEN, fill=True)
    cv.circle(x + s // 2, y + s // 2, s // 2 - 3, INK)
    cv.line(x + s // 2 - 14, y + 8, x + s // 2 - 4, y + s // 2, CREAM, 2)
    cv.line(x + s // 2 - 4, y + s // 2, x + s // 2 - 14, y + s - 8, CREAM, 2)
    cv.line(x + s // 2 + 14, y + 8, x + s // 2 + 4, y + s // 2, CREAM, 2)
    cv.line(x + s // 2 + 4, y + s // 2, x + s // 2 + 14, y + s - 8, CREAM, 2)


def icon_balloon(cv, x, y, s, color=INK):
    # Parade balloon: ellipse, basket lines and string.
    cv.ellipse(x + s // 2, y + s // 3, s // 3, s // 4, RED, fill=True)
    cv.ellipse(x + s // 2, y + s // 3, s // 3, s // 4, INK)
    cv.line(x + s // 2, y + 2 * s // 3, x + s // 2 - 8, y + s - 4, color, 2)
    cv.line(x + s // 2, y + 2 * s // 3, x + s // 2 + 8, y + s - 4, color, 2)
    cv.rect(x + s // 2 - 8, y + s - 6, 16, 5, GOLD)


ICONS = {
    'ballot': icon_ballot,
    'school': icon_school,
    'quake': icon_quake,
    'unity': icon_unity,
    'bank': icon_bank,
    'tennis': icon_tennis,
    'balloon': icon_balloon,
}


# ---------------------------------------------------------------- stories
# (kicker, headline, summary, icon) — every fact verified against at least
# two reputable sources; see NEWS.md for the sources.
STORIES = [
    ("TAIWAN", "KMT HOLDS TAIWAN, NUCLEAR VOTE PASSES",
     "KMT WINS 11 OF 22 LOCAL RACES, DPP 10. VOTERS BACK NUCLEAR POWER, 7.4M YES TO 4.6M NO.",
     'ballot'),
    ("AFGHANISTAN", "SCHOOL BLAST KILLS 10 IN KUNAR",
     "BLAST AT A MINING EXPLOSIVES DEPOT BESIDE A SCHOOL IN ASADABAD WOUNDS 110, MOSTLY CHILDREN.",
     'school'),
    ("CALIFORNIA, USA", "M5.0 QUAKE RATTLES LOS ANGELES",
     "STRONGEST NEAR LA SINCE 2014. EPICENTRE OFF MANHATTAN BEACH, DOZENS OF AFTERSHOCKS FOLLOW.",
     'quake'),
    ("ISRAEL", "NETANYAHU OFFERS RIVAL THE TOP JOB",
     "NETANYAHU SAYS EISENKOT MAY SERVE FIRST AS PM IN A ROTATION UNITY GOVERNMENT. TALKS DUE SUNDAY.",
     'unity'),
    ("USA - BANKING", "BIGGEST US BANK FAILURE SINCE 2024",
     "REGULATORS SEIZE UNITED FIDELITY, $5.9BN IN ASSETS. FIRST CITIZENS TAKES OVER. FDIC COST $1.83BN.",
     'bank'),
    ("SPORT - DAVIS CUP", "ALCARAZ SENDS SPAIN INTO DAVIS CUP FINAL",
     "BEAT BRITAIN 2-0 IN BOLOGNA. JODAR, ALCARAZ WIN IN STRAIGHT SETS. FINAL VS ITALY TODAY.",
     'tennis'),
]

LEAD = ("SPAIN VOTES TODAY",
        "SPAIN VOTES IN SNAP ELECTION",
        "POLLS OPEN 9AM-8PM CET. THE CENTRE-RIGHT PP LEADS THE POLLS, BUT MAY NEED "
        "FAR-RIGHT VOX TO WIN THE 176 SEATS FOR A MAJORITY.",
        'ballot')

STRIP = ("NEW YORK",
         "100TH MACY'S PARADE MARCHES - A DAY LATE",
         "FIRST-EVER POSTPONEMENT AFTER A THANKSGIVING STORM: THE CENTURY PARADE "
         "STEPPED OFF ON SATURDAY WITH 100 BALLOONS.",
         'balloon')


def draw_story(cv, x, y, w, h, story, icon_size=52):
    kicker, headline, summary, icon = story
    tx = x + icon_size + 14
    tw = w - icon_size - 14
    ICONS[icon](cv, x + 4, y + 6, icon_size)
    cv.text(tx, y + 2, kicker, 2, RED, bold=True)
    lines = wrap(headline, tw, 3)
    yy = y + 22
    for ln in lines[:2]:
        cv.text(tx, yy, ln, 3, INK, bold=True)
        yy += 24
    yy += 2
    for ln in wrap(summary, tw, 2)[:3]:
        cv.text(tx, yy, ln, 2, INK)
        yy += 16


def draw_page():
    cv = Canvas(W, H, CREAM)
    M = 36  # margin

    # Masthead.
    cv.text_center(28, "THE WORLD TODAY", 9, INK, bold=True)
    cv.text_center(112, "SUNDAY, 29 NOVEMBER 2026", 3, DARKRED, bold=True)
    cv.text_center(140, "THE DAY'S NEWS FROM EVERY CORNER OF THE GLOBE",
                   2, GREY)
    cv.hline(M, 168, W - 2 * M, RED, 4)
    cv.hline(M, 176, W - 2 * M, INK, 2)

    # Lead story: Spain votes today.
    ly = 192
    cv.rect(M, ly, W - 2 * M, 132, (255, 253, 247))
    cv.hline(M, ly, W - 2 * M, INK, 2)
    cv.hline(M, ly + 132, W - 2 * M, INK, 2)
    kicker, headline, summary, icon = LEAD
    ICONS[icon](cv, M + 10, ly + 28, 76)
    tx = M + 102
    cv.text(tx, ly + 10, kicker, 2, RED, bold=True)
    cv.text(tx, ly + 32, headline, 5, INK, bold=True)
    yy = ly + 78
    for ln in wrap(summary, W - 2 * M - 102 - 8, 2):
        cv.text(tx, yy, ln, 2, INK)
        yy += 17

    # Grid: six stories, two columns x three rows.
    gy = 344
    cw = (W - 2 * M - 16) // 2
    ch = 158
    for i, story in enumerate(STORIES):
        cx = M + (i % 2) * (cw + 16)
        cy = gy + (i // 2) * (ch + 12)
        draw_story(cv, cx, cy, cw, ch, story)
        if i % 2 == 0:
            cv.vline(cx + cw + 8, cy, ch, LIGHTGREY, 1)
        if i // 2 < 2:
            cv.hline(cx, cy + ch + 5, cw, LIGHTGREY, 1)

    # Bottom strip: Macy's parade.
    sy = gy + 3 * ch + 2 * 12 + 16
    cv.hline(M, sy, W - 2 * M, INK, 2)
    kicker, headline, summary, icon = STRIP
    ICONS[icon](cv, M + 6, sy + 12, 56)
    tx = M + 76
    cv.text(tx, sy + 10, kicker, 2, RED, bold=True)
    cv.text(tx, sy + 32, headline, 3, INK, bold=True)
    yy = sy + 62
    for ln in wrap(summary, W - 2 * M - 76 - 8, 2):
        cv.text(tx, yy, ln, 2, INK)
        yy += 17
    cv.hline(M, sy + 104, W - 2 * M, INK, 2)

    # Footer.
    fy = sy + 116
    cv.text_center(fy, "ALL STORIES REPORTED ON SUNDAY 29 NOVEMBER 2026",
                   2, GREY, bold=True)
    cv.text_center(fy + 20, "SOURCES: REUTERS - AP - CNN - BBC - USGS - TAIWAN CEC",
                   1, GREY)
    return cv


# ---------------------------------------------------------------- PNG
def chunk(kind, data):
    c = struct.pack('>I', len(data)) + kind + data
    return c + struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)


def encode_png(cv):
    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
           + chunk(b'IDAT', zlib.compress(bytes(raw), 9))
           + chunk(b'IEND', b''))
    return png


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(draw_page())
    out_path = os.path.join(out_dir, 'entry.png')
    with open(out_path, 'wb') as f:
        f.write(png)
    # Local copy for verification when the script directory is writable
    # (in the grader the repository is read-only, so this is best-effort).
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, 'entry.png'), 'wb') as f:
            f.write(png)
    except OSError:
        pass
    print(f"wrote {out_path} ({len(png)} bytes, {W}x{H})")


if __name__ == '__main__':
    main()
