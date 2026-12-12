import random
from actions import handle_hack, handle_use
from events import (
    check_alert_level,
    increase_alert_level,
    msg,
    print_c64_header,
    talk_to_cypher,
    trigger_first_message,
    trigger_phone_event_check,
)
from minigames import start_port_scan_minigame
from ui import render, rewrap_state_lines
from world import ITEMS, LOCATIONS, make_state

GS = make_state()


def say_msg(text, clear=False):
    msg(GS, LOCATIONS, text, clear=clear)


def display_location():
    loc_id = GS["current_location"]
    loc = LOCATIONS[loc_id]
    if loc_id == "APARTMENT" and loc.get("first_visit", False):
        say_msg(
            "You sit in your spartan apartment. Your CRT monitor flickers, "
            "and your old home PC crackles under your fingers in 1999. Your "
            "life plays out mostly in the digital shadows as a quiet hacker.",
            clear=True,
        )
        say_msg(
            "Lately you have noticed strange anomalies in systems - glitches "
            "and code sequences lurking beneath the digital surface."
        )
        loc["first_visit"] = False
        trigger_first_message(GS, LOCATIONS)
    else:
        say_msg(loc["description"], clear=True)
    visible = [k for k, v in ITEMS.items() if v["location"] == loc_id]
    if visible:
        say_msg("You see here: " + ", ".join(visible))
    exits = loc.get("exits", {})
    if exits:
        say_msg("Possible exits: " + ", ".join(exits.keys()))


def handle_go(args):
    if not args:
        say_msg("Where should you [g]o?")
        return
    direction = args[0]
    exits = LOCATIONS[GS["current_location"]].get("exits", {})
    target = exits.get(direction) or next((d for d in exits.values() if d == direction), None)
    if not target:
        say_msg("You cannot [g]o to '%s'." % direction)
        return
    if LOCATIONS[target].get("requires_computer", False) and not GS["computer_logged_in"]:
        say_msg("You must [u]se the computer for that.")
        return
    GS["current_location"] = target
    display_location()
    if target == "BOOTH_INSIDE" and GS["phone_ringing"]:
        say_msg("The ringing is deafening inside here!")


def handle_take(args):
    if not args:
        say_msg("What do you want to [t]ake?")
        return
    name = " ".join(args)
    for item_id, data in ITEMS.items():
        if data["location"] == GS["current_location"] and item_id == name:
            if item_id == "NOTE" and GS["apartment_password_cracked"]:
                say_msg("You already used the info from the note.")
                return
            if data.get("can_take", False):
                GS["player_inventory"].append(item_id)
                data["location"] = None
                say_msg("You [t]ake: %s" % item_id)
                increase_alert_level(GS, LOCATIONS, 1)
            else:
                say_msg("You cannot [t]ake '%s'." % name)
            return
    say_msg("There is no '%s' here." % name)


def handle_look(args):
    loc_id = GS["current_location"]
    loc = LOCATIONS[loc_id]
    if not args:
        display_location()
        if loc.get("interactables"):
            say_msg("Things here: " + ", ".join(loc["interactables"]))
        return
    target = " ".join(args)
    if target in loc.get("details", {}):
        say_msg(loc["details"][target])
    elif target in GS["player_inventory"] or (target in ITEMS and ITEMS[target]["location"] == loc_id):
        say_msg(ITEMS[target]["description"])
        if target == "NOTE" and GS["apartment_password_cracked"]:
            say_msg("The writing is smudged and barely legible.")
    else:
        say_msg("You see nothing special about '%s'." % target)


def handle_read(args):
    if not args:
        say_msg("What do you want to [r]ead?")
        return
    target = " ".join(args)
    loc_id = GS["current_location"]
    if target == "NOTE" and ("NOTE" in GS["player_inventory"] or ITEMS["NOTE"]["location"] == loc_id):
        txt = "Info already used. Writing is smudged." if GS["apartment_password_cracked"] else ITEMS["NOTE"]["description"]
        say_msg(txt)
    elif target in GS["player_inventory"] and target in ITEMS:
        txt = "Use computer first, then '[r]ead disk'." if target == "DATA_DISK" else ITEMS[target].get("read_text", ITEMS[target]["description"])
        say_msg(txt)
    elif target in LOCATIONS[loc_id].get("details", {}):
        say_msg(LOCATIONS[loc_id]["details"][target])
    else:
        say_msg("You cannot [r]ead '%s'." % target)


def handle_code(args):
    if GS["current_location"] != "SERVER_FARM_ENTRANCE":
        say_msg("No numpad here.")
        return
    if not args:
        say_msg("Use: code [number]")
        return
    if not GS["server_farm_hacked"]:
        say_msg("You do not know the code yet.")
        increase_alert_level(GS, LOCATIONS, 1)
        return
    if args[0] == GS["server_farm_access_code"]:
        say_msg("Green light. Code accepted.")
        GS["server_farm_code_correct"] = True
        increase_alert_level(GS, LOCATIONS, 1)
        if GS["server_farm_card_used"]:
            GS["server_farm_access_granted"] = True
            say_msg("Click! Door unlocked. Try '[o]pen door'.")
    else:
        say_msg("Wrong code. Red light flashes.")
        GS["server_farm_code_correct"] = False
        increase_alert_level(GS, LOCATIONS, 3)
        check_alert_level(GS, LOCATIONS)


