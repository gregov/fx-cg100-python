# METRO DASH - 3-lane endless runner for fx-CG100 / Graph Math+ / fx-1AU Graph. LEFT/RIGHT: lane, UP/OK/EXE: jump
# red hurdles, DOWN: slide under yellow gates, AC/ON: quit. Trains: switch lanes. Keep under 300 lines (Python app limit).
from casioplot import *
from random import randint, random
W, H = 384, 192
CX, HZ, CAM, GY = 192, 40, 136, 176  # vanishing point; px from horizon down to the runner's feet; feet row
LW, D = 100, 20.0           # lane width in px at the runner's depth; scale at depth z is D/(z+D)
ZN, ZFAR, ZTIE, TIE, RAIL_TOP = -8.0, 130, 72, 8, 56  # near clip, spawn depth, sleepers, rails
SPEED0, SPEEDMAX, JUMP_V, GRAV, SLIDE_T, LANE_V = 2.2, 4.8, 0.12, 0.017, 12, 0.34  # depth/frame; jump ~14 frames
STAND, LOW, PD, TRAIN_H, HURDLE_TOP, GATE_LOW, GATE_TOP = 0.34, 0.16, 0.8, 0.62, 0.2, 0.24, 0.55  # PD: runner half depth
UP, DN, LT, RT, OK, EXE, DELAY = 14, 34, 23, 25, 24, 95, 0  # DELAY: raise this if the game runs too fast
JUMP_KEYS, HURDLE, GATE, TRAIN, COIN = (UP, OK, EXE), 1, 2, 3, 4
BK, GREY, BLUE, RED, YEL = (0, 0, 0), (110, 110, 110), (30, 80, 190), (215, 35, 35), (245, 190, 0)
RAIL, SLEEPER, CITY, POST, SHADOW = (95, 95, 105), (160, 125, 90), (165, 175, 200), (90, 90, 90), (160, 160, 160)
GOLD, GOLD2, GLASS, LAMP, TRAINS = (240, 180, 0), (175, 115, 0), (120, 190, 240), (255, 225, 60), ((30, 80, 190), (200, 60, 30), (20, 140, 80))
SKIN, HAIR, BAND, JACKET = (235, 185, 145), (70, 45, 25), (220, 30, 60), (0, 150, 135)
PANTS, SHOE, PACK, PACK2 = (40, 50, 110), (225, 225, 225), (250, 140, 20), (195, 95, 10)
TOP = ((-7, -25, 14, 13, JACKET), (-5, -24, 10, 9, PACK), (-5, -24, 10, 2, PACK2), (-4, -33, 8, 6, HAIR), (-4, -31, 8, 1, BAND), (-3, -27, 6, 2, SKIN))  # runner sprites from behind: (dx, dy, w, h, colour) from the feet
RUN_A = ((-5, -12, 4, 8, PANTS), (-5, -5, 4, 2, SHOE), (1, -12, 4, 10, PANTS), (1, -2, 4, 2, SHOE), (-9, -24, 2, 7, JACKET), (-9, -17, 2, 2, SKIN), (7, -22, 2, 7, JACKET), (7, -15, 2, 2, SKIN)) + TOP
RUN_B = ((-5, -12, 4, 10, PANTS), (-5, -2, 4, 2, SHOE), (1, -12, 4, 8, PANTS), (1, -5, 4, 2, SHOE), (-9, -22, 2, 7, JACKET), (-9, -15, 2, 2, SKIN), (7, -24, 2, 7, JACKET), (7, -17, 2, 2, SKIN)) + TOP
JUMP = ((-5, -12, 4, 6, PANTS), (-5, -7, 4, 2, SHOE), (1, -12, 4, 6, PANTS), (1, -7, 4, 2, SHOE), (-9, -31, 2, 7, JACKET), (-9, -33, 2, 2, SKIN), (7, -31, 2, 7, JACKET), (7, -33, 2, 2, SKIN)) + TOP
SLIDE = ((-7, -4, 14, 3, PANTS), (-9, -3, 4, 3, SHOE), (5, -3, 4, 3, SHOE), (-8, -12, 16, 9, JACKET), (-5, -14, 10, 7, PACK), (-5, -14, 10, 2, PACK2), (-4, -20, 8, 5, HAIR), (-4, -18, 8, 1, BAND), (-3, -15, 6, 1, SKIN))
RAILS = [  # rails never move: their x on every screen row, per lane, worked out once
         ([int(CX + (l - 1.25) * LW * ((y - HZ) / CAM)) for y in range(RAIL_TOP, H)],
          [int(CX + (l - 0.75) * LW * ((y - HZ) / CAM)) for y in range(RAIL_TOP, H)]) for l in range(3)]
