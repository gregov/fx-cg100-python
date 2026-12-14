"""Look of the GRAPH MATH+ emulator: the calculator body, keys and LCD frame.

Everything is drawn with Pillow in "design units" (one unit is one pixel of the
reference layout the coordinates below were measured on).
render_body(s) draws the whole calculator at s display pixels per unit (4x
supersampled for smooth edges); the emulator puts the LCD on top of it and
swaps in a pressed-key sprite while a key is held.

    python3 emulator/skin.py out.png [scale]     # write a preview image
"""

import functools
import math
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

# ---- geometry, in photo pixels -------------------------------------------

VIEW = (190, 70, 610, 940)        # part of the photo shown: x0, y0, x1, y1
BODY = (205, 85, 595, 924)        # outer edge of the white case
BEZEL = (220, 100, 580, 407)      # black front plate
LCD_FRAME = (233, 178, 569, 373)  # black surround of the screen
LCD = (239, 184, 563, 367)        # the 396 x 224 pixel screen
LCD_PX = (396, 224)               # screen pixels; casioplot uses 384 x 192 of them
DRAW_AREA = (6, 16, 390, 208)     # that area, in screen pixels

COLS = (259.3, 316.0, 372.3, 428.7, 485.7, 541.7)       # columns of the top six rows
NUM_COLS = (264.0, 332.3, 400.0, 468.3, 536.7)          # columns of the number keys
R_SMALL, R_BIG = 17.5, 22.5

# Key styles: (top colour, bottom colour, edge colour).
LIGHT = ((250, 250, 251), (221, 221, 224), (172, 172, 176))
DARK = ((70, 70, 72), (38, 38, 40), (20, 20, 21))
BLUE = ((44, 98, 205), (10, 52, 140), (6, 32, 90))
RED = ((232, 62, 56), (178, 28, 28), (120, 16, 16))

INK = (70, 70, 73)               # dark icon and label colour on light keys
LBL_BLUE = (14, 62, 160)
LBL_RED = (208, 44, 48)
WHITE = (244, 244, 244)

# Each logical font maps to candidate (path, .ttc index) pairs tried in order; the
# first that loads wins, else Pillow's default. macOS fonts (the reference look) come
# first, then stock Windows fonts, then common Linux (DejaVu/Liberation) ones, so the
# keypad labels render everywhere. Without the Windows and Linux fallbacks every text
# label on the keys was blank off macOS (the vector-drawn glyphs still showed).
_MAC = "/System/Library/Fonts/"
_MACX = _MAC + "Supplemental/"
_WIN = "C:/Windows/Fonts/"
_DEJAVU_DIRS = ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/dejavu/")
_LIB = "/usr/share/fonts/truetype/liberation/"


def _dj(*names):
    """DejaVu/Liberation files under the usual Linux font directories, with .ttc index 0."""
    out = []
    for name in names:
        dirs = (_LIB,) if name.startswith("Liberation") else _DEJAVU_DIRS
        out += [(d + name, 0) for d in dirs]
    return out


FONTS = {
    # condensed sans (ON/OK/AC/EXE, SHIFT/function names): Avenir Next Condensed
    "cond-bold": [(_MAC + "Avenir Next Condensed.ttc", 0), (_WIN + "bahnschrift.ttf", 0),
                  (_WIN + "arialbd.ttf", 0)] + _dj("DejaVuSansCondensed-Bold.ttf", "DejaVuSans-Bold.ttf"),
    "cond-demi": [(_MAC + "Avenir Next Condensed.ttc", 2), (_WIN + "bahnschrift.ttf", 0),
                  (_WIN + "arialbd.ttf", 0)] + _dj("DejaVuSansCondensed-Bold.ttf", "DejaVuSans-Bold.ttf"),
    "cond-med": [(_MAC + "Avenir Next Condensed.ttc", 5), (_WIN + "bahnschrift.ttf", 0),
                 (_WIN + "arial.ttf", 0)] + _dj("DejaVuSansCondensed.ttf", "DejaVuSans.ttf"),
    # upright sans (small legends, logos)
    "next-med": [(_MAC + "Avenir Next.ttc", 5), (_WIN + "segoeui.ttf", 0),
                 (_WIN + "arial.ttf", 0)] + _dj("DejaVuSans.ttf"),
    "next-reg": [(_MAC + "Avenir Next.ttc", 7), (_WIN + "segoeui.ttf", 0),
                 (_WIN + "arial.ttf", 0)] + _dj("DejaVuSans.ttf"),
    "next-bold": [(_MAC + "Avenir Next.ttc", 0), (_WIN + "segoeuib.ttf", 0),
                  (_WIN + "arialbd.ttf", 0)] + _dj("DejaVuSans-Bold.ttf"),
    "next-demi": [(_MAC + "Avenir Next.ttc", 2), (_WIN + "seguisb.ttf", 0), (_WIN + "segoeuib.ttf", 0),
                  (_WIN + "arialbd.ttf", 0)] + _dj("DejaVuSans-Bold.ttf"),
    "futura": [(_MAC + "Futura.ttc", 0), (_WIN + "segoeui.ttf", 0),
               (_WIN + "arial.ttf", 0)] + _dj("DejaVuSans.ttf"),
    "black": [(_MACX + "Arial Black.ttf", 0), (_WIN + "ariblk.ttf", 0),
              (_WIN + "arialbd.ttf", 0)] + _dj("DejaVuSans-Bold.ttf"),
    # serif italic (the x / e / θ variable glyphs)
    "serif-i": [(_MACX + "Times New Roman Italic.ttf", 0), (_WIN + "timesi.ttf", 0)]
               + _dj("DejaVuSerif-Italic.ttf", "LiberationSerif-Italic.ttf"),
    "serif-bi": [(_MACX + "Times New Roman Bold Italic.ttf", 0), (_WIN + "timesbi.ttf", 0)]
                + _dj("DejaVuSerif-BoldItalic.ttf", "LiberationSerif-BoldItalic.ttf"),
    "sans": [(_MAC + "Helvetica.ttc", 0), (_WIN + "arial.ttf", 0)] + _dj("DejaVuSans.ttf"),
    "sans-bold": [(_MAC + "Helvetica.ttc", 1), (_WIN + "arialbd.ttf", 0)] + _dj("DejaVuSans-Bold.ttf"),
    "uni": [(_MACX + "Arial Unicode.ttf", 0), (_WIN + "arial.ttf", 0)] + _dj("DejaVuSans.ttf"),
}
_font_cache = {}


