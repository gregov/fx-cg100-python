# turtle for the GRAPH MATH+ emulator. Runs inside MicroPython 1.9.4.
#
# A reimplementation of the calculator's proprietary `turtle` module (software
# manual, "turtle Module"). It is NOT the PC Python turtle: the coordinates are
# fixed, the function set is the manual's, and drawing goes to the same
# off-screen buffer as casioplot, shown by show_screen() and when the script
# ends.
#
# The drawing area is 384 x 192. Turtle coordinates have their origin at the
# centre, x from -192 to 191 and y from -95 to 96, with y pointing up. A point
# maps to the casioplot buffer (origin top-left, y down) by
#     sx = round(x) + 192,  sy = 96 - round(y).
#
# The live turtle cursor (the arrow or turtle icon) is not drawn; the emulator
# shows only the path, which is exact. showturtle()/hideturtle() still track
# visibility for isvisible(). See emulator/README.md, "Known differences".

import math
import casioplot

_W = 384
_H = 192

# Keyword colours as (r, g, b), 0-255. The manual gives them as 0-1 floats
# (red [1,0,0], orange [1,0.65,0], purple [0.66,0,0.66], ...); these are those
# rounded to 0-255. The screen shows an approximation of the colour anyway.
_COLOURS = {
    "black": (0, 0, 0),
    "blue": (0, 0, 255),
    "green": (0, 255, 0),
    "red": (255, 0, 0),
    "cyan": (0, 255, 255),
    "yellow": (255, 255, 0),
    "magenta": (255, 0, 255),
    "white": (255, 255, 255),
    "orange": (255, 166, 0),
    "purple": (168, 0, 168),
    "brown": (165, 42, 42),
    "pink": (255, 192, 203),
    "grey": (128, 128, 128),
}

# Speed keywords -> number, per the manual.
_SPEEDS = {"fastest": 0, "fast": 10, "normal": 6, "slow": 3, "slowest": 1}


class _State:
    def __init__(self):
        self.reset()

    def reset(self):
        self.x = 0.0
        self.y = 0.0
        self.heading = 0.0        # degrees, east = 0, counterclockwise
        self.colour = (0, 0, 0)   # current pen colour, 0-255
        self.colour_name = "black"
        self.down = True
        self.width = 1.0
        self.speed = 5
        self.visible = True
        self.shape = "classic"


_t = _State()


def _screen(x, y):
    return int(round(x)) + 192, 96 - int(round(y))


def _disc(cx, cy, r, colour):
    # A filled disc of radius r (in pixels) centred on (cx, cy), to give the
    # pen its width. r == 0 draws a single pixel.
    if r <= 0:
        casioplot.set_pixel(cx, cy, colour)
        return
    rr = r * r
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            if dx * dx + dy * dy <= rr:
                casioplot.set_pixel(cx + dx, cy + dy, colour)


def _line(x0, y0, x1, y1):
    # Bresenham between two turtle points, drawn in the current colour and
    # width. Both ends are mapped to the screen first.
    sx0, sy0 = _screen(x0, y0)
    sx1, sy1 = _screen(x1, y1)
    r = int(round(_t.width / 2.0))
    colour = _t.colour
    dx = abs(sx1 - sx0)
    dy = -abs(sy1 - sy0)
    sx = 1 if sx0 < sx1 else -1
    sy = 1 if sy0 < sy1 else -1
    err = dx + dy
    while True:
        _disc(sx0, sy0, r, colour)
        if sx0 == sx1 and sy0 == sy1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            sx0 += sx
        if e2 <= dx:
            err += dx
            sy0 += sy


def _move_to(x, y):
    if _t.down:
        _line(_t.x, _t.y, x, y)
    _t.x = x
    _t.y = y


# --- Pen -----------------------------------------------------------------

def pendown():
    _t.down = True


def penup():
    _t.down = False


def isdown():
    return _t.down


