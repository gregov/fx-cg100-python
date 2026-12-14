# rogue.py - Entry point for Casio fx-CG100 Rogue port (run via: import rogue)
import random
import casioplot
from rmap import DungeonMap, W, H, C_MSG, C_ITEM, C_MON, C_PLAYER, C_HUD
from rmob import ItemRegistry, spawn_monsters, spawn_items, attack_monster, step_monsters

KEY_UP = 14
KEY_DOWN = 34
KEY_LEFT = 23
KEY_RIGHT = 25
KEY_OK = 24
KEY_EXE = 95
DIGIT_KEYS = {81: 0, 82: 1, 83: 2, 71: 3, 72: 4, 73: 5, 61: 6, 62: 7, 63: 8}
KEY_ZERO = 91

def wait_key():
    while casioplot.getkey() is not None:
        for _ in range(150):
            pass
    while True:
        k = casioplot.getkey()
        if k is not None:
            while casioplot.getkey() is not None:
                for _ in range(150):
                    pass
            return k
        for _ in range(250):
            pass

def new_player():
    return {
        "x": 1, "y": 1, "lv": 1, "xp": 0,
        "hp": 16, "mhp": 16, "str": 15, "arm": 3,
        "gold": 0, "food": 100, "depth": 1,
        "turns": 0, "kills": 0, "killer": "Starvation", "last_hit": 1
    }

def new_floor(dmap, player):
    px, py = dmap.generate()
    player["x"] = px
    player["y"] = py
    mons = spawn_monsters(dmap, player["depth"], px, py)
    items = spawn_items(dmap, player["depth"], px, py)
    dmap.compute_fov(px, py)
    return mons, items

def open_inventory(dmap, player, inv, reg, mons):
    dmap.reset_screen()
    dmap.draw_line_text(0, "INVENTORY: 1-9 Use, EXE Cancel", C_MSG)
    for i in range(9):
        if i < len(inv):
            kind, rname, chg = inv[i]
            desc = reg.describe(kind, rname)
            if kind == "/":
                desc += " (%d)" % chg
            line = "%d) %s %s" % (i + 1, kind, desc)
            dmap.draw_line_text(i + 2, line, C_ITEM)
        else:
            dmap.draw_line_text(i + 2, "%d) ---" % (i + 1), (70, 70, 80))
    casioplot.show_screen()
    k = wait_key()
    msg = "Closed pack."
    if k in DIGIT_KEYS and DIGIT_KEYS[k] < len(inv):
        idx = DIGIT_KEYS[k]
        kind, rname, chg = inv[idx]
        msg = use_item(dmap, player, inv, idx, reg, mons)
    dmap.reset_screen()
    return msg

def use_item(dmap, player, inv, idx, reg, mons):
    kind, rname, chg = inv[idx]
    if kind == "%":
        inv.pop(idx)
        player["food"] = min(120, player["food"] + 55)
        return "You eat the ration. Tastes dry (+55 Food)."
    if kind == "!":
        inv.pop(idx)
        reg.identify(rname)
        if rname == "Healing":
            player["hp"] = min(player["mhp"], player["hp"] + 7)
            return "Potion of Healing! (+7 HP)"
        if rname == "Extra Healing":
            player["hp"] = player["mhp"]
            return "Potion of Extra Healing! Full HP!"
        if rname == "Gain Strength":
            player["str"] += 1
            return "Potion of Gain Strength! Str:%d" % player["str"]
        player["hp"] -= 4
        player["killer"] = "Poison potion"
        player["last_hit"] = 4
        return "Aack! Potion of Poison! (-4 HP)"
    if kind == "?":
        inv.pop(idx)
        reg.identify(rname)
        if rname == "Identify":
            for it in inv:
                reg.identify(it[1])
            return "Scroll of Identify! Pack revealed."
        if rname == "Teleport":
            rx, ry, rw, rh = random.choice(dmap.rooms)
            player["x"] = rx + rw // 2
            player["y"] = ry + rh // 2
            dmap.compute_fov(player["x"], player["y"])
            return "Scroll of Teleport! Space warps!"
        if rname == "Enchant Armor":
            player["arm"] += 1
            return "Scroll of Enchant Armor! Arm:%d" % player["arm"]
        for i in range(W * H):
            if dmap.tiles[i] != " " and dmap.vis[i] == 0:
                dmap.vis[i] = 1
        return "Scroll of Magic Mapping! Layout known."
    if kind == "/":
        if chg <= 0:
            return "The wand clicks emptily."
        inv[idx][2] -= 1
        for m in mons:
            if abs(m[1] - player["x"]) + abs(m[2] - player["y"]) <= 4:
                m[3] -= 8
                if m[3] <= 0:
                    mons.remove(m)
                    player["kills"] += 1
                    return "Zap! %s vaporized!" % m[7]
                return "Zap! %s scorched for 8 dmg!" % m[7]
        return "A bolt sparks into the stone."
    return "Nothing happens."

