# gfwviews: ready-made views for gfw. A scrolling text reader and an event
# card with choices.
from gfw import (ACCENT, BODY_END, BODY_Y, box, CHARS, hline, K_DOWN, K_LEFT,
                 K_RIGHT, K_UP, scrollbar, text, View, W, wrap_text)


class TextPager(View):
    """Scrolling reader for a long text."""
    rows = 10

    def __init__(self, app, title, body, on_done=None):
        View.__init__(self, app)
        self.title, self.on_done = title, on_done
        self.lines = wrap_text(body, CHARS)
        self.top = 0

    def hint(self):
        if len(self.lines) <= self.rows:
            return "OK:Continue"
        return "Up/Down:Scroll  OK:Next page  DEL:Close"

    def update(self, inp):
        last = max(0, len(self.lines) - self.rows)
        if inp.pressed(K_DOWN, True) and self.top < last:
            self.top += 1
        elif inp.pressed(K_UP, True) and self.top > 0:
            self.top -= 1
        elif inp.ok() and self.top < last:
            self.top = min(last, self.top + self.rows - 1)
        elif inp.ok() or inp.back():
            return self.close()
        else:
            return
        self.dirty = True

    def paint(self):
        text(8, BODY_Y + 3, self.title, ACCENT, "medium")
        for i in range(self.top, min(len(self.lines), self.top + self.rows)):
            text(8, BODY_Y + 25 + 12 * (i - self.top), self.lines[i])
        scrollbar(W - 4, BODY_Y + 25, 12 * self.rows, self.top, self.rows, len(self.lines))


class Card(View):
    """Event card: coloured title, wrapped text, then choices.

    choices is a list of (label, value). on_select(value) gets the pick, or
    None when the card has no choices or is cancelled. It may return None to
    close the card, a text to show as the result, or (text, choices) to play
    another round on the same card."""

    def __init__(self, app, title, body, choices=None, on_select=None,
                 color=ACCENT, on_done=None, cancel=False):
        View.__init__(self, app)
        self.title, self.color, self.cancel = title, color, cancel
        self.on_select, self.on_done = on_select, on_done
        self.show(body, choices)

    def show(self, body, choices):
        self.lines = wrap_text(body, CHARS - 2)
        self.choices = choices or []
        self.rows = (116 - 13 * len(self.choices)) // 12   # text lines that fit
        self.idx, self.top, self.dirty = 0, 0, True

    def hint(self):
        s = "Up/Down:Choose  OK:Select" if self.choices else "OK:Continue"
        return s + ("  </>:More text" if len(self.lines) > self.rows else "")

    def update(self, inp):
        n = len(self.choices)
        if n and inp.pressed(K_UP, True):
            self.idx = (self.idx - 1) % n
        elif n and inp.pressed(K_DOWN, True):
            self.idx = (self.idx + 1) % n
        elif inp.pressed(K_RIGHT, True) and self.top + self.rows < len(self.lines):
            self.top += self.rows - 1
        elif inp.pressed(K_LEFT, True) and self.top:
            self.top = max(0, self.top - self.rows + 1)
        elif inp.ok():
            return self.pick(self.choices[self.idx][1] if n else None)
        elif inp.back() and (self.cancel or not n):
            return self.pick(None)
        else:
            return
        self.dirty = True

    def pick(self, value):
        out = self.on_select(value) if self.on_select else None
        if out is None:
            return self.close()
        if isinstance(out, str):
            out, self.on_select = (out, None), None
        self.show(out[0], out[1])

    def paint(self):
        text(8, BODY_Y + 3, self.title, self.color, "medium")
        hline(8, BODY_Y + 22, W - 16, self.color)
        for i in range(self.top, min(len(self.lines), self.top + self.rows)):
            text(12, BODY_Y + 28 + 12 * (i - self.top), self.lines[i])
        n = len(self.choices)
        for i in range(n):
            label, y = self.choices[i][0], BODY_END - 13 - 13 * (n - 1 - i)
            if i == self.idx:
                box(10, y - 2, 8 * len(label) + 32, 14, self.color)
                text(16, y, "> " + label, self.color)
            else:
                text(32, y, label)
