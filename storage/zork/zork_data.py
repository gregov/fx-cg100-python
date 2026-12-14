# zork_data.py - Compact Zork I subset for Casio fx-CG100 (MicroPython 1.9.4)
# Strict ASCII, no f-strings, no bytearray.

# Room flags (bitmask)
F_DARK = 1
F_WIN  = 2

# Vignette IDs:
# 0: White House, 1: Forest, 2: Interior/Kitchen, 3: Trap Door/Cellar, 4: Troll/Cavern

# ROOMS dict:
# id -> (short_code, name, desc, exits_dict, initial_nouns_list, flags, map_xy, vig_id)
ROOMS = {
    0: ("WH", "West of House",
        "You are in an open field west of a white house, with a boarded front door. A small mailbox is here.",
        {"N": 1, "S": 2}, ["mailbox"], 0, (48, 44), 0),

    1: ("NH", "North of House",
        "You are facing the north side of a white house. There is no door here, and all windows are barred.",
        {"W": 0, "E": 3, "N": 4}, [], 0, (104, 20), 0),

    2: ("SH", "South of House",
        "You are facing the south side of a white house. There is no door here, and all windows are boarded.",
        {"W": 0, "E": 3}, [], 0, (104, 68), 0),

    3: ("BH", "Behind House",
        "You are behind the white house. A path leads into the forest to the east. A small window is slightly ajar.",
        {"N": 1, "S": 2, "E": 5, "W": 6}, ["window"], 0, (160, 44), 0),

    4: ("FR", "Forest Path",
        "This is a dimly lit forest, with large trees all around. One particularly large tree has low branches.",
        {"S": 1, "U": 7}, ["tree"], 0, (48, 20), 1),

    5: ("CL", "Clearing",
        "You are in a small clearing in a well marked forest path that extends to the east and west.",
        {"W": 3}, ["leaves"], 0, (216, 44), 1),

    6: ("KI", "Kitchen",
        "You are in the kitchen of the white house. A table seems to have been used recently. A passage goes west.",
        {"E": 3, "W": 8, "U": 9}, ["bottle", "sack"], 0, (160, 68), 2),

    7: ("TR", "Up a Tree",
        "You are about 10 feet above the ground nestled among large branches. Below you is the forest floor.",
        {"D": 4}, ["nest", "egg"], 0, (48, 0), 1),

    8: ("LR", "Living Room",
        "You are in the living room. There is a doorway to the east, a wooden door with strange gothic lettering, and a trophy case.",
        {"E": 6, "D": 10}, ["lantern", "sword", "rug", "case"], 0, (160, 92), 2),

    9: ("AT", "Attic",
        "This is the attic. The only exit is a stairway leading down. A large coil of rope is lying in the corner.",
        {"D": 6}, ["rope", "knife"], F_DARK, (216, 68), 2),

    10: ("CE", "Cellar",
        "You are in a dark and damp cellar with a narrow passageway leading north, and a crawlway to the south.",
        {"U": 8, "N": 11, "S": 12}, [], F_DARK, (160, 116), 3),

    11: ("TM", "The Troll Room",
        "This is a small room with passages to the east and south. Bloodstains and deep scratches mar the walls.",
        {"S": 10, "E": 13}, ["troll"], F_DARK, (216, 116), 4),

    12: ("EG", "East of Chasm",
        "You are on the east edge of a chasm, the bottom of which cannot be seen. A narrow passage goes north.",
        {"N": 10}, ["painting"], F_DARK, (104, 116), 3),

    13: ("MZ", "Twisty Maze",
        "You are in a maze of twisty little passages, all alike. A faint glint of gold shines to the east.",
        {"W": 11, "E": 14, "S": 13}, ["bones"], F_DARK, (272, 116), 4),

    14: ("TRZ", "Treasure Vault",
        "You have entered the ancient Treasure Vault of the Great Underground Empire! A jeweled chalice rests on a pedestal.",
        {"W": 13}, ["chalice"], F_DARK | F_WIN, (328, 116), 4)
}