def inspect_mode(dmap, player, mons):
    str_mod = (player["str"] - 10) // 2
    target = None
    for m in mons:
        if dmap.vis[m[2] * W + m[1]] == 2:
            target = m
            break
    if target is None:
        return "Inspect: No visible foes. Atk:1d6%+d" % str_mod
    hit_pct = min(95, max(5, (21 - (target[5] - str_mod)) * 5))
    return "%s HP:%d AC:%d | Hit:%d%% Dmg:1d6%+d" % (
        target[7], target[3], target[5], hit_pct, str_mod
    )

def death_screen(dmap, player):
    dmap.reset_screen()
    dmap.draw_line_text(2, "       ###################", C_MON)
    dmap.draw_line_text(3, "       #   R . I . P .   #", C_MON)
    dmap.draw_line_text(4, "       ###################", C_MON)
    dmap.draw_line_text(6, "Slain by %s on depth %d" % (player["killer"], player["depth"]), C_PLAYER)
    dmap.draw_line_text(8, "Final Lv:%d  Gold:%d  Kills:%d" % (player["lv"], player["gold"], player["kills"]), C_HUD)
    dmap.draw_line_text(9, "Strength:%d  Armor:%d Turns:%d" % (player["str"], player["arm"], player["turns"]), C_HUD)
    dmap.draw_line_text(11, "(Permadeath active - run erased)", C_MSG)
    dmap.draw_line_text(14, "   [ EXE: New Run | AC: Quit ]", C_ITEM)
    casioplot.show_screen()
    while True:
        k = wait_key()
        if k == KEY_EXE:
            return True

def quit_screen(dmap, player):
    dmap.reset_screen()
    dmap.draw_line_text(6, "Run abandoned on Depth %d." % player["depth"], C_MSG)
    dmap.draw_line_text(8, "Gold:%d  Kills:%d  Turns:%d" % (player["gold"], player["kills"], player["turns"]), C_HUD)
    dmap.draw_line_text(11, "Thanks for playing Rogue!", C_PLAYER)
    casioplot.show_screen()

def main():
    dmap = DungeonMap()
    try:
        while True:
            player = new_player()
            reg = ItemRegistry()
            inv = [["%", "Food", 1], ["!", random.choice(["Healing", "Gain Strength"]), 1]]
            mons, items = new_floor(dmap, player)
            dmap.reset_screen()
            msg = "Depth 1: Arrows move, OK pack, 0 inspect."
            while player["hp"] > 0:
                dmap.render(player, mons, items, msg)
                k = wait_key()
                msg = ""
                if k == KEY_OK:
                    msg = open_inventory(dmap, player, inv, reg, mons)
                    continue
                if k == KEY_ZERO:
                    msg = inspect_mode(dmap, player, mons)
                    continue
                if k == KEY_EXE:
                    if (player["x"], player["y"]) == dmap.stairs:
                        player["depth"] += 1
                        mons, items = new_floor(dmap, player)
                        dmap.reset_screen()
                        msg = "You descend to Depth %d..." % player["depth"]
                    else:
                        msg = "Find '>' stairs to descend."
                    continue
                dx, dy = 0, 0
                if k == KEY_UP:
                    dy = -1
                elif k == KEY_DOWN:
                    dy = 1
                elif k == KEY_LEFT:
                    dx = -1
                elif k == KEY_RIGHT:
                    dx = 1
                else:
                    continue
                nx, ny = player["x"] + dx, player["y"] + dy
                hit_mon = None
                for m in mons:
                    if m[1] == nx and m[2] == ny:
                        hit_mon = m
                        break
                acted = False
                if hit_mon is not None:
                    killed, msg = attack_monster(player, hit_mon)
                    if killed:
                        mons.remove(hit_mon)
                    acted = True
                elif dmap.is_walkable(nx, ny):
                    player["x"] = nx
                    player["y"] = ny
                    dmap.compute_fov(nx, ny)
                    acted = True
                    for it in list(items):
                        if it[1] == nx and it[2] == ny:
                            if it[0] == "*":
                                player["gold"] += it[4]
                                items.remove(it)
                                msg = "Picked up %d gold." % it[4]
                            elif len(inv) < 9:
                                inv.append([it[0], it[3], it[4]])
                                items.remove(it)
                                msg = "Got: %s." % reg.describe(it[0], it[3])
                            else:
                                msg = "Pack full!"
                    if not msg and (nx, ny) == dmap.stairs:
                        msg = "Stairs down ('>'). Press EXE."
                if acted:
                    player["turns"] += 1
                    player["food"] -= 1
                    if player["food"] <= 0:
                        player["food"] = 0
                        player["hp"] -= 1
                        player["killer"] = "Starvation"
                        msg = "Starving! (-1 HP)"
                    elif player["turns"] % 8 == 0 and player["hp"] < player["mhp"]:
                        player["hp"] += 1
                    m_msg = step_monsters(dmap, player, mons)
                    if m_msg:
                        msg = (msg + " " + m_msg).strip()
            if not death_screen(dmap, player):
                break
    except KeyboardInterrupt:
        quit_screen(dmap, player)

main()
