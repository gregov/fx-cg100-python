# matplotlib.pyplot for the GRAPH MATH+ emulator. Runs inside MicroPython
# 1.9.4. A reimplementation of the calculator's proprietary matplotlib.pyplot
# module (software manual, "matplotlib.pyplot Module"), NOT PC matplotlib.
#
# Drawing calls (plot, scatter, bar, hist, arrow, text) are stored, then drawn
# on the casioplot buffer by show(), which maps the data to the 384 x 192 area
# using the current axis range. show() then clears the stored drawing and
# resets the axis, grid and automatic colour, as the manual states.
#
# Markers are always '+'. The axis and text are always black. Only the
# functions below exist; anything else of PC matplotlib is absent, as on the
# device.

import casioplot

_W = 384
_H = 192

# Plot area inside the screen: room on the left and bottom for value labels.
_L = 26
_R = _W - 4
_T = 4
_B = _H - 12

_BLACK = (0, 0, 0)
_GREY = (128, 128, 128)

# Colour keywords and one-letter abbreviations, per the manual.
_COLOURS = {
    "b": (0, 0, 255), "blue": (0, 0, 255),
    "r": (255, 0, 0), "red": (255, 0, 0),
    "g": (0, 255, 0), "green": (0, 255, 0),
    "m": (255, 0, 255), "magenta": (255, 0, 255),
    "k": (0, 0, 0), "black": (0, 0, 0),
    "c": (0, 255, 255), "cyan": (0, 255, 255),
    "y": (255, 255, 0), "yellow": (255, 255, 0),
    "w": (255, 255, 255), "white": (255, 255, 255),
    "grey": (128, 128, 128),
    "orange": (255, 166, 0),
    "purple": (168, 0, 168),
    "brown": (165, 42, 42),
    "pink": (255, 192, 203),
}

# The automatic colour sequence applied when a colour argument is omitted.
_AUTO = ["b", "r", "g", "m", "k", "c", "y"]

_DEFAULT_AXIS = [0.0, 1.0, 0.0, 1.0]


class _Fig:
    def __init__(self):
        self.reset()

    def reset(self):
        self.ops = []                      # stored drawing operations
        self.axis = list(_DEFAULT_AXIS)    # [xmin, xmax, ymin, ymax]
        self.axis_user = False             # user called axis([...])
        self.axis_visible = True
        self.grid = False
        self.grid_colour = _GREY
        self.colour_idx = 0
        self._bounds = None                # running data bounds for the auto axis


_f = _Fig()


def _next_colour():
    c = _COLOURS[_AUTO[_f.colour_idx % len(_AUTO)]]
    _f.colour_idx += 1
    return c


def _resolve_colour(c):
    # A colour argument: a keyword/abbreviation or an [r, g, b] list 0-1. An
    # unknown string (e.g. a PC marker style) is ignored -> automatic colour.
    if c is None:
        return _next_colour()
    if isinstance(c, str):
        key = c.lower()
        if key in _COLOURS:
            return _COLOURS[key]
        return _next_colour()
    if isinstance(c, (list, tuple)) and len(c) == 3:
        return (int(round(c[0] * 255)), int(round(c[1] * 255)), int(round(c[2] * 255)))
    return _next_colour()


def _aslist(v):
    return list(v) if isinstance(v, (list, tuple)) else [v]


# --- Coordinate mapping (filled in by show()) ----------------------------

def _mapper():
    xmin, xmax, ymin, ymax = _f.axis
    if xmax == xmin:
        xmax = xmin + 1
    if ymax == ymin:
        ymax = ymin + 1
    sx = (_R - _L) / (xmax - xmin)
    sy = (_B - _T) / (ymax - ymin)

    def to_px(x, y):
        return (int(round(_L + (x - xmin) * sx)),
                int(round(_B - (y - ymin) * sy)))
    return to_px


def _line_px(x0, y0, x1, y1, colour):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    ex = 1 if x0 < x1 else -1
    ey = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        casioplot.set_pixel(x0, y0, colour)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += ex
        if e2 <= dx:
            err += dx
            y0 += ey


def _plus(px, py, colour):
    for d in range(-2, 3):
        casioplot.set_pixel(px + d, py, colour)
        casioplot.set_pixel(px, py + d, colour)


# --- Auto axis -----------------------------------------------------------

