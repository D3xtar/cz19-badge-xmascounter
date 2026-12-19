# Christmas Counter - graphics helpers (fonts, colours, pixels)
import math
W = 32
H = 8
N = W * H

# ---------------------------------------------------------------- fonts
_FONT_SRC = {
    "0": "111 101 101 101 111", "1": "010 110 010 010 111", "2": "111 001 111 100 111",
    "3": "111 001 011 001 111", "4": "101 101 111 001 001", "5": "111 100 111 001 111",
    "6": "111 100 111 101 111", "7": "111 001 001 010 010", "8": "111 101 111 101 111",
    "9": "111 101 111 001 111", "-": "000 000 111 000 000", ".": "0 0 0 0 1",
    ":": "0 1 0 1 0", " ": "00 00 00 00 00", "!": "1 1 1 0 1", "?": "111 001 011 000 010",
    "A": "010 101 111 101 101", "B": "110 101 110 101 110", "C": "011 100 100 100 011",
    "D": "110 101 101 101 110", "E": "111 100 110 100 111", "F": "111 100 110 100 100",
    "G": "011 100 101 101 011", "H": "101 101 111 101 101", "I": "111 010 010 010 111",
    "J": "001 001 001 101 010", "K": "101 101 110 101 101", "L": "100 100 100 100 111",
    "M": "101 111 111 101 101", "N": "110 101 101 101 101", "O": "010 101 101 101 010",
    "P": "110 101 110 100 100", "Q": "010 101 101 110 011", "R": "110 101 110 101 101",
    "S": "011 100 010 001 110", "T": "111 010 010 010 010", "U": "101 101 101 101 111",
    "V": "101 101 101 101 010", "W": "101 101 111 111 101", "X": "101 101 010 101 101",
    "Y": "101 101 010 010 010", "Z": "111 001 010 100 111",
}
_BIG_SRC = {
    "0": "0110 1001 1011 1101 1001 1001 0110", "1": "0010 0110 0010 0010 0010 0010 0111",
    "2": "0110 1001 0001 0010 0100 1000 1111", "3": "1110 0001 0001 0110 0001 0001 1110",
    "4": "0011 0101 1001 1111 0001 0001 0001", "5": "1111 1000 1110 0001 0001 1001 0110",
    "6": "0110 1000 1000 1110 1001 1001 0110", "7": "1111 0001 0010 0010 0100 0100 0100",
    "8": "0110 1001 1001 0110 1001 1001 0110", "9": "0110 1001 1001 0111 0001 0001 0110",
}


def _build(src):
    out = {}
    for ch, s in src.items():
        rows = s.split(" ")
        out[ch] = (len(rows[0]), tuple(int(r, 2) for r in rows))
    return out


FONT = _build(_FONT_SRC)
BIG = _build(_BIG_SRC)
del _FONT_SRC, _BIG_SRC


def text_width(s, font=None):
    font = font or FONT
    w = 0
    for ch in s:
        w += font.get(ch, FONT["?"])[0] + 1
    return max(0, w - 1)


def draw_text(fb, s, x, y, color, x0=0, x1=W, font=None):
    """color is een int of een functie (x, y) -> int"""
    font = font or FONT
    fn = color if callable(color) else None
    for ch in s:
        cw, rows = font.get(ch, FONT["?"])
        for ry in range(len(rows)):
            bits = rows[ry]
            for cx in range(cw):
                if bits & (1 << (cw - 1 - cx)):
                    px = x + cx
                    if x0 <= px < x1:
                        setp(fb, px, y + ry, fn(px, y + ry) if fn else color)
        x += cw + 1


# ---------------------------------------------------------------- colours & pixels
# The badge's rgb.frame() expects 0xRRGGBBAA (not 0x00RRGGBB as the docs say),
# so colours are stored in that format right away (alpha = 0xFF).
def c(r, g, b):
    return (int(r) << 24) | (int(g) << 16) | (int(b) << 8) | 0xFF


def lerp(c1, c2, f):
    f = 0.0 if f < 0 else (1.0 if f > 1 else f)
    r1, g1, b1 = (c1 >> 24) & 255, (c1 >> 16) & 255, (c1 >> 8) & 255
    r2, g2, b2 = (c2 >> 24) & 255, (c2 >> 16) & 255, (c2 >> 8) & 255
    return c(r1 + (r2 - r1) * f, g1 + (g2 - g1) * f, b1 + (b2 - b1) * f)


def dim(col, f):
    return lerp(0, col, f)


def setp(fb, x, y, col):
    if 0 <= x < W and 0 <= y < H:
        fb[y * W + x] = col


def sprite(fb, rows, ox, oy, palette):
    for y in range(len(rows)):
        row = rows[y]
        for x in range(len(row)):
            k = row[x]
            if k != ".":
                setp(fb, ox + x, oy + y, palette[k])


def pulse(t, period, phase=0.0):
    return 0.5 + 0.5 * math.sin(t / float(period) + phase)


WHITE = c(235, 235, 235)
RED = c(230, 0, 0)
GREEN = c(0, 150, 30)
DKGREEN = c(0, 70, 15)
GOLD = c(255, 180, 0)
YELLOW = c(255, 230, 60)
BROWN = c(120, 60, 15)
SNOW = c(120, 130, 160)
SKIN = c(255, 170, 120)
LIGHTS = (c(255, 0, 0), c(0, 220, 0), c(255, 190, 0), c(0, 90, 255), c(255, 0, 200))
