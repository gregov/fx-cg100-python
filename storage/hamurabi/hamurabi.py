# hamurabi.py - Casio fx-CG100 (MicroPython 1.9.4, ASCII only)
import random
from casioplot import set_pixel, draw_string, clear_screen, show_screen, getkey

# Colors (R, G, B)
BG = (255, 250, 240)
INK = (30, 25, 20)
MUTED = (110, 100, 90)
ACCENT = (165, 65, 25)
GOLD = (205, 145, 20)
TEAL = (35, 115, 130)
CLAY = (175, 120, 75)
DARK_CLAY = (125, 80, 45)
WARN = (195, 35, 35)

# Keypad codes (10*row + col)
K_UP = 14
K_DOWN = 34
K_LEFT = 23
K_RIGHT = 25
K_OK = 24
K_EXE = 95
K_DEL = 64
DIGITS = {
    91: 0, 81: 1, 82: 2, 83: 3,
    71: 4, 72: 5, 73: 6,
    61: 7, 62: 8, 63: 9
}

def fill_box(x, y, w, h, col):
    x2 = min(384, x + w)
    y2 = min(192, y + h)
    for py in range(max(0, y), y2):
        for px in range(max(0, x), x2):
            set_pixel(px, py, col)

def wait_release():
    while getkey() is not None:
        pass

def wait_key():
    wait_release()
    while True:
        k = getkey()
        if k is not None:
            wait_release()
            return k

def wait_exe():
    while True:
        if wait_key() in (K_EXE, K_OK):
            return

def draw_bar(x, y, label, val, max_val, col):
    draw_string(x, y, label, INK, "small")
    bx = x + 36
    bw = 180
    fill_box(bx, y + 1, bw, 8, (225, 218, 205))
    fill = int(bw * min(1.0, max(0.0, float(val) / max_val)))
    if fill > 0:
        fill_box(bx, y + 1, fill, 8, col)
    draw_string(bx + bw + 6, y, str(val), INK, "small")

