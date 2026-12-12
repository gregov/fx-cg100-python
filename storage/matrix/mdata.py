# Matrix data: every table, text and tunable number of the game is here.

ALERT_MAX = 10      # at this alert level they have you
WORDS = ("Calm", "Uneasy", "Watched", "Hunted")   # for alert 0-2, 3-5, 6-7, 8-9
CODE = 1999         # the door code
CIPHER = "SBYYBJ GUR JUVGR ENOOVG."

# Event kinds; mflow.py gives each one a colour.
NEWS, BAD, GOOD = 0, 1, 2

# Icons: 8 rows of 8 pixels, one number per row, bit 7 is the left pixel.
ICON_PC = (0x7E, 0x42, 0x5A, 0x42, 0x7E, 0x18, 0x7E, 0x00)
ICON_NOTE = (0x7C, 0x44, 0x5C, 0x44, 0x5C, 0x44, 0x7C, 0x00)
ICON_MAN = (0x3C, 0x3C, 0x18, 0x7E, 0x18, 0x18, 0x24, 0x66)
ICON_GO = (0x08, 0x0C, 0xFE, 0xFF, 0xFE, 0x0C, 0x08, 0x00)
ICON_CARD = (0x00, 0xFF, 0x81, 0xFF, 0xFF, 0x81, 0xFF, 0x00)
ICON_DISK = (0x7E, 0x5A, 0x5A, 0x42, 0x7E, 0x7E, 0x66, 0x7E)
ICON_PHONE = (0x00, 0x3C, 0x7E, 0xC3, 0xC3, 0xC3, 0x42, 0x00)
ICON_PAD = (0x92, 0x00, 0x92, 0x00, 0x92, 0x00, 0x10, 0x00)
ICON_DOOR = (0x7E, 0x42, 0x42, 0x42, 0x4A, 0x42, 0x42, 0x7E)
ICON_SCAN = (0x3C, 0x42, 0x99, 0x24, 0x00, 0x18, 0x18, 0x00)

# Places: name (10 characters at most), map x, map y, exits, a line about
# the place, and the text shown on the first visit. The last place, the
# forum, is online: it is not on the map and has no exits.
ROOMS = (
    ("Apartment", 118, 56, (1,), "Your flat. Computer, desk and a rainy window.",
     "A sparse room with an old bed, a cluttered desk and your trusty home computer. "
     "Rain runs down the window. A note lies on the desk."),
    ("Street", 118, 108, (0, 2, 3, 4), "The wet street. Cafe, booth, server farm.",
     "The rain has stopped. A phone booth stands on one side, the Cyber Cafe on the "
     "other. Down the road is a windowless server farm."),
    ("Cyber Cafe", 40, 108, (1,), "Stale coffee and monitor ozone.",
     "Dark, with a smell of stale coffee and monitor ozone. Figures hunch at "
     "terminals. Behind the counter stands a man in mirrored sunglasses, even at night."),
    ("Booth", 200, 108, (1,), "An old phone booth with a green light.",
     "Cramped in here. The phone looks old, but a green light glows next to the "
     "coin slot. The handset lies beside the unit."),
    ("Server Farm", 118, 150, (1,), "A windowless building with one steel door.",
     "An unremarkable windowless building. A heavy metal door is the only way in. "
     "Beside it are a card reader and a numpad."),
    ("Rabbithole", 0, 0, (), "The hidden forum.",
     "The hidden forum Rabbithole. Lines of text flicker across the screen. "
     "There are News, Rumors and a private area for the Oracle."),
)
FORUM = 5

