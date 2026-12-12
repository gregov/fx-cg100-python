import random
from events import check_alert_level, increase_alert_level, msg


def crack_apartment_password(gs, locations, items):
    msg(gs, locations, "Password protected. System: 'HOMEBASE'.")
    note_ok = (
        ("NOTE" in gs["player_inventory"] or items["NOTE"]["location"] == "APARTMENT")
        and not gs["apartment_password_cracked"]
    )
    hint = " (hint on NOTE - '[r]ead note')" if note_ok else ""
    attempts = 3
    while attempts > 0:
        guess = input("Enter password%s: " % hint).strip().lower()
        if guess == "matrix":
            msg(gs, locations, "Access granted. Welcome back.")
            gs["computer_logged_in"] = True
            gs["apartment_password_cracked"] = True
            increase_alert_level(gs, locations, 1)
            if "NOTE" in gs["player_inventory"] or items["NOTE"]["location"] == "APARTMENT":
                items["NOTE"]["description"] = "A crumpled note. Barely legible."
                items["NOTE"]["read_text"] = "The writing is smudged and barely legible."
            return True
        attempts -= 1
        msg(gs, locations, "Wrong password. Attempts left: %d" % attempts)
        increase_alert_level(gs, locations, 2)
        check_alert_level(gs, locations)
    msg(gs, locations, "Too many failed attempts. System temporarily locked.")
    return False


def use_computer(gs, locations, items, on_enter_forum):
    if not gs["computer_logged_in"] and not crack_apartment_password(gs, locations, items):
        return
    msg(gs, locations, "System 'HOMEBASE': go online, [r]ead disk, scan network, logout")
    while gs["computer_logged_in"] and gs["current_location"] == "APARTMENT":
        cmd = input("COMPUTER> ").strip().upper()
        if cmd in ("GO ONLINE", "ONLINE"):
            if gs["decrypted_message_content"] == "FOLLOW THE WHITE RABBIT.":
                msg(gs, locations, "Connecting to 'Rabbithole' forum... Connected.")
                gs["current_location"] = "RABBITHOLE_FORUM"
                on_enter_forum()
                return
            msg(gs, locations, "Decrypt the first message first.")
        elif cmd in ("READ DISK", "R DISK"):
            if "DATA_DISK" in gs["player_inventory"]:
                msg(gs, locations, "Protocol 7: Logs match glitches. Sig: 'Morpheus'. Booth on STREET.")
                gs["diskette_read"] = True
                increase_alert_level(gs, locations, 2)
            else:
                msg(gs, locations, "No disk in drive.")
        elif cmd in ("SCAN NETWORK", "NETWORK SCAN"):
            msg(gs, locations, "Scan: HOMEBASE, CAFE (192.168.1.101), SERVERFARM (213.45.67.89)")
            increase_alert_level(gs, locations, 1)
        elif cmd == "LOGOUT":
            gs["computer_logged_in"] = False
            msg(gs, locations, "Logged out of computer.")
        else:
            msg(gs, locations, "Unknown computer command: '%s'." % cmd)


def start_port_scan_minigame(gs, locations):
    if gs["current_location"] != "SERVER_FARM_ENTRANCE":
        msg(gs, locations, "Stand outside the server farm to scan ports.")
        return
    if gs["server_farm_hacked"]:
        msg(gs, locations, "Already connected via telnet. Code: %s" % gs["server_farm_access_code"])
        return
    msg(gs, locations, "Port scan on 213.45.67.89... Telnet = old unencrypted port.")
    increase_alert_level(gs, locations, 2)
    ports = ["21 (FTP)", "22 (SSH)", "23 (TELNET)", "80 (HTTP)", "443 (HTTPS)", "6667 (IRC)"]
    random.shuffle(ports)
    msg(gs, locations, "Ports: " + " | ".join("%d: %s" % (i + 1, p) for i, p in enumerate(ports)))
    msg(gs, locations, "ROT13 hint: 'GUR GRYARG NPPRFF VF BYQ, HFR GUR CBEG BSGRA HFRQ SBE HAFRPHRERQ PBAARPGVBAF.'")
    correct_idx = ports.index("23 (TELNET)") + 1
    attempts = 2
    while attempts > 0:
        try:
            choice = int(input("Port (1-%d)> " % len(ports)))
        except ValueError:
            msg(gs, locations, "Please enter a number.")
            continue
        if not (1 <= choice <= len(ports)):
            msg(gs, locations, "Enter a number from 1 to %d." % len(ports))
            continue
        if choice == correct_idx:
            msg(gs, locations, "Port 23 open! Admin note: door code = first film year (1999).")
            gs["server_farm_hacked"] = True
            increase_alert_level(gs, locations, 4)
            check_alert_level(gs, locations)
            return
        attempts -= 1
        msg(gs, locations, "Connection failed. %d attempt(s) left." % attempts)
        increase_alert_level(gs, locations, 2)
        check_alert_level(gs, locations)
    msg(gs, locations, "Too many failed attempts. Connection blocked.")
    increase_alert_level(gs, locations, 3)
    check_alert_level(gs, locations)