# Street Hustle travel view: the district map and the destination panel.
from gfw import (ACCENT, AMBER, BLACK, BODY_END, BODY_Y, box, DIM, fill,
                 GREEN, hline, K_DOWN, K_LEFT, K_RIGHT, line, RED, text, View,
                 vline, W)
from hdata import DAYS, HOME, ITEMS, PLACES, RISK
from hgame import money, short

RISK_COLOR = (DIM, GREEN, AMBER, RED, RED)
ROUTE = (160, 160, 160)
PANEL_X = 246


class TravelView(View):
    """Pick a destination on the map. The panel tells what the trip costs
    and what waits there, so the choice can be weighed before OK."""
    legend = "Arrows:Pick district  OK:Go  DEL:Back"

    def __init__(self, app, flow):
        View.__init__(self, app)
        self.flow = flow
        self.sel = flow.g.loc    # starts on the current district: OK does nothing

    def update(self, inp):
        k = inp.arrow()
        if k:
            self.sel = self.toward(k)
            self.dirty = True
        elif inp.ok() and self.sel != self.flow.g.loc:
            self.close()
            self.flow.go(self.sel)
        elif inp.back():
            self.close()

    def toward(self, key):
        """The district nearest to the selected one in the arrow's direction."""
        sx, sy = PLACES[self.sel][1:3]
        best, pick = 9999, self.sel
        for i in range(len(PLACES)):
            dx, dy = PLACES[i][1] - sx, PLACES[i][2] - sy
            if key in (K_LEFT, K_RIGHT):
                along, across = (dx if key == K_RIGHT else -dx), abs(dy)
            else:
                along, across = (dy if key == K_DOWN else -dy), abs(dx)
            # only districts lying mostly that way; prefer near and well aligned
            if along > 0 and across <= 2 * along and along + 2 * across < best:
                best, pick = along + 2 * across, i
        return pick

    def paint(self):
        g = self.flow.g
        here = PLACES[g.loc]
        if self.sel != g.loc:
            self.route(here[1], here[2], PLACES[self.sel][1], PLACES[self.sel][2])
        for i in range(len(PLACES)):
            name, x, y, risk = PLACES[i][:4]
            if i == g.loc:
                fill(x - 4, y - 4, 9, 9, ACCENT)
            else:
                box(x - 4, y - 4, 9, 9, RISK_COLOR[risk])
                box(x - 3, y - 3, 7, 7, RISK_COLOR[risk])
            if i == self.sel:
                box(x - 7, y - 7, 15, 15, BLACK)
            label_y = y - 19 if y < 70 else y + 9
            text(x - 4 * len(name), label_y, name, ACCENT if i == self.sel else BLACK)
        vline(PANEL_X - 8, BODY_Y, BODY_END - BODY_Y + 1, DIM)
        self.panel(g)

    def route(self, ax, ay, bx, by):
        """Dotted line between two districts, stopping 10 pixels short of each."""
        n = max(abs(bx - ax), abs(by - ay))
        dx, dy = (bx - ax) * 10 // n, (by - ay) * 10 // n
        line(ax + dx, ay + dy, bx - dx, by - dy, ROUTE, 2)

    def panel(self, g):
        x, y, d = PANEL_X, BODY_Y + 2, self.sel
        name, risk, cheap, dear = PLACES[d][0], g.risk(d), PLACES[d][4], PLACES[d][5]
        text(x, y, name, ACCENT, "medium")
        if d == g.loc:
            text(x, y + 22, "You are here.", DIM)
        elif g.on_foot(d):
            text(x, y + 22, "On foot: free", RED)
        else:
            text(x, y + 22, "Fare " + money(g.fare(d)))
        if d != g.loc:
            text(x, y + 34, "Risk")
            for j in range(3):
                if j < risk:
                    fill(x + 40 + 10 * j, y + 35, 7, 7, RISK_COLOR[risk])
                else:
                    box(x + 40 + 10 * j, y + 35, 7, 7, DIM)
            text(x + 74, y + 34, RISK[risk], RISK_COLOR[risk])
        text(x, y + 50, "Cheap", DIM)
        text(x + 56, y + 50, ITEMS[cheap][0], GREEN)
        text(x, y + 62, "Pricey", DIM)
        text(x + 56, y + 62, ITEMS[dear][0], RED)
        if d == HOME:
            text(x, y + 76, "Bank and Lender", ACCENT)
        hline(x, y + 92, W - x - 4, DIM)
        if d == g.loc:
            text(x, y + 98, "Pick a district", DIM)
            text(x, y + 110, "with the arrows.", DIM)
        else:
            left = DAYS - g.day
            text(x, y + 98, "The trip: 1 day")
            text(x, y + 110, "Days left %d > %d" % (left, left - 1))
            if not g.on_foot(d):
                text(x, y + 122, "Leaves " + short(g.cash - g.fare(d)))
