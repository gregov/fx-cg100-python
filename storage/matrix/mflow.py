# Matrix flow: joins the rules (mgame) to the views, with one method per
# thing the player can do. What OK does on a room row is in mact.py.
from gfw import ACCENT, AMBER, App, bar, BLACK, DIM, GREEN, RED, text, text_r
from gfwviews import Card, TextPager
from mact import Acts
from mdata import ALERT_MAX, CAUGHT, FORUM, HELP, INTRO, ITEMS, MESSAGE, ROOMS, WORDS
from mgame import Game
from mmap import MapView
from mroom import RoomView

KIND_COLOR = (ACCENT, RED, GREEN)           # NEWS, BAD, GOOD
MOOD_COLOR = (GREEN, ACCENT, AMBER, RED)    # by Game.mood()


class Flow(Acts):
    def __init__(self):
        self.app = App()
        self.app.header = self.header
        self.new_game()

    def new_game(self):
        self.g = Game()
        self.app.reset(RoomView(self.app, self))
        self.app.push(TextPager(self.app, "MATRIX 1999", INTRO % ALERT_MAX, self.first_message))

    def first_message(self):
        self.g.f.add("msg")
        self.card("Incoming message", MESSAGE)

    def header(self):
        """The two status rows at the top of every screen."""
        g = self.g
        color = MOOD_COLOR[g.mood()]
        text(4, 2, ROOMS[g.loc][0], ACCENT)
        text(150, 2, "Alert")
        bar(196, 4, 80, 6, g.alert, ALERT_MAX, color)
        text(282, 2, "%d/%d" % (g.alert, ALERT_MAX))
        text_r(382, 2, WORDS[g.mood()], color)
        if g.loc == FORUM:
            text(4, 14, "ONLINE", GREEN)
            return
        names = ", ".join([ITEMS[k][0] for k in g.inv])
        text(4, 14, "Carry: " + (names or "nothing"), BLACK if names else DIM)

    # ---- moving and what happens on arrival -------------------------------

    def travel(self):
        """EXE in the room: the map. Returns why not, if it can't be opened."""
        if self.g.loc == FORUM:
            return "You are online. Log out first."
        self.app.push(MapView(self.app, self))

    def go(self, d):
        self.g.go(d)
        self.next_event()

    def next_event(self):
        """Show the next arrival event as a card; each card calls this again
        when it closes, until none is left. Then see whether they caught you."""
        event = self.g.next_event()
        if event:
            kind, title, body, choices, fn = event
            self.app.push(Card(self.app, title, body, choices, fn, KIND_COLOR[kind], self.next_event))
        elif self.g.caught():
            self.finish(False)

    def finish(self, won):
        g = self.g
        if won:
            body = ("The heavy door swings open. Cold air, humming racks, and a voice from "
                    "the dark: 'Welcome to the real world.'\n\n%s\nMoves %d, highest alert %d of %d."
                    % (("A ghost. Nobody noticed you.", "Careful work.", "Lucky. They were right behind you.")
                       [0 if g.peak < 4 else 1 if g.peak < 8 else 2], g.moves, g.peak, ALERT_MAX))
        else:
            body = CAUGHT[g.loc] + "\n\n'We have him,' a cold voice says. Everything goes black..."
        self.app.push(Card(self.app, "Access granted" if won else "CAUGHT", body,
                           [("Play again", 1), ("Quit", 2)], self.menu_pick, GREEN if won else RED))

    def win(self):
        self.finish(True)

    # ---- menu -------------------------------------------------------------

    def menu(self):
        g = self.g
        body = "Alert %d of %d. Moves %d." % (g.alert, ALERT_MAX, g.moves)
        self.app.push(Card(self.app, "Paused", body, [("Resume", 0), ("Items", 4), ("What now?", 5),
                           ("How to play", 3), ("New game", 1), ("Quit", 2)], self.menu_pick,
                           ACCENT, None, True))

    def menu_pick(self, value):
        if value == 1:
            self.new_game()
        elif value == 2:
            self.app.running = False
        elif value == 3:
            self.app.push(TextPager(self.app, "How to play", HELP))
        elif value == 4:
            note = self.bag()
            if note:
                self.card("Items", note)
        elif value == 5:
            self.card("What now?", self.g.objective())