def _grow_bounds(xs, ys):
    # Expand the automatic axis to include these data points.
    if _f.axis_user or not xs:
        return
    b = getattr(_f, "_bounds", None)
    if b is None:
        b = [min(xs), max(xs), min(ys), max(ys)]
    else:
        b = [min(b[0], min(xs)), max(b[1], max(xs)),
             min(b[2], min(ys)), max(b[3], max(ys))]
    _f._bounds = b
    xmin, xmax, ymin, ymax = b
    if xmax == xmin:
        xmin -= 1
        xmax += 1
    if ymax == ymin:
        ymin -= 1
        ymax += 1
    padx = (xmax - xmin) * 0.05
    pady = (ymax - ymin) * 0.05
    _f.axis = [xmin - padx, xmax + padx, ymin - pady, ymax + pady]


# --- Public functions ----------------------------------------------------

def plot(*args):
    # plot(x, y[, color]) one point, or plot([listx,] listy[, color]) a line.
    colour = None
    a = list(args)
    if a and isinstance(a[-1], str):
        colour = a.pop()
    if len(a) == 1:
        ys = _aslist(a[0])
        xs = list(range(len(ys)))
    elif len(a) == 2 and isinstance(a[0], (list, tuple)) and isinstance(a[1], (list, tuple)):
        xs = list(a[0])
        ys = list(a[1])
        if len(xs) != len(ys):
            raise ValueError("plot: x and y must be the same length")
    elif len(a) == 2:
        xs = [a[0]]
        ys = [a[1]]
    else:
        raise TypeError("plot: bad arguments")
    rgb = _resolve_colour(colour)
    _f.ops.append(("line", xs, ys, rgb))
    _grow_bounds(xs, ys)


def scatter(x, y):
    xs = _aslist(x)
    ys = _aslist(y)
    if len(xs) != len(ys):
        raise ValueError("scatter: x and y must be the same length")
    _f.ops.append(("marker", xs, ys, _next_colour()))
    _grow_bounds(xs, ys)


def bar(x, y, width=0.8):
    xs = _aslist(x)
    ys = _aslist(y)
    if len(xs) != len(ys):
        raise ValueError("bar: x and y must be the same length")
    rgb = _next_colour()
    _f.ops.append(("bar", xs, ys, width, rgb))
    bx = []
    for v in xs:
        bx.append(v - width / 2.0)
        bx.append(v + width / 2.0)
    _grow_bounds(bx, ys + [0.0])


def hist(x, bins=10):
    xs = _aslist(x)
    if not xs:
        return
    if isinstance(bins, (list, tuple)):
        edges = sorted(bins)
    else:
        lo = min(xs)
        hi = max(xs)
        if hi == lo:
            hi = lo + 1
        step = (hi - lo) / bins
        edges = [lo + i * step for i in range(bins + 1)]
    counts = [0] * (len(edges) - 1)
    top = max(xs)
    for v in xs:
        placed = False
        for i in range(len(edges) - 1):
            if v == top and i == len(edges) - 2:
                counts[i] += 1
                placed = True
                break
            if edges[i] <= v < edges[i + 1]:
                counts[i] += 1
                placed = True
                break
        if not placed and v >= edges[-1]:
            counts[-1] += 1
    rgb = _next_colour()
    for i in range(len(counts)):
        _f.ops.append(("rect", edges[i], edges[i + 1], counts[i], rgb))
    _grow_bounds(list(edges), counts + [0.0])


def arrow(x, y, dx, dy, edgecolor="k", facecolor="b", head_width=0.003,
          head_length=None):
    if head_length is None:
        head_length = head_width * 1.5
    _f.ops.append(("arrow", x, y, dx, dy, _resolve_colour(edgecolor)))


def text(x, y, s):
    _f.ops.append(("text", x, y, str(s)))


def axis(*args):
    if not args:
        return list(_f.axis)
    a = args[0]
    if isinstance(a, str):
        if a == "off":
            _f.axis_visible = False
        elif a == "on":
            _f.axis_visible = True
        elif a == "auto":
            _f.axis_user = False
        else:
            raise ValueError("axis: 'on', 'off' or 'auto'")
        return None
    if isinstance(a, (list, tuple)) and len(a) == 4:
        _f.axis = [float(a[0]), float(a[1]), float(a[2]), float(a[3])]
        _f.axis_user = True
        return None
    raise TypeError("axis: [xmin, xmax, ymin, ymax], or 'on'/'off'/'auto'")


