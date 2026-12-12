# matrix

> Adapted from *Matrix, Text Adventure (Joshua Edition)* by Oliver (DevTron),
> <https://github.com/oliverdevtron/Matrix>. The story, places, items and puzzles come from
> that game; this version is in English and rebuilt for the calculator. That repository states
> no licence, so this project's MIT licence covers the changes made here, not the original
> work. See [Credits and licences](../../README.md#credits-and-licences).

A 1999-inspired text adventure set around an apartment, a street with a phone
booth, a cyber cafe, a hidden forum, and a server farm entrance, rendered on the
384x192 `casioplot` screen with a mini-map.

## Files

* `matrix.py`: main game loop, command parser, and navigation/item/code handlers.
* `actions.py`: `use` and `hack` command handlers, including item-with-object interactions.
* `minigames.py`: `HOMEBASE` password prompt, computer session, and server-farm port scan.
* `events.py`: C=64 boot header, alert level escalation/game-over checks, Cypher dialogue, and phone ring event.
* `world.py`: locations, items, initial state, and room details.
* `ui.py`: line wrapping, high-contrast `casioplot` layout, alert readout, and node mini-map.

## Gameplay and commands

Commands can be entered in uppercase or lowercase at `What to do?> `:

* `[g]o <exit>` (`g`, `walk`): move between rooms (`out`, `back`, `cafe`, `booth`, `serverfarm`, `logout`).
* `[l]ook` (`l`) or `[l]ook <thing>`: inspect the current room, items, or details.
* `[t]ake <item>` (`get`, `n`, `t`): pick up an item (`note`, `data_disk`, `keycard`).
* `[r]ead <thing>` (`r`): read a note, disk info prompt, or detail.
* `[u]se <object>` (`u`) or `[u]se <item> with <object>`: interact with the computer, terminal, phone handset, card reader, or numpad.
* `[i]nventory` (`inv`, `i`): list carried items.
* `decrypt message with redpill`: decode the incoming ROT13 message.
* `hack <target>` or `scan ports`: hack the cafe terminal or scan ports outside the server farm.
* `talk to <name>`: speak with `man` in the cyber cafe.
* `code <number>` and `[o]pen <object>` (`o`): enter the door code on the numpad and open the steel door.
* `push <object>` (`press`): press a button or object.
* `help` (`h`, `?`) and `[q]uit` (`exit`, `q`): show commands or exit.

## Running and constraints

* Split desktop window (`casioplot` + console): `python tools/run_split_window.py programs/matrix`
* Repository checks: `python tools/check_programs.py` and `python tools/micropython_test.py`
* Written in plain ASCII with `%` formatting (no f-strings), under 300 lines per file, and under 255 characters per line for MicroPython 1.9.4 and fx-CG100 compatibility.