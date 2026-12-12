# Street Hustle flow: joins the rules (hgame) to the views, with one method
# per thing the player can do. The dealings on a market row are in htrade.py.
from gfw import ACCENT, AMBER, App, bar, BLACK, DIM, GREEN, RED, text
from gfwviews import Card, TextPager
from hdata import DAYS, DEBT_PCT, HELP, HOME, INTRO, PLACES, START_DEBT
from hgame import Game, money, short
from hmarket import MarketView
from hmap import TravelView
from htrade import Trade

KIND_COLOR = (ACCENT, RED, GREEN)    # NEWS, BAD, GOOD


class Flow(Trade):
    def __init__(self):
        self.app = App()
        self.app.header = self.header
        self.new_game()

    def new_game(self):
        self.g = Game()
        self.app.reset(MarketView(self.app, self))
        intro = INTRO % (money(START_DEBT), DEBT_PCT, DAYS, PLACES[HOME][0])
        self.app.push(TextPager(self.app, "STREET HUSTLE", intro))

    def header(self):
        """The two status rows at the top of every screen."""
        g = self.g
        text(4, 2, "Day %d/%d" % (g.day, DAYS))
        bar(84, 4, 62, 6, g.day, DAYS)
        text(156, 2, PLACES[g.loc][0], ACCENT)
        if g.day >= DAYS:
            text(304, 2, "LAST DAY!", RED)
        text(4, 14, "Cash " + short(g.cash))
        text(116, 14, "Debt " + short(g.debt), RED if g.debt else DIM)
        text(228, 14, "Bag %d/%d" % (g.load(), g.cap), RED if g.space() < 1 else BLACK)
        text(328, 14, "HP %d" % g.hp, GREEN if g.hp > 50 else RED)

    # ---- travel and what happens on arrival -----------------------------

    def travel(self):
        """EXE in the market: the map, or the end of the game on the last day."""
        if self.g.day < DAYS:
            return self.app.push(TravelView(self.app, self))
        self.app.push(Card(self.app, "Last day", "Cash out and end the game? Goods you still "
                           "carry are worth nothing.", [("Keep trading", 0), ("Cash out", 1)],
                           lambda v: self.finish() if v else None, AMBER, None, True))

    def go(self, district):
        self.g.travel(district)
        self.next_event()

    def next_event(self):
        """Show the next arrival event as a card; each card calls this again
        when it closes, until none is left."""
        event = self.g.next_event()
        if event:
            kind, title, body, choices, fn = event
            self.app.push(Card(self.app, title, body, choices, fn, KIND_COLOR[kind], self.next_event))
        elif self.g.hp <= 0:
            self.finish()

    def finish(self):
        g = self.g
        dead = g.hp <= 0
        body = "%sNet worth %s\n%s\n\nCash %s, bank %s, debt %s." % (
            "You were shot down on day %d.\n" % g.day if dead else "",
            short(g.worth()), g.rating(), short(g.cash), short(g.bank), short(g.debt))
        self.app.push(Card(self.app, "GAME OVER" if dead else "Time's up!", body,
                           [("Play again", 1), ("Quit", 2)], self.menu_pick, RED if dead else ACCENT))

    # ---- menu ----------------------------------------------------------

    def menu(self):
        g = self.g
        body = "Day %d of %d. Net worth %s." % (g.day, DAYS, short(g.worth()))
        self.app.push(Card(self.app, "Paused", body, [("Resume", 0), ("How to play", 3),
                           ("New game", 1), ("Quit", 2)], self.menu_pick, ACCENT, None, True))

    def menu_pick(self, value):
        if value == 1:
            self.new_game()
        elif value == 2:
            self.app.running = False
        elif value == 3:
            self.app.push(TextPager(self.app, "How to play", HELP))
