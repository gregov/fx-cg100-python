import random
import casioplot
import ot_gfx as g
import ot_events as evm

STORE_ITEMS = [
    ("Oxen (pair)", 40, "oxen", 1),
    ("Food (50 lb)", 20, "food", 50),
    ("Bullets (20)", 15, "bullets", 20),
    ("Spare part", 25, "parts", 1),
    ("Leave store", 0, "done", 0),
]

PACE_NAMES = ["Steady", "Grueling"]
PACE_MILES = [16, 24]
PACE_HP_LOSS = [2, 6]

RATION_NAMES = ["Meager", "Normal", "Filling"]
RATION_UNITS = [1, 2, 3]
RATION_HP_MOD = [-3, 0, 2]


def new_state():
    return {
        "miles": 0,
        "day": 1,
        "food": 100,
        "cash": 160,
        "bullets": 40,
        "oxen": 2,
        "parts": 1,
        "pace": 0,
        "rations": 1,
        "party": [
            {"name": "Jed", "hp": 100},
            {"name": "Clara", "hp": 100},
            {"name": "Sam", "hp": 100},
            {"name": "Tess", "hp": 100},
        ],
        "msg": "Outfitting at Independence, MO.",
        "river_done": False,
    }


def draw_header(title_s, sub_s):
    g.clear_rect(0, 0, g.W, 42, g.BG)
    casioplot.draw_string(8, 2, title_s, g.FG, "large")
    casioplot.draw_string(210, 12, sub_s, g.DIM, "small")
    g.draw_hline(0, 40, g.W, g.FG)


def draw_store_screen(st, cur):
    casioplot.clear_screen()
    draw_header("OREGON TRAIL", "INDEPENDENCE")
    redraw_store_list(st, cur)
    redraw_store_cash(st)
    casioplot.show_screen()


def redraw_store_list(st, cur):
    g.clear_rect(8, 46, 260, 140, g.BG)
    for i in range(len(STORE_ITEMS)):
        name, cost, key, amt = STORE_ITEMS[i]
        y = 50 + i * 24
        prefix = ">" if i == cur else " "
        col = g.ACC if i == cur else g.FG
        if cost > 0:
            line = "%s %-14s $%d" % (prefix, name, cost)
        else:
            line = "%s %s" % (prefix, name)
        casioplot.draw_string(10, y, line, col, "small")
        if key != "done":
            have_txt = "x%d" % st[key]
            casioplot.draw_string(220, y, have_txt, g.DIM, "small")


def redraw_store_cash(st):
    g.clear_rect(272, 46, 108, 140, g.BG)
    g.draw_box(274, 48, 104, 134, g.FG)
    casioplot.draw_string(282, 56, "CASH: $%d" % st["cash"], g.OKC, "small")
    casioplot.draw_string(282, 76, "Oxen: %d" % st["oxen"], g.FG, "small")
    casioplot.draw_string(282, 94, "Food: %d" % st["food"], g.FG, "small")
    casioplot.draw_string(282, 112, "Bul : %d" % st["bullets"], g.FG, "small")
    casioplot.draw_string(282, 130, "Part: %d" % st["parts"], g.FG, "small")
    casioplot.draw_string(282, 154, "UP/DN move", g.DIM, "small")
    casioplot.draw_string(282, 166, "EXE buy", g.DIM, "small")


def run_store(st):
    cur = 0
    draw_store_screen(st, cur)
    while True:
        k = g.wait_key()
        if k == 14:
            cur = (cur - 1) % len(STORE_ITEMS)
            redraw_store_list(st, cur)
            casioplot.show_screen()
        elif k == 34:
            cur = (cur + 1) % len(STORE_ITEMS)
            redraw_store_list(st, cur)
            casioplot.show_screen()
        elif k == 95 or k == 24:
            name, cost, key, amt = STORE_ITEMS[cur]
            if key == "done":
                if st["oxen"] < 1:
                    st["msg"] = "Need at least 1 ox!"
                    redraw_store_cash(st)
                    casioplot.show_screen()
                else:
                    st["msg"] = "Rolled west from Independence."
                    return
            elif st["cash"] >= cost:
                st["cash"] = st["cash"] - cost
                st[key] = st[key] + amt
                redraw_store_list(st, cur)
                redraw_store_cash(st)
                casioplot.show_screen()
            else:
                st["msg"] = "Short on cash!"
                redraw_store_cash(st)
                casioplot.show_screen()


