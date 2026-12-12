# matrix

> Inspired by *Matrix, Text Adventure (Joshua Edition)* by Oliver (DevTron),
> <https://github.com/oliverdevtron/Matrix>. The code, text, design and gameplay here are
> written from scratch.

A short 1999 hacker adventure for the GRAPH MATH+ Python app (MicroPython 1.9.4,
384 x 192 `casioplot` screen). Decode a message, follow the white rabbit, and get through
the steel door of the server farm before the alert level reaches the top.

It was a text adventure played with typed `input()` commands. It is now built on the same
`gfw` view framework as [hustle](hustle.md) and is played the same way: no typing, a list
with a panel, cards for what happens, a number selector and a map. It needs about 53 KB of
heap on a 32-bit ARM build (hustle: 48 KB); see [Memory](#memory).

Not yet run on a calculator. The things the emulator cannot tell are the same as for
hustle: see [What to check on the calculator](hustle.md#what-to-check-on-the-calculator).

## Run it

```sh
python3 emulator/graphmath.py storage/matrix
```

On the calculator, copy all ten `.py` files to the storage memory and run `matrix.py`.

## Controls

Every screen keeps the status rows at the top (place, alert level, what you carry) and
shows its own keys at the bottom. **BACK** works like **DEL** everywhere.

| Screen | Keys |
|---|---|
| Room | **Up/Down** pick a row; the panel on the right describes it. **OK** does what the bottom line names (Take, Use, Talk, Hack, Go ...). **Left** shows what you carry. **EXE** opens the map. **DEL** opens the menu. |
| Map | **Arrows** pick a place next to yours. **OK** goes there. It does nothing on the place you are in. **DEL** goes back. |
| Cards | **Up/Down** choose, **OK** selects, **DEL** cancels where a card allows it. **Left/Right** page a text too long for the card. |
| Numbers | The cipher shift and the door code. **Up/Down** change it by 1, **Left/Right** by 5 or 10. **Digit keys** type it. **OK** confirms, **DEL** cancels. |

The menu (**DEL**) has Items, **What now?** (the next step of the story), How to play,
New game and Quit.

## Rules

* The **alert** level starts at 0. At 10 they have you and the game is over.
* Failed hacks, wrong passwords, wrong codes and noisy scans raise it. Each move between two
  places on the map cools it by 1. The phone call and the Oracle cool it too.
* The path through the story:
  1. Take the note on the desk, log in to the computer (HOMEBASE) with the right film, and
     decode the message with the ROT shift selector. The decoded text shows live, so the
     right shift is the one that gives words.
  2. Go online: the forum Rabbithole. Log out from its list to come back.
  3. In the Cyber Cafe, talk to the man for a keycard.
  4. At the Server Farm, scan the ports (pick the old unencrypted remote login) for the door
     code, swipe the keycard at the reader, type the code on the numpad, open the door.
* A side path: hack the cafe terminal (one try in two) for a data disk, read it on the
  computer, and the Street phone rings. Answer it in the Booth and the forum's Oracle opens
  to you. The Oracle cools the alert and tells you what to do next.

## Files

| File | Lines | What it holds |
|---|---|---|
| `matrix.py` | 18 | Entry point. It only loads the other modules, largest first, to keep the memory peak low. |
| `mdata.py` | 117 | Every table and text: places, things to do, icons, story texts. **Change the game here.** |
| `mgame.py` | 163 | The rules and the state of one game. Draws nothing. |
| `mroom.py` | 83 | The room view: the list of things to do and the panel. |
| `mmap.py` | 86 | The map and the panel about the selected place. |
| `mact.py` | 239 | What OK does on each row: password, decoder, port scan, numpad and the rest. Mixed into the flow. |
| `mflow.py` | 103 | The flow of the game: start, header, moves, end, menu. It joins the rules to the views. |
| `mamount.py` | 59 | The number selector (a copy of hustle's `hamount.py`). |
| `gfw.py`, `gfwviews.py` | 269, 106 | Copies of the `gfw` framework, the same files as in `storage/hustle/`. |

### Changing the data

* A place is one entry in `ROOMS`: name (10 characters at most), map position, the places
  next to it, a line for the list and the text of the first visit. The forum is the last
  entry and is not on the map.
* A thing to do is one entry in `OBJ`. Which rows a place shows, and their status words, are
  in `Game.rows` and `Game.tag` in `mgame.py`; what OK does is `do_<key>` in `mact.py`.
* The alert limit, the door code and the cipher are the constants at the top of `mdata.py`.

## Memory

On a 32-bit ARM build of MicroPython 1.9.4 (`emulator/testgames.py --docker32 --min-heap`)
this game needs 53 KB; hustle needs 48 KB and `metrodash.py`, which runs on the calculator,
61 KB. As in hustle, the code is in many small modules loaded largest first by `matrix.py`.

## Tested

* `emulator/testgames.py storage/matrix`: survives scripted random play under MicroPython 1.9.4.
* Random play with every frame checked: no text outside the screen and no two texts
  overlapping.
* The whole story played through the flow code: password, decoder, cafe, disk, phone,
  port scan, numpad, door, the caught ending and a new game.
