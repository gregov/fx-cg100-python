# fx-cg100-python

Python programs for the GRAPH MATH+ graphing calculator (sold outside France as the
fx-CG100), documentation for its Python app, and an emulator (macOS and Windows) to run
the programs on a computer.

![The emulator: the calculator running matrix on the left; on the right the editor with the file list, the linter's problem list and the Shell](docs/emulator.png)

The emulator runs a program in the calculator's own MicroPython 1.9.4, and provides the
modules it has in firmware — `casioplot`, `turtle` and `matplotlib.pyplot` — so programs
that draw with any of them run.

## Layout

| Folder | What is in it |
|---|---|
| [docs/](docs/) | English reference: the Python app, heap size, USB transfer, a guide to the software and a hardware guide. Start with [docs/README.md](docs/README.md). |
| [storage/](storage/) | The programs, one folder each, with only the files that go onto the calculator. Notes about them are in [docs/programs/](docs/programs/README.md). |
| [emulator/](emulator/) | The emulator for macOS and Windows. See [emulator/README.md](emulator/README.md). |

## Install the app (macOS and Windows)

Download the latest file from the [Releases](../../releases) page. Nothing else needs
installing: Python, MicroPython and the emulator are inside.

* **macOS** (Apple silicon): open the `.dmg`, drag **GRAPH MATH+** to Applications, and start it
  like any app. The app is not notarized, so the first time Gatekeeper refuses it: right-click
  the app > **Open** > **Open** (or **System Settings > Privacy & Security > Open Anyway**).
  If macOS says the app is "damaged", run
  `xattr -dr com.apple.quarantine "/Applications/GRAPH MATH+.app"` once.
* **Windows** (64-bit): unzip the `.zip` anywhere and double-click `GRAPH MATH+.exe`. SmartScreen
  may warn about an unknown publisher: **More info > Run anyway**. To get an icon on the desktop
  or in the Start menu, right-click the `.exe` > Send to > Desktop (create shortcut) or Pin to Start.

The first start copies the programs to `Documents/GRAPH MATH+ programs`; that is the folder the
editor changes. Updating the app does not touch it. Delete the folder to get the original
programs back.

To build the app yourself, see [packaging/](packaging/README.md). The sections below are for
running from the source.

## Quick start (from source)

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
files in `storage/` and lints them. A linter checks the code as you type and flags what
would fail on the calculator — unsupported syntax (no f-strings in MicroPython 1.9.4),
non-ASCII text, over-long files, modules the device lacks, undefined names, bad `casioplot`
calls, and names the drawing modules (`casioplot`, `turtle`, `matplotlib.pyplot`) do not
have — so you catch the mistakes before copying the program to the device.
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

* This project was built with the help of [Claude](https://claude.com/claude-code)
  (Anthropic's AI assistant) — code, documentation and tests — written and reviewed under
  the author's direction. The device research, the design and the final say are the author's.
* The [MIT licence](LICENSE) covers this project's own code and documents.
* [storage/matrix](storage/matrix/) was inspired by *Matrix, Text Adventure (Joshua Edition)*
  by Oliver (DevTron), <https://github.com/oliverdevtron/Matrix>. The code, text, design and
  gameplay here are written from scratch.
* The release downloads include a build of [MicroPython](https://micropython.org) (MIT licence;
  the licence file is shipped next to the binary).

## Disclaimer

This is an independent project. It is not affiliated with or endorsed by the calculator's
manufacturer. Product and model names are trademarks of their respective owners and are used
only to say which device the code and documents are for. The documentation is written from
scratch; it contains no manufacturer text, images or logos.
