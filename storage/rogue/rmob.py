# rmob.py - Monsters, combat math, and item identification for fx-CG100
import random

# Monster templates: (glyph, name, base_hp, atk_die, ac, xp)
MON_DEFS = [
    ("K", "Kobold", 6, 4, 10, 5),
    ("H", "Hobgoblin", 11, 6, 12, 12),
    ("Z", "Zombie", 14, 6, 9, 15),
    ("O", "Orc", 18, 8, 13, 25),
    ("D", "Dragon", 32, 12, 15, 80)
]

POTION_TYPES = ["Healing", "Extra Healing", "Gain Strength", "Poison"]
POTION_COLORS = ["blue", "red", "green", "amber"]
SCROLL_TYPES = ["Identify", "Teleport", "Enchant Armor", "Magic Mapping"]
SCROLL_LABELS = ["ZELGO MER", "JUYED AWK", "NR 9", "XIXAXA"]

class ItemRegistry:
    def __init__(self):
        p_cols = list(POTION_COLORS)
        s_lbls = list(SCROLL_LABELS)
        self._shuffle(p_cols)
        self._shuffle(s_lbls)
        self.pot_alias = {}
        self.scr_alias = {}
        self.known = {}
        for i in range(len(POTION_TYPES)):
            self.pot_alias[POTION_TYPES[i]] = p_cols[i] + " potion"
        for i in range(len(SCROLL_TYPES)):
            self.scr_alias[SCROLL_TYPES[i]] = 'scroll "' + s_lbls[i] + '"'

    def _shuffle(self, lst):
        for i in range(len(lst) - 1, 0, -1):
            j = random.randint(0, i)
            lst[i], lst[j] = lst[j], lst[i]

    def describe(self, kind, real_name):
        if kind == "%":
            return "Ration of food"
        if kind == "/":
            return "Wand of Magic Missile"
        if real_name in self.known:
            if kind == "!":
                return "Potion of " + real_name
            return "Scroll of " + real_name
        if kind == "!":
            return "Unidentified " + self.pot_alias[real_name]
        return "Unidentified " + self.scr_alias[real_name]

    def identify(self, real_name):
        self.known[real_name] = True

def spawn_monsters(dmap, depth, px, py):
    monsters = []
    max_tier = min(len(MON_DEFS) - 1, depth // 2 + 1)
    count = min(7, 3 + depth // 2)
    for _ in range(count):
        rx, ry, rw, rh = random.choice(dmap.rooms)
        mx = random.randint(rx + 1, rx + rw - 2)
        my = random.randint(ry + 1, ry + rh - 2)
        if (mx == px and my == py) or (mx, my) == dmap.stairs:
            continue
        tier = random.randint(0, max_tier)
        g, name, hp, die, ac, xp = MON_DEFS[tier]
        # [glyph, x, y, hp, die, ac, xp, name]
        monsters.append([g, mx, my, hp + depth, die, ac, xp, name])
    return monsters

def spawn_items(dmap, depth, px, py):
    items = []
    for _ in range(random.randint(4, 6)):
        rx, ry, rw, rh = random.choice(dmap.rooms)
        ix = random.randint(rx + 1, rx + rw - 2)
        iy = random.randint(ry + 1, ry + rh - 2)
        if (ix == px and iy == py):
            continue
        roll = random.randint(1, 10)
        if roll <= 3:
            items.append(["*", ix, iy, "Gold", random.randint(10, 25 + depth * 5)])
        elif roll <= 5:
            items.append(["%", ix, iy, "Food", 1])
        elif roll <= 8:
            items.append(["!", ix, iy, random.choice(POTION_TYPES), 1])
        elif roll == 9:
            items.append(["?", ix, iy, random.choice(SCROLL_TYPES), 1])
        else:
            items.append(["/", ix, iy, "Wand", 3])
    return items

def attack_monster(player, mon):
    str_mod = (player["str"] - 10) // 2
    roll = random.randint(1, 20)
    if roll + str_mod >= mon[5] or roll == 20:
        dmg = max(1, random.randint(1, 6) + str_mod)
        mon[3] -= dmg
        if mon[3] <= 0:
            player["xp"] += mon[6]
            player["kills"] += 1
            msg = "Hit %s (%d)! Slain! (+%d XP)" % (mon[7], dmg, mon[6])
            if player["xp"] >= player["lv"] * 25:
                player["lv"] += 1
                player["mhp"] += 4
                player["hp"] = player["mhp"]
                msg = "Level up! Now Lv:%d!" % player["lv"]
            return True, msg
        return False, "Hit %s for %d dmg (HP:%d)." % (mon[7], dmg, mon[3])
    return False, "Missed %s (d20:%d+%d vs AC:%d)." % (mon[7], roll, str_mod, mon[5])

def step_monsters(dmap, player, monsters):
    msg = ""
    occupied = set((m[1], m[2]) for m in monsters)
    for m in monsters:
        dx = player["x"] - m[1]
        dy = player["y"] - m[2]
        dist = abs(dx) + abs(dy)
        if dist == 1:
            roll = random.randint(1, 20)
            if roll + 2 >= 10 + player["arm"]:
                dmg = random.randint(1, m[4])
                player["hp"] -= dmg
                player["killer"] = m[7]
                player["last_hit"] = dmg
                msg = "%s hits you for %d dmg!" % (m[7], dmg)
            else:
                msg = "%s swings and misses." % m[7]
        elif dist <= 7:
            sx = 0 if dx == 0 else (1 if dx > 0 else -1)
            sy = 0 if dy == 0 else (1 if dy > 0 else -1)
            nx, ny = m[1] + sx, m[2]
            if sx != 0 and dmap.is_walkable(nx, ny) and (nx, ny) not in occupied:
                occupied.remove((m[1], m[2]))
                m[1] = nx
                occupied.add((nx, ny))
            else:
                nx, ny = m[1], m[2] + sy
                if sy != 0 and dmap.is_walkable(nx, ny) and (nx, ny) not in occupied:
                    occupied.remove((m[1], m[2]))
                    m[2] = ny
                    occupied.add((nx, ny))
    return msg
