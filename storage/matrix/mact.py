# Matrix actions: what OK does on a row of the room view. A mix-in for
# mflow.Flow: it uses self.g (the game), self.app, self.go and self.win.
from random import choice, randint
from gfw import ACCENT, AMBER, DIM, GREEN, RED
from gfwviews import Card
from mamount import AmountView
from mdata import CIPHER, CODE, FILMS, FORUM, ITEMS, PORTS, TALK
from mgame import rot, shuffled

MAN = ("'Well?' says the man without looking up. 'New here in the shadows? Be careful who "
       "you trust. Nothing is as it seems.'\n\nHe slides something across the counter. "
       "'Maybe this helps with a locked door in town. Don't ask how I got it.'\n\n"
       "A KEYCARD lies on the counter.")
NEWS_TEXT = "System scan running...\nNew firewall rules active...\nWarning: agent activity high."
RUMOR_TEXT = "'Saw a glitch...'\n'Who is Morpheus?'\n'The Matrix has you...'"


class Acts:
    def card(self, title, body, choices=None, fn=None, color=ACCENT, cancel=False):
        """Show a card; when it closes, see what is next (see Flow.next_event)."""
        self.app.push(Card(self.app, title, body, choices, fn, color, self.next_event, cancel))

    def act(self, key):
        """OK on a row. Returns a short note, or None when a card or view took over."""
        if key[:2] == "go":
            return self.go(int(key[2:]))
        return getattr(self, "do_" + key)()

    # ---- taking things ---------------------------------------------------

    def take(self, key):
        self.g.inv.append(key)
        return "+You take the " + ITEMS[key][0].lower() + "."

    def do_note(self):
        return self.take("NOTE")

    def do_card(self):
        return self.take("KEYCARD")

    def do_disk(self):
        return self.take("DISK")

    def bag(self):
        """Left: the items carried, to read one."""
        inv = self.g.inv
        if not inv:
            return "You carry nothing."
        self.card("You carry", "Pick one to look at it.", [(ITEMS[k][0], k) for k in inv],
                  lambda k: self.g.item_text(k) if k else None, ACCENT, True)

    # ---- the computer ----------------------------------------------------

    def do_pc(self):
        g, tries = self.g, [3]
        if "pw" in g.f:
            return self.card("HOMEBASE", "Pick a program.", self.pc_choices(), self.pc_run, ACCENT, True)

        def password(v):
            if v is None or "pw" in g.f:
                return self.pc_run(v)
            if v == 1:
                g.f.add("pw")
                return ("Access granted. Welcome back.", self.pc_choices())
            tries[0] -= 1
            g.warn(2)
            if tries[0] < 1:
                return "Wrong again. HOMEBASE locks you out for now."
            return ("Wrong password. %d tries left." % tries[0], list(FILMS))

        hint = " Your note says: first major film by the director of Bound." if "NOTE" in g.inv else ""
        self.card("HOMEBASE", "Password protected. Which film?" + hint, list(FILMS), password, AMBER, True)

    def pc_choices(self):
        g, f = self.g, self.g.f
        out = []
        if "msg" in f and "dec" not in f:
            out.append(("Decode message", "dec"))
        if "dec" in f:
            out.append(("Go online", "net"))
        if "DISK" in g.inv:
            out.append(("Read disk", "disk"))
        return out + [("Scan network", "scan"), ("Log off", "x")]

    def pc_run(self, v):
        g = self.g
        if v is None or v == "x":
            return None
        if v == "dec":
            self.decoder()
        elif v == "net":
            self.go(FORUM)
        elif v == "disk" and "disk_read" in g.f:
            return ("You have read it already: Protocol 7, signed Morpheus.", self.pc_choices())
        elif v == "disk":
            g.f.add("disk_read")
            g.warn(1)
            return ("Protocol 7: the logs match the glitches. Signed 'Morpheus'. "
                    "A phone booth on the Street is mentioned.", self.pc_choices())
        else:
            return ("Network: HOMEBASE, CAFE 192.168.1.101, SERVERFARM 213.45.67.89.", self.pc_choices())

    def decoder(self):
        """Amount selector for the ROT shift, with the decoded text live."""
        def preview(q):
            return [("Plain text:", DIM), (rot(CIPHER, q), GREEN)]

        self.app.push(AmountView(self.app, "Decoder", ACCENT, 25, 1, (1, 5), str, "ROT shift",
                                 ["Ciphertext:", CIPHER, "Find the shift that", "gives words."],
                                 preview, self.decoded))

    def decoded(self, q):
        if q == 13:
            self.g.f.add("dec")
            self.card("Decoded", "'Follow the white rabbit.'\n\nGo online with your computer.",
                      None, None, GREEN)
        else:
            self.g.warn(1)
            self.card("Gibberish", "That shift gives nonsense, and the failed attempt "
                      "leaves a trace on the line.", None, None, RED)

    # ---- the cafe and the booth -------------------------------------------

    def do_man(self):
        g = self.g
        if "card_off" in g.f:
            return self.card("The man", choice(TALK))
        g.f.add("card_off")
        self.card("The man", MAN)

    def do_term(self):
        g = self.g
        if "disk_off" in g.f:
            return "Nothing new on the terminal."

        def pick(v):
            if not v:
                return None
            if randint(1, 2) == 1:
                g.f.add("disk_off")
                g.warn(2)
                return "Transfer.log mentions 'Protocol 7'. A DATA DISK lies on the counter now."
            g.warn(3)
            return "Hack failed! The attempt is logged."

        self.card("Terminal", "Hack the public terminal for files? It works one time in two. "
                  "A failure raises the alert by 3.", [("Hack it", 1), ("Walk away", 0)],
                  pick, AMBER, True)

    def do_phone(self):
        g = self.g
        if "ring" not in g.f:
            return "Just a dial tone."
        g.f.discard("ring")
        g.f.add("oracle")
        g.warn(-2)
        self.card("The call", "A voice: 'I know about the glitches. Seek the Oracle in "
                  "Rabbithole.' Click.\n\nThe alert cools by 2.", None, None, GREEN)

    # ---- the server farm ---------------------------------------------------

    def do_scan(self):
        g, tries = self.g, [2]
        if "hack" in g.f:
            return self.card("Telnet", "Connected. Admin note: 'door code = year of the first film.'"
                             "\n\nThe code is %d." % CODE, None, None, GREEN)
        ports = [(p, int(p[:2] == "23")) for p in shuffled(PORTS)]

        def pick(v):
            if v is None:
                return None
            if v:
                g.f.add("hack")
                g.warn(2)
                return ("Port 23 is open! Admin note: 'door code = year of the first film.'\n\n"
                        "The code is %d. The scan made noise: alert +2." % CODE)
            tries[0] -= 1
            g.warn(2)
            if tries[0] < 1:
                return "Connection blocked. Too many failed attempts."
            return ("Connection failed. %d try left. Alert +2." % tries[0], ports)

        self.card("Port scan", "Banner: 'Remote login is open on the old unencrypted port.' "
                  "Pick it. 2 tries.", ports, pick, AMBER, True)

    def do_reader(self):
        g = self.g
        if "card_used" in g.f:
            return "The reader already accepted your card."
        if "KEYCARD" not in g.inv:
            return "You have no card to swipe."
        g.f.add("card_used")
        return "+Green light. Card accepted."

    def do_pad(self):
        g = self.g
        if "hack" not in g.f:
            return "You do not know the code yet."
        if "code_ok" in g.f:
            return "The code is already accepted."
        self.app.push(AmountView(self.app, "Numpad", ACCENT, 9999, 0, (1, 10), lambda q: "%04d" % q,
                                 "4 digits", ["Type the door code."], lambda q: [], self.coded))

    def coded(self, q):
        if q == CODE:
            self.g.f.add("code_ok")
            self.card("Numpad", "Green light. Code accepted.", None, None, GREEN)
        else:
            self.g.warn(3)
            self.card("Numpad", "Wrong code. A red light flashes. Alert +3.", None, None, RED)

    def do_door(self):
        g = self.g
        if g.door_ready():
            return self.win()
        miss = [w for w, f in (("a keycard swipe", "card_used"), ("the code", "code_ok")) if f not in g.f]
        return "Locked. It still needs " + " and ".join(miss) + "."

    # ---- the forum ---------------------------------------------------------

    def do_news(self):
        self.card("News", NEWS_TEXT)

    def do_rumors(self):
        self.card("Rumors", RUMOR_TEXT)

    def do_oracle(self):
        g = self.g
        if "oracle" not in g.f:
            return "Access locked. Someone must vouch for you."
        first = "oracle_met" not in g.f
        if first:
            g.f.add("oracle_met")
            g.warn(-3)
        self.card("The Oracle", "'You came. Here is what I see.'\n\n" + g.objective()
                  + ("\n\nThe alert cools by 3." if first else ""), None, None, GREEN)

    def do_out(self):
        self.go(0)
