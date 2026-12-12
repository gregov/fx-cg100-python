# Matrix amount selector: a number to type or adjust (a code, a cipher shift).
# Same as hustle/hamount.py.
from gfw import bar, BODY_Y, DIM, hline, K_DOWN, K_LEFT, K_UP, text, text_r, View, W


class AmountView(View):
    """Choose an amount from 0 to top: the arrows adjust it, digit keys type it.

    steps is (Up/Down step, Left/Right step). show(q) turns the amount into
    text. info is a list of lines; preview(q) returns (text, colour) lines
    telling what confirming q would do. confirm(q) is called for q above 0."""
    legend = "Arrows:Adjust 0-9:Type OK:Confirm DEL:Cancel"

    def __init__(self, app, title, color, top, start, steps, show, note, info, preview, confirm):
        View.__init__(self, app)
        self.title, self.color, self.top, self.q = title, color, top, start
        self.steps, self.show, self.note, self.info = steps, show, note, info
        self.preview, self.confirm = preview, confirm
        self.fresh = True    # the next digit starts a new number

    def update(self, inp):
        k, d = inp.arrow(), inp.digit()
        if k:
            step = self.steps[0] if k in (K_UP, K_DOWN) else self.steps[1]
            if k in (K_DOWN, K_LEFT):
                step = -step
            self.q, self.fresh = max(0, min(self.top, self.q + step)), True
        elif d >= 0:
            self.q = min(self.top, d if self.fresh else self.q * 10 + d)
            self.fresh = False
        elif inp.ok():
            self.close()
            if self.q:
                self.confirm(self.q)
            return
        elif inp.back():
            return self.close()
        else:
            return
        self.dirty = True

    def paint(self):
        y = BODY_Y
        text(8, y + 3, self.title, self.color, "medium")
        text_r(W - 8, y + 8, self.note, DIM)
        hline(8, y + 22, W - 16, self.color)
        for i in range(len(self.info)):
            text(12, y + 30 + 12 * i, self.info[i])
        s = self.show(self.q)
        if len(s) <= 9:
            text(288 - 9 * len(s), y + 28, s, self.color, "large")
        else:
            text(288 - 6 * len(s), y + 32, s, self.color, "medium")
        bar(210, y + 58, 156, 5, self.q, self.top, self.color)
        text(210, y + 67, "0", DIM)
        text_r(366, y + 67, "max " + self.show(self.top), DIM)
        lines = self.preview(self.q)
        for i in range(len(lines)):
            text(12, y + 86 + 12 * i, lines[i][0], lines[i][1])
