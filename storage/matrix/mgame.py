# Matrix rules: the state of one game and everything that changes it.
#
# Nothing is drawn here. After a move, next_event() hands out what happens
# on arrival, one event at a time, as (kind, title, text, choices, function).
# mflow.py shows each as a card (see gfw.Card).
from random import randint
from mdata import (ALERT_MAX, FORUM, ICON_GO, ITEMS, NEWS, OBJ, ROOMS,
                   SMUDGED)


def rot(s, n):
    """Shift every letter of s by n places in the alphabet."""
    out = ""
    for c in s:
        o = ord(c)
        if 65 <= o <= 90:
            o = 65 + (o - 65 + n) % 26
        out += chr(o)
    return out


def shuffled(items):
    """A shuffled copy of a list (random.shuffle is missing on the calculator)."""
    a = list(items)
    for i in range(len(a) - 1, 0, -1):
        j = randint(0, i)
        a[i], a[j] = a[j], a[i]
    return a


class Game:
    def __init__(self):
        self.loc, self.alert, self.peak, self.moves = 0, 0, 0, 0
        self.inv = []           # item keys carried: "NOTE", "DISK", "KEYCARD"
        self.f = set()          # what has happened (flags, see the code)
        self.seen = set([0])    # places visited
        self.pending = iter(())

    # ---- figures -------------------------------------------------------

    def warn(self, n):
        """Raise the alert level by n, or lower it when n is negative."""
        self.alert = max(0, min(ALERT_MAX, self.alert + n))
        self.peak = max(self.peak, self.alert)

    def caught(self):
        return self.alert >= ALERT_MAX

    def mood(self):
        a = self.alert
        return 0 if a < 3 else 1 if a < 6 else 2 if a < 8 else 3

    def door_ready(self):
        return "card_used" in self.f and "code_ok" in self.f

    def item_text(self, key):
        return SMUDGED if key == "NOTE" and "pw" in self.f else ITEMS[key][1]

    def objective(self):
        f = self.f
        if "dec" not in f:
            return "Decode the message on your computer. The note on the desk hints at the password."
        if FORUM not in self.seen:
            return "Follow the white rabbit: go online with your computer."
        if "card_off" not in f:
            return "Visit the Cyber Cafe and talk to the man."
        if "hack" not in f:
            return "Scan the ports of the server farm to find the door code."
        if "card_used" not in f:
            return "Swipe the keycard at the reader by the steel door."
        if "code_ok" not in f:
            return "Enter the door code on the numpad."
        return "Open the steel door."

    # ---- what can be done here ------------------------------------------

    def rows(self):
        """Keys of the things to do in the current place, in list order."""
        f, inv, r = self.f, self.inv, self.loc
        out = []
        if r == 0:
            out = ["pc"] + ([] if "NOTE" in inv else ["note"])
        elif r == 2:
            out = ["man", "term"]
            if "card_off" in f and "KEYCARD" not in inv:
                out.append("card")
            if "disk_off" in f and "DISK" not in inv:
                out.append("disk")
        elif r == 3:
            out = ["phone"]
        elif r == 4:
            out = ["scan", "reader", "pad", "door"]
        elif r == FORUM:
            return ["news", "rumors", "oracle", "out"]
        return out + ["go%d" % d for d in ROOMS[r][3]]

    def info(self, key):
        """(label, icon, what OK does, description) of a row."""
        if key[:2] == "go":
            r = ROOMS[int(key[2:])]
            ring = key == "go3" and "ring" in self.f
            return (r[0], ICON_GO, "Go", "The phone is ringing!" if ring else r[4])
        label, ic, verb, desc = OBJ[key]
        f = self.f
        if key == "phone" and "ring" in f:
            desc = "It is ringing! Pick up the handset."
        elif key == "pc" and "pw" not in f:
            desc = "Password protected: HOMEBASE."
        elif key == "pad" and "hack" not in f:
            desc = "A numpad. You do not know the code yet."
        elif key == "oracle" and "oracle" not in f:
            desc = "Private area. Locked: authentication required."
        elif key == "door" and self.door_ready():
            desc = "The lock has released. Push it open."
        elif key == "term" and "disk_off" in f:
            desc = "Nothing more to find here."
        return (label, ic, verb, desc)

    def tag(self, key):
        """Short status shown at the end of a row: (text, 0 grey, 1 green, 2 red)."""
        f = self.f
        if key in ("phone", "go3") and "ring" in f:
            return ("Ringing!", 2)
        if key == "pc" and "pw" not in f:
            return ("Locked", 0)
        if key == "oracle" and "oracle" not in f:
            return ("Locked", 0)
        if key == "pad" and "hack" not in f:
            return ("No code", 0)
        if key == "door" and self.door_ready():
            return ("Ready", 1)
        done = (("scan", "hack"), ("reader", "card_used"), ("pad", "code_ok"), ("term", "disk_off"))
        for k, flag in done:
            if key == k and flag in f:
                return ("Done", 1)
        return ("", 0)

    # ---- moving --------------------------------------------------------

    def go(self, d):
        """Go to place d. Between two places on the map the alert cools by 1."""
        if self.loc != FORUM and d != FORUM:
            self.warn(-1)
            self.moves += 1
        self.loc = d
        self.pending = self.arrival()

    def next_event(self):
        """The next thing that happens on arrival, or None when all is told."""
        try:
            return next(self.pending)
        except StopIteration:
            return None

    def arrival(self):
        d = self.loc
        if d not in self.seen:
            self.seen.add(d)
            yield (NEWS, ROOMS[d][0], ROOMS[d][5], None, None)
        f = self.f
        if d == 1 and "disk_read" in f and "ring" not in f and "oracle" not in f:
            f.add("ring")
            yield (NEWS, "Riiing!", "The phone in the booth beside you is ringing loudly.", None, None)