SKYLINE, _x, _v = [], 0, 7  # city on the horizon: (x0, x1, top y), from a fixed pseudo-random list
while _x < W:
    _v = (_v * 37 + 11) % 101; _w = 12 + _v % 19
    SKYLINE.append((_x, min(W - 1, _x + _w), HZ - 6 - (_v * 7) % 19)); _x += _w
YMAX = H  # rows at or below this are not drawn (hides things behind trains)
def hline(x0, x1, y, c, step=1):
    y = int(y)
    if y < 0 or y >= YMAX: return
    for x in range(max(0, int(x0)), min(W - 1, int(x1)) + 1, step): set_pixel(x, y, c)
def vline(x, y0, y1, c):
    x = int(x)
    if 0 <= x < W:
        for y in range(max(0, int(y0)), min(YMAX - 1, int(y1)) + 1): set_pixel(x, y, c)
def rect(x, y, w, h, c):
    x0, y0, x1, y1 = max(0, int(x)), max(0, int(y)), min(W, int(x + w)), min(YMAX, int(y + h))
    for yy in range(y0, y1):
        for xx in range(x0, x1): set_pixel(xx, yy, c)
def line(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    dx, dy, sx, sy = abs(x1 - x0), -abs(y1 - y0), (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        if 0 <= x0 < W and 0 <= y0 < YMAX: set_pixel(x0, y0, c)
        if x0 == x1 and y0 == y1: return
        e2 = 2 * err
        if e2 >= dy: err += dy; x0 += sx
        if e2 <= dx: err += dx; y0 += sy
def text_c(s, y, c, size): draw_string(max(0, (W - len(s) * (6 if size == "small" else (8 if size == "medium" else 11))) // 2), y, s, c, size)
def key():
    try: return int(getkey())
    except: return 0
def wait_release():
    while key(): pass
def wait_press():
    while True:
        k = key()
        if k: return k
class Game: pass
def new_game():
    g = Game()
    g.dist, g.speed, g.frame, g.coins, g.lane, g.px = 0.0, SPEED0, 0, 0, 1, 1.0  # lane: heading for, px: drawn
    g.h, g.vy, g.air, g.slide, g.dive, g.bump, g.bside = 0.0, 0.0, False, 0, False, 0, 0  # dive: slide on landing
    g.obs, g.next_row, g.busy = [], 90.0, [-999.0, -999.0, -999.0]  # [kind, lane, front z, back z, extra]; lane ends
    return g
def score(g): return int(g.dist / 2) + 10 * g.coins
def make_row(g, s):
    # A lane is busy while a train (+ margin) is in it. Never 3 busy, no new outer train while the middle is busy.
    busy, m, kind = g.busy, 14 + g.speed * 6, [0, 0, 0]
    free = [busy[l] + m < s for l in range(3)]
    for l in (0, 2, 1):
        if not free[l]: continue
        r = random()
        if r < 0.4:
            n = 0
            for o in range(3):
                if o != l and (not free[o] or kind[o] == TRAIN): n += 1
            if n < 2 and (l == 1 or free[1]): kind[l] = TRAIN; continue
            r = 0.4 + 0.6 * random()
        if r < 0.6: kind[l] = HURDLE
        elif r < 0.77: kind[l] = GATE
    blocked = [l for l in range(3) if not free[l] or kind[l] == TRAIN]
    if len(blocked) == 2: kind = [kind[l] if l in blocked else 0 for l in range(3)]  # keep the one way out clear
    for l in range(3):
        if kind[l] == TRAIN:
            n = randint(16, 44); g.obs.append([TRAIN, l, s, s + n, randint(0, 2)]); busy[l] = s + n
        elif kind[l]: g.obs.append([kind[l], l, s, s + 0.6, 0])
    ok = [l for l in range(3) if free[l] and kind[l] in (0, HURDLE)]
    if random() < 0.65 and ok:
        l = ok[randint(0, len(ok) - 1)]
        for i in range(5):
            if kind[l] == HURDLE:  # an arc to catch by jumping
                z = s + (i - 2) * 3.5; g.obs.append([COIN, l, z, z, (0.14, 0.3, 0.38, 0.3, 0.14)[i]])
            else: g.obs.append([COIN, l, s + 6 + 4 * i, s + 6 + 4 * i, 0.1])
def beside(g, l):
    for o in g.obs:
        if o[0] == TRAIN and o[1] == l and o[2] - g.dist <= PD + 1 and o[3] - g.dist >= -PD: return True
    return False
def step(g, k):  # one frame; k is a newly pressed key (0 if none). Returns True on a crash.
    g.frame += 1
    if g.bump: g.bump -= 1
    if k == LT or k == RT:
        t = g.lane + (1 if k == RT else -1)
        if 0 <= t <= 2:
            if beside(g, t): g.bump, g.bside = 4, t - g.lane
            else: g.lane = t
    elif k in JUMP_KEYS:
        if not g.air: g.air, g.vy, g.slide = True, JUMP_V, 0
    elif k == DN:
        if g.air: g.vy, g.dive = min(g.vy, -0.1), True
        else: g.slide = SLIDE_T
    if g.px < g.lane: g.px = min(g.lane, g.px + LANE_V)
    elif g.px > g.lane: g.px = max(g.lane, g.px - LANE_V)
    if g.air:
        g.h += g.vy; g.vy -= GRAV
        if g.h <= 0:
            g.h, g.vy, g.air = 0.0, 0.0, False
            if g.dive: g.slide, g.dive = SLIDE_T, False
    elif g.slide: g.slide -= 1
    old = g.dist; g.dist += g.speed
    g.speed = min(SPEEDMAX, SPEED0 + g.dist / 2500)
    while g.next_row < g.dist + ZFAR:
        make_row(g, g.next_row)
        g.next_row += max(30.0, g.speed * 11) + randint(0, 24)
    # An obstacle hits if, during this frame, it swept through the runner's depth in their lane.
    top, keep, crash = g.h + (LOW if g.slide else STAND), [], None
    for o in g.obs:
        if o[2] - g.dist <= PD and o[3] - old >= -PD:
            kind, off = o[0], abs(g.px - o[1])
            if kind == COIN:
                if off < 0.5 and g.h <= o[4] + 0.06 and top >= o[4] - 0.06:
                    g.coins += 1; continue
            elif off < (0.6 if kind == TRAIN else 0.55):
                if (kind == TRAIN or (kind == HURDLE and g.h < HURDLE_TOP)
                        or (kind == GATE and top > GATE_LOW and g.h < GATE_TOP)): crash = o
        if o[3] - g.dist > ZN - 1: keep.append(o)
    g.obs = keep
    if crash and crash[2] - old > PD: g.dist = crash[2] - PD  # head-on: show the moment of impact
    return crash is not None
def clip_y(hide, z):  # top row of the trains in this lane that are nearer than depth z
    c = H
    for t in hide:
        if t[0] < z and t[1] < c: c = t[1]
    return c
def draw_rails(l, y0, y1):
    a, b = RAILS[l]
    for y in range(max(y0, RAIL_TOP), min(y1, H)): set_pixel(a[y - RAIL_TOP], y, RAIL); set_pixel(b[y - RAIL_TOP], y, RAIL)
def draw_train(o, dist, hide):
    global YMAX
    l, zf, zb = o[1], o[2] - dist, min(o[3] - dist, ZFAR + 40)
    if zb < ZN: return
    front = zf >= ZN; zf = max(zf, ZN)
    pf, pb = D / (zf + D), D / (zb + D)
    sf, sb, gf, gb = LW * pf, LW * pb, HZ + CAM * pf, HZ + CAM * pb
    tf, tb = gf - TRAIN_H * sf, gb - TRAIN_H * sb
    YMAX = clip_y(hide[l], zf)
    if tb >= YMAX: YMAX = H; return
    x, c = l - 1, TRAINS[o[4]]
    xlf, xrf, xlb, xrb = CX + (x - 0.4) * sf, CX + (x + 0.4) * sf, CX + (x - 0.4) * sb, CX + (x + 0.4) * sb
    line(xlf, tf, xlb, tb, c); line(xrf, tf, xrb, tb, c); hline(xlb, xrb, tb, c)  # roof
    if x:  # the side facing the middle
        xf, xb = (xrf, xrb) if x < 0 else (xlf, xlb)
        line(xf, gf, xb, gb, c); vline(xb, tb, gb, c); line(xf, gf - 0.3 * sf, xb, gb - 0.3 * sb, c)
    if front:
        hline(xlf, xrf, tf, c); hline(xlf, xrf, gf, c); vline(xlf, tf, gf, c); vline(xrf, tf, gf, c)
        if sf > 45: hline(xlf, xrf, tf + 1, c); vline(xlf + 1, tf, gf, c); vline(xrf - 1, tf, gf, c)
        if sf >= 14:
            xc, r = CX + x * sf, 0.07 * sf
            rect(xc - 0.28 * sf, gf - 0.54 * sf, 0.56 * sf, 0.15 * sf, GLASS)
            hline(xlf, xrf, gf - 0.3 * sf, c); hline(xlf, xrf, gf - 0.26 * sf, c)
            rect(xc - 0.3 * sf, gf - 0.18 * sf, r, r, LAMP); rect(xc + 0.3 * sf - r, gf - 0.18 * sf, r, r, LAMP)
            hline(xlf, xrf, gf - 0.06 * sf, c)
    YMAX = H
def draw_thing(o, z, hide, frame):  # hurdle, gate or coin
    global YMAX
    kind, l = o[0], o[1]
    if z < ZN: return
    p = D / (z + D); s, gy = LW * p, HZ + CAM * p
    xc = CX + (l - 1) * s
    top = gy - ((o[4] + 0.05) if kind == COIN else (GATE_TOP if kind == GATE else HURDLE_TOP)) * s
    YMAX = clip_y(hide[l], z)
    if top >= YMAX: YMAX = H; return
    if kind == COIN:
        r, x, y = int(0.05 * s + 0.5), int(xc), int(gy - o[4] * s)
        if r < 2: rect(x, y, 2, 2, GOLD)
        else:
            w = r if (frame >> 1) & 1 else max(1, r // 2)  # spinning
            for dy in range(-r, r + 1): hw = (r - abs(dy)) * w // r; hline(x - hw, x + hw, y + dy, GOLD)
            vline(x, y - r // 2, y + r // 2, GOLD2)
    else:
        x0, x1 = xc - 0.4 * s, xc + 0.4 * s
        if kind == HURDLE:
            yt, yb, seg = gy - HURDLE_TOP * s, gy - 0.09 * s, (x1 - x0) / 5
            for i in (0, 2, 4): rect(x0 + i * seg, yt, seg + 1, yb - yt + 1, RED)
            hline(x0, x1, yt, RED); hline(x0, x1, yb, RED)
        else:
            yt, yb, seg = gy - GATE_TOP * s, gy - 0.36 * s, (x1 - x0) / 6
            for i in (0, 2, 4): rect(x0 + i * seg, yb, seg + 1, 0.12 * s + 1, YEL)
            hline(x0, x1, yb, BK); hline(x0, x1, yb + 0.12 * s, BK); hline(x0, x1, yt, POST)
        vline(x0, yt, gy, POST); vline(x1, yt, gy, POST)
        if s > 40: vline(x0 + 1, yt, gy, POST); vline(x1 - 1, yt, gy, POST)
    YMAX = H
def draw_runner(g):
    x, y = int(CX + (g.px - 1) * LW), GY - int(g.h * LW)
    if g.air: hline(x - 7, x + 7, GY, SHADOW); hline(x - 5, x + 5, GY + 1, SHADOW)
    sprite = JUMP if g.air else (SLIDE if g.slide else (RUN_B if (g.frame >> 1) & 1 else RUN_A))
    for r in sprite: rect(x + r[0], y + r[1], r[2], r[3], r[4])
    if g.bump:  # a train is in the way
        bx = x + 13 * g.bside
        vline(bx, y - 30, y - 6, RED); vline(bx + g.bside, y - 26, y - 10, RED)
def render(g, msg=None):
    clear_screen(); dist = g.dist
    if msg is None:
        prev = HZ
        for b in SKYLINE:
            vline(b[0], min(prev, b[2]), max(prev, b[2]), CITY); hline(b[0], b[1], b[2], CITY, 2); prev = b[2]
    hide = ([], [], [])  # where trains cover each lane: (front z, top row, bottom row)
    for o in g.obs:
        if o[0] == TRAIN and o[3] - dist > ZN:
            zf, zb = max(o[2] - dist, ZN), min(o[3] - dist, ZFAR + 40)
            hide[o[1]].append((zf, int(HZ + (CAM - TRAIN_H * LW) * D / (zb + D)), int(HZ + CAM * D / (zf + D))))
    for l in range(3):
        y = RAIL_TOP
        for t in sorted(hide[l], key=lambda t: t[1]):
            draw_rails(l, y, t[1]); y = max(y, t[2] + 1)
        draw_rails(l, y, H)
    wz = TIE * int((dist + ZN) / TIE + 1)
    while wz - dist < ZTIE:  # sleepers
        p = D / (wz - dist + D)
        y, half = int(HZ + CAM * p), 0.36 * LW * p
        if y < H:
            for l in range(3):
                for t in hide[l]:
                    if t[1] <= y <= t[2]: break
                else: hline(CX + (l - 1) * LW * p - half, CX + (l - 1) * LW * p + half, y, SLEEPER, 2)
        wz += TIE
    me = False
    for o in sorted(g.obs, key=lambda o: -o[2]):  # far to near
        z = o[2] - dist
        if not me and z < 0: draw_runner(g); me = True
        if o[0] == TRAIN: draw_train(o, dist, hide)
        else: draw_thing(o, z, hide, g.frame)
    if not me: draw_runner(g)
    if msg is None:
        s = "COINS " + str(g.coins)
        draw_string(4, 2, "SCORE " + str(score(g)), BK, "small"); draw_string(W - 4 - 7 * len(s), 2, s, GOLD2, "small")
    else: text_c(msg[0], 4, RED, "medium"); text_c(msg[1], 26, BK, "small")
    show_screen()
def title():
    clear_screen()
    text_c("METRO DASH", 14, BLUE, "large")
    text_c("Run the rails. How far can you get?", 44, GREY, "small")
    y = 70
    for a, b in (("LEFT / RIGHT", "change lane"), ("UP / OK / EXE", "jump the red hurdles"), ("DOWN", "slide under yellow gates"),
                 ("Trains", "too tall: switch lanes!"), ("Coins", "+10 points each")):
        draw_string(70, y, a, BLUE, "small"); draw_string(170, y, b, BK, "small"); y += 16
    for r in RUN_A: rect(36 + r[0], 110 + r[1], r[2], r[3], r[4])
    text_c("Press any key to run", 166, RED, "medium")
    show_screen()
def main():
    title(); wait_release(); wait_press()  # wait_release: the EXE press that started the script
    best = 0
    while True:
        wait_release()
        g, last = new_game(), 0
        while True:
            k = key()
            if step(g, k if k != last else 0): break
            last = k
            render(g)
            for _ in range(DELAY): pass
        sc = score(g)
        line2 = "NEW BEST!" if sc > best else "Best " + str(best)
        best = max(best, sc)
        render(g, ("CRASH!  Score " + str(sc) + "  (" + str(g.coins) + " coins)", line2 + "   -   EXE: run again   other key: quit"))
        wait_release()
        if wait_press() not in (EXE, OK): break
    print("METRO DASH - best score:", best)
main()
