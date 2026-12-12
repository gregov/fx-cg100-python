import random
from events import check_alert_level, increase_alert_level, msg
from minigames import start_port_scan_minigame, use_computer


def handle_use(gs, locations, items, args, on_enter_forum):
    if not args:
        msg(gs, locations, "[u]se what?")
        return
    loc_id = gs["current_location"]
    loc = locations[loc_id]
    if len(args) >= 3 and args[1] in ("WITH", "ON", "AT"):
        item, obj = args[0], " ".join(args[2:])
        if item not in gs["player_inventory"]:
            msg(gs, locations, "You do not have '%s'." % item)
        elif item == "KEYCARD" and obj == "READER" and loc_id == "SERVER_FARM_ENTRANCE":
            msg(gs, locations, "Green light. Card accepted.")
            gs["server_farm_card_used"] = True
            increase_alert_level(gs, locations, 1)
            if gs["server_farm_code_correct"]:
                gs["server_farm_access_granted"] = True
                msg(gs, locations, "Click! Door unlocked. Try '[o]pen door'.")
        elif item == "DATA_DISK" and obj == "COMPUTER" and loc_id == "APARTMENT":
            txt = "Disk inserted. [u]se '[r]ead disk' in computer mode." if gs["computer_logged_in"] else "[u]se computer first."
            msg(gs, locations, txt)
        else:
            msg(gs, locations, "You cannot [u]se '%s' with '%s'." % (item, obj))
        return
    t = args[0]
    if t == "COMPUTER" and loc_id == "APARTMENT":
        use_computer(gs, locations, items, on_enter_forum)
    elif t == "PHONE" and loc_id == "BOOTH_INSIDE":
        msg(gs, locations, "The phone is ringing! [u]se handset." if gs["phone_ringing"] else "Dial tone. You hang up.")
    elif t == "HANDSET" and loc_id == "BOOTH_INSIDE":
        if not gs["phone_ringing"]:
            msg(gs, locations, "Just a normal dial tone. You hang up.")
        else:
            gs["phone_ringing"] = False
            gs["oracle_contacted"] = True
            increase_alert_level(gs, locations, -1)
            locations["RABBITHOLE_FORUM"]["details"]["ORACLE"] = "The Oracle's private area. Access now possible."
            msg(gs, locations, "Voice: 'I know of the glitches. Seek the Oracle in Rabbithole.' Click.")
    elif t == "TERMINAL" and loc_id == "CAFE":
        msg(gs, locations, "Requires login or coins. Try 'hack terminal'.")
        increase_alert_level(gs, locations, 1)
    elif t == "NUMPAD" and loc_id == "SERVER_FARM_ENTRANCE":
        msg(gs, locations, "Numpad ready. [u]se 'code [number]'.")
    elif t == "READER" and loc_id == "SERVER_FARM_ENTRANCE":
        msg(gs, locations, "[u]se 'keycard with reader'.")
    elif t in loc.get("details", {}):
        msg(gs, locations, loc["details"][t])
    else:
        msg(gs, locations, "Nothing useful happens with '%s'." % t)


def handle_hack(gs, locations, items, args):
    if not args:
        msg(gs, locations, "Hack what?")
        return
    target = " ".join(args)
    loc_id = gs["current_location"]
    if target in ("SERVER", "SERVER-FARM", "SERVERFARM", "PORTS") and loc_id == "SERVER_FARM_ENTRANCE":
        start_port_scan_minigame(gs, locations)
    elif target == "TERMINAL" and loc_id == "CAFE":
        if random.randint(1, 3) == 1:
            if not gs["diskette_received"]:
                items["DATA_DISK"]["location"] = "CAFE"
                gs["diskette_received"] = True
                increase_alert_level(gs, locations, 3)
                msg(gs, locations, "Transfer.log mentions 'Protocol 7'. DATA_DISK here!")
            else:
                increase_alert_level(gs, locations, 1)
                msg(gs, locations, "Logs checked. Nothing new.")
        else:
            increase_alert_level(gs, locations, 4)
            check_alert_level(gs, locations)
            msg(gs, locations, "Hack failed! Attempt logged.")
    else:
        msg(gs, locations, "You cannot hack '%s' here." % target)