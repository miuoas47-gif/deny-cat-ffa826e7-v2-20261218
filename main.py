#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

Draws one close-up cartoon frame with only the standard library:
a huge orange tabby sitting on a keyboard in front of a glowing
monitor full of gibberish, staring out with wide innocent eyes.
Writes entry.png (1024x1024) to $MAKEFUN_OUTPUT_DIR or /output.
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)

# palette
NAVY = (24, 28, 64)
NAVY2 = (38, 44, 92)
DESK = (112, 66, 38)
DESK_D = (84, 46, 26)
FRAME = (28, 30, 44)
SCREEN = (178, 240, 244)
SCREEN_D = (140, 214, 226)
INK = (26, 24, 38)
ORANGE = (245, 146, 44)
ORANGE_D = (214, 104, 26)
CREAM = (255, 238, 205)
PINK = (248, 130, 150)
PINK_D = (226, 84, 112)
WHITE = (255, 255, 255)
RED = (226, 44, 52)
MAGENTA = (196, 38, 140)
BLUE_TXT = (30, 52, 140)
KEY = (238, 240, 248)
KEY_D = (196, 202, 220)
YELLOW = (255, 205, 52)


def _span(y, x0, x1, c):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0), int(y1) + 1):
        _span(y, int(x0), int(x1), c)


