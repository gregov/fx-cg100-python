import random
from ui import say


def msg(gs, locations, text, clear=False):
    say(gs, locations, text, clear=clear)


def print_c64_header(gs, locations):
    msg(gs, locations, "**** C=64 Time Machine ****", clear=True)
    msg(gs, locations, "64K RAM system 38911 BASIC bytes free")
    msg(gs, locations, "Ready. Load \"*\",8,1 -> Searching... Ready. Run")


def increase_alert_level(gs, locations, amount):
    if amount == 0:
        return
    gs["alert_level"] = max(0, min(10, gs["alert_level"] + amount))
    lvl = gs["alert_level"]
    if amount > 0:
        if lvl <= 2:
            msg(gs, locations, "(You still feel relatively unnoticed.)")
        elif lvl <= 4:
            msg(gs, locations, "(An uneasy feeling... as if someone notices your activity.)")
        elif lvl <= 6:
            msg(gs, locations, "[System warning: increased surveillance in your sector]")
        else:
            msg(gs, locations, "[Alarm! Maximum danger level! Position likely compromised]")
    else:
        msg(gs, locations, "(Digital tension eases slightly.)")


def check_alert_level(gs, locations):
    lvl = gs["alert_level"]
    if lvl >= 8:
        msg(gs, locations, "!!! System alarm !!!", clear=True)
        msg(gs, locations, "Your connection is being hijacked! Multiple external intrusions!")
        loc = gs["current_location"]
        if loc == "APARTMENT":
            msg(gs, locations, "Sirens outside! Footsteps in the hall! Your door is forced open.")
        elif loc == "CAFE":
            msg(gs, locations, "The man draws a weapon! Other figures stand up! Lights flicker.")
        elif loc in ("STREET", "BOOTH_INSIDE"):
            msg(gs, locations, "Black sedans screech around the corner! Men in black leap out.")
        else:
            msg(gs, locations, "Deafening static fills your senses! Ejected from the system.")
        msg(gs, locations, "'We have him,' a cold voice says. Everything goes black...")
        msg(gs, locations, "--- Connection terminated --- Game over ---")
        raise SystemExit
    if lvl >= 6 and random.randint(1, 3) == 1:
        msg(gs, locations, "[System warning: unknown processes analyzing your network]")
    elif lvl >= 4 and random.randint(1, 5) == 1:
        msg(gs, locations, "(A brief glitch across your monitor...)")


def trigger_first_message(gs, locations):
    if gs["first_message_received"]:
        return
    gs["first_message_received"] = True
    msg(gs, locations, "A window flashes on your CRT screen.")
    msg(gs, locations, "Incoming message | Source: Unknown | Key: REDPiLL")
    msg(gs, locations, "Ciphertext: 'SBYYBJ GUR JUVGR ENOOVG.' (ROT13)")
    msg(gs, locations, "(Try: decrypt message with redpill)")


def talk_to_cypher(gs, locations, items, npc_name):
    if gs["current_location"] != "CAFE":
        return
    label = npc_name.title()
    if not gs["met_cypher"]:
        msg(gs, locations, "'Well?' says %s without looking up. 'New here in the shadows?'" % label)
        msg(gs, locations, "'Be careful who you trust. Nothing is as it seems.'")
        msg(gs, locations, "'Some seek the truth, others just a way out.'")
        gs["met_cypher"] = True
        increase_alert_level(gs, locations, 1)
        if "KEYCARD" not in gs["player_inventory"] and items["KEYCARD"]["location"] is None:
            msg(gs, locations, "%s slides something across the counter." % label)
            msg(gs, locations, "'Maybe this helps with a locked door in town. Don't ask how I got it.'")
            items["KEYCARD"]["location"] = "CAFE"
            msg(gs, locations, "You now see here: KEYCARD")
    else:
        responses = [
            "%s polishes his glasses. 'Still here? Looking for something?'" % label,
            "%s shrugs. 'Questions upon questions... find your own answers.'" % label,
            "%s mutters: 'Ignorance is bliss sometimes... though rarely profitable.'" % label,
            "%s glances up. 'Watch out for the Agents. They are everywhere.'" % label,
        ]
        msg(gs, locations, random.choice(responses))


def trigger_phone_event_check(gs, locations):
    should_ring = (
        gs.get("diskette_read", False)
        and gs["current_location"] == "STREET"
        and not gs["phone_ringing"]
        and not gs["oracle_contacted"]
        and random.randint(1, 8) == 1
    )
    if should_ring:
        gs["phone_ringing"] = True
        msg(gs, locations, "*** Riiing riiing! ***")
        msg(gs, locations, "The phone in the booth beside you starts ringing loudly!")
        msg(gs, locations, "([g]o to 'booth' and '[u]se handset' to answer.)")
        increase_alert_level(gs, locations, 1)