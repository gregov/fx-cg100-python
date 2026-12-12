# Street Hustle dealings: what OK, Left and Right do on a market row.
# A mix-in for hflow.Flow: it uses self.g (the game) and self.app.
from gfw import ACCENT, BLACK, GREEN, RED
from gfwviews import Card
from hdata import BANK_PCT, DEBT_PCT, ITEMS
from hgame import money, short
from hamount import AmountView

# Money operations: what one unit does to cash, the other account, and to it.
MOVES = {"Deposit": (-1, "Bank", 1), "Withdraw": (1, "Bank", -1),
         "Repay": (-1, "Debt", -1), "Borrow": (1, "Debt", 1)}


class Trade:
    def act(self, row, side):
        """OK (side 0), Right (1) or Left (-1) on a market row. Returns a
        short reason when nothing can be done."""
        g, bank = self.g, row == len(ITEMS)
        if row < len(ITEMS):
            return self.trade(row, side)
        if side == 0:
            pick = lambda v: self.act(row, v) if v else None
            if bank:
                title, body = "Bank", "Savings earn %d%% a day." % BANK_PCT
                choices = [("Deposit", 1), ("Withdraw", -1), ("Back", 0)]
            else:
                title, body = "The Lender", "Debt grows %d%% a day." % DEBT_PCT
                choices = [("Repay", 1), ("Borrow", -1), ("Back", 0)]
            self.app.push(Card(self.app, title, body, choices, pick, ACCENT, None, True))
        elif bank and side > 0:
            return self.amount("Deposit", g.cash, g.cash, g.deposit, "No cash to deposit.")
        elif bank:
            return self.amount("Withdraw", g.bank, g.bank, g.withdraw, "Nothing in the bank.")
        elif side > 0:
            top = min(g.cash, g.debt)
            return self.amount("Repay", top, top, g.repay, "No cash to repay." if g.debt else "You owe nothing.")
        else:
            return self.amount("Borrow", g.credit(), 0, g.borrow, "The Lender says no.")

    def trade(self, i, side):
        """Open the amount selector to buy (side 1) or sell (side -1) item i.
        Side 0 buys if that is possible, else sells."""
        g = self.g
        name, price, have = ITEMS[i][0], g.price[i], g.have[i]
        if not price:
            return "Nobody deals %s here today." % name
        can = g.max_buy(i)
        if side > 0 or (side == 0 and (can > 0 or not have)):
            if can < 1:
                return "Your bag is full." if g.space() < 1 else "Not enough cash."
            info = ["Can afford %d" % (g.cash // price), "Bag space  %d" % g.space()]
            title, color, top, sign, done = "Buy " + name, ACCENT, can, 1, g.buy
        else:
            if not have:
                return "You carry no %s." % name
            info = ["You carry  %d" % have, "Paid about %s" % money(g.avg(i))]
            title, color, top, sign, done = "Sell " + name, GREEN, have, -1, g.sell

        def preview(q):
            lines = [("%s  %s" % ("Cost" if sign > 0 else "Gain", money(q * price)), BLACK),
                     ("Cash  %s > %s" % (short(g.cash), short(g.cash - sign * q * price)), BLACK),
                     ("Bag   %d > %d of %d" % (g.load(), g.load() + sign * q, g.cap), BLACK)]
            if sign < 0:
                gain = q * (price - g.avg(i))
                lines.append(("%s %s" % ("Profit" if gain >= 0 else "Loss", money(abs(gain))),
                              GREEN if gain >= 0 else RED))
            return lines

        self.app.push(AmountView(self.app, title, color, top, top, (1, 10), str,
                                 money(price) + " each", info, preview, lambda q: done(i, q)))

    def amount(self, title, top, start, done, why):
        """Amount selector for a bank or lender operation, or the reason
        why there is nothing to select."""
        if top < 1:
            return why
        g, step = self.g, 1
        while step * 1000 <= top:
            step *= 10
        cash_sign, label, sign = MOVES[title]
        other = g.bank if label == "Bank" else g.debt

        def preview(q):
            return [("Cash  %s > %s" % (short(g.cash), short(g.cash + cash_sign * q)), BLACK),
                    ("%s  %s > %s" % (label, short(other), short(other + sign * q)), BLACK)]

        info = ["Savings earn %d%% a day" % BANK_PCT] if label == "Bank" else ["Debt grows %d%% a day" % DEBT_PCT]
        if title == "Borrow":
            info.append("Limit " + short(top))
        self.app.push(AmountView(self.app, title, ACCENT, top, start, (step, step * 10), money,
                                 "", info, preview, done))
