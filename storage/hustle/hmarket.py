# Street Hustle market view: the goods list and the status panel.
from gfw import (ACCENT, BLACK, BODY_END, BODY_Y, box, DIM, GREEN, hline,
                 icon, K_EXE, K_LEFT, K_OK, K_RIGHT, ListView, RED, text,
                 text_r, vline, W, wrap_text)
from hdata import (BANK_PCT, DAYS, DEBT_PCT, HOME, ICON_BANK, ICON_DOWN,
                   ICON_FLAT, ICON_LENDER, ICON_UP, ITEMS, MAX_GUNS)
from hgame import money, short

LEVEL_WORD = {-2: "CRASH", -1: "Cheap", 0: "Usual", 1: "Pricey", 2: "SPIKE"}
LIST_W = 246     # width of the goods list; the status panel is to its right
PANEL_X = 260
PANEL_CHARS = 15


def level_mark(x, y, level):
    """Price arrows: green down = cheap, red up = pricey, two = street news."""
    if level == 0:
        return icon(x, y, ICON_FLAT, DIM)
    rows, color = (ICON_UP, RED) if level > 0 else (ICON_DOWN, GREEN)
    icon(x, y, rows, color)
    if abs(level) > 1:
        icon(x + 9, y, rows, color)


class MarketView(ListView):
    """Main screen. Left: one row per good, plus Bank and Lender in the home
    district. Right: details of the selected row and the player's summary."""
    top_y, row_h, rows, bar_x = BODY_Y + 14, 16, 8, LIST_W + 4

    def __init__(self, app, flow):
        ListView.__init__(self, app)
        self.flow = flow
        self.note = ""    # why the last action was refused

    def count(self):
        return len(ITEMS) + (2 if self.flow.g.loc == HOME else 0)

    def enter(self):
        self.cursor = min(self.cursor, self.count() - 1)
        self.move(0)

    def hint(self):
        k = max(0, self.cursor - len(ITEMS) + 1)   # 0 good, 1 bank, 2 lender
        keys = ("<Sell >Buy OK:Trade", "<Withdraw >Deposit OK:Bank", "<Borrow >Repay OK:Lender")[k]
        last = self.flow.g.day >= DAYS
        return keys + (" EXE:Finish" if last else " EXE:Travel") + " DEL:Menu"

    def update(self, inp):
        if self.update_list(inp):
            self.note = ""
            return
        side = 1 if inp.pressed(K_RIGHT) else -1 if inp.pressed(K_LEFT) else 0
        if inp.pressed(K_EXE):
            self.flow.travel()
        elif inp.back():
            self.flow.menu()
        elif side or inp.pressed(K_OK):
            self.note = self.flow.act(self.cursor, side) or ""
            self.dirty = True

    def paint(self):
        text(22, BODY_Y + 2, "Item", DIM)
        text_r(170, BODY_Y + 2, "Price", DIM)
        text_r(240, BODY_Y + 2, "Have", DIM)
        self.draw_list()
        vline(LIST_W + 8, BODY_Y, BODY_END - BODY_Y + 1, DIM)
        self.panel()

    def draw_row(self, i, y, selected):
        g, color = self.flow.g, (ACCENT if selected else BLACK)
        if selected:
            box(0, y, LIST_W, self.row_h, ACCENT)
        if i >= len(ITEMS):
            bank = i == len(ITEMS)
            icon(7, y + 4, ICON_BANK if bank else ICON_LENDER, color)
            text(22, y + 3, "Bank" if bank else "Lender", color)
            text_r(240, y + 3, short(g.bank if bank else g.debt), color)
            return
        icon(7, y + 4, ITEMS[i][4], ITEMS[i][3])
        text(22, y + 3, ITEMS[i][0], color)
        if g.price[i]:
            text_r(170, y + 3, money(g.price[i]), color)
            level_mark(176, y + 4, g.level(i))
        else:
            text_r(170, y + 3, "--", DIM)
        if g.have[i]:
            text_r(240, y + 3, str(g.have[i]), color)

    def panel(self):
        g, x, y, i = self.flow.g, PANEL_X, BODY_Y + 2, self.cursor
        if i < len(ITEMS):
            name, lo, hi = ITEMS[i][:3]
            level = g.level(i)
            lines = ["Usual", money(lo) + "-" + money(hi)[1:],
                     "Paid " + (money(g.avg(i)) if g.have[i] else "-"),
                     "Can buy %d" % g.max_buy(i)]
            if g.price[i]:
                text_r(W - 4, y, LEVEL_WORD[level], RED if level > 0 else GREEN if level < 0 else DIM)
            else:
                text_r(W - 4, y, "No deal", DIM)
        elif i == len(ITEMS):
            name = "Bank"
            lines = ["Savings earn", "%d%% a day." % BANK_PCT, "Saved " + short(g.bank)]
        else:
            name = "Lender"
            lines = ["Debt grows", "%d%% a day." % DEBT_PCT, "Owe " + short(g.debt),
                     "Limit " + short(g.credit())]
        text(x, y, name, ACCENT)
        for j in range(len(lines)):
            text(x, y + 14 + 12 * j, lines[j], DIM if j == 0 else BLACK)
        hline(x, y + 64, 8 * PANEL_CHARS, DIM)
        text(x, y + 69, "Bank " + short(g.bank))
        text(x, y + 81, "Guns %d of %d" % (g.guns, MAX_GUNS))
        text(x, y + 93, "Worth " + short(g.worth()), GREEN if g.worth() >= 0 else RED)
        note = wrap_text(self.note, PANEL_CHARS) if self.note else []
        for j in range(min(3, len(note))):
            text(x, y + 108 + 12 * j, note[j], RED)
