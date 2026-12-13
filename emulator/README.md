# GRAPH MATH+ emulator (macOS, Windows, Linux)

Runs programs written for the GRAPH MATH+ Python app on your computer. It shows the
384 × 192 `casioplot` drawing screen, a clickable copy of the keypad, and the Shell
(text from `print()` and `input()`).

Programs run in **MicroPython 1.9.4**, the same version as the calculator, so syntax and
built-ins behave as they do on the device. It emulates the Python app only, not the
calculator's other apps or its firmware.

## Run it

```sh
python3 emulator/graphmath.py                     # then choose from the Programs menu
.venv/bin/python emulator/graphmath.py storage/metrodash   # a program folder
.venv/bin/python emulator/graphmath.py path/to/script.py   # any single .py file
```

(`.venv` is the virtual environment from [Requirements](#requirements); with Pillow installed
in your own Python you can use `python3` instead.)

Or double-click **graphmath.command** in Finder (macOS) or **graphmath.bat** in Explorer (Windows).
On Windows type `python emulator\graphmath.py ...` (or `py -3`) with backslashes in paths.

### Requirements

* Python 3.10 or later with tkinter, and Pillow. Install Pillow into a virtual environment in
  the project root, so it does not end up in an unrelated environment:

  ```sh
  python3 -m venv .venv         # a Python that has tkinter: python3 -c "import tkinter"
  .venv/bin/pip install pillow
  ```

  If you see `ModuleNotFoundError: No module named 'PIL'`, you ran a Python without Pillow
  (commonly another project's virtualenv first on your PATH): use `.venv/bin/python`.
  **graphmath.command** uses `.venv` automatically when it exists.
* MicroPython 1.9.4, built once. On Windows `build/micropython-windows.exe` is already there if
  it came with the project; otherwise see [Windows](#windows).

  ```sh
  sh emulator/build_micropython.sh           # binary for this machine (macOS or Linux)
  sh emulator/build_micropython.sh --windows # Windows .exe, cross-compiled in Docker (from macOS/Linux)
  sh emulator/build_micropython.sh --arm32   # also a 32-bit ARM one in Docker, for testgames.py
  ```

  It clones the MicroPython v1.9.4 source into `emulator/build/micropython-upstream` if
  needed (set `MICROPYTHON_SRC` to use another tree) and builds into `emulator/build/`, with
  two changes to the unix port's settings, plus a one-line patch so it compiles on macOS:
  * **AC-safe interrupts** (`MICROPY_ASYNC_KBD_INTR 0`). The stock unix port raises
    `KeyboardInterrupt` from inside the signal handler, wherever the C code happens to be,
    which can crash MicroPython when AC is pressed repeatedly.
  * **Native `random` functions** (`randint`, `choice`, ...), as on the calculator.

  To use another binary, pass `--micropython PATH` or set `GRAPHMATH_MICROPYTHON`.

  **macOS Gatekeeper.** The binary you build is not signed or notarized, so launching it
  from Finder (e.g. double-clicking graphmath.command) can show "micropython-macos Not
  Opened". Click **Done** (not "Move to Bin"), then **System Settings > Privacy & Security >
  Open Anyway**. Starting the emulator from Terminal avoids the prompt. Each rebuild makes a
  new binary, so you may have to approve it again.

### Options

| Option | Default | Meaning |
|---|---|---|
| `--heap SIZE` | `62k` | Calculator heap to emulate. 62 KB is the least the calculator is known to have ([../docs/heap.md](../docs/heap.md)). The macOS build is 64-bit, so the emulator gives it 1.5 × SIZE plus room for the firmware modules the program loads (`casioplot` and `random` always; `turtle` and `matplotlib.pyplot` only when imported), so the program keeps the full 1.5 × SIZE whichever it uses. |
| `--host-heap SIZE` | – | Pass this `-X heapsize` to MicroPython unchanged instead. |
| `--scale N` | fit screen | Size of the calculator. 1.0 is the size of the product photo (870 px tall); the default fits the screen height. Also in **View > Calculator size** (50–200 %, or Fit to screen) and with Cmd/Ctrl + `+` / `-`, which resize the window while it runs (sizes too big for your display are greyed out, and `--scale` is capped the same way). The **Editor**, **Shell** and **Screen** buttons under the calculator show or hide those panels. The Screen panel (also View > Screen panel) is the 384 × 192 drawing alone, magnified by a whole number, 2×–6× (View > Screen panel zoom), so each calculator pixel is a sharp square; the calculator shrinks to make room when needed. The look is drawn by [skin.py](skin.py) from that photo. |
| `--speed PERCENT` | `100` | Run programs at this percent of full speed (1-100). Also the **Speed** menu, which can change it while a program runs. It pauses and resumes the MicroPython process in a 40 ms cycle, so it slows tight loops too. Timing in the program (`time.sleep`) is unaffected by the pauses, but everything else slows down. |
| `--micropython PATH` | see above | Interpreter binary. |

### Windows

You need Python 3.10+ from python.org (it includes tkinter) and `pip install pillow`. Then
double-click **graphmath.bat** or run `py -3 emulator\graphmath.py storage\metrodash`.

`build/micropython-windows.exe` is MicroPython 1.9.4 from its Windows port, a static 64-bit
`.exe` with the same changes as the macOS build (native `random`, no `bytearray`). To make it:

* from macOS or Linux with Docker: `sh emulator/build_micropython.sh --windows`;
* on Windows: install [MSYS2](https://www.msys2.org), open its **MinGW x64** shell, run
  `pacman -S make mingw-w64-x86_64-gcc python git`, then `sh emulator/build_micropython.sh`.

Differences from macOS: Windows cannot send a signal to another process, so **AC** is sent as
`CTRL_BREAK_EVENT` (the Windows build treats it as Ctrl+C), which needs a console: start the
emulator with `python.exe` or `py.exe`, as graphmath.bat does, not `pythonw.exe`. **Speed** uses
`NtSuspendProcess` instead of SIGSTOP. Menu shortcuts use Ctrl instead of Cmd. The text font
is Consolas.

The Windows `.exe` has been built and run through the 28 games and demos that `storage/`
held at the time (they have since been removed) under Wine, with the same results as on macOS. The window, AC and the speed throttle have not
been tried on Windows itself.

## Using it

| Action | How |
|---|---|
| Run a program | **Programs** menu (lists the program folders in `storage/`), or **File > Open** (Cmd+O; Ctrl+O on Windows and Linux) |
| Run it again | Cmd+R (Ctrl+R). With the editor showing a Python file, it saves that file and runs its program instead (see [The editor](#the-editor)) |
| Debug a program | **Debug** button or Cmd+D (Ctrl+D): run the editor's program with breakpoints and single-stepping (see [The debugger](#the-debugger)) |
| Press AC | Esc, or click **AC**. Raises `KeyboardInterrupt` in the program, which stops it unless the program catches it (see below) |
| Force stop | Cmd+. (Ctrl+.) |
| Press a calculator key | Click it, or use the computer keys below |
| Show or hide the Shell | **View > Shell panel** (Cmd+L, Ctrl+L). Hidden at start; it opens itself on the first `print()`, `input()` or error, unless you closed it during that run |
| Answer `input()` | Type in the box under the Shell and press Return |
| Save the screen as PNG | Shift+Cmd+S (Shift+Ctrl+S) |
| Show or hide the editor | **View > Editor panel** (Cmd+E, Ctrl+E). Open at start; `--no-editor` starts with it hidden |

Computer keys and the key codes `getkey()` returns:

| Key | Calculator key | Code |
|---|---|---|
| 0–9 | 0–9 | 91, 81, 82, 83, 71, 72, 73, 61, 62, 63 |
| ↑ ↓ ← → | cursor keys | 14, 34, 23, 25 |
| Space | OK | 24 |
| Return | EXE | 95 |
| Backspace | DEL | 64 |
| `.` `+` `-` `*` `/` | . + − × ÷ | 92, 84, 85, 74, 75 |
| `(` `)` `,` `^` | ( ) , power | 55, 56, 51, 44 |
| Home, Page Up, Page Down | HOME, ⇈, ⇊ | 12, 16, 26 |
| Esc | AC (`KeyboardInterrupt`, see below) | – |

Every key on the drawn keypad shows its code in small grey type. The codes are
`10 × row + column`, from the figure on page 104 of the manual
(see [../docs/python-app.md](../docs/python-app.md#getkey-key-codes)).
They are not ASCII: the key **1** gives 81, not 49.

## What is emulated

Following the software manual (pages 98–106):

* `casioplot`: `set_pixel`, `get_pixel`, `draw_string`, `clear_screen`, `show_screen`
  and `getkey`. Drawing appears on `show_screen()` and when the program ends.
  Out-of-range coordinates are ignored without an error. `getkey()` returns the key held
  down, or `None` when there is none, as on the calculator. A click or key press
  released before the program looks is still reported once.
* `random`: the MicroPython 1.9.4 functions `getrandbits`, `seed`, `randrange`,
  `randint`, `choice`, `random` and `uniform`. There is no `shuffle` or `sample`,
  as on the calculator.
* No `bytearray`, as on the calculator (`NameError: name 'bytearray' is not defined`).
* `math` and the built-ins come from MicroPython itself.
* A program is **imported**, as the calculator does ("importé dans Shell", manual p. 98),
  with its folder on the import path so it can import its other `.py` files. So
  `__name__` is the module name and `if __name__ == "__main__":` blocks do not run, as on
  the calculator; the Shell shows a warning when a program has one.
* **AC raises `KeyboardInterrupt`** in the running program. An uncaught one stops it; some
  games catch it and use AC as a button (Gravity Guy jumps with it).
* **Text** is drawn on a fixed character grid: 8 × 10 px for `"small"`, 12 × 17 for
  `"medium"` and 18 × 25 for `"large"`. The widths come from games that work on the
  calculator and centre text with `len(s) * 8`, `12` and `18`; the small and medium heights
  from games that centre text vertically. The large height is an estimate.
* The Shell keeps the last 200 lines.

Stricter than the manual says, to catch mistakes early: coordinates must be `int`,
colours must be three integers 0–255, and `draw_string` text must be printable ASCII.

## Known differences from the calculator

* **Speed.** Programs run much faster than on the device.
* **Heap size.** 62 KB is a measured lower bound; the calculator may have more. A program
  that runs out of memory here may still fit on the device (the Shell says so).
* **Not a guarantee it runs on the device.** The emulator runs the same MicroPython 1.9.4, and
  the linter flags the device's documented limits, so most things that fail on the calculator
  fail here too. But the exact heap, instruction speed, key-repeat rate and BACK-key behaviour
  on the hardware are not all known, so a program that runs here can still fail on the device
  (most often `MemoryError`, or timing a game paces by empty loops). Programs marked "Not yet
  run on a calculator" in [../docs/programs/README.md](../docs/programs/README.md) are exactly
  those this has not yet been confirmed for.
* **Text.** Characters sit on the calculator's grid (above), but the glyphs are the computer's own
  monospace font (Menlo, Consolas or DejaVu Sans Mono), not the calculator's.
* **Screen.** Only the 384 × 192 drawing area is shown, not the status bar.
* **`turtle` and `matplotlib.pyplot`** are provided (as Python modules, since the calculator
  has them in firmware), drawing to the same screen as `casioplot`. Two small differences: the
  live turtle cursor (the arrow or turtle icon) is not drawn, only the path it traces; and the
  plots `matplotlib.pyplot` renders are laid out by the emulator, so axes, grid and labels are
  approximations of the calculator's, not pixel-for-pixel copies.
* The calculator's own Python editor, catalogue and the Shell's `>>>` prompt are not emulated.
  The emulator has its own [editor](#the-editor) for the files in `storage/`.

## The editor

The **editor panel** (open at start; **View > Editor panel**, Cmd+E, hides it) sits next to the calculator: a list of the files in
`storage/`, a text editor for them, a list of the linter's findings, and the Shell below.
It reads and writes only inside `storage/`.

| Action | How |
|---|---|
| Open a file | Double-click it in the list. **Programs** and **File > Open** also open the program in the editor while it is showing |
| Save | Cmd+S. Keeps the file's own newlines (CR+LF in files saved by the calculator) |
| Run | **Run** button or Cmd+R: saves the file, then runs the program its folder holds (the entry file, if you are editing one of its modules). The Mac keyboard then plays the program; click in the editor to type again |
| Debug | **Debug** button or Cmd+D: run the program with breakpoints (click the left edge of the line-number column) and single-stepping (see [The debugger](#the-debugger)) |
| New program | **File > New program** (Cmd+N) makes `storage/<name>/<name>.py` from a small casioplot starter. Names must be Python identifiers, because the calculator imports the file |
| New file, folder, rename, delete | **New file** button, or right-click in the list. Delete moves to the Trash (macOS) or `storage/.trash/` |
| Find | Cmd+F in the text; Return / Shift+Return step through matches |
| Indent, comment | Tab and Shift+Tab indent and dedent the selected lines (the step is taken from the file, 4 spaces by default); Cmd+/ toggles `#` comments; Return keeps the indent and adds a step after a `:` |

A run that stops with an error opens the file at the line where the traceback ends and marks it.
Typing in the editor never reaches the calculator keys.

### The linter

It runs 0.5 s after you stop typing and shows findings as an underline, a dot in the line-number
column, a row in the list (click it to jump) and, under the text, the message for the line
you are on. Source: [lint.py](lint.py).

| Layer | Finds |
|---|---|
| Syntax | Whatever **MicroPython 1.9.4** itself rejects, so f-strings, `:=`, annotations on variables and bad indentation are errors, as on the calculator |
| The calculator's rules | Non-ASCII characters; more than 300 lines or 255 characters per line (warnings: such a file still imports); tabs mixed with spaces; `if __name__ == "__main__":` (never runs, see above); file names the calculator cannot import (starting with a digit, `.` in the name) |
| Mistakes Python 3 allows | Undefined names (`bytearray`, a typo); modules the calculator lacks (`time`, `os`); names a module lacks on the calculator (`random.shuffle`, `from math import foo`); the same for your own modules in the program's folder; unused imports; `getkey()` compared with `0` (it returns `None`) or with `<`; float coordinates such as `set_pixel(w / 2, 3)`; wrong argument counts, colours and sizes for the `casioplot` functions |

The linter reads the module contents from the MicroPython binary, so it agrees with what the
emulator runs. Without the binary it falls back to the computer's own parser and a built-in list.
It cannot know what a variable holds, so it does not check types beyond the cases above.

### The debugger

**Debug** (the button next to Run, **File > Debug**, Cmd+D) runs the editor's program under a
source-level debugger: breakpoints, single-stepping, and a view of the variables in scope.

| Action | How |
|---|---|
| Set a breakpoint | Click the left edge of the line-number column; a red dot marks the line. Click again to clear it. A breakpoint on a blank or comment line snaps to the next real statement |
| Start | **Debug**. With breakpoints it runs to the first one; with none it stops at the first line |
| When stopped | A green arrow and a green line mark where it stopped; the **Variables** panel lists the names in scope and their values |
| Continue / Step / Over / Out | The buttons that appear while stopped: run on, step into the next line, step over a call, or run to the end of the current function |
| Inspect a value | Type an expression in the **eval** box and press Return; it is evaluated in the stopped frame |
| Stop | **Stop**, Cmd+. , or AC |

**How it works.** MicroPython 1.9.4 has no `sys.settrace`, `locals()` returns the module
globals inside a function, and exceptions carry no frame, so a debugger cannot run inside the
interpreter. Instead the host rewrites the program's source ([debugsource.py](debugsource.py))
before running it: a hook is inserted before every statement, and each local assignment is
mirrored into a per-function dict (the only way to see a function's variables). The rewritten
copy runs in MicroPython under the same name ([bootstrap.py](runtime/bootstrap.py) mode `debug`),
and the hook ([runtime/_dbg.py](runtime/_dbg.py)) parks the program at breakpoints and steps,
talking to the window over the same stdin/stdout as `casioplot` (the `D`/`L`/`V` lines above).

Two things to know. The debugger is **emulator-only** — the calculator's Python app is closed and
cannot host it. And a debug run is **not memory-faithful**: the instrumentation inflates the line
count and heap, so it runs with a large heap and is for finding logic bugs, not for checking that a
program fits the calculator's memory (use an ordinary run and [testgames.py](#testing-programs-and-measuring-the-heap)
for that). Only the entry file is instrumented; breakpoints in imported modules are not hit.

## How it works

```
graphmath.py (Tk window, Python 3)
   │  starts:  micropython -X heapsize=100k runtime/bootstrap.py runtime/ PROGRAM.py PROGRAM_DIR
   │
   ├─ reads stdout:  lines starting with \x01 are casioplot calls, the rest is Shell text
   └─ writes stdin:  answers to getkey(), get_pixel() and input()
```

| File | Role |
|---|---|
| `graphmath.py` | The window: screen, keypad, Shell, menus. Draws into a Pillow image. |
| `editor.py` | The editor panel: file list, text editor with colours and line numbers, Run / Save / New. Tk only. |
| `lint.py` | The linter the editor uses. No Tk, so it can be called on its own: `lint.Linter(binary).lint(source, path)`. |
| `debugsource.py` | The debugger's source instrumenter (host side); see [The debugger](#the-debugger). No Tk: `debugsource.instrument(source, path)`. |
| `runtime/syntaxcheck.py` | Runs in MicroPython: compiles the source on stdin and prints the error and its line. |
| `runtime/bootstrap.py` | Runs in MicroPython. Sets the import path, replaces `input()`, compiles and runs the program, reports errors. Mode `debug` imports the instrumented copy with the debugger hook active. |
| `runtime/casioplot.py` | MicroPython-side `casioplot`: checks arguments and sends each call to the window. |
| `runtime/_dbg.py` | MicroPython-side debugger hook: stops at breakpoints and steps, reports the line and the frame's variables, evaluates expressions. See [The debugger](#the-debugger). |
| `runtime/random.py` | The calculator's `random` module: `urandom`, plus Python versions of any functions the build lacks (`_random_extra.py`). |
| `build_micropython.sh` | Builds the MicroPython binaries into `build/`. |
| `testgames.py` | Plays programs without a window and measures their heap; see below. |

Protocol lines from the program (after `\x01`):

| Line | Meaning | Reply |
|---|---|---|
| `P x y r g b` | set pixel | – |
| `T x y size r g b text` | draw string | – |
| `C` / `S` | clear screen / show screen | – |
| `G x y` | get pixel | `r g b` |
| `K` | getkey | key code, or `0` |
| `I prompt` | input | the typed line |
| `E` / `X` / `A` | program ended / ended with an error / stopped by AC | – |
| `M bytes` | heap the runtime's own modules hold, before the program starts | – |
| `D line depth` | debugger: stopped at a line (then an `L` line) | a command (below) |
| `L name⟨US⟩repr…` | debugger: the stopped frame's variables (`US` = `chr(31)`) | – |
| `V ok repr` / `V err repr` | debugger: result of an `e expr` command | – |

While stopped, the window replies with one command: `c` continue, `s` step into, `n` step
over, `o` step out, `q` stop, `b lines…` set breakpoints, `e expr` evaluate. The first line
the window sends in a debug run is `run` or `step` followed by the initial breakpoints.

## Testing programs and measuring the heap

`testgames.py` plays programs without a window. A seeded script holds and releases keys
(arrows, OK, EXE, digits; never HOME or AC, which many games quit on), answers `input()`,
and presses AC now and then in programs that catch `KeyboardInterrupt`. With the same
seed and heap a run repeats exactly, apart from AC timing.

```sh
python3 emulator/testgames.py storage                      # every program, one run each
python3 emulator/testgames.py --screens shots/ storage     # also save each last screen
python3 emulator/testgames.py --min-heap storage           # smallest heap each one needs
sh emulator/build_micropython.sh --arm32                   # once, needs Docker
python3 emulator/testgames.py --docker32 --min-heap storage/metrodash
```

Results per program:

| Result | Meaning |
|---|---|
| `survived` | still running after `--calls` getkey() calls (default 3000) |
| `finished` | the program ended by itself, e.g. after game over |
| `AC exit` | an AC press the program did not catch ended it |
| `memory` | `MemoryError` |
| `error` | another exception; the message is shown |
| `crashed` / `timeout` | MicroPython died, or the time limit (`--seconds`) passed |

`--min-heap` searches for the smallest `-X heapsize` with which the program ends the
same way as with a large heap. The `program` column subtracts what the emulator's own
`casioplot` and `random` hold, since those are built into the calculator.

`--docker32` uses a 32-bit ARM build, run in Docker under emulation (slow). Use it for
heap figures: the macOS build is 64-bit, and its objects take roughly twice the memory of
the calculator's. Pass `--hints` with the `--json` output of a macOS run to narrow its
search. Results for the programs in `storage/` are in [../docs/heap.md](../docs/heap.md).