def font(name, px):
    """PIL font by short name at px pixels; the first candidate that loads, else default."""
    key = (name, round(px))
    if key not in _font_cache:
        f = None
        for path, index in FONTS[name]:
            try:
                f = ImageFont.truetype(path, max(1, round(px)), index=index)
                break
            except OSError:
                continue
        _font_cache[key] = f or ImageFont.load_default()
    return _font_cache[key]


class Canvas:
    """A Pillow image addressed in design units, drawn at k pixels per unit."""

    def __init__(self, image, k, origin=(0.0, 0.0)):
        self.im = image
        self.k = k
        self.ox, self.oy = origin
        self.d = ImageDraw.Draw(image, "RGBA")

    def p(self, x, y):
        return ((x - self.ox) * self.k, (y - self.oy) * self.k)

    def box(self, x0, y0, x1, y1):
        return [(x0 - self.ox) * self.k, (y0 - self.oy) * self.k,
                (x1 - self.ox) * self.k, (y1 - self.oy) * self.k]

    def w(self, units):
        return max(1, round(units * self.k))

    def line(self, pts, colour, width, joint="curve"):
        d = self.d
        pts = [self.p(*q) for q in pts]
        d.line(pts, fill=colour, width=self.w(width), joint=joint)
        r = self.w(width) / 2.0           # round caps
        for q in (pts[0], pts[-1]):
            d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=colour)

    def poly(self, pts, fill=None, outline=None, width=1.0):
        pts = [self.p(*q) for q in pts]
        if fill:
            self.d.polygon(pts, fill=fill)
        if outline:
            self.d.line(pts + [pts[0]], fill=outline, width=self.w(width), joint="curve")

    def rect(self, x0, y0, x1, y1, fill=None, outline=None, width=1.0, r=0):
        b = self.box(x0, y0, x1, y1)
        if r:
            self.d.rounded_rectangle(b, radius=r * self.k, fill=fill, outline=outline,
                                     width=self.w(width))
        else:
            self.d.rectangle(b, fill=fill, outline=outline, width=self.w(width))

    def oval(self, x0, y0, x1, y1, fill=None, outline=None, width=1.0):
        self.d.ellipse(self.box(x0, y0, x1, y1), fill=fill, outline=outline, width=self.w(width))

    def arc(self, cx, cy, r, a0, a1, colour, width):
        self.d.arc(self.box(cx - r, cy - r, cx + r, cy + r), a0, a1, fill=colour,
                   width=self.w(width))

    def text(self, x, y, s, fnt, size, colour, anchor="mm", spacing=0.0):
        f = font(fnt, size * self.k)
        px, py = self.p(x, y)
        if not spacing:
            self.d.text((px, py), s, fill=colour, font=f, anchor=anchor)
            return
        # Letter-spaced text (CLASSWIZ, MODE EXAMEN): place one letter at a time.
        adv = [f.getlength(c) for c in s]
        total = sum(adv) + spacing * self.k * (len(s) - 1)
        start = px - total / 2 if anchor[0] == "m" else (px - total if anchor[0] == "r" else px)
        for c, a in zip(s, adv):
            self.d.text((start, py), c, fill=colour, font=f, anchor="l" + anchor[1])
            start += a + spacing * self.k


def gradient(size, top, bottom):
    """Vertical gradient image of size (w, h)."""
    w, h = size
    col = Image.linear_gradient("L").resize((w, h))
    return Image.composite(Image.new("RGB", size, bottom), Image.new("RGB", size, top), col)


def blur_shadow(image, mask, offset, radius, opacity):
    """Composite a soft drop shadow of mask (L) onto image (RGBA)."""
    sh = Image.new("L", image.size, 0)
    sh.paste(mask, offset)
    sh = sh.filter(ImageFilter.GaussianBlur(radius)).point(lambda v: int(v * opacity))
    layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
    layer.putalpha(sh)
    return Image.alpha_composite(image, layer)


# ---- the keypad -----------------------------------------------------------
#
# Each key: code, x, y, radius, style, icon name. Codes are the getkey() codes
# (10 * row + column, manual p. 104). The two arrow keys on the right are
# halves of one tall pill.

Y1, Y2, Y3, Y4, Y5 = 444.0, 491.3, 550.0, 596.7, 644.3
NUM_Y = (696.7, 753.7, 810.3, 867.0)
PILL = (522.7, 426.0, 560.7, 510.0)     # x0, y0, x1, y1 of the ⇈/⇊ key

