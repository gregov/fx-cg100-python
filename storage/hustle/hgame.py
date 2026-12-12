# Street Hustle rules: the state of one game and everything that changes it.
#
# Nothing is drawn here. After a trip, next_event() hands out what happens on
# arrival, one event at a time, as (kind, title, text, choices, function).
# hustle.py shows each as a card and calls function(value) with the pick;
# the function returns the text of the outcome (see gfw.Card).
from random import randint, random, choice
from hdata import (BAD, BAG, BANK_PCT, CHEAP_PCT, COP_PCT, CRASH, DEAR_PCT,
                   DEBT_PCT, FARE_BASE, FARE_RATE, GOOD, HOME, ITEMS,
                   MAX_GUNS, NEWS, PLACES, RATINGS, SPIKE, START_CASH,
                   START_DEBT, TOP_RATING)

YES_NO = (("Yes", 1), ("No thanks", 0))


def money(n):
    """1234567 -> '$1,234,567'."""
    s, out = str(abs(n)), ""
    while len(s) > 3:
        out, s = "," + s[-3:] + out, s[:-3]
    return ("-$" if n < 0 else "$") + s + out


def short(n):
    """Money in few characters: '$999,999', then '$1.23M', '$4.50B'."""
    a = abs(n)
    if a < 1000000:
        return money(n)
    unit, name = (10 ** 9, "B") if a >= 10 ** 9 else (10 ** 6, "M")
    return "%s$%d.%02d%s" % ("-" if n < 0 else "", a // unit, a % unit * 100 // unit, name)


class Game:
    def __init__(self):
        n = len(ITEMS)
        self.day, self.loc = 1, HOME
        self.cash, self.debt, self.bank = START_CASH, START_DEBT, 0
        self.hp, self.guns, self.cap = 100, 0, BAG
        self.have = [0] * n     # units carried, per item
        self.paid = [0] * n     # what the carried units cost in total
        self.price = [0] * n    # today's price here; 0 = nobody deals it
        self.hot = [0] * n      # 1 = price spike, -1 = crash (street news)
        self.news = ""
        self.cops = self.shot = 0   # officers on your tail / shot so far
        self.pending = iter(())     # events still to show after a trip
        self.roll_market()

    # ---- figures -------------------------------------------------------

    def load(self):
        return sum(self.have)

    def space(self):
        return self.cap - self.load()

    def worth(self):
        return self.cash + self.bank - self.debt

    def avg(self, i):
        """Average price paid for the units of item i now carried."""
        return self.paid[i] // max(1, self.have[i])

    def max_buy(self, i):
        return min(self.cash // self.price[i], self.space()) if self.price[i] else 0

    def credit(self):
        """How much more the Lender will lend."""
        return max(0, 10000 + 2 * (self.cash + self.bank) - self.debt)

    def level(self, i):
        """Today's price against the usual range: -1 cheap, 0 usual,
        1 pricey; -2 and 2 for a crash or a spike from street news."""
        if self.hot[i]:
            return 2 * self.hot[i]
        lo, hi = ITEMS[i][1], ITEMS[i][2]
        third = (hi - lo) // 3
        return -1 if self.price[i] <= lo + third else 1 if self.price[i] >= hi - third else 0

    def rating(self):
        for limit, words in RATINGS:
            if self.worth() < limit:
                return words
        return TOP_RATING

    # ---- market --------------------------------------------------------

    def roll_market(self):
        """New prices for the current district, and maybe street news."""
        n, place = len(ITEMS), PLACES[self.loc]
        for i in range(n):
            p = randint(ITEMS[i][1], ITEMS[i][2])
            if i == place[4]:
                p = p * CHEAP_PCT // 100
            elif i == place[5]:
                p = p * DEAR_PCT // 100
            self.price[i], self.hot[i] = max(1, p), 0
        for _ in range(randint(0, 2)):
            self.price[randint(0, n - 1)] = 0
        self.news = ""
        if random() < 0.3:
            i = randint(0, n - 1)
            name, lo, hi = ITEMS[i][:3]
            if random() < 0.5:
                self.price[i], self.hot[i] = hi * randint(2, 4), 1
                self.news = choice(SPIKE) % name
            else:
                self.price[i], self.hot[i] = max(1, lo // randint(2, 5)), -1
                self.news = choice(CRASH) % name

    def buy(self, i, q):
        cost = q * self.price[i]
        self.cash -= cost
        self.have[i] += q
        self.paid[i] += cost

    def sell(self, i, q):
        self.paid[i] -= self.paid[i] * q // self.have[i]
        self.have[i] -= q
        self.cash += q * self.price[i]

    # ---- bank and lender -----------------------------------------------

    def deposit(self, a):
        self.cash, self.bank = self.cash - a, self.bank + a

    def withdraw(self, a):
        self.deposit(-a)

    def repay(self, a):
        self.cash, self.debt = self.cash - a, self.debt - a

    def borrow(self, a):
        self.repay(-a)

    # ---- travel --------------------------------------------------------

    def fare(self, d):
        ax, ay = PLACES[self.loc][1:3]
        bx, by = PLACES[d][1:3]
        return FARE_BASE + FARE_RATE * int(((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5) // 10

    def on_foot(self, d):
        """No cash for the fare: the trip is free but one risk level worse."""
        return self.cash < self.fare(d)

    def risk(self, d):
        return PLACES[d][3] + (1 if self.on_foot(d) else 0)

    def travel(self, d):
        """Go to district d: pay the fare or walk, spend a day, new prices."""
        risk, walk = self.risk(d), self.on_foot(d)
        if not walk:
            self.cash -= self.fare(d)
        self.loc, self.day = d, self.day + 1
        self.debt = self.debt * (100 + DEBT_PCT) // 100
        self.bank = self.bank * (100 + BANK_PCT) // 100
        self.roll_market()
        self.pending = self.arrival(risk, walk)

    def next_event(self):
        """The next thing that happens on arrival, or None when all is told."""
        try:
            return next(self.pending)
        except StopIteration:
            return None

    def arrival(self, risk, walk):
        """Generator of the events of one arrival. Each is decided only when
        asked for, so it sees what the earlier ones did to cash and health."""
        if walk:
            yield (BAD, "On foot", "No cash for the fare, so you walk the back "
                   "streets to %s. It is a risky way in." % PLACES[self.loc][0], None, None)
        if self.news:
            yield (NEWS, "Street news", self.news, None, None)
        if self.day > 2 and randint(1, 100) <= COP_PCT[risk] + self.load() // 10:
            self.cops, self.shot = randint(1, min(6, 2 + self.day // 8)), 0
            yield (BAD, "Heat!", self.cop_text(), self.cop_choices(), self.cop_round)
        if self.hp > 0 and self.debt > 15000 and self.loc != HOME and random() < 0.15:
            d = randint(10, 25)
            self.hp = max(0, self.hp - d)
            yield (BAD, "The Lender's crew", "Two big guys find you: 'The Lender wants "
                   "his money.' They rough you up: -%d health." % d, None, None)
        if self.hp <= 0:
            return
        r, sp = random(), self.space()
        if r < 0.07 and self.cash > 100:
            f = self.cash * randint(10, 30) // 100
            self.cash -= f
            yield (BAD, "Pickpocket!", "Someone in the crowd lifts %s from your pocket."
                   % money(f), None, None)
        elif r < 0.14 and sp > 0:
            i, q = randint(0, len(ITEMS) - 1), min(randint(2, 10), sp)
            self.have[i] += q
            yield (GOOD, "Lucky find", "You find %d %s stashed behind a dumpster."
                   % (q, ITEMS[i][0]), None, None)
        elif r < 0.22:
            x = choice((20, 30, 40))
            p = x * randint(15, 35)
            if self.cash >= p:
                yield (NEWS, "Bigger bag?", "A guy offers you a bag with %d more space "
                       "for %s. Buy it?" % (x, money(p)), YES_NO, self.offer(p, "cap", x))
        elif r < 0.30 and self.guns < MAX_GUNS:
            p = randint(300, 700)
            if self.cash >= p:
                yield (NEWS, "Gun for sale", "Someone offers you a pistol for %s. You have "
                       "%d of %d. Buy it?" % (money(p), self.guns, MAX_GUNS), YES_NO,
                       self.offer(p, "guns", 1))
        if self.hp < 100 and random() < 0.3:
            p = (100 - self.hp) * randint(20, 40)
            if self.cash >= p:
                yield (GOOD, "Street medic", "A medic offers to patch you up for %s. Pay?"
                       % money(p), YES_NO, self.offer(p, "hp", 100 - self.hp))

    def offer(self, cost, what, gain):
        """Function for a Yes/No offer: on Yes pay cost and add gain to the
        attribute named what ('cap', 'guns' or 'hp')."""
        def take(yes):
            if yes:
                self.cash -= cost
                setattr(self, what, getattr(self, what) + gain)
                return "Done. You pay %s." % money(cost)
        return take

    # ---- police --------------------------------------------------------

    def cop_text(self):
        n = self.cops - 1
        who = "Officer Rook" + ("" if n < 1 else " and 1 deputy" if n == 1 else " and %d deputies" % n)
        return "%s %s on your tail! Health %d, guns %d." % (who, "are" if n else "is", self.hp, self.guns)

    def cop_choices(self):
        return [("Run", "run")] + ([("Fight", "fight")] if self.guns else []) + [("Give up", "stop")]

    def cop_round(self, action):
        """One round of the chase. Returns the final text, or (text, choices)
        while the chase goes on."""
        if action == "stop":
            fine = self.cash // 4
            self.cash -= fine
            self.have, self.paid = [0] * len(ITEMS), [0] * len(ITEMS)
            return ("Arrested. They take all your goods and %s in 'fines'. "
                    "You are back on the street by morning." % money(fine))
        if action == "run":
            if random() < 0.65 - 0.05 * self.cops:
                return "You lose them in the back alleys."
            log = "You can't shake them!"
        else:
            hits = 0
            for _ in range(self.guns):
                if hits < self.cops and random() < 0.5:
                    hits += 1
            self.cops, self.shot = self.cops - hits, self.shot + hits
            log = "You fire! %d of them go down." % hits if hits else "You fire and miss."
            if not self.cops:
                loot = randint(800, 2500) * self.shot
                self.cash += loot
                return "%s You grab %s they dropped and run." % (log, money(loot))
        hurt = 0
        for _ in range(self.cops):
            if random() < 0.35:
                hurt += randint(4, 12)
        self.hp = max(0, self.hp - hurt)
        log += " They shoot back: -%d health." % hurt if hurt else " They shoot and miss."
        if self.hp <= 0:
            return log + " You go down."
        return (log + " " + self.cop_text(), self.cop_choices())