def draw_travel_scene(st):
    # Top scene: horizon + wagon + progress bar (y=0..78)
    g.clear_rect(0, 0, g.W, 78, g.BG)
    g.draw_hline(0, 52, g.W, g.FG)
    ratio = st["miles"] / 2000.0
    wx = 12 + int(ratio * 340)
    g.draw_wagon(wx, 42, g.FG)
    casioplot.draw_string(10, 6, "OREGON TRAIL", g.FG, "medium")
    casioplot.draw_string(230, 10, "%d/2000 mi" % st["miles"], g.ACC, "small")
    g.draw_bar(10, 60, 364, 12, ratio, g.OKC)


def draw_travel_status(st):
    # Middle panel: status strip + landmark + message (y=78..146)
    g.clear_rect(0, 78, g.W, 68, g.BG)
    g.draw_hline(0, 78, g.W, g.FG)
    hp = evm.avg_health(st)
    _, lm = evm.next_milestone(st["miles"])
    s1 = "Day:%d Food:%d HP:%d%%" % (st["day"], st["food"], hp)
    s2 = "Pace:%s Next:%s" % (PACE_NAMES[st["pace"]], lm)
    casioplot.draw_string(10, 84, s1, g.FG, "small")
    casioplot.draw_string(10, 100, s2, g.DIM, "small")
    casioplot.draw_string(10, 118, st["msg"][:45], g.ACC, "small")


def draw_travel_menu():
    # Bottom panel: 1-key menu (y=146..192)
    g.clear_rect(0, 146, g.W, 46, g.BG)
    g.draw_hline(0, 146, g.W, g.FG)
    casioplot.draw_string(10, 154, "1:Continue  2:Rations", g.FG, "small")
    casioplot.draw_string(10, 172, "3:Hunt      4:Rest", g.FG, "small")


def draw_travel_full(st):
    casioplot.clear_screen()
    draw_travel_scene(st)
    draw_travel_status(st)
    draw_travel_menu()
    casioplot.show_screen()


def run_event_card(st, ev):
    g.clear_rect(12, 24, 360, 144, g.BG)
    g.draw_box(12, 24, 360, 144, g.FG)
    casioplot.draw_string(22, 32, ev["title"][:40], g.ACC, "small")
    casioplot.draw_string(22, 48, ev["body"][:42], g.FG, "small")
    y = 68
    for line, odds in ev["opts"]:
        casioplot.draw_string(22, y, line[:42], g.FG, "small")
        casioplot.draw_string(30, y + 12, odds[:40], g.DIM, "small")
        y = y + 28
    casioplot.show_screen()

    valid = {81: 0, 82: 1, 83: 2}
    while True:
        k = g.wait_key()
        if k in valid and valid[k] < len(ev["opts"]):
            st["msg"] = evm.apply_event_choice(st, ev, valid[k])
            return


