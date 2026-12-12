# gfw: a small view framework for casioplot programs on the CASIO GRAPH MATH+.
#
# A view has enter(), update(inp) and draw(). App keeps a stack of views,
# gives the keys to the top one and lets it draw. A view redraws only when
# its "dirty" flag is set, because every pixel costs time on the calculator.
# This file is the core; gfwviews.py (text reader, event card) and
# gfwmenu.py (titled menu) have ready-made views built on it.
from casioplot import *

# getkey() codes: 10 * row + column on the keypad.
K_UP, K_DOWN, K_LEFT, K_RIGHT = 14, 34, 23, 25
K_OK, K_EXE, K_BACK, K_DEL, K_HOME = 24, 95, 22, 64, 12
DIGITS = {91: 0, 81: 1, 82: 2, 83: 3, 71: 4, 72: 5, 73: 6, 61: 7, 62: 8, 63: 9}

# Key repeat. There is no clock, so it counts passes of the main loop.
# Tune these three on the calculator.
REPEAT_DELAY = 60   # passes a key stays down before it starts to repeat
REPEAT_EVERY = 12   # passes between two repeats
IDLE_SPIN = 100     # empty iterations per pass, to even out its length

BLACK, WHITE, DIM = (0, 0, 0), (255, 255, 255), (120, 120, 120)
ACCENT, RED, GREEN, AMBER = (20, 90, 200), (190, 0, 0), (0, 130, 0), (200, 120, 0)

W, H = 384, 192
BODY_Y, BODY_END = 28, 175   # rows left to a view, between header and legend
CHARS = 46                   # small characters that fit across the body


def wrap_text(text, width):
    """Split text into lines of at most width characters; '\\n' ends a line."""
    lines = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split(" "):
            if not cur:
                cur = word[:width]
            elif len(cur) + 1 + len(word) <= width:
                cur += " " + word
            else:
                lines.append(cur)
                cur = word[:width]
        lines.append(cur)
    return lines


def text(x, y, s, color=BLACK, size="small"):
    draw_string(x, y, s, color, size)


def text_r(x, y, s, color=BLACK):
    """Small text that ends at x."""
    draw_string(x - 8 * len(s), y, s, color, "small")


def hline(x, y, n, color=BLACK):
    for i in range(x, x + n):
        set_pixel(i, y, color)


def vline(x, y, n, color=BLACK):
    for i in range(y, y + n):
        set_pixel(x, i, color)