def rrect(x0, y0, x1, y1, r, c):
    x0, y0, x1, y1, r = int(x0), int(y0), int(x1), int(y1), int(r)
    for y in range(y0, y1 + 1):
        dy = 0
        if y < y0 + r:
            dy = y0 + r - y
        elif y > y1 - r:
            dy = y - (y1 - r)
        inset = 0
        if dy:
            inset = r - int(math.sqrt(max(0, r * r - dy * dy)))
        _span(y, x0 + inset, x1 - inset, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _span(y, int(cx - dx), int(cx + dx), c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(y, int(xs[i]), int(xs[i + 1]), c)


def line(x0, y0, x1, y1, wdt, c):
    dist = max(1.0, math.hypot(x1 - x0, y1 - y0))
    steps = int(dist * 2) + 1
    r = wdt / 2
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, c)


def polyline(points, wdt, c):
    for a, b in zip(points, points[1:]):
        line(a[0], a[1], b[0], b[1], wdt, c)


# --- stroke font: glyphs as polylines on a 4x6 grid -------------------------
G = {
    'A': [[(0, 6), (2, 0), (4, 6)], [(1, 4), (3, 4)]],
    'B': [[(0, 0), (0, 6)], [(0, 0), (3, 0), (4, 1.5), (3, 3), (0, 3)],
          [(3, 3), (4, 4.5), (3, 6), (0, 6)]],
    'C': [[(4, 1), (2.5, 0), (1, 0.5), (0, 2), (0, 4), (1, 5.5), (2.5, 6), (4, 5)]],
    'D': [[(0, 0), (0, 6)], [(0, 0), (2.5, 0), (4, 2), (4, 4), (2.5, 6), (0, 6)]],
    'E': [[(4, 0), (0, 0), (0, 6), (4, 6)], [(0, 3), (3, 3)]],
    'F': [[(4, 0), (0, 0), (0, 6)], [(0, 3), (3, 3)]],
    'G': [[(4, 1), (2.5, 0), (1, 0.5), (0, 2), (0, 4), (1, 5.5), (2.5, 6),
           (4, 5), (4, 3.5), (2.5, 3.5)]],
    'H': [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    'I': [[(2, 0), (2, 6)], [(0.5, 0), (3.5, 0)], [(0.5, 6), (3.5, 6)]],
    'J': [[(4, 0), (4, 4.5), (3, 6), (1, 6), (0, 5)]],
    'K': [[(0, 0), (0, 6)], [(4, 0), (0.5, 3.2)], [(1.2, 2.6), (4, 6)]],
    'L': [[(0, 0), (0, 6), (4, 6)]],
    'M': [[(0, 6), (0, 0), (2, 3), (4, 0), (4, 6)]],
    'N': [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    'O': [[(1, 0), (3, 0), (4, 1.5), (4, 4.5), (3, 6), (1, 6), (0, 4.5),
           (0, 1.5), (1, 0)]],
    'P': [[(0, 6), (0, 0), (3, 0), (4, 1.5), (3, 3), (0, 3)]],
    'Q': [[(1, 0), (3, 0), (4, 1.5), (4, 4.5), (3, 6), (1, 6), (0, 4.5),
           (0, 1.5), (1, 0)], [(2.5, 4), (4.2, 6.2)]],
    'R': [[(0, 6), (0, 0), (3, 0), (4, 1.5), (3, 3), (0, 3)], [(2, 3), (4, 6)]],
    'S': [[(4, 1), (2.5, 0), (1, 0.5), (0, 1.8), (1, 3), (3, 3.2), (4, 4.2),
           (3, 5.8), (1, 6), (0, 5)]],
    'T': [[(0, 0), (4, 0)], [(2, 0), (2, 6)]],
    'U': [[(0, 0), (0, 4.5), (1, 6), (3, 6), (4, 4.5), (4, 0)]],
    'V': [[(0, 0), (2, 6), (4, 0)]],
    'W': [[(0, 0), (1, 6), (2, 2.5), (3, 6), (4, 0)]],
    'X': [[(0, 0), (4, 6)], [(4, 0), (0, 6)]],
    'Y': [[(0, 0), (2, 3), (4, 0)], [(2, 3), (2, 6)]],
    'Z': [[(0, 0), (4, 0), (0, 6), (4, 6)]],
    '0': [[(1, 0), (3, 0), (4, 1.5), (4, 4.5), (3, 6), (1, 6), (0, 4.5),
           (0, 1.5), (1, 0)]],
    '1': [[(1, 1), (2.5, 0), (2.5, 6)], [(0.5, 6), (4, 6)]],
    ';': [[(2, 1.2), (2, 1.4)], [(2.4, 3.6), (2, 5), (1.2, 6)]],
    ':': [[(2, 1.2), (2, 1.4)], [(2, 4.6), (2, 4.8)]],
    '!': [[(2, 0), (2, 4)], [(2, 5.6), (2, 5.8)]],
    "'": [[(2.4, 0), (1.8, 1.6)]],
    '-': [[(0.5, 3), (3.5, 3)]],
    '.': [[(2, 5.7), (2, 5.9)]],
    ' ': [],
}


def text(x, y, s, size, c, wdt=None):
    """Draw s with glyph height=size at top-left (x, y). Returns width."""
    unit = size / 6.0
    wdt = wdt or max(3.0, size * 0.16)
    cx = x
    for ch in s.upper():
        for stroke in G.get(ch, []):
            pts = [(cx + gx * unit, y + gy * unit) for gx, gy in stroke]
            if len(pts) == 1:
                circle(pts[0][0], pts[0][1], wdt / 2, c)
            else:
                polyline(pts, wdt, c)
        cx += 5.4 * unit
    return cx - x


def text_w(s, size):
    return len(s) * 5.4 * size / 6.0


def text_c(cx, y, s, size, c, wdt=None):
    text(cx - text_w(s, size) / 2, y, s, size, c, wdt)


# --- scene ------------------------------------------------------------------
def draw():
    rect(0, 0, W - 1, H - 1, NAVY)
    ellipse(512, 430, 620, 520, NAVY2)          # soft room glow
    rect(0, 700, W - 1, H - 1, DESK)            # desk
    rect(0, 700, W - 1, 724, DESK_D)

    # monitor
    rrect(45, 35, 979, 640, 34, INK)
    rrect(58, 48, 966, 627, 26, FRAME)
    rrect(82, 72, 942, 603, 18, SCREEN)
    rect(82, 72, 942, 118, SCREEN_D)            # title bar
    circle(112, 95, 11, RED)
    circle(146, 95, 11, YELLOW)
    circle(180, 95, 11, (70, 200, 110))
    text(215, 80, "REPLY-ALL", 30, RED)
    text(415, 80, "- SENT!", 30, BLUE_TXT)

    # gibberish the cat just typed, ending clear of the speech bubble
    text(112, 140, "ASDFGHJKL;", 52, BLUE_TXT)
    text(112, 212, "QWERTYUIOP", 52, MAGENTA)
    text(112, 284, "ZZZZZZ", 52, BLUE_TXT)


    # body
    poly([(300, 640), (724, 640), (800, 880), (224, 880)], INK)
    poly([(316, 650), (708, 650), (778, 868), (246, 868)], ORANGE)
    ellipse(512, 800, 150, 105, CREAM)          # belly

    # ears
    poly([(268, 400), (238, 218), (420, 308)], INK)
    poly([(756, 400), (786, 218), (604, 308)], INK)
    poly([(282, 386), (262, 252), (398, 318)], ORANGE)
    poly([(742, 386), (762, 252), (626, 318)], ORANGE)
    poly([(292, 362), (282, 284), (362, 326)], PINK)
    poly([(732, 362), (742, 284), (662, 326)], PINK)

    # head
    ellipse(512, 545, 292, 242, INK)
    ellipse(512, 545, 276, 226, ORANGE)
    # forehead stripes
    for dx in (-110, -38, 38, 110):
        line(512 + dx, 336, 512 + dx * 0.92, 366, 20, ORANGE_D)
    line(268, 500, 322, 516, 18, ORANGE_D)      # cheek stripes
    line(756, 500, 702, 516, 18, ORANGE_D)
    ellipse(512, 668, 150, 92, CREAM)           # muzzle patch

    # wide innocent eyes, pupils slid sideways: the guilty side-eye
    for ex in (402, 622):
        ellipse(ex, 528, 78, 92, INK)
        ellipse(ex, 528, 68, 82, WHITE)
        circle(ex - 28, 514, 34, INK)
        circle(ex - 40, 498, 12, WHITE)
        circle(ex - 14, 532, 6, WHITE)
    # brows arched high in protest
    polyline([(326, 416), (362, 388), (402, 380), (442, 388), (478, 416)], 14, INK)
    polyline([(546, 416), (582, 388), (622, 380), (662, 388), (698, 416)], 14, INK)
    # sweat drops flying off: caught!
    for sx, sy in ((212, 428), (812, 428)):
        poly([(sx, sy - 44), (sx - 24, sy + 16), (sx + 24, sy + 16)], INK)
        circle(sx, sy + 14, 27, INK)
        poly([(sx, sy - 34), (sx - 17, sy + 14), (sx + 17, sy + 14)], (90, 190, 245))
        circle(sx, sy + 14, 20, (90, 190, 245))
        circle(sx - 7, sy + 6, 6, WHITE)

    # nose + small round mouth
    poly([(486, 622), (538, 622), (512, 652)], PINK_D)
    ellipse(512, 688, 30, 36, INK)
    ellipse(512, 688, 21, 27, (120, 40, 48))
    ellipse(512, 704, 13, 11, PINK)
    # whiskers
    for sgn in (-1, 1):
        for i, dy in enumerate((-26, 0, 26)):
            line(512 + sgn * 120, 648 + dy // 2,
                 512 + sgn * 300, 628 + dy * 2, 8, WHITE)
    # blush
    ellipse(318, 626, 42, 24, PINK)
    ellipse(706, 626, 42, 24, PINK)

    # keyboard in the foreground
    poly([(120, 792), (904, 792), (1000, 1006), (24, 1006)], INK)
    poly([(134, 804), (890, 804), (978, 994), (46, 994)], FRAME)
    rows = [(822, 852, 74), (866, 902, 82), (916, 958, 92)]
    letters = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
    for ri, (ky0, ky1, kw) in enumerate(rows):
        x = 92 - ri * 22
        li = 0
        while x + kw < 950:
            rrect(x, ky0, x + kw - 12, ky1, 10, KEY_D)
            rrect(x, ky0 - 5, x + kw - 12, ky1 - 5, 10, KEY)
            if li < len(letters[ri]):
                text_c(x + (kw - 12) / 2, ky0 + 1, letters[ri][li], 26, INK)
            li += 1
            x += kw
    # spacebar
    rrect(330, 962, 700, 992, 12, KEY_D)
    rrect(330, 957, 700, 987, 12, KEY)

    # the big red SEND key the paw is mashing, glowing from the press
    rrect(178, 846, 556, 940, 16, INK)
    rrect(188, 854, 546, 932, 14, RED)
    rrect(188, 854, 546, 892, 14, (245, 92, 96))
    text(404, 882, "SEND", 40, WHITE)

    # front leg + paw planted squarely on SEND
    polyline([(368, 756), (318, 850)], 104, INK)
    polyline([(368, 756), (318, 850)], 86, ORANGE)
    ellipse(308, 884, 96, 62, INK)
    ellipse(308, 884, 84, 52, ORANGE)
    for dx in (-46, 0, 46):                     # toe separations
        line(308 + dx, 906, 308 + dx, 932, 9, INK)
    ellipse(308, 868, 30, 20, PINK)             # main pad peeking up

    # other paw raised in a flat "stop, not me" denial, pads to camera
    polyline([(668, 772), (788, 668)], 104, INK)
    polyline([(668, 772), (788, 668)], 86, ORANGE)
    # waving motion arcs beside the raised paw
    polyline([(894, 544), (908, 574), (914, 604), (910, 636), (898, 662)], 11, YELLOW)
    polyline([(934, 528), (952, 564), (960, 602), (954, 642), (940, 674)], 11, YELLOW)
    ellipse(826, 612, 74, 88, INK)
    ellipse(826, 612, 62, 76, ORANGE)
    ellipse(826, 640, 30, 24, PINK)             # main pad
    for dx, dy in ((-38, -34), (0, -48), (38, -34)):
        ellipse(826 + dx, 612 + dy, 15, 19, PINK)   # toe beans

    # speech bubble: the denial itself, overlapping the monitor corner
    poly([(688, 268), (642, 372), (764, 282)], INK)
    poly([(692, 262), (660, 350), (756, 274)], WHITE)
    rrect(604, 88, 992, 282, 44, INK)
    rrect(616, 100, 980, 270, 36, WHITE)
    text_c(798, 126, "IT WASN'T", 42, INK)
    text_c(798, 186, "ME!", 62, RED)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path)
    assert 0 < size <= 1048576, size
    assert W <= 1024 and H <= 1024
    print(f"wrote {path} {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
