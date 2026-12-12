# fx-cg100-python

Python programs for the GRAPH MATH+ graphing calculator (sold outside France as the
fx-CG100), documentation for its Python app, and an emulator (macOS and Windows) to run
the programs on a computer.

![The emulator: the calculator on the left; on the right the editor, with the linter flagging random.shuffle, which the calculator lacks, and the Shell](docs/emulator.png)

The emulator runs a program in the calculator's own MicroPython 1.9.4.

## Layout

| Folder | What is in it |
|---|---|
| [docs/](docs/) | English reference: the Python app, heap size, USB transfer, a guide to the software and a hardware guide. Start with [docs/README.md](docs/README.md). |
| [storage/](storage/) | The programs, one folder each, with only the files that go onto the calculator. Notes about them are in [docs/programs/](docs/programs/README.md). |
| [emulator/](emulator/) | The emulator for macOS and Windows. See [emulator/README.md](emulator/README.md). |

## Quick start

```sh
# Once: build MicroPython 1.9.4 (needs git, make and a C compiler)
sh emulator/build_micropython.sh

# Once: a virtual environment for the emulator's one dependency, Pillow
python3 -m venv .venv
.venv/bin/pip install pillow

# Run a program in the emulator
.venv/bin/python emulator/graphmath.py storage/metrodash
```

Use a virtual environment rather than `pip install pillow` into whatever `python3` is first on
your PATH: that is often another project's environment, and fails with
`ModuleNotFoundError: No module named 'PIL'` if Pillow is missing there. The Python must have
tkinter (python.org builds do; `python3 -c "import tkinter"` checks).

Or double-click `emulator/graphmath.command` (macOS, uses `.venv` if it exists) or `emulator\graphmath.bat` (Windows)
and pick a program from the **Programs** menu. On Windows you need Python 3.10+ and
`pip install pillow`; see [emulator/README.md](emulator/README.md#windows).

The window opens with an editor panel (hide it with Cmd+E or `--no-editor`): it edits the
files in `storage/` and lints them against the calculator's limits.
See [emulator/README.md](emulator/README.md#the-editor).

## Writing a program

1. Make `storage/<name>/<name>.py` (in the editor: **File > New program**). Extra modules
   go in the same folder.
2. Keep within the calculator's limits: ASCII only, at most 300 lines of 255 characters,
   MicroPython 1.9.4 syntax (no f-strings), and only the modules `math`, `random`,
   `casioplot`, `turtle` and `matplotlib.pyplot`.
3. Use the `getkey()` codes in [docs/python-app.md](docs/python-app.md#getkey-key-codes),
   not ASCII codes.
4. Run it in the emulator, then on the calculator: connect it by USB, copy the `.py` files
   to its storage memory, and open them from the Python app (TOOLS > File > Open).

## For an LLM picking this up

* Facts about the device: [docs/python-app.md](docs/python-app.md) first, then
  [docs/user-guide.md](docs/user-guide.md) and [docs/device-guide.md](docs/device-guide.md).
* The emulator's design and protocol: [emulator/README.md](emulator/README.md#how-it-works).
* The programs and their known problems: [docs/programs/README.md](docs/programs/README.md).
* The device is the GRAPH MATH+ (ClassWiz range). The fx-CG100 runs the
  same MicroPython 1.9.4 with a 384 × 192 `casioplot` area.

## Credits and licences

* The [MIT licence](LICENSE) covers this project's own code and documents.
* [storage/matrix](storage/matrix/) is adapted from *Matrix, Text Adventure (Joshua Edition)*
  by Oliver (DevTron), <https://github.com/oliverdevtron/Matrix>. The story, places, items and
  puzzles come from that game; this version is in English and rebuilt for the calculator.
  That repository states no licence, so the MIT licence here covers the changes made in this
  project, not Oliver's original work. If you are the author and want this credited
  differently, or removed, please open an issue.
* The release downloads include a build of [MicroPython](https://micropython.org) (MIT licence;
  the licence file is shipped next to the binary).

## Disclaimer

This is an independent project. It is not affiliated with or endorsed by the calculator's
manufacturer. Product and model names are trademarks of their respective owners and are used
only to say which device the code and documents are for. The documentation is written from
scratch; it contains no manufacturer text, images or logos.