KEYS = [
    (11, COLS[0], Y1, R_SMALL, LIGHT, "on"),
    (12, COLS[1], Y1, R_SMALL, LIGHT, "home"),
    (13, COLS[2], Y1, R_SMALL, LIGHT, "first"),
    (14, COLS[3], Y1, R_SMALL, LIGHT, "up"),
    (15, COLS[4], Y1, R_SMALL, LIGHT, "last"),
    (21, COLS[0], Y2, R_SMALL, LIGHT, "settings"),
    (22, COLS[1], Y2, R_SMALL, LIGHT, "back"),
    (23, COLS[2], Y2, R_SMALL, LIGHT, "left"),
    (24, COLS[3], Y2, 19.5, LIGHT, "ok"),
    (25, COLS[4], Y2, R_SMALL, LIGHT, "right"),
    (31, COLS[0], Y3, R_SMALL, BLUE, "shift"),
    (32, COLS[1], Y3, R_SMALL, RED, "alpha"),
    (33, COLS[2], Y3, R_SMALL, DARK, "variable"),
    (34, COLS[3], 538.3, R_SMALL, LIGHT, "down"),
    (35, COLS[4], Y3, R_SMALL, DARK, "catalog"),
    (36, COLS[5], Y3, R_SMALL, DARK, "tools"),
    (41, COLS[0], Y4, R_SMALL, DARK, "xtheta"),
    (42, COLS[1], Y4, R_SMALL, DARK, "frac"),
    (43, COLS[2], Y4, R_SMALL, DARK, "sqrt"),
    (44, COLS[3], Y4, R_SMALL, DARK, "pow"),
    (45, COLS[4], Y4, R_SMALL, DARK, "sq"),
    (46, COLS[5], Y4, R_SMALL, DARK, "exp"),
    (51, COLS[0], Y5, R_SMALL, DARK, "comma"),
    (52, COLS[1], Y5, R_SMALL, DARK, "t:sin"),
    (53, COLS[2], Y5, R_SMALL, DARK, "t:cos"),
    (54, COLS[3], Y5, R_SMALL, DARK, "t:tan"),
    (55, COLS[4], Y5, R_SMALL, DARK, "t:("),
    (56, COLS[5], Y5, R_SMALL, DARK, "t:)"),
]
for _row, (_y, _icons) in enumerate(zip(NUM_Y, (
        ("t:7", "t:8", "t:9", "del", "t:AC"),
        ("t:4", "t:5", "t:6", "times", "divide"),
        ("t:1", "t:2", "t:3", "plus", "minus"),
        ("t:0", "dot", "x10", "format", "t:EXE")))):
    for _col, _icon in enumerate(_icons):
        KEYS.append((61 + 10 * _row + _col, NUM_COLS[_col], _y, R_BIG, DARK, _icon))
# The pill: ⇈ (16) on top, ⇊ (26) below; drawn as one shape, pressed per half.
KEYS.append((16, COLS[5], 443.3, R_SMALL, LIGHT, "pgup"))
KEYS.append((26, COLS[5], 490.0, R_SMALL, LIGHT, "pgdn"))
KEY_BY_CODE = {k[0]: k for k in KEYS}

# ---- calculator model ------------------------------------------------------
# Two skins share one interface. "cg100" is the procedural GRAPH MATH+ drawn by the
# code in this file. "cg50" is an image skin: a photo of the fx-CG50 (skins/cg50/skin.png)
# with its screen blanked, onto which the emulator paints the LCD. set_model() swaps the
# geometry globals the renderers and the host (graphmath) read; the transform helpers
# (view_size, to_view, from_view, lcd_geometry) and key_at work off those globals unchanged.
# The CG50 has no key hit-boxes yet (KEYS empty), so its keys are played from the computer
# keyboard, which is skin-independent; mouse clicks on it simply do nothing until measured.
_CG50_PNG = os.path.join(os.path.dirname(__file__), "skins", "cg50", "skin.png")
_CG50_IMG = None

_PROFILES = {
    "cg100": dict(VIEW=VIEW, LCD=LCD, LCD_PX=LCD_PX, DRAW_AREA=DRAW_AREA,
                  KEYS=KEYS, KEY_BY_CODE=KEY_BY_CODE, PILL=PILL),
    # Image is 339 x 716 px; the glass (detected from the photo) is x 34..305, y 93..245,
    # and stands for the real 384 x 216-dot panel.
    "cg50": dict(VIEW=(0, 0, 339, 716), LCD=(34, 93, 305, 245), LCD_PX=(384, 216),
                 DRAW_AREA=(0, 0, 384, 192), KEYS=[], KEY_BY_CODE={}, PILL=(0, 0, -1, -1)),
}
_MODEL = "cg100"


def models():
    return ("cg100", "cg50")


def model():
    return _MODEL


def set_model(name):
    """Switch the active calculator. Reassigns the geometry globals for `name`."""
    global _MODEL, VIEW, LCD, LCD_PX, DRAW_AREA, KEYS, KEY_BY_CODE, PILL
    p = _PROFILES["cg50" if name == "cg50" else "cg100"]
    _MODEL = "cg50" if name == "cg50" else "cg100"
    VIEW, LCD, LCD_PX, DRAW_AREA = p["VIEW"], p["LCD"], p["LCD_PX"], p["DRAW_AREA"]
    KEYS, KEY_BY_CODE, PILL = p["KEYS"], p["KEY_BY_CODE"], p["PILL"]


def key_at(x, y):
    """getkey code of the key under design point (x, y), or None."""
    best = None
    for code, kx, ky, r, _style, _icon in KEYS:
        if code in (16, 26):
            continue
        dist = math.hypot(x - kx, y - ky)
        if dist <= r + 2 and (best is None or dist < best[0]):
            best = (dist, code)
    if best:
        return best[1]
    px0, py0, px1, py1 = PILL
    if px0 <= x <= px1 and py0 <= y <= py1:
        return 16 if y < (py0 + py1) / 2 else 26
    return None


# ---- icons ----------------------------------------------------------------

def chevron(c, x, y, direction, colour, size=6.5, width=2.6):
    dx, dy = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}[direction]
    px, py = -dy, dx
    tip = (x + dx * size * 0.55, y + dy * size * 0.55)
    a = (x - dx * size * 0.45 + px * size, y - dy * size * 0.45 + py * size)
    b = (x - dx * size * 0.45 - px * size, y - dy * size * 0.45 - py * size)
    c.line([a, tip, b], colour, width)