# What can be done: key -> label, icon, what OK does, description.
OBJ = {
    "pc": ("Computer", ICON_PC, "Use", "Your old Turbo-XT clone, ready for commands."),
    "note": ("Note", ICON_NOTE, "Take", "A yellowed note with handwritten text."),
    "man": ("Man", ICON_MAN, "Talk", "He polishes his glasses and eyes you coldly. 'What do you want, rookie?'"),
    "term": ("Terminal", ICON_PC, "Hack", "A public terminal. A coin a minute, or hack it."),
    "card": ("Keycard", ICON_CARD, "Take", "A worn magnetic stripe card."),
    "disk": ("Data disk", ICON_DISK, "Take", "A 3.5 inch floppy labeled 'Protocol 7'."),
    "phone": ("Phone", ICON_PHONE, "Use", "An old rotary phone. A green LED glows next to the coin slot."),
    "reader": ("Card reader", ICON_CARD, "Swipe", "A standard magnetic stripe reader."),
    "pad": ("Numpad", ICON_PAD, "Enter", "A numpad for a four digit code."),
    "door": ("Steel door", ICON_DOOR, "Open", "Heavy, reinforced. No handle on the outside."),
    "scan": ("Scan ports", ICON_SCAN, "Scan", "Probe the building's network for a way in."),
    "news": ("News", ICON_NOTE, "Read", "System scan running. New firewall rules. Agent activity high."),
    "rumors": ("Rumors", ICON_NOTE, "Read", "Saw a glitch... Who is Morpheus? The Matrix has you..."),
    "oracle": ("Oracle", ICON_MAN, "Ask", "The Oracle's private area. Access is open now."),
    "out": ("Log out", ICON_GO, "Leave", "Back to your desk."),
}

ITEMS = {
    "NOTE": ("Note", "A yellowed note: 'Password hint: first major film by the director of Bound.'"),
    "DISK": ("Data disk", "A 3.5 inch floppy labeled 'Protocol 7'. Read it on your computer."),
    "KEYCARD": ("Keycard", "A worn magnetic stripe card. It might open a locked door in town."),
}
SMUDGED = "The writing is smudged and barely legible. You no longer need it."

FILMS = (("Speed Racer", 0), ("The Matrix", 1), ("Cloud Atlas", 2), ("Jupiter Ascending", 3))
PORTS = ("21  FTP", "22  SSH", "23  Telnet", "80  HTTP", "443  HTTPS", "6667  IRC")

# What happens in each place when the alert level reaches its maximum.
CAUGHT = (
    "Sirens outside! Footsteps in the hall! Your door is forced open.",
    "Black sedans screech round the corner! Men in black leap out.",
    "The man draws a weapon! The other figures stand up. The lights flicker.",
    "Black sedans screech round the corner! Men in black leap out.",
    "Floodlights! Alarms howl and armed guards pour out of the building.",
    "Deafening static fills your senses. Your connection is hijacked.",
)

TALK = ("'Still here? Looking for something?'",
        "'Questions upon questions... find your own answers.'",
        "'Ignorance is bliss sometimes. Though rarely profitable.'",
        "'Watch out for the Agents. They are everywhere.'")

INTRO = ("**** C=64 Time Machine ****\n64K RAM system 38911 BASIC bytes free\n\n"
         "1999. Your CRT flickers in a spartan apartment while rain runs down the "
         "window. Your life plays out in the digital shadows: a quiet hacker.\n\n"
         "Lately you notice anomalies in systems: glitches and code sequences "
         "lurking beneath the surface.\n\n"
         "Risky moves raise your ALERT. At %d they have you. Moving between places "
         "lets it cool down.")

MESSAGE = ("A window flashes on your CRT.\n\nFrom: unknown   Key: REDPiLL\n\n"
           "'" + CIPHER + "' (ROT13)\n\nLog in to your computer to decode it.")

HELP = ("ROOM\n"
        "Up/Down pick a row, the panel on the right describes it. OK does the "
        "action named at the bottom. Left shows what you carry. EXE opens the "
        "map. DEL opens the menu.\n\n"
        "MAP\n"
        "The arrows pick a place next to you. OK goes there. Each move cools "
        "the alert by 1.\n\n"
        "ALERT\n"
        "Failed hacks, wrong codes and loud tricks raise it. At the top you are "
        "caught. The Oracle can cool it too.\n\n"
        "NUMBERS\n"
        "Up/Down change by 1, Left/Right by 5 or 10. The digit keys type a "
        "number. OK confirms, DEL cancels.\n\n"
        "Stuck? The menu has What now?\n\n"
        "BACK works like DEL.")