def grid(*args, **kwargs):
    colour = kwargs.get("color")
    on = None
    if args:
        a = args[0]
        if isinstance(a, bool):
            on = a
        elif a in ("on", "True", "true"):
            on = True
        elif a in ("off", "False", "false"):
            on = False
        elif isinstance(a, str):
            colour = a            # grid(color)
            on = True
    if colour is not None:
        _f.grid_colour = _COLOURS.get(str(colour).lower(), _GREY)
        if on is None:
            on = True
    if on is None:
        on = not _f.grid           # toggle
    _f.grid = on


# --- Rendering -----------------------------------------------------------

def _draw_axes(to_px):
    xmin, xmax, ymin, ymax = _f.axis
    # The plot frame.
    _line_px(_L, _T, _R, _T, _BLACK)
    _line_px(_L, _B, _R, _B, _BLACK)
    _line_px(_L, _T, _L, _B, _BLACK)
    _line_px(_R, _T, _R, _B, _BLACK)
    # Axis lines through the origin, when it is in range.
    if xmin <= 0 <= xmax:
        px, _ = to_px(0, ymin)
        _line_px(px, _T, px, _B, _BLACK)
    if ymin <= 0 <= ymax:
        _, py = to_px(xmin, 0)
        _line_px(_L, py, _R, py, _BLACK)
    # Corner value labels (small).
    casioplot.draw_string(0, _B - 4, _fmt(ymin), _BLACK, "small")
    casioplot.draw_string(0, _T, _fmt(ymax), _BLACK, "small")
    casioplot.draw_string(_L, _B + 2, _fmt(xmin), _BLACK, "small")
    casioplot.draw_string(_R - 24, _B + 2, _fmt(xmax), _BLACK, "small")


def _fmt(v):
    if v == int(v):
        return str(int(v))
    return "%.2g" % v


def _draw_grid(to_px):
    xmin, xmax, ymin, ymax = _f.axis
    for i in range(1, 4):
        x = xmin + (xmax - xmin) * i / 4.0
        px, _ = to_px(x, ymin)
        _line_px(px, _T, px, _B, _f.grid_colour)
        y = ymin + (ymax - ymin) * i / 4.0
        _, py = to_px(xmin, y)
        _line_px(_L, py, _R, py, _f.grid_colour)


def show():
    casioplot.clear_screen()
    to_px = _mapper()
    if _f.axis_visible and _f.grid:
        _draw_grid(to_px)
    for op in _f.ops:
        kind = op[0]
        if kind == "line":
            _, xs, ys, rgb = op
            pts = [to_px(xs[i], ys[i]) for i in range(len(xs))]
            if len(pts) == 1:
                _plus(pts[0][0], pts[0][1], rgb)
            else:
                for i in range(len(pts) - 1):
                    _line_px(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], rgb)
        elif kind == "marker":
            _, xs, ys, rgb = op
            for i in range(len(xs)):
                px, py = to_px(xs[i], ys[i])
                _plus(px, py, rgb)
        elif kind == "bar":
            _, xs, ys, width, rgb = op
            _, base = to_px(0, 0)
            base = min(max(base, _T), _B)
            for i in range(len(xs)):
                x0, _u = to_px(xs[i] - width / 2.0, 0)
                x1, _u = to_px(xs[i] + width / 2.0, 0)
                _, ytop = to_px(0, ys[i])
                for px in range(min(x0, x1), max(x0, x1) + 1):
                    _line_px(px, base, px, ytop, rgb)
        elif kind == "rect":
            _, lo, hi, count, rgb = op
            x0, _u = to_px(lo, 0)
            x1, _u = to_px(hi, 0)
            _, base = to_px(0, 0)
            base = min(max(base, _T), _B)
            _, ytop = to_px(0, count)
            for px in range(min(x0, x1), max(x0, x1) + 1):
                _line_px(px, base, px, ytop, rgb)
        elif kind == "arrow":
            _, x, y, dx, dy, rgb = op
            px0, py0 = to_px(x, y)
            px1, py1 = to_px(x + dx, y + dy)
            _line_px(px0, py0, px1, py1, rgb)
        elif kind == "text":
            _, x, y, s = op
            px, py = to_px(x, y)
            casioplot.draw_string(px, py, s, _BLACK)
    if _f.axis_visible:
        _draw_axes(to_px)
    casioplot.show_screen()
    _f.reset()