def arrow_bar(c, x, y, to_left, colour, width=2.6):
    """⇤ / ⇥ : an arrow running into a vertical bar."""
    s = -1 if to_left else 1
    c.line([(x + s * 8, y - 7), (x + s * 8, y + 7)], colour, width)
    c.line([(x - s * 8, y), (x + s * 6, y)], colour, width)
    c.line([(x + s * 6 - s * 5, y - 5.5), (x + s * 6, y), (x + s * 6 - s * 5, y + 5.5)],
           colour, width)


def square(c, x, y, size, colour, hollow=False):
    h = size / 2.0
    if hollow:
        c.rect(x - h, y - h, x + h, y + h, outline=colour, width=1.5)
    else:
        c.rect(x - h, y - h, x + h, y + h, fill=colour)


def draw_icon(c, name, x, y, r, style):
    """Face of one key, centred on (x, y)."""
    fg = INK if style is LIGHT else WHITE
    if name.startswith("t:"):
        label = name[2:]
        big = r > 20
        if label in ("AC", "EXE"):
            c.text(x, y + 0.5, label, "cond-bold", 21, fg)
        elif label.isdigit():
            c.text(x, y + 0.5, label, "next-demi", 27, fg)
        else:
            f, sz = ("next-demi", 19) if label.isalpha() else ("next-demi", 22)
            c.text(x, y + (0 if label.isalpha() else 1), label, f, sz, fg)
        return
    if name == "on":
        c.text(x, y + 0.5, "ON", "cond-bold", 19, fg)
    elif name == "home":
        c.line([(x - 8, y + 6), (x - 8, y - 1), (x, y - 8), (x + 8, y - 1), (x + 8, y + 6),
                (x - 8, y + 6)], fg, 2.4)
    elif name == "first":
        arrow_bar(c, x, y, True, fg)
    elif name == "last":
        arrow_bar(c, x, y, False, fg)
    elif name in ("up", "down", "left", "right"):
        chevron(c, x, y, name, fg, size=7.5, width=2.8)
    elif name == "ok":
        c.text(x, y + 0.5, "OK", "cond-bold", 21, fg)
    elif name == "settings":
        for i, kx in enumerate((-3, 4, -2)):
            yy = y - 7 + i * 7
            c.line([(x - 9, yy), (x + 9, yy)], fg, 2.0)
            c.rect(x + kx - 2.5, yy - 3.2, x + kx + 2.5, yy + 3.2, fill=fg)
    elif name == "back":
        c.line([(x - 4, y - 7), (x - 9.5, y - 2), (x - 4, y + 3)], fg, 2.4)
        c.line([(x - 9, y - 2), (x + 4, y - 2)], fg, 2.4)
        c.arc(x + 4, y + 2.5, 4.5, -90, 90, fg, 2.4)
        c.line([(x + 4, y + 7), (x - 8, y + 7)], fg, 2.4)
    elif name == "pgup":
        chevron(c, x, y + 4, "up", fg, size=7, width=2.6)
        chevron(c, x, y - 3, "up", fg, size=7, width=2.6)
    elif name == "pgdn":
        chevron(c, x, y - 4, "down", fg, size=7, width=2.6)
        chevron(c, x, y + 3, "down", fg, size=7, width=2.6)
    elif name == "shift":
        c.poly([(x, y - 9), (x + 9, y + 1), (x + 3.5, y + 1), (x + 3.5, y + 8),
                (x - 3.5, y + 8), (x - 3.5, y + 1), (x - 9, y + 1)],
               fill=(120, 160, 235), outline=(190, 210, 250), width=1.2)
    elif name == "alpha":
        c.text(x, y + 0.5, "ALPHA", "cond-bold", 13, (255, 255, 255))
    elif name == "variable":
        c.line([(x - 4, y), (x - 11, y)], fg, 1.8)
        c.line([(x - 8, y - 3), (x - 11, y), (x - 8, y + 3)], fg, 1.8)
        c.text(x + 4.5, y - 0.5, "x", "serif-i", 19, fg)
        c.line([(x - 3, y - 8), (x + 11, y - 8), (x + 11, y + 8), (x - 3, y + 8)], fg, 1.6)
    elif name == "catalog":
        c.poly([(x, y - 5), (x - 4.5, y - 7), (x - 11, y - 7), (x - 11, y + 6), (x - 4.5, y + 6),
                (x, y + 8), (x + 4.5, y + 6), (x + 11, y + 6), (x + 11, y - 7),
                (x + 4.5, y - 7), (x, y - 5), (x, y + 8)], outline=fg, width=1.7)
    elif name == "tools":
        for dx in (-7.5, 0, 7.5):
            c.oval(x + dx - 3, y - 3, x + dx + 3, y + 3, outline=fg, width=1.6)
    elif name == "xtheta":
        c.text(x, y - 5, "x", "serif-i", 19, fg)
        c.text(x, y + 8, "θ.T.Y", "cond-demi", 10, fg)
    elif name == "frac":
        c.rect(x - 8, y - 9, x + 8, y - 1.5, outline=fg, width=2.0, r=1.5)
        c.rect(x - 8, y + 1.5, x + 8, y + 9, outline=fg, width=2.0, r=1.5)
        c.line([(x - 8, y), (x + 8, y)], fg, 1.4)
    elif name == "sqrt":
        c.line([(x - 11, y + 1), (x - 8, y - 2), (x - 5, y + 7), (x - 2, y - 8), (x + 10, y - 8)],
               fg, 1.9)
        square(c, x + 3.5, y + 3, 8, fg)
    elif name == "pow":
        square(c, x - 2.5, y + 3.5, 12, fg)
        square(c, x + 7.5, y - 7, 5, fg, hollow=True)
    elif name == "sq":
        square(c, x - 3, y + 3.5, 12, fg)
        c.text(x + 8, y - 5, "2", "next-demi", 12, fg)
    elif name == "exp":
        c.text(x - 3.5, y + 1.5, "e", "serif-i", 22, fg)
        square(c, x + 8, y - 6.5, 6, fg, hollow=False)
    elif name == "comma":
        c.text(x, y + 1, ",", "next-bold", 30, fg)
    elif name == "del":
        c.poly([(x - 14, y), (x - 6.5, y - 8.5), (x + 11, y - 8.5), (x + 11, y + 8.5),
                (x - 6.5, y + 8.5)], fill=fg)
        c.line([(x - 2, y - 3.5), (x + 6, y + 3.5)], (40, 40, 42), 2.2)
        c.line([(x + 6, y - 3.5), (x - 2, y + 3.5)], (40, 40, 42), 2.2)
    elif name == "times":
        c.line([(x - 6, y - 6), (x + 6, y + 6)], fg, 2.6)
        c.line([(x + 6, y - 6), (x - 6, y + 6)], fg, 2.6)
    elif name == "divide":
        c.line([(x - 8, y), (x + 8, y)], fg, 2.6)
        c.oval(x - 2, y - 8.5, x + 2, y - 4.5, fill=fg)
        c.oval(x - 2, y + 4.5, x + 2, y + 8.5, fill=fg)
    elif name == "plus":
        c.line([(x - 8, y), (x + 8, y)], fg, 2.6)
        c.line([(x, y - 8), (x, y + 8)], fg, 2.6)
    elif name == "minus":
        c.line([(x - 8, y), (x + 8, y)], fg, 2.6)
    elif name == "dot":
        c.oval(x - 2.2, y + 5.5, x + 2.2, y + 9.9, fill=fg)
    elif name == "x10":
        c.text(x - 3.5, y + 1.5, "×10", "next-demi", 18, fg)
        square(c, x + 12, y - 8, 5, fg)
    elif name == "format":
        c.text(x, y + 0.5, "FORMAT", "cond-bold", 13, fg)
        c.arc(x, y - 1, 12.5, 205, 335, fg, 1.4)
        c.arc(x, y + 1, 12.5, 25, 155, fg, 1.4)
        c.poly([(x + 11.8, y - 8.5), (x + 7.5, y - 8.5), (x + 11.4, y - 4.5)], fill=fg)
        c.poly([(x - 11.8, y + 8.5), (x - 7.5, y + 8.5), (x - 11.4, y + 4.5)], fill=fg)


