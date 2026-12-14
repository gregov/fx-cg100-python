import random

MILESTONES = [
    (400, "Fort Kearny"),
    (850, "Chimney Rock"),
    (1300, "Fort Bridger"),
    (1700, "Snake River"),
    (2000, "Oregon City"),
]


def next_milestone(miles):
    for m, name in MILESTONES:
        if miles < m:
            return m, name
    return 2000, "Oregon City"


def alive_party(st):
    return [p for p in st["party"] if p["hp"] > 0]


def damage_random_member(st, dmg):
    alive = alive_party(st)
    if not alive:
        return None
    p = random.choice(alive)
    p["hp"] = p["hp"] - dmg
    if p["hp"] < 0:
        p["hp"] = 0
    return p


def heal_party(st, pts):
    for p in st["party"]:
        if p["hp"] > 0:
            p["hp"] = min(100, p["hp"] + pts)


def avg_health(st):
    alive = alive_party(st)
    if not alive:
        return 0
    tot = 0
    for p in alive:
        tot = tot + p["hp"]
    return tot // len(alive)


def river_odds(st):
    # Ford 60%, Ferry 85%, Wait 95%
    ox_bonus = min(10, st["oxen"] * 2)
    ford_p = min(75, 50 + ox_bonus)
    ferry_p = 85 if st["cash"] >= 15 else 0
    return ford_p, ferry_p, 95


def make_river_event(st):
    ford_p, ferry_p, wait_p = river_odds(st)
    opts = [
        ("1. Ford river", "%d%% safe | -0d" % ford_p),
        ("2. Take ferry ($15)", "%d%% safe | -1d" % ferry_p if ferry_p else "Need $15 cash"),
        ("3. Camp & wait", "%d%% safe | +1d, -food" % wait_p),
    ]
    return {
        "title": "SNAKE RIVER CROSSING",
        "body": "Swift current ahead. Choose crossing:",
        "opts": opts,
        "kind": "river",
        "odds": (ford_p, ferry_p, wait_p),
    }


def make_random_event(st):
    roll = random.randint(1, 6)
    if roll == 1:
        p = random.choice(alive_party(st) or st["party"])
        return {
            "title": "ILLNESS ON TRAIL",
            "body": "%s has dysentery." % p["name"],
            "opts": [
                ("1. Push ahead", "55% -22HP | 0d"),
                ("2. Rest 1 day", "80% -8HP | +1d"),
            ],
            "kind": "ill",
            "target": p["name"],
        }
    if roll == 2:
        return {
            "title": "BROKEN AXLE",
            "body": "Front axle cracked on rut.",
            "opts": [
                ("1. Spare part", "100% fix if part>0"),
                ("2. Whittled brace", "65% ok, 35% -15mi"),
            ],
            "kind": "axle",
        }
    if roll == 3:
        return {
            "title": "HEAVY RAINSTORM",
            "body": "Mud slows wagon & chills crew.",
            "opts": [
                ("1. Drive through", "60% -12HP, -10mi"),
                ("2. Pitch camp", "90% -4HP, +1d"),
            ],
            "kind": "storm",
        }
    if roll == 4:
        return {
            "title": "THIEF AT CAMP",
            "body": "Straggler eyes food & cash.",
            "opts": [
                ("1. Fire warning shot", "70% safe | -2 bul"),
                ("2. Give up goods", "100% safe | -25 food"),
            ],
            "kind": "thief",
        }
    if roll == 5:
        return {
            "title": "BERRY GROVE",
            "body": "Wild berries line the creek.",
            "opts": [
                ("1. Gather all day", "85% +35 food | +1d"),
                ("2. Quick handful", "95% +12 food | 0d"),
            ],
            "kind": "berry",
        }
    return {
        "title": "ABANDONED CACHE",
        "body": "Crate left near sagebrush.",
        "opts": [
            ("1. Pry it open", "75% +$20 or +15 bul"),
            ("2. Leave & roll on", "100% safe | 0d"),
        ],
        "kind": "cache",
    }