def line(x0, y0, x1, y1, color=BLACK, step=1):
    """Straight line; step 2 or more makes it dotted (and cheaper)."""
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(0, n + 1, step):
        set_pixel(x0 + (x1 - x0) * i // n, y0 + (y1 - y0) * i // n, color)


def box(x, y, w, h, color=BLACK):
    hline(x, y, w, color)
    hline(x, y + h - 1, w, color)
    vline(x, y, h, color)
    vline(x + w - 1, y, h, color)


def fill(x, y, w, h, color=BLACK):
    """Filled rectangle. Keep it small: it sets w * h pixels."""
    for j in range(y, y + h):
        hline(x, j, w, color)


def bar(x, y, w, h, part, whole, color=ACCENT):
    """Outlined gauge filled to part / whole."""
    box(x, y, w, h, DIM)
    fill(x + 1, y + 1, (w - 2) * max(0, min(part, whole)) // max(1, whole), h - 2, color)


def icon(x, y, rows, color=BLACK):
    """8-pixel-wide bitmap: one number per row, bit 7 is the left pixel."""
    for j in range(len(rows)):
        for i in range(8):
            if rows[j] & (128 >> i):
                set_pixel(x + i, y + j, color)


def scrollbar(x, y, h, first, shown, total):
    """Thin track with a thumb, drawn only when there is more than fits."""
    if total > shown:
        vline(x, y, h, DIM)
        t = max(8, h * shown // total)
        fill(x - 1, y + (h - t) * first // (total - shown), 3, t, BLACK)


class Input:
    """Turns getkey(), which reports the key held now, into key presses."""

    def __init__(self):
        self.curr = getkey() or 0   # the key that started the program
        self.prev = self.curr
        self.ticks = 0
        self.rep = 0

    def poll(self):
        self.prev = self.curr
        self.curr = getkey() or 0
        self.rep = 0
        if self.curr and self.curr == self.prev:
            self.ticks += 1
            n = self.ticks - REPEAT_DELAY
            if n >= 0 and n % REPEAT_EVERY == 0:
                self.rep = self.curr
        else:
            self.ticks = 0

    def hold_off(self):
        """No repeat for the key held now (used when the screen changes)."""
        self.ticks = -REPEAT_DELAY * 1000

    def pressed(self, code, repeat=False):
        """True on a new press of code; with repeat, also while it is held."""
        return (self.curr == code and self.prev != code) or (repeat and self.rep == code)

    def ok(self):
        return self.pressed(K_OK) or self.pressed(K_EXE)

    def back(self):
        return self.pressed(K_BACK) or self.pressed(K_DEL)

    def arrow(self):
        """The arrow key pressed or repeating, else 0."""
        for k in (K_UP, K_DOWN, K_LEFT, K_RIGHT):
            if self.pressed(k, True):
                return k
        return 0

    def digit(self):
        """The digit key newly pressed, else -1."""
        return DIGITS.get(self.curr, -1) if self.curr != self.prev else -1


class View:
    """Base view. Subclasses write update(inp) and paint()."""
    legend = ""       # key hints shown at the bottom
    on_done = None    # called after the view has closed

    def __init__(self, app):
        self.app = app
        self.dirty = True

    def enter(self):
        """The view has become the top of the stack."""
        self.dirty = True

    def hint(self):
        return self.legend

    def update(self, inp):
        pass

    def paint(self):
        pass

    def draw(self):
        if self.dirty:
            self.app.frame(self.hint())
            self.paint()
            show_screen()
            self.dirty = False

    def close(self):
        self.app.close(self)
        if self.on_done:
            self.on_done()


class ListView(View):
    """Scrolling list with a cursor. Subclasses write count() and draw_row()."""
    legend = "Up/Down:Move  OK:Select  DEL:Back"
    top_y, row_h, rows, bar_x = BODY_Y + 2, 16, 9, W - 4

    def __init__(self, app):
        View.__init__(self, app)
        self.cursor = 0
        self.scroll = 0

    def count(self):
        return 0

    def draw_row(self, i, y, selected):
        pass

    def move(self, step):
        n = self.count()
        if n:
            self.cursor = (self.cursor + step) % n
            self.scroll = max(self.cursor - self.rows + 1, min(self.scroll, self.cursor))
            self.dirty = True

    def update_list(self, inp):
        """Handle Up and Down. Returns True if the key was used."""
        step = 1 if inp.pressed(K_DOWN, True) else -1 if inp.pressed(K_UP, True) else 0
        if step:
            self.move(step)
        return step != 0

    def draw_list(self):
        n = self.count()
        for i in range(self.scroll, min(n, self.scroll + self.rows)):
            self.draw_row(i, self.top_y + (i - self.scroll) * self.row_h, i == self.cursor)
        scrollbar(self.bar_x, self.top_y, self.rows * self.row_h, self.scroll, self.rows, n)


class App:
    """The view stack and the main loop."""

    def __init__(self):
        self.stack = []
        self.inp = Input()
        self.header = None    # function that draws the status rows, if any
        self.running = True

    def push(self, view):
        self.stack.append(view)
        self.inp.hold_off()
        view.enter()

    def close(self, view):
        """Take view off the stack, wherever it is in it."""
        if view in self.stack:
            self.stack.remove(view)
        self.inp.hold_off()
        if self.stack:
            self.stack[-1].enter()

    def reset(self, view):
        """Drop every view and start again from view."""
        self.stack = []
        self.push(view)

    def frame(self, legend=""):
        """Start a redraw: clear, then draw header, rules and key legend."""
        clear_screen()
        if self.header:
            self.header()
            hline(0, BODY_Y - 2, W, DIM)
        hline(0, BODY_END + 1, W, DIM)
        text(4, BODY_END + 5, legend, DIM)

    def run(self):
        while self.running and self.stack:
            self.inp.poll()
            self.stack[-1].update(self.inp)
            if self.stack:
                self.stack[-1].draw()   # the top may have changed: draw the new one
            for _ in range(IDLE_SPIN):
                pass