# ---- key sprites ----------------------------------------------------------

def draw_key(c, code, pressed=False):
    """Draw one key onto Canvas c: shadow, cap and face."""
    _code, x, y, r, style, icon = KEY_BY_CODE[code]
    top, bottom, edge = style
    if code in (16, 26):
        return
    k = c.k
    pad = 8
    size = int((2 * r + 2 * pad) * k)
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    local = Canvas(layer, k, origin=(x - r - pad, y - r - pad))
    cap = Image.new("L", (size, size), 0)
    capd = ImageDraw.Draw(cap)
    b = local.box(x - r, y - r, x + r, y + r)
    capd.ellipse(b, fill=255)
    off = (0, 0 if pressed else int(1.6 * k))
    layer = blur_shadow(layer, cap, off, 1.6 * k, 0.55 if not pressed else 0.25)
    local.im = layer
    local.d = ImageDraw.Draw(layer, "RGBA")
    # Cap: vertical gradient inside an edge-coloured disc.
    fill = (bottom, top) if pressed else (top, bottom)
    body = gradient((size, size), fill[0], fill[1])
    layer.paste(body, (0, 0), cap)
    ring = Image.new("L", (size, size), 0)
    ImageDraw.Draw(ring).ellipse(b, outline=255, width=max(1, round(0.9 * k)))
    layer.paste(Image.new("RGB", (size, size), edge), (0, 0), ring)
    # Soft highlight on the upper rim of the cap.
    if not pressed:
        hl = Image.new("L", (size, size), 0)
        hd = ImageDraw.Draw(hl)
        inset = 1.4 * k
        hd.arc([b[0] + inset, b[1] + inset, b[2] - inset, b[3] - inset], 200, 340,
               fill=70 if style is not LIGHT else 160, width=max(1, round(1.2 * k)))
        layer.paste(Image.new("RGB", (size, size), (255, 255, 255)), (0, 0), hl)
    local.d = ImageDraw.Draw(layer, "RGBA")
    local.im = layer
    dy = 0.8 if pressed else 0.0
    draw_icon(local, icon, x, y + dy, r, style)
    return layer, (x - r - pad, y - r - pad)


def key_sprite(code, s, pressed=True, ss=4):
    """RGBA sprite of one key at s display px per unit, and its (x, y) offset in
    design units. The two halves of the pill are drawn as one half-highlight."""
    k = s * ss
    if code in (16, 26):
        x0, y0, x1, y1 = PILL
        mid = (y0 + y1) / 2
        w, h = int((x1 - x0 + 16) * k), int((y1 - y0 + 16) * k)
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        c = Canvas(layer, k, origin=(x0 - 8, y0 - 8))
        yy0, yy1 = (y0, mid) if code == 16 else (mid, y1)
        c.d.rectangle(c.box(x0 + 1, yy0 + 1, x1 - 1, yy1 - 1), fill=(0, 0, 0, 55))
        draw_icon(c, "pgup" if code == 16 else "pgdn", COLS[5], KEY_BY_CODE[code][2], R_SMALL, LIGHT)
        mask = Image.new("L", layer.size, 0)
        md = ImageDraw.Draw(mask)
        md.rounded_rectangle(c.box(x0, y0, x1, y1), radius=19 * k, fill=255)
        layer.putalpha(ImageChops.multiply(layer.getchannel("A"), mask))
        sprite = layer
        origin = (x0 - 8, y0 - 8)
    else:
        sprite, origin = draw_key(Canvas(Image.new("RGBA", (1, 1)), k), code, pressed)
    w = max(1, round(sprite.width / ss))
    h = max(1, round(sprite.height / ss))
    return sprite.resize((w, h), Image.LANCZOS), origin