def draw_skyline(pop):
    # Ground line at y=188
    fill_box(0, 188, 384, 4, DARK_CLAY)
    if pop <= 0:
        return
    # Central ziggurat (1 to 3 tiers based on pop)
    tiers = 1 + min(2, pop // 70)
    for t in range(tiers):
        w = 64 - t * 18
        h = 9
        zx = 192 - (w // 2)
        zy = 188 - (t + 1) * h
        fill_box(zx, zy, w, h, CLAY)
        fill_box(zx, zy, w, 1, DARK_CLAY)
        fill_box(zx, zy, 1, h, DARK_CLAY)
    # Flanking mud-brick huts (up to 12)
    huts = min(12, max(1, pop // 14))
    offsets = (-52, 42, -74, 64, -96, 86, -118, 108, -140, 130, -162, 152)
    for i in range(huts):
        hx = 192 + offsets[i]
        hh = 8 + (i % 3) * 3
        hy = 188 - hh
        fill_box(hx, hy, 14, hh, CLAY)
        fill_box(hx + 5, hy + hh - 4, 3, 4, DARK_CLAY)

def draw_report(yr, starved, imm, pop, acres, yld, rats, grain, plague):
    fill_box(0, 0, 384, 192, BG)
    draw_string(8, 6, "YEAR " + str(yr), ACCENT, "large")
    draw_string(280, 10, "SUMERIA", MUTED, "small")
    if plague:
        draw_string(135, 10, "! PLAGUE STRUCK !", WARN, "small")
    fill_box(8, 28, 368, 1, DARK_CLAY)

    draw_string(8, 34, "Starved: " + str(starved), INK, "small")
    draw_string(196, 34, "Yield:    " + str(yld) + " bu/ac", INK, "small")
    draw_string(8, 46, "Joined:  " + str(imm), INK, "small")
    draw_string(196, 46, "Rats ate: " + str(rats) + " bu", INK, "small")
    draw_string(8, 58, "People:  " + str(pop), INK, "small")
    draw_string(196, 58, "Store:    " + str(grain) + " bu", INK, "small")
    draw_string(8, 70, "Land:    " + str(acres) + " ac", INK, "small")

    draw_bar(8, 90, "PPL", pop, 250, TEAL)
    draw_bar(8, 104, "LND", acres, 2000, CLAY)
    draw_bar(8, 118, "GRN", grain, 6000, GOLD)

    draw_skyline(pop)
    draw_string(272, 138, "[EXE] Decree", ACCENT, "small")
    show_screen()

def get_decisions(yr, pop, acres, grain, price):
    # Three decisions edited on one screen:
    #   UP/DOWN pick a row, LEFT/RIGHT nudge the quantity by STEP,
    #   0-9 type a value, DEL erases a digit, EXE confirms all three.
    vals = [0, 0, 0]  # buy/sell acres (signed), feed bu, plant acres
    labels = ["1. Buy/Sell acres", "2. Feed people (bu)", "3. Plant seed (ac)"]
    maxdig = [4, 5, 4]
    rowy = [56, 78, 100]
    sel = 0
    STEP = 10

    def evaluate():
        d_acres, feed, plant = vals
        a2 = acres + d_acres
        g2 = grain - d_acres * price
        seed = (plant + 1) // 2
        g_left = g2 - feed - seed
        err_row = -1
        msg = ""
        if a2 < 0:
            err_row, msg = 0, "Cannot sell more land than you own!"
        elif g2 < 0:
            err_row, msg = 0, "Not enough grain to buy that land!"
        elif feed > g2:
            err_row, msg = 1, "Exceeds grain in store!"
        elif plant > a2:
            err_row, msg = 2, "You only own " + str(a2) + " acres!"
        elif plant > pop * 10:
            err_row, msg = 2, "Not enough people (10 ac/person)!"
        elif seed > g2 - feed:
            err_row, msg = 2, "Not enough grain for seed!"
        return a2, g_left, err_row, msg

    def draw():
        a2, g_left, err_row, msg = evaluate()
        fill_box(0, 0, 384, 192, BG)
        draw_string(8, 6, "YEAR " + str(yr) + " - ROYAL DECREE", ACCENT, "medium")
        fill_box(8, 24, 368, 1, DARK_CLAY)
        draw_string(8, 30, "Land trades at " + str(price) + " bu/ac.", INK, "small")
        for i in range(3):
            y = rowy[i]
            if i == sel:
                fill_box(4, y - 2, 372, 16, (238, 230, 214))
                draw_string(8, y, ">", ACCENT, "small")
            draw_string(20, y, labels[i], INK, "small")
            vcol = ACCENT if i == sel else INK
            if i == 0 and vals[i] > 0:
                vs = "+" + str(vals[i])
            else:
                vs = str(vals[i])
            draw_string(300, y, vs, vcol, "small")
        fill_box(8, 120, 368, 1, DARK_CLAY)
        g_col = WARN if g_left < 0 else INK
        draw_string(8, 126, "Grain left: " + str(g_left) + " bu", g_col, "small")
        draw_string(230, 126, "Land: " + str(a2) + " ac", INK, "small")
        draw_string(8, 140, "Max farm: " + str(pop * 10) + " ac (1 bu/2 ac)", MUTED, "small")
        if msg:
            draw_string(8, 154, msg, WARN, "small")
        draw_string(8, 174, "[^v] Row  [<>] +/-10  [0-9] Type  [EXE] OK", MUTED, "small")
        show_screen()

    while True:
        draw()
        k = wait_key()
        if k == K_UP:
            sel = (sel - 1) % 3
        elif k == K_DOWN:
            sel = (sel + 1) % 3
        elif k == K_LEFT:
            vals[sel] -= STEP
            if sel != 0 and vals[sel] < 0:
                vals[sel] = 0
        elif k == K_RIGHT:
            vals[sel] += STEP
        elif k in DIGITS:
            cur = abs(vals[sel])
            if len(str(cur)) < maxdig[sel]:
                vals[sel] = cur * 10 + DIGITS[k]
        elif k == K_DEL:
            v = vals[sel]
            a = abs(v) // 10
            vals[sel] = -a if v < 0 else a
        elif k in (K_EXE, K_OK):
            a2, g_left, err_row, msg = evaluate()
            if err_row < 0:
                d_acres, feed, plant = vals
                seed = (plant + 1) // 2
                return a2, grain - d_acres * price - feed - seed, feed, plant
            sel = err_row

def draw_end(yr, pop, acres, tot_starved, avg_pct, impeached):
    fill_box(0, 0, 384, 192, BG)
    if impeached:
        draw_string(8, 6, "IMPEACHED! (YEAR " + str(yr) + ")", WARN, "large")
        draw_string(8, 34, "Over 45% starved in one year.", INK, "small")
        draw_string(8, 48, "The people have overthrown you.", INK, "small")
    else:
        draw_string(8, 6, "REIGN COMPLETE", ACCENT, "large")
        ac_per = round(float(acres) / max(1, pop), 1)
        draw_string(8, 34, "Final Pop: " + str(pop) + "   Land/Ppl: " + str(ac_per), INK, "small")
        draw_string(8, 48, "Starved: " + str(tot_starved) + " (" + str(round(avg_pct, 1)) + "%/yr)", INK, "small")
        if avg_pct > 33.0 or ac_per < 7.0:
            grade = "TYRANT - Worse than Nero!"
        elif avg_pct > 10.0 or ac_per < 9.0:
            grade = "HARSH - Heavy-handed ruler."
        elif avg_pct > 3.0 or ac_per < 10.0:
            grade = "STEWARD - Fair and steady."
        else:
            grade = "GREAT KING - Golden age of Ur!"
        draw_string(8, 68, grade, TEAL, "medium")

    draw_skyline(0 if impeached else pop)
    draw_string(8, 138, "[EXE] Play Again", ACCENT, "small")
    draw_string(290, 138, "[AC] Quit", MUTED, "small")
    show_screen()

def play_game():
    pop = 100
    acres = 1000
    grain = 2800
    starved = 0
    imm = 5
    yld = 3
    rats = 200
    plague = False
    tot_starved = 0
    pct_sum = 0.0

    for yr in range(1, 11):
        draw_report(yr, starved, imm, pop, acres, yld, rats, grain, plague)
        wait_exe()

        price = random.randint(17, 26)
        acres, grain, feed, plant = get_decisions(yr, pop, acres, grain, price)

        # Harvest & Rats
        yld = random.randint(1, 5)
        harvest = plant * yld
        rats = 0
        if random.randint(1, 5) == 1:
            rats = grain // random.randint(2, 5)
        grain = max(0, grain - rats + harvest)

        # Population dynamics
        imm = int((20 * acres + grain) / (100.0 * pop) + 1)
        fed_ppl = feed // 20
        plague = (random.randint(1, 100) <= 15)

        if pop > fed_ppl:
            starved = pop - fed_ppl
            yr_pct = (100.0 * starved) / pop
            if yr_pct > 45.0:
                draw_end(yr, 0, acres, tot_starved + starved, 100.0, True)
                return
            tot_starved += starved
            pct_sum += yr_pct
            pop = fed_ppl
        else:
            starved = 0

        if plague:
            pop //= 2
        pop += imm

    draw_end(10, pop, acres, tot_starved, pct_sum / 10.0, False)

def main():
    try:
        while True:
            play_game()
            wait_exe()
    except KeyboardInterrupt:
        clear_screen()
        show_screen()

main()
