# Passage schema:
# id: (text, [(label, cond, effects, target), ...], optional_callback_or_ending)

STORY = {
    "start": "gate",
    "stats": ["Courage", "Gold", "Torch"],
    "init": {"Courage": 3, "Gold": 12, "Torch": True, "Spared": False},
    "nodes": {
        "gate": (
            "Waves hammer the sea-wall outside the Sunken Archive. "
            "Inside the entry hall, a hooded cutpurse struggles beneath a fallen oak beam.",
            [
                ("Lift the beam and free him", None, [("Spared", "=", True), ("Courage", "+=", 1)], "basin"),
                ("Take his coin purse and leave him", None, [("Gold", "+=", 5), ("Courage", "-=", 1)], "basin"),
                ("Advance straight to the iron gate", None, [], "basin")
            ]
        ),
        "basin": (
            "You descend slick steps to a rusted portcullis blocking the eastern gallery. "
            "A stone basin beside the arch holds black oil and dry reeds.",
            [
                ("Soak and light a reed", ("Torch", "==", True), [("Courage", "+=", 1)], "winch"),
                ("Squeeze under the bent bars", None, [("Torch", "=", False)], "winch"),
                ("Search the basin base", None, [("Gold", "+=", 3)], "basin_loot")
            ]
        ),
        "basin_loot": (
            "Behind the basin you pry loose a corroded bronze key and three silver drachmas.",
            [
                ("Proceed to the portcullis winch", None, [], "winch")
            ]
        ),
        "winch": (
            "The portcullis winch is jammed with salt crust. Thick air smells of damp parchment "
            "and rot; forcing the gear risks a snapped wrist.",
            [
                ("Force the jammed winch lever", ("Courage", ">=", 5), [], "vault"),
                ("Bribe the gallery sentry through the bars", ("Gold", ">=", 15), [("Gold", "-=", 15)], "vault"),
                ("Check the upper ledge for help", None, [], "ledge")
            ]
        ),
        "ledge": (
            "You peer up into the vaulted shadows along the gallery wall, listening for movement.",
            [
                ("Climb the dropped rope", ("Spared", "==", True), [], "vault"),
                ("Retreat to relight your torch at the oil basin", ("Torch", "==", False), [("Torch", "=", True)], "winch"),
                ("Return to the winch and brace yourself", None, [("Courage", "+=", 1)], "winch")
            ],
            (("Spared", "==", True), "Because you spared the thief...")
        ),
        "vault": (
            "Dry cedar shelves line the inner archive. On the central lectern rests the "
            "tide-ledger wrapped in oiled sealskin, untouched by the rising brine.",
            [
                ("Seal the ledger and exit via the sea-gate", ("Torch", "==", True), [], "end_s"),
                ("Carry the ledger out in darkness", ("Torch", "==", False), [], "end_b")
            ]
        ),
        "end_s": (
            "With the dry ledger sealed in oiled leather, you breach the sea-gate as dawn breaks "
            "over the breakwater.",
            [],
            ("THE SUNKEN ARCHIVE", "S")
        ),
        "end_b": (
            "Bruised from stumbling in the pitch-black culvert, you emerge onto the shingle "
            "with the damp but legible ledger intact.",
            [],
            ("SALT-STAINED SURVIVOR", "B")
        )
    }
}