# ---- the body ---------------------------------------------------------------

def draw_labels(c):
    """Blue (SHIFT) and red (ALPHA) legends and the black function names."""
    f = "cond-bold"

    def blue(x, y, s, size=12.5, anchor="lm", fnt=f, colour=LBL_BLUE):
        c.text(x, y, s, fnt, size, colour, anchor)

    def red(x, y, s):
        c.text(x, y, s, f, 13, LBL_RED, "rm")

    def name(x, y, s):
        c.text(x, y, s, f, 11.5, (64, 64, 67), "mm", spacing=0.3)

    name(COLS[1], 419, "HOME")
    name(COLS[0], 468.5, "SETTINGS")
    c.text(COLS[0], 524, "SHIFT", f, 11.5, LBL_BLUE, "mm", spacing=0.3)
    c.rect(COLS[1] - 17.5, 517.5, COLS[1] - 8, 529.5, outline=LBL_BLUE, width=1.3, r=1)
    c.text(COLS[1] - 12.7, 523.8, "A", f, 11.5, LBL_BLUE, "mm")
    c.text(COLS[1] + 8.5, 524, "-LOCK", f, 11.5, LBL_BLUE, "mm", spacing=0.3)
    name(COLS[2], 524, "VARIABLE")
    name(COLS[4], 524, "CATALOG")
    name(COLS[5], 524, "TOOLS")

    # Row 4 (y 596.7): legends sit 21.7 above the key centre.
    y = Y4 - 21.7
    blue(COLS[0] - 24, y, "→", 15)
    square(c, COLS[1] - 26, y, 5, LBL_BLUE)
    c.rect(COLS[1] - 20, y - 5.5, COLS[1] - 11, y - 0.5, outline=LBL_BLUE, width=1.2)
    c.rect(COLS[1] - 20, y + 0.5, COLS[1] - 11, y + 5.5, outline=LBL_BLUE, width=1.2)
    blue(COLS[2] - 26, y + 1, "√", 14)
    square(c, COLS[2] - 14.5, y - 2, 4, LBL_BLUE)
    square(c, COLS[2] - 8.5, y + 1.5, 6, LBL_BLUE, hollow=True)
    blue(COLS[3] - 29.5, y, "log")
    square(c, COLS[3] - 14, y + 3.5, 4, LBL_BLUE)
    square(c, COLS[3] - 8, y, 6.5, LBL_BLUE, hollow=True)
    blue(COLS[4] - 26, y, "log")
    blue(COLS[5] - 25, y, "ln")
    for i, ch in enumerate("ABCDEF"):
        red(COLS[i] + 21, y, ch)

    # Row 5 (y 644.3).
    y = Y5 - 22.7
    for i, (b, r_) in enumerate(((":", "G"), ("sin", "H"), ("cos", "I"), ("tan", "J"),
                                 ("=", "K"), ("", "L"))):
        if b and len(b) == 1:
            blue(COLS[i] - 23, y, b, 13)
        elif b:
            blue(COLS[i] - 28.5, y, b)
            c.text(COLS[i] - 28.5 + 19.5, y - 4, "-1", f, 8.5, LBL_BLUE, "lm")
        red(COLS[i] + 21, y, r_)

    # Number rows.
    legends = [
        (("π", "M"), ("", "N"), ("i", "O"), ("INS", ""), ("", "")),
        (("[", "P"), ("]", "Q"), ("", "R"), ("", "S"), ("", "T")),
        (("r", "U"), ("θ", "V"), ("", "W"), ("° ’ ”", "X"), ("(−)", "Y")),
        (("", "Z"), ("", ""), ("", "”"), ("Ans", ""), ("≈", "")),
    ]
    for row, (yy, items) in enumerate(zip(NUM_Y, legends)):
        for col, (b, r_) in enumerate(items):
            x = NUM_COLS[col]
            if b:
                fnt = "serif-bi" if b in ("π", "i", "θ") else f
                blue(x - 25, yy - 25, b, 14 if fnt == "serif-bi" else 12.5, fnt=fnt)
            if r_:
                c.text(x + 25, yy - 25, r_, f, 13, LBL_RED, "rm")
    # Hand-drawn legends: the angle sign (8), the space sign (.).
    x, y = NUM_COLS[1] - 24, NUM_Y[0] - 25
    c.line([(x + 9, y + 4), (x, y + 4), (x + 7.5, y - 4.5)], LBL_BLUE, 1.5)
    c.arc(x + 3, y + 4, 6, -50, 0, LBL_BLUE, 1.2)
    x, y = NUM_COLS[1] + 25, NUM_Y[3] - 25
    c.line([(x - 9, y - 2), (x - 9, y + 3), (x, y + 3), (x, y - 2)], LBL_RED, 1.5)
    # Icon legends of the bottom row: select, copy, camera.
    yb = NUM_Y[3] - 25
    x = NUM_COLS[0] - 25
    c.rect(x, yb - 8, x + 14, yb + 6, outline=LBL_BLUE, width=1.2, r=1.5)
    c.poly([(x + 6, yb), (x + 6, yb + 9), (x + 9, yb + 6.5), (x + 12, yb + 9.5), (x + 13.5, yb + 8),
            (x + 10.5, yb + 5), (x + 14, yb + 4)], fill=LBL_BLUE)
    x = NUM_COLS[1] - 25
    c.rect(x, yb - 8, x + 8, yb + 1, fill=LBL_BLUE, r=1)
    c.rect(x + 5, yb - 3, x + 14, yb + 6, fill=LBL_BLUE, outline=(235, 235, 238), width=1, r=1)
    x = NUM_COLS[2] - 25
    c.rect(x, yb - 7, x + 14, yb + 7, outline=LBL_BLUE, width=1.4, r=3)
    c.oval(x + 4, yb - 3, x + 10, yb + 3, outline=LBL_BLUE, width=1.4)
    # OFF pill above AC.
    c.rect(NUM_COLS[4] - 40, 660.5, NUM_COLS[4] - 6.5, 677.5, fill=(18, 78, 190), r=5)
    c.text(NUM_COLS[4] - 23.2, 669.3, "OFF", "cond-bold", 15, (255, 255, 255), "mm", spacing=0.2)


