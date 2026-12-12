# The programs in storage/

[../../storage/](../../storage/) holds the programs for the GRAPH MATH+ Python app, one folder
per program. It contains only what goes onto the calculator; notes about the programs, like
this page, are kept here in `docs/programs/`. The emulator lists the programs in its
**Programs** menu and edits them in its editor panel, and `emulator/testgames.py storage`
play-tests them all.

## Programs

| Folder | What it is | Status |
|---|---|---|
| [metrodash](../../storage/metrodash/) | Metro Dash: 3-lane endless runner | Runs on the calculator (needs about 61 KB of heap, see [../heap.md](../heap.md)). |
| [matrix](../../storage/matrix/) | Matrix: a 1999 hacker adventure with graphics, built on `gfw` like hustle: a list of things to do with a description panel, a map, cards, a cipher decoder and a numpad. Ten files; start `matrix.py` ([notes](matrix.md)). | Not yet run on a calculator (needs about 53 KB of heap, see [matrix.md](matrix.md#memory)). Speed, key repeat and the BACK key are unknown there, as for hustle. |
| [hustle](../../storage/hustle/) | Street Hustle with graphics: a buy-low/sell-high trading game built on `gfw`, with an icon market list, an amount selector, a district map (fares, police risk) and event cards. Ten files; start `hustle.py` ([notes](hustle.md)). | Not yet run on a calculator: speed, memory, key repeat and the BACK key are unknown there. |

For a program of several files, copy all its files to the calculator and run the first one.

A new program goes in a new folder here: **File > New program** in the emulator's editor
creates `storage/<name>/<name>.py`.

## Layout of a program folder

```
<name>/
    <name>.py        the file you start (otherwise: the one file no other file imports)
    *.py             modules it imports
```

Keep the folder to the program's own files. Notes go in `docs/programs/<name>.md`, so a
folder can be copied to the calculator as it is.

The emulator runs the entry file with its folder on the import path, like the calculator,
where all files sit together in storage memory. Folder names here do not matter on the
calculator; only the `.py` file names do.

## Rules from the manual (pages 105–106)

* ASCII only. The editor opens files of at most 300 lines × 255 characters; larger files
  can still be imported.
* File names: ASCII, without `\ / : * ? " < > | .` in the name. Names longer than 8
  characters are shown shortened (the manual's example: `AAAABBBBCC.py` → `AAAABB~1.py`).
* Tabs become two spaces and newlines CR+LF when the calculator opens a file.
