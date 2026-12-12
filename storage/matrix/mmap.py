# Matrix map view: the places and the ways between them.
from gfw import (ACCENT, BLACK, BODY_END, BODY_Y, box, DIM, fill, K_DOWN,
                 K_LEFT, K_RIGHT, line, text, View, vline, W, wrap_text)
from mdata import FORUM, ROOMS

PANEL_X = 246


class MapView(View):
    """Pick a place next to the one you are in. The panel says what is there."""
    legend = "Arrows:Pick place  OK:Go  DEL:Back"

    def __init__(self, app, flow):
        View.__init__(self, app)
        self.flow = flow
        self.sel = flow.g.loc    # starts on the current place: OK does nothing

    def update(self, inp):
        k = inp.arrow()
        if k:
            self.sel = self.toward(k)
            self.dirty = True
        elif inp.ok() and self.sel != self.flow.g.loc:
            self.flow.go(self.sel)
            self.close()
        elif inp.back():
            self.close()

    def toward(self, key):
        """The exit nearest to the selected place in the arrow's direction
        (or the place you are in). From where you stand, any arrow finds
        the nearest exit."""
        here = self.flow.g.loc
        sx, sy = ROOMS[self.sel][1:3]
        best, pick, near, nearest = 9999, self.sel, 9999, self.sel
        for i in ROOMS[here][3] + (here,):
            dx, dy = ROOMS[i][1] - sx, ROOMS[i][2] - sy
            if i == self.sel:
                continue
            if key in (K_LEFT, K_RIGHT):
                along, across = (dx if key == K_RIGHT else -dx), abs(dy)
            else:
                along, across = (dy if key == K_DOWN else -dy), abs(dx)
            if along > 0 and across <= 2 * along and along + 2 * across < best:
                best, pick = along + 2 * across, i
            if abs(dx) + abs(dy) < near:
                near, nearest = abs(dx) + abs(dy), i
        if pick == self.sel and self.sel == here:
            pick = nearest
        return pick

    def paint(self):
        g = self.flow.g
        for i in range(FORUM):
            for j in ROOMS[i][3]:
                if j > i:
                    line(ROOMS[i][1], ROOMS[i][2], ROOMS[j][1], ROOMS[j][2], DIM, 2)
        for i in range(FORUM):
            name, x, y = ROOMS[i][:3]
            if i == g.loc:
                fill(x - 4, y - 4, 9, 9, ACCENT)
            else:
                near = i in ROOMS[g.loc][3]
                box(x - 4, y - 4, 9, 9, BLACK if near else DIM)
                box(x - 3, y - 3, 7, 7, BLACK if near else DIM)
            if i == self.sel:
                box(x - 7, y - 7, 15, 15, BLACK)
            label_y = y - 19 if y < 70 else y + 9
            text(x - 4 * len(name), label_y, name, ACCENT if i == self.sel else BLACK)
        vline(PANEL_X - 8, BODY_Y, BODY_END - BODY_Y + 1, DIM)
        self.panel(g)

    def panel(self, g):
        x, y, d = PANEL_X, BODY_Y + 2, self.sel
        text(x, y, ROOMS[d][0], ACCENT, "medium")
        lines = wrap_text(ROOMS[d][4], (W - x - 4) // 8)
        for j in range(len(lines)):
            text(x, y + 24 + 12 * j, lines[j])
        if d == g.loc:
            text(x, y + 84, "You are here.", DIM)
            text(x, y + 98, "Pick a place", DIM)
            text(x, y + 110, "with the arrows.", DIM)
        else:
            text(x, y + 84, "The trip: 1 move")
            if g.alert:
                text(x, y + 98, "Alert %d > %d" % (g.alert, g.alert - 1))