def draw_codes(c):
    """Each key's getkey() code in small grey type below its cap: a developer aid
    (the codes are 10*row + column, manual p. 104). Drawn on the case, so they stay
    put when a key is pressed and keep clear of the icon on the cap."""
    grey = (124, 124, 130)
    for code, x, y, r, _style, _icon in KEYS:
        c.text(x, y + r + 6.5, str(code), "next-med", 8, grey, "mm")


def draw_dpad_plate(c):
    plate = (205, 205, 208)
    edge = (190, 190, 194)
    cx, cy = COLS[3], Y2
    spots = ((COLS[3], Y1), (COLS[2], Y2), (COLS[4], Y2), (COLS[3], 538.3))
    r = 23.5
    for fill, grow in ((edge, 1.0), (plate, 0.0)):
        for x, y in spots:
            c.oval(x - r - grow, y - r - grow, x + r + grow, y + r + grow, fill=fill)
        c.rect(cx - 33 - grow, cy - 6.5 - grow, cx + 33 + grow, cy + 6.5 + grow, fill=fill)
        c.rect(cx - 6.5 - grow, cy - 33 - grow, cx + 6.5 + grow, cy + 33 + grow, fill=fill)
        c.oval(cx - 21 - grow, cy - 21 - grow, cx + 21 + grow, cy + 21 + grow, fill=fill)


def draw_pill(c):
    x0, y0, x1, y1 = PILL
    c.rect(x0 - 0.8, y0 - 0.8, x1 + 0.8, y1 + 0.8, fill=(172, 172, 176), r=20)
    c.rect(x0, y0, x1, y1, fill=(246, 246, 247), r=19.5)
    draw_icon(c, "pgup", COLS[5], 443.3, R_SMALL, LIGHT)
    draw_icon(c, "pgdn", COLS[5], 490.0, R_SMALL, LIGHT)


def _cg50_body(s):
    """The fx-CG50 image skin, scaled to s px per unit (RGBA: corners stay transparent)."""
    global _CG50_IMG
    if _CG50_IMG is None:
        _CG50_IMG = Image.open(_CG50_PNG).convert("RGBA")
    return _CG50_IMG.resize(view_size(s), Image.LANCZOS)