def handle_command(verb, args):
    if verb in ("GO", "G", "WALK"):
        handle_go(args)
    elif verb in ("TAKE", "GET", "N", "T"):
        handle_take(args)
    elif verb in ("LOOK", "L"):
        handle_look(args)
    elif verb in ("READ", "R"):
        handle_read(args)
    elif verb in ("USE", "U"):
        handle_use(GS, LOCATIONS, ITEMS, args, display_location)
    elif verb in ("INVENTORY", "INV", "I"):
        inv = GS["player_inventory"]
        say_msg("Carrying: " + (", ".join(inv) if inv else "nothing"))
    elif verb in ("MAP", "M"):
        if args and args[0] == "ON":
            GS["show_map"] = True
        elif args and args[0] == "OFF":
            GS["show_map"] = False
        else:
            GS["show_map"] = not GS.get("show_map", True)
        rewrap_state_lines(GS)
        render(GS, LOCATIONS)
        say_msg("Map %s." % ("shown" if GS["show_map"] else "hidden"))
    elif verb == "HACK":
        handle_hack(GS, LOCATIONS, ITEMS, args)
    elif verb == "DECRYPT":
        ok = (
            len(args) >= 3 and args[1] == "WITH" and args[0] == "MESSAGE"
            and " ".join(args[2:]) == "REDPILL" and GS["first_message_received"]
        )
        increase_alert_level(GS, LOCATIONS, 1)
        if ok:
            GS["known_codeword"] = "REDPiLL"
            GS["decrypted_message_content"] = "FOLLOW THE WHITE RABBIT."
            say_msg("Decrypted: 'Follow the white rabbit.' Go online now.")
        else:
            say_msg("Decryption failed. Use: decrypt message with redpill")
    elif verb in ("TALK", "SPEAK"):
        npc = " ".join(args[1:] if args and args[0] == "TO" else args)
        if npc == "MAN" and GS["current_location"] == "CAFE":
            talk_to_cypher(GS, LOCATIONS, ITEMS, npc)
        else:
            say_msg("Nobody named '%s' to talk to here." % npc)
    elif verb == "SCAN":
        if args and " ".join(args) == "PORTS" and GS["current_location"] == "SERVER_FARM_ENTRANCE":
            start_port_scan_minigame(GS, LOCATIONS)
        elif GS["computer_logged_in"] and GS["current_location"] == "APARTMENT":
            say_msg("Scan: HOMEBASE, CAFE, SERVERFARM IP")
            increase_alert_level(GS, LOCATIONS, 1)
        else:
            say_msg("Nothing to scan.")
    elif verb in ("CODE", "ENTER"):
        handle_code(args)
    elif verb in ("OPEN", "O"):
        t = " ".join(args)
        if t == "DOOR" and GS["current_location"] == "SERVER_FARM_ENTRANCE":
            if GS["server_farm_access_granted"]:
                LOCATIONS["SERVER_FARM_ENTRANCE"]["details"]["DOOR"] = "The heavy steel door stands ajar."
                say_msg("Heavy steel door swings open! Access granted.")
            else:
                say_msg("Door locked. Need KEYCARD and code 1999.")
        elif t == "BOOTH" and GS["current_location"] == "STREET":
            handle_go(["BOOTH"])
        else:
            say_msg("Cannot [o]pen '%s'." % t)
    elif verb in ("PUSH", "PRESS"):
        hit = args and " ".join(args) == "BUTTON" and GS["current_location"] == "BOOTH_INSIDE"
        say_msg("Nothing happens." if hit else "Nothing to push.")
    elif verb in ("HELP", "H", "?"):
        say_msg("[g]o, [t]ake, [l]ook, [r]ead, [u]se, [i]nventory, [m]ap, hack, decrypt, talk to, scan, code, [o]pen, push, [q]uit")
    elif verb in ("QUIT", "EXIT", "Q"):
        say_msg("See you soon in the digital nirvana...")
        raise SystemExit
    else:
        say_msg("I do not understand '%s'." % verb)


def main():
    print_c64_header(GS, LOCATIONS)
    display_location()
    while True:
        check_alert_level(GS, LOCATIONS)
        if GS["current_location"] != "RABBITHOLE_FORUM" and not GS["computer_logged_in"]:
            trigger_phone_event_check(GS, LOCATIONS)
        raw = input("\nWhat to do?> ").strip().upper()
        if raw:
            parts = raw.split()
            handle_command(parts[0], parts[1:])


try:
    main()
except (SystemExit, EOFError):
    pass