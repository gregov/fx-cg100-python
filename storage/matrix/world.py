LOCATIONS = {
    "APARTMENT": {
        "name": "Your Apartment",
        "description": (
            "A sparse room with an old bed, a cluttered desk, and your "
            "trusty home computer. The window shows a rainy street. A note "
            "lies on the desk."
        ),
        "items": ["NOTE"],
        "interactables": ["COMPUTER", "WINDOW", "BED"],
        "exits": {"OUT": "STREET"},
        "details": {
            "COMPUTER": "Your old home computer. A Turbo-XT clone, ready for commands.",
            "WINDOW": "You look out at the wet street. The city never sleeps.",
            "BED": "A simple bed. Not very comfortable.",
            "NOTE": "A yellowed note with handwritten text.",
        },
        "first_visit": True,
    },
    "STREET": {
        "name": "Street Outside",
        "description": (
            "You stand on the wet sidewalk. The rain has stopped. To the left "
            "is a phone booth, to the right is the 'Cyber Cafe'. Behind you "
            "is your apartment building."
        ),
        "items": [],
        "interactables": ["BOOTH"],
        "exits": {
            "CAFE": "CAFE",
            "BACK": "APARTMENT",
            "BOOTH": "BOOTH_INSIDE",
            "SERVERFARM": "SERVER_FARM_ENTRANCE",
        },
        "details": {
            "BOOTH": "A weathered, old-fashioned phone booth. Looks functional.",
        },
    },
    "CAFE": {
        "name": "Cyber Cafe",
        "description": (
            "The 'Cyber Cafe' is dark and smells of stale coffee and monitor "
            "ozone. A few figures sit at terminals. Behind the counter stands "
            "a man in mirrored sunglasses, even at night. You can step back "
            "out to the street."
        ),
        "items": [],
        "interactables": ["MAN", "TERMINAL", "FIGURES"],
        "exits": {"OUT": "STREET"},
        "details": {
            "MAN": "The man polishes his glasses and eyes you coldly. 'What do you want, rookie?'",
            "TERMINAL": "A public terminal. Costs 1 coin per minute.",
            "FIGURES": "Deep in their work. One has a silver implant by his neck.",
        },
        "npcs": ["MAN"],
    },
    "BOOTH_INSIDE": {
        "name": "Inside the Booth",
        "description": (
            "It is cramped in here. The phone looks old, but a light is "
            "glowing. The handset lies beside the unit. You can step back out."
        ),
        "items": [],
        "interactables": ["PHONE", "HANDSET", "BUTTON"],
        "exits": {"OUT": "STREET"},
        "details": {
            "PHONE": "An old rotary phone. A green LED glows next to the coin slot.",
            "HANDSET": "The black bakelite handset. It is off the hook.",
            "BUTTON": "A small unlabeled button next to the coin slot.",
        },
    },
    "SERVER_FARM_ENTRANCE": {
        "name": "Server Farm Gate",
        "description": (
            "You stand before an unremarkable windowless building. A heavy "
            "metal door is the only entrance. Beside it are a card reader and "
            "a numpad."
        ),
        "items": [],
        "interactables": ["DOOR", "READER", "NUMPAD"],
        "exits": {"BACK": "STREET"},
        "details": {
            "DOOR": "A heavy, reinforced steel door. No handle on the outside.",
            "READER": "A standard magnetic stripe reader.",
            "NUMPAD": "A numpad for entering a code.",
        },
    },
    "RABBITHOLE_FORUM": {
        "name": "Rabbithole Forum",
        "description": (
            "You are in the hidden online forum 'Rabbithole'. Lines of text "
            "flicker across the screen. There are sections for 'News', "
            "'Rumors', and a private area for the 'Oracle'."
        ),
        "items": [],
        "interactables": ["NEWS", "RUMORS", "ORACLE"],
        "exits": {"LOGOUT": "APARTMENT"},
        "details": {
            "NEWS": "'System scan running...', 'New firewall rules active...', 'Warning: Agent activity high'",
            "RUMORS": "'Saw a glitch...', 'Who is Morpheus?', 'The Matrix has you...'",
            "ORACLE": "Access locked. Authentication required.",
        },
        "requires_computer": True,
    },
}

ITEMS = {
    "NOTE": {
        "name": "NOTE",
        "description": (
            "A note reading: 'Password hint: first major film by the "
            "director of Bound. All lowercase.'"
        ),
        "location": "APARTMENT",
        "can_take": True,
    },
    "DATA_DISK": {
        "name": "DATA_DISK",
        "description": "A 3.5 inch floppy disk labeled 'Protocol 7'.",
        "location": None,
        "can_take": True,
    },
    "KEYCARD": {
        "name": "KEYCARD",
        "description": "A worn magnetic stripe card. Looks like an access card.",
        "location": None,
        "can_take": True,
    },
}


def make_state():
    return {
        "current_location": "APARTMENT",
        "player_inventory": [],
        "alert_level": 0,
        "known_codeword": None,
        "computer_logged_in": False,
        "decrypted_message_content": None,
        "apartment_password_cracked": False,
        "oracle_contacted": False,
        "met_cypher": False,
        "phone_ringing": False,
        "first_message_received": False,
        "server_farm_access_code": "1999",
        "server_farm_hacked": False,
        "server_farm_card_used": False,
        "server_farm_code_correct": False,
        "server_farm_access_granted": False,
        "diskette_received": False,
        "diskette_read": False,
        "show_map": True,
        "lines": [],
    }