def pencolor(*args):
    if not args:
        if _t.colour_name is not None:
            return _t.colour_name
        return [_t.colour[0] / 255.0, _t.colour[1] / 255.0, _t.colour[2] / 255.0]
    c = args[0]
    if isinstance(c, str):
        key = c.lower()
        if key not in _COLOURS:
            raise ValueError("unknown colour '%s'" % c)
        _t.colour = _COLOURS[key]
        _t.colour_name = key
        return None
    if isinstance(c, (list, tuple)) and len(c) == 3:
        rgb = []
        for v in c:
            if v < 0 or v > 1:
                raise ValueError("colour component %r is outside 0..1" % v)
            rgb.append(int(round(v * 255)))
        _t.colour = (rgb[0], rgb[1], rgb[2])
        _t.colour_name = None
        return None
    raise TypeError("pencolor: a colour name or an [r, g, b] list, 0..1")


def pensize(*args):
    if not args:
        return _t.width
    w = args[0]
    if w < 0 or w > 5:
        raise ValueError("pensize must be 0..5")
    _t.width = w
    return None


width = pensize


# --- Direction and movement ----------------------------------------------

def right(a):
    _t.heading = (_t.heading - a) % 360


def left(a):
    _t.heading = (_t.heading + a) % 360


def setheading(a):
    _t.heading = a % 360


def forward(n):
    rad = math.radians(_t.heading)
    _move_to(_t.x + n * math.cos(rad), _t.y + n * math.sin(rad))


def backward(n):
    forward(-n)


def goto(x, y):
    _move_to(x, y)


setposition = goto


def setx(x):
    _move_to(x, _t.y)


def sety(y):
    _move_to(_t.x, y)


def home():
    _move_to(0.0, 0.0)
    _t.heading = 0.0


# --- Arcs and text -------------------------------------------------------

def circle(radius, extent=360):
    # An arc of `extent` degrees, counterclockwise, starting at the current
    # position. The centre is `radius` to the left of the heading (standard
    # turtle). Drawn as short straight segments.
    steps = max(1, int(abs(extent) / 5) + 1)
    cx = _t.x + radius * math.cos(math.radians(_t.heading + 90))
    cy = _t.y + radius * math.sin(math.radians(_t.heading + 90))
    start = math.atan2(_t.y - cy, _t.x - cx)
    sign = 1 if radius >= 0 else -1
    for i in range(1, steps + 1):
        ang = start + sign * math.radians(extent) * i / steps
        _move_to(cx + abs(radius) * math.cos(ang), cy + abs(radius) * math.sin(ang))
    _t.heading = (_t.heading + sign * extent) % 360


def write(text):
    sx, sy = _screen(_t.x, _t.y)
    casioplot.draw_string(sx, sy, str(text), _t.colour)


# --- Shape, speed, visibility --------------------------------------------

def shape(*args):
    if not args:
        return _t.shape
    name = args[0]
    if name not in ("classic", "turtle"):
        raise ValueError("shape must be 'classic' or 'turtle'")
    _t.shape = name
    return None


def speed(*args):
    if not args:
        return _t.speed
    s = args[0]
    if isinstance(s, str):
        if s not in _SPEEDS:
            raise ValueError("unknown speed '%s'" % s)
        _t.speed = _SPEEDS[s]
    else:
        _t.speed = s if 0 <= s <= 10 else 0
    return None


def showturtle():
    _t.visible = True


def hideturtle():
    _t.visible = False


def isvisible():
    return _t.visible


# --- Status queries ------------------------------------------------------

def xcor():
    return _t.x


def ycor():
    return _t.y


def position():
    return (_t.x, _t.y)


def distance(x, y):
    return math.sqrt((x - _t.x) ** 2 + (y - _t.y) ** 2)


def towards(x, y):
    dx = x - _t.x
    dy = y - _t.y
    if dx == 0 and dy == 0:
        return 0.0
    return math.degrees(math.atan2(dy, dx)) % 360


def heading():
    return _t.heading


# --- Reset ---------------------------------------------------------------

def reset():
    _t.reset()
    casioplot.clear_screen()


def clear():
    casioplot.clear_screen()