def apply_event_choice(st, ev, idx):
    kind = ev["kind"]
    if kind == "river":
        ford_p, ferry_p, wait_p = ev["odds"]
        if idx == 0:
            if random.randint(1, 100) <= ford_p:
                return "Forded cleanly! Dry goods safe."
            st["food"] = max(0, st["food"] - 25)
            m = damage_random_member(st, 15)
            who = m["name"] if m else "Crew"
            return "Tipped! -25 food, %s -15HP." % who
        if idx == 1:
            if st["cash"] < 15:
                return "No $15 cash. Stayed on bank."
            st["cash"] = st["cash"] - 15
            st["day"] = st["day"] + 1
            if random.randint(1, 100) <= ferry_p:
                return "Ferry crossed safely. +1 day."
            st["food"] = max(0, st["food"] - 15)
            return "Rough ferry! -15 food, +1 day."
        st["day"] = st["day"] + 1
        st["food"] = max(0, st["food"] - st["rations"] * len(alive_party(st)))
        if random.randint(1, 100) <= wait_p:
            return "Water eased. +1 day, rations used."
        return "Waited; still choppy. +1 day."

    if kind == "ill":
        if idx == 0:
            st["miles"] = st["miles"] + 12
            if random.randint(1, 100) <= 55:
                m = damage_random_member(st, 22)
                who = m["name"] if m else "Crew"
                return "%s worsened (-22HP). +12mi." % who
            return "Tough stretch held. +12mi."
        st["day"] = st["day"] + 1
        if random.randint(1, 100) <= 80:
            m = damage_random_member(st, 8)
            who = m["name"] if m else "Crew"
            return "Rested 1d; %s -8HP." % who
        m = damage_random_member(st, 18)
        who = m["name"] if m else "Crew"
        return "Fever spiked! %s -18HP, +1d." % who

    if kind == "axle":
        if idx == 0:
            if st["parts"] > 0:
                st["parts"] = st["parts"] - 1
                return "Fitted spare axle. Ready!"
            return "No spare parts left! +1 day."
        st["day"] = st["day"] + 1
        if random.randint(1, 100) <= 65:
            return "Brace held for now. +1 day."
        st["miles"] = max(0, st["miles"] - 15)
        return "Brace slipped! Lost 15mi, +1d."

    if kind == "storm":
        if idx == 0:
            st["miles"] = max(0, st["miles"] - 10)
            if random.randint(1, 100) <= 60:
                m = damage_random_member(st, 12)
                who = m["name"] if m else "Crew"
                return "Mud & cold: %s -12HP, -10mi." % who
            return "Pushed through rain. -10mi."
        st["day"] = st["day"] + 1
        if random.randint(1, 100) <= 90:
            m = damage_random_member(st, 4)
            who = m["name"] if m else "Crew"
            return "Dry tent kept warm. %s -4HP." % who
        m = damage_random_member(st, 14)
        who = m["name"] if m else "Crew"
        return "Tent leaked! %s -14HP, +1d." % who

    if kind == "thief":
        if idx == 0:
            if st["bullets"] >= 2:
                st["bullets"] = st["bullets"] - 2
                if random.randint(1, 100) <= 70:
                    return "Shot scared thief off! -2 bul."
                st["food"] = max(0, st["food"] - 20)
                return "Thief bolted w/ 20 food! -2 bul."
            return "Out of bullets! Thief took 20 food."
        st["food"] = max(0, st["food"] - 25)
        return "Paid 25 food; no fight."

    if kind == "berry":
        if idx == 0:
            st["day"] = st["day"] + 1
            if random.randint(1, 100) <= 85:
                st["food"] = st["food"] + 35
                return "Picked +35 food! +1 day."
            return "Berries picked clean. +1 day."
        if random.randint(1, 100) <= 95:
            st["food"] = st["food"] + 12
            return "Grabbed +12 food on move."
        return "Thorns scratched hands; +0 food."

    if idx == 0:
        if random.randint(1, 100) <= 75:
            if random.randint(0, 1) == 0:
                st["cash"] = st["cash"] + 20
                return "Found $20 cash in crate!"
            st["bullets"] = st["bullets"] + 15
            return "Found +15 bullets in crate!"
        return "Crate was empty."
    return "Kept rolling without delay."