def _cg50_lcd(front, s):
    """Paint the 384x192 drawing into the CG50 glass, keeping its aspect (the glass stands
    for the 384x216 panel, so the drawing fills the width and is centred top-to-bottom)."""
    gx0, gy0, gx1, gy1 = LCD
    w, h = round((gx1 - gx0) * s), round((gy1 - gy0) * s)
    im = Image.new("RGB", (w, h), (14, 15, 18))
    fw, fh = w, round(w * 192 / 384)
    method = Image.NEAREST if fw / 384 >= 2 else Image.BILINEAR
    im.paste(front.resize((fw, fh), method), (0, (h - fh) // 2))
    return im


def render_body(s, ss=4):
    """The whole calculator without the LCD, as an image at s px per unit."""
    if _MODEL == "cg50":
        return _cg50_body(s)
    k = s * ss
    vx0, vy0, vx1, vy1 = VIEW
    size = (round((vx1 - vx0) * k), round((vy1 - vy0) * k))
    bg = (244, 244, 246)
    im = Image.new("RGBA", size, bg + (255,))
    c = Canvas(im, k, origin=(vx0, vy0))

    # Soft shadow of the case on the window.
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(c.box(*BODY), radius=52 * k, fill=255)
    im = blur_shadow(im, mask, (0, int(5 * k)), 7 * k, 0.28)
    c.im = im
    c.d = ImageDraw.Draw(im, "RGBA")

    # Case: grey rim, bright inner edge, light grey face. Corners are rounder at
    # the top than at the bottom, as on the real thing.
    def case(box, top_r, bot_r, fill):
        x0, y0, x1, y1 = c.box(*box)
        up = Image.new("L", size, 0)
        ImageDraw.Draw(up).rounded_rectangle([x0, y0, x1, y1], radius=top_r * k, fill=255,
                                             corners=(True, True, False, False))
        low = Image.new("L", size, 0)
        ImageDraw.Draw(low).rounded_rectangle([x0, y0, x1, y1], radius=bot_r * k, fill=255,
                                              corners=(False, False, True, True))
        m = ImageChops.multiply(up, low)
        im.paste(Image.new("RGB", size, fill), (0, 0), m)
        return m

    rim = gradient(size, (214, 214, 216), (200, 200, 202))
    m = case(BODY, 56, 38, (200, 200, 202))
    im.paste(rim, (0, 0), m)
    inner = (BODY[0] + 8.5, BODY[1] + 8.5, BODY[2] - 8.5, BODY[3] - 8.5)
    case((inner[0] - 1.2, inner[1] - 1.2, inner[2] + 1.2, inner[3] + 1.2), 49, 30, (250, 250, 250))
    case(inner, 48, 29, (225, 225, 226))
    c.d = ImageDraw.Draw(im, "RGBA")

    # Faint sheen across the face, brighter at the top.
    sheen = gradient(size, (232, 232, 233), (222, 222, 223))
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle(c.box(*inner), radius=47 * k, fill=255)
    im.paste(sheen, (0, 0), m)
    c.d = ImageDraw.Draw(im, "RGBA")

    # Black front plate: rounded at the top and bottom, with the logos.
    c.rect(*BEZEL, fill=(34, 34, 34), r=42)
    c.text(248, 145, "GAMIO", "black", 22, (236, 236, 236), "lm", spacing=-0.4)
    c.text(554, 142.5, "GRAPH MATH+ Lycée", "next-demi", 13.5, (236, 236, 236), "rm")
    c.text(554, 157.5, "MODE HACKER", "next-demi", 9.5, (236, 236, 236), "rm", spacing=0.9)
    c.text(554, 389, "CLASSWIZ", "futura", 14, (214, 214, 216), "rm", spacing=5.4)
    c.rect(*LCD_FRAME, fill=(12, 12, 12), r=10)

    # Keys.
    draw_dpad_plate(c)
    draw_pill(c)
    draw_labels(c)
    for code in sorted(KEY_BY_CODE):
        if code in (16, 26):
            continue
        layer, (ox, oy) = draw_key(c, code)
        im.alpha_composite(layer, (round((ox - vx0) * k), round((oy - vy0) * k)))
    draw_codes(c)

    out = im.convert("RGB").resize((round(size[0] / ss), round(size[1] / ss)), Image.LANCZOS)
    return out


def view_size(s):
    return round((VIEW[2] - VIEW[0]) * s), round((VIEW[3] - VIEW[1]) * s)


def to_view(x, y):
    """Design point -> point in the view (before scaling by s)."""
    return x - VIEW[0], y - VIEW[1]


def from_view(px, py, s):
    """Pixel in the rendered body -> design point."""
    return px / s + VIEW[0], py / s + VIEW[1]


# ---- the LCD, with the status bars -------------------------------------------

def lcd_geometry(s):
    """(width, height) in px of the screen at s px per unit, and px per LCD pixel."""
    w, h = round((LCD[2] - LCD[0]) * s), round((LCD[3] - LCD[1]) * s)
    return w, h, w / LCD_PX[0]


@functools.lru_cache(maxsize=8)
def lcd_bars(s, status, speed):
    """(status bar, bottom bar) images of the LCD, drawn at s px per unit."""
    w, h, k = lcd_geometry(s)
    ss = 3
    bars = Image.new("RGB", (w * ss, h * ss), (255, 255, 255))
    c = Canvas(bars, k * ss)         # LCD pixels as units
    white, black = (255, 255, 255), (0, 0, 0)
    c.rect(0, 0, LCD_PX[0], 16, fill=black)
    c.rect(0, 208, LCD_PX[0], 224, fill=black)
    # Status bar: battery, angle mode, number format.
    c.rect(4, 3.5, 10, 12.5, outline=white, width=1, r=1)
    c.rect(5.5, 6, 8.5, 11.5, fill=white)
    c.rect(6.3, 2.3, 7.7, 3.5, fill=white)
    c.text(79, 8.3, "Rad Norm1", "cond-bold", 14, white, "lm")
    c.text(213, 8.3, "Réel", "cond-bold", 14, white, "lm")
    c.rect(177, 4.5, 187, 7, outline=white, width=0.9)
    c.rect(177, 9, 187, 11.5, outline=white, width=0.9)
    # Bottom bar: first/last arrows, a white tab with the state, a speed tab.
    c.rect(0, 208, 21, 224, fill=white)
    arrow_bar(c, 11, 216, True, black, width=1.6)
    c.rect(21, 208, 250, 224, fill=white)
    c.text(135, 216.5, status or "Python", "cond-bold", 14, black, "mm")
    c.text(312, 216.5, "speed %d%%" % speed, "cond-bold", 14, white, "mm")
    arrow_bar(c, 385, 216, False, white, width=1.6)
    bars = bars.resize((w, h), Image.LANCZOS)
    return bars.crop((0, 0, w, round(16 * k))), bars.crop((0, round(208 * k), w, h))


def render_lcd(front, s, status="", speed=100):
    """Screen contents: Python's 384x192 drawing area between a status bar and a
    bottom bar. front is the RGB drawing; status is shown in the bottom bar."""
    if _MODEL == "cg50":
        return _cg50_lcd(front, s)
    w, h, k = lcd_geometry(s)
    im = Image.new("RGB", (w, h), (255, 255, 255))
    dx, dy, dx1, dy1 = DRAW_AREA
    box = (round(dx * k), round(dy * k))
    size = (round(dx1 * k) - box[0], round(dy1 * k) - box[1])
    method = Image.NEAREST if k >= 2 else Image.BOX if k < 1 else Image.BILINEAR
    im.paste(front.resize(size, method), box)
    top, bottom = lcd_bars(s, status, speed)
    im.paste(top, (0, 0))
    im.paste(bottom, (0, round(208 * k)))
    return im


if __name__ == "__main__":
    # python3 emulator/skin.py out.png [scale] [cg100|cg50]
    scale = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
    if len(sys.argv) > 3:
        set_model(sys.argv[3])
    body = render_body(scale).convert("RGBA")
    demo = Image.new("RGB", (384, 192), (255, 255, 255))
    ImageDraw.Draw(demo).ellipse([40, 20, 344, 172], outline=(0, 0, 0), width=3)
    lcd = render_lcd(demo, scale, "running demo").convert("RGBA")
    body.alpha_composite(lcd, (round((LCD[0] - VIEW[0]) * scale), round((LCD[1] - VIEW[1]) * scale)))
    body.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "skin-preview.png")
