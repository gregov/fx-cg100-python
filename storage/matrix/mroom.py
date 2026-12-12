# Matrix room view: what you can do here, and the panel about the selected row.
from gfw import (ACCENT, BLACK, BODY_END, BODY_Y, box, DIM, GREEN, hline, icon,
                 K_EXE, K_LEFT, K_OK, ListView, RED, text, text_r, vline,
                 wrap_text)

LIST_W = 206     # width of the list; the panel is to its right
PANEL_X = 220
PANEL_CHARS = 20
TAG_COLOR = (DIM, GREEN, RED)


class RoomView(ListView):
    """Main screen. Left: one row per thing to do here, exits included.
    Right: the description of the selected row and the result of the last action."""
    top_y, row_h, rows, bar_x = BODY_Y + 14, 16, 8, LIST_W + 4

    def __init__(self, app, flow):
        ListView.__init__(self, app)
        self.flow = flow
        self.keys = []     # row keys, see Game.rows
        self.at = -1       # the place the list was made for
        self.note = ""     # result of the last action; '+' starts a good one

    def count(self):
        return len(self.keys)

    def enter(self):
        g = self.flow.g
        self.keys = g.rows()
        if self.at != g.loc:
            self.at, self.cursor, self.scroll = g.loc, 0, 0
        self.cursor = min(self.cursor, len(self.keys) - 1)
        self.move(0)

    def hint(self):
        verb = self.flow.g.info(self.keys[self.cursor])[2]
        return "OK:%s <:Items EXE:Map DEL:Menu" % verb

    def update(self, inp):
        if self.update_list(inp):
            self.note = ""
            return
        if inp.pressed(K_EXE):
            self.note = self.flow.travel() or ""
        elif inp.back():
            return self.flow.menu()
        elif inp.pressed(K_LEFT):
            self.note = self.flow.bag() or ""
        elif inp.pressed(K_OK):
            self.note = self.flow.act(self.keys[self.cursor]) or ""
        else:
            return
        self.enter()

    def paint(self):
        text(22, BODY_Y + 2, "Around you", DIM)
        self.draw_list()
        vline(LIST_W + 8, BODY_Y, BODY_END - BODY_Y + 1, DIM)
        self.panel()

    def draw_row(self, i, y, selected):
        label, ic = self.flow.g.info(self.keys[i])[:2]
        word, kind = self.flow.g.tag(self.keys[i])
        color = ACCENT if selected else BLACK
        if selected:
            box(0, y, LIST_W, self.row_h, ACCENT)
        icon(7, y + 4, ic, color)
        text(22, y + 3, label, color)
        text_r(LIST_W - 6, y + 3, word, TAG_COLOR[kind])

    def panel(self):
        x, y = PANEL_X, BODY_Y + 2
        label, ic, verb, desc = self.flow.g.info(self.keys[self.cursor])
        text(x, y, label, ACCENT)
        lines = wrap_text(desc, PANEL_CHARS)
        for j in range(min(6, len(lines))):
            text(x, y + 14 + 12 * j, lines[j])
        hline(x, y + 90, 8 * PANEL_CHARS, DIM)
        note = self.note
        color = GREEN if note[:1] == "+" else RED
        lines = wrap_text(note.lstrip("+"), PANEL_CHARS) if note else []
        for j in range(min(4, len(lines))):
            text(x, y + 96 + 12 * j, lines[j], color)