# Item properties:
# noun -> (takeable, is_treasure, examine_text)
ITEMS = {
    "mailbox":  (0, 0, "The small mailbox is closed."),
    "leaflet":  (1, 0, "'WELCOME TO ZORK! Zork is a game of adventure, danger, and low cunning.'"),
    "window":   (0, 0, "The window is slightly ajar, just wide enough to squeeze through."),
    "tree":     (0, 0, "The branches are sturdy enough to climb up."),
    "leaves":   (1, 0, "A pile of dry leaves. Beneath them is a rusty key."),
    "key":      (1, 0, "A small tarnished brass key."),
    "nest":     (0, 0, "Beside the nest is a jewel-encrusted golden egg."),
    "egg":      (1, 1, "The egg is encrusted with precious jewels and gold filigree."),
    "bottle":   (1, 0, "A clear glass bottle containing a quantity of water."),
    "sack":     (1, 0, "An elongated brown sack, smelling of hot peppers."),
    "lantern":  (1, 0, "A battery-powered brass lantern. Use it to toggle light."),
    "sword":    (1, 0, "An elvish sword of great antiquity. Its blade glows faintly blue."),
    "rug":      (0, 0, "A heavy oriental rug. Moving it reveals a closed trap door!"),
    "trapdoor": (0, 0, "A dusty wooden trap door leading down into darkness."),
    "case":     (0, 0, "A sturdy glass trophy case for storing treasures."),
    "rope":     (1, 0, "A large coil of strong hemp rope."),
    "knife":    (1, 0, "A nasty-looking steel stiletto."),
    "troll":    (0, 0, "A nasty-looking troll brandishing a bloody axe blocks the east passage!"),
    "painting": (1, 1, "A masterpiece painting of a sunburst over the Flathead Ocean."),
    "bones":    (0, 0, "The skeletal remains of an unlucky adventurer."),
    "chalice":  (1, 1, "An intricately engraved silver chalice set with rubies.")
}

# Vector line segments (x1, y1, x2, y2) for 384x64 top-panel vignettes
VIGNETTES = {
    0: [  # White House
        (140, 32, 192, 10), (192, 10, 244, 32), (140, 32, 244, 32),
        (150, 32, 150, 56), (234, 32, 234, 56), (150, 56, 234, 56),
        (184, 56, 184, 40), (200, 56, 200, 40), (184, 40, 200, 40),
        (160, 38, 172, 38), (160, 46, 172, 46), (160, 38, 160, 46), (172, 38, 172, 46),
        (212, 38, 224, 38), (212, 46, 224, 46), (212, 38, 212, 46), (224, 38, 224, 46),
        (95, 56, 95, 44), (89, 44, 101, 44), (89, 38, 101, 38), (89, 38, 89, 44), (101, 38, 101, 44),
        (20, 56, 364, 56)
    ],
    1: [  # Forest
        (70, 56, 70, 34), (50, 34, 90, 34), (50, 34, 70, 14), (90, 34, 70, 14),
        (192, 56, 192, 28), (162, 28, 222, 28), (162, 28, 192, 6), (222, 28, 192, 6),
        (310, 56, 310, 36), (292, 36, 328, 36), (292, 36, 310, 16), (328, 36, 310, 16),
        (20, 56, 364, 56)
    ],
    2: [  # Interior / Kitchen & Living Room
        (40, 10, 40, 56), (344, 10, 344, 56), (40, 56, 344, 56),
        (120, 38, 180, 38), (125, 38, 125, 56), (175, 38, 175, 56),
        (240, 18, 280, 18), (240, 56, 280, 56), (240, 18, 240, 56), (280, 18, 280, 56),
        (248, 28, 272, 28), (248, 42, 272, 42)
    ],
    3: [  # Cellar / Underground
        (30, 56, 60, 16), (60, 16, 140, 10), (140, 10, 260, 14), (260, 14, 354, 56),
        (30, 56, 354, 56), (165, 56, 185, 24), (215, 56, 195, 24),
        (170, 48, 210, 48), (175, 40, 205, 40), (180, 32, 200, 32)
    ],
    4: [  # Troll / Cavern
        (20, 56, 50, 12), (50, 12, 120, 26), (120, 26, 192, 8), (192, 8, 270, 24),
        (270, 24, 340, 14), (340, 14, 364, 56), (20, 56, 364, 56),
        (110, 24, 115, 38), (115, 38, 120, 26), (250, 22, 255, 36), (255, 36, 260, 23)
    ]
}