def run_hunt(st):
    g.clear_rect(12, 24, 360, 144, g.BG)
    g.draw_box(12, 24, 360, 144, g.FG)
    if st["bullets"] < 5:
        casioplot.draw_string(24, 60, "Need 5+ bullets to hunt!", g.ACC, "small")
        casioplot.draw_string(24, 90, "Press any key...", g.DIM, "small")
        casioplot.show_screen()
        g.wait_key()
        st["msg"] = "Too few bullets to hunt."
        return

    st["bullets"] = st["bullets"] - 5
    st["day"] = st["day"] + 1
    glyph = random.choice(["^v^", "<o>", "/\\"])
    ax = random.randint(36, 320)
    ay = random.randint(56, 112)

    casioplot.draw_string(24, 32, "HUNT: Press EXE on target!", g.OKC, "small")
    casioplot.draw_string(ax, ay, glyph, g.FG, "medium")
    casioplot.show_screen()

    hit = False
    for _ in range(18):
        k = g.getkey()
        if k == 65:
            raise KeyboardInterrupt
        if k == 95 or k == 24:
            hit = True
            g.drain_keys()
            break
        g.pause_steps(18)

    g.clear_rect(14, 50, 356, 114, g.BG)
    if hit and random.randint(1, 100) <= 75:
        gain = random.randint(25, 65)
        st["food"] = st["food"] + gain
        st["msg"] = "Hit! +%d food (-5 bul, +1d)." % gain
        casioplot.draw_string(24, 72, "Good shot! +%d food" % gain, g.OKC, "medium")
    elif hit:
        st["msg"] = "Shot grazed brush; +0 food."
        casioplot.draw_string(24, 72, "Shot missed! +0 food", g.ACC, "medium")
    else:
        st["msg"] = "Animal bolted! +0 food."
        casioplot.draw_string(24, 72, "Too slow! +0 food", g.DIM, "medium")
    casioplot.show_screen()
    g.pause_steps(45)


def step_travel(st):
    st["day"] = st["day"] + 1
    ox_factor = 1.0 if st["oxen"] >= 2 else 0.6
    step_mi = int(PACE_MILES[st["pace"]] * ox_factor)
    st["miles"] = min(2000, st["miles"] + step_mi)

    alive = evm.alive_party(st)
    need_food = len(alive) * RATION_UNITS[st["rations"]]
    if st["food"] >= need_food:
        st["food"] = st["food"] - need_food
        hp_delta = PACE_HP_LOSS[st["pace"]] + RATION_HP_MOD[st["rations"]]
        if hp_delta > 0:
            evm.damage_random_member(st, hp_delta)
        elif hp_delta < 0:
            evm.heal_party(st, -hp_delta)
        st["msg"] = "Covered %d mi. Food -%d." % (step_mi, need_food)
    else:
        st["food"] = 0
        evm.damage_random_member(st, 12)
        st["msg"] = "Starving! -12HP, +%d mi." % step_mi

    draw_travel_scene(st)
    draw_travel_status(st)
    casioplot.show_screen()

    if st["miles"] >= 1650 and not st["river_done"]:
        st["river_done"] = True
        run_event_card(st, evm.make_river_event(st))
    elif random.randint(1, 100) <= 45:
        run_event_card(st, evm.make_random_event(st))


def end_screen(reason):
    casioplot.clear_screen()
    draw_header("TRAIL ENDED", "SUMMARY")
    casioplot.draw_string(16, 62, reason[:44], g.ACC, "small")
    casioplot.draw_string(16, 94, "Press any key to exit.", g.DIM, "small")
    casioplot.show_screen()
    g.wait_key()


def main():
    try:
        st = new_state()
        run_store(st)
        draw_travel_full(st)

        while st["miles"] < 2000 and evm.avg_health(st) > 0:
            k = g.wait_key()
            if k == 81:
                step_travel(st)
                draw_travel_status(st)
                casioplot.show_screen()
            elif k == 82:
                st["rations"] = (st["rations"] + 1) % len(RATION_NAMES)
                st["msg"] = "Rations: %s." % RATION_NAMES[st["rations"]]
                draw_travel_status(st)
                casioplot.show_screen()
            elif k == 83:
                run_hunt(st)
                draw_travel_scene(st)
                draw_travel_status(st)
                draw_travel_menu()
                casioplot.show_screen()
            elif k == 71:
                st["day"] = st["day"] + 1
                st["pace"] = 0
                evm.heal_party(st, 10)
                st["msg"] = "Camped 1d; crew +10HP."
                draw_travel_status(st)
                casioplot.show_screen()

        if st["miles"] >= 2000:
            end_screen("Reached Oregon City in %d days!" % st["day"])
        else:
            end_screen("Party perished on day %d at %d mi." % (st["day"], st["miles"]))
    except KeyboardInterrupt:
        end_screen("Aborted via AC. Trail ended cleanly.")


main()