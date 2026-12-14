#!/usr/bin/env python3
"""GRAPH MATH+ Python app emulator for macOS, Windows and Linux.

Runs a calculator program in the real MicroPython 1.9.4 interpreter (the
version the calculator uses) and shows its casioplot drawing screen, its
Shell output and a clickable copy of the keypad in a Tk window.

    python3 emulator/graphmath.py                        # pick from storage/
    python3 emulator/graphmath.py storage/metrodash       # run one program

The editor panel (View > Editor panel, Cmd+E) edits the programs in storage/ with a linter;
Cmd+R runs them. It is open at start; --no-editor hides it.
See emulator/README.md for the keys, options and how it works.
"""

import argparse
import os
import queue
import re
import sys
import threading
import tkinter as tk
from tkinter import filedialog, ttk

from PIL import Image, ImageDraw, ImageFont, ImageTk

import debugsource
import editor
import lint
import procctl
import skin

HERE = os.path.dirname(os.path.abspath(__file__))
FROZEN = getattr(sys, "frozen", False)     # running as the packaged app (packaging/build_app.py)
if FROZEN:
    # HERE is the app's resource folder (runtime/ and build/ were bundled into it). The
    # programs live in the user's Documents so they can be edited and survive an update.
    import appdata
    STORAGE = appdata.programs_folder(os.path.join(HERE, "storage"))
    ROOT = os.path.dirname(STORAGE)
else:
    ROOT = os.path.dirname(HERE)
    STORAGE = os.path.join(ROOT, "storage")
RUNTIME = os.path.join(HERE, "runtime")
BOOTSTRAP = os.path.join(RUNTIME, "bootstrap.py")
US = "\x1f"                                # field separator in the debugger protocol (runtime/_dbg.py)
# Built by emulator/build_micropython.sh (AC-safe interrupts, native random).
WINDOWS = sys.platform == "win32"
MACOS = sys.platform == "darwin"
DEFAULT_MICROPYTHON = os.path.join(
    HERE, "build", "micropython-windows.exe" if WINDOWS else
    "micropython-macos" if MACOS else "micropython-linux")
BUILD_SCRIPT = os.path.join(HERE, "build_micropython.sh")
BUILD_HINT = ("sh emulator/build_micropython.sh --windows   (Docker; or run the script in an "
              "MSYS2 MinGW 64-bit shell)" if WINDOWS else "sh " + BUILD_SCRIPT)

LCD_W, LCD_H = 384, 192          # casioplot drawing area (manual p. 103)
WHITE = (255, 255, 255)


def rgb565(r, g, b):
    """Quantise a colour the way the panel does: it stores RGB565, so the low
    3 bits of red and blue and the low 2 bits of green are dropped. The real
    device confirms pure truncation, e.g. (127,127,127)->(120,124,120) and
    (200,100,50)->(200,100,48) (HWPROBE, storage/probe)."""
    return (r & 0xF8, g & 0xFC, b & 0xF8)

# Character cells (width, height) of casioplot's three text sizes. The
# widths come from games that work on the calculator and centre text with
# len(s) * 8, 12 and 18; the small and medium heights (10, 17) from games
# that centre text vertically. The large height is scaled from medium.
CELL = {"small": (8, 10), "medium": (12, 17), "large": (18, 25)}
FONT_PX = {"small": 9, "medium": 15, "large": 21}   # monospace size that fills a cell
FONT_FILES = (
    "/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/Monaco.ttf",        # macOS
    "C:/Windows/Fonts/consola.ttf", "C:/Windows/Fonts/cour.ttf",                  # Windows
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",                        # Linux
    "/usr/share/fonts/dejavu/DejaVuSansMono.ttf",
)
MONO = "Menlo" if MACOS else "Consolas" if WINDOWS else "DejaVu Sans Mono"   # Tk font family

# Menu shortcuts use Command on macOS and Control elsewhere. MOD_MASK is that key in
# a Tk key event's state.
MOD, MOD_NAME, MOD_MASK = ("Command", "Cmd", 0x8) if MACOS else ("Control", "Ctrl", 0x4)

# Height of the button row under the calculator, and what the window needs besides the
# calculator (title bar, menu bar, dock), in pixels. They decide the biggest size that fits.
TOOLBAR_H = 44
WINDOW_MARGIN = 90 if MACOS else 120      # macOS: menu bar and title bar; elsewhere also a taskbar

TOOLBAR_FG, TOOLBAR_ON = "#3b3f47", "#1d4ed8"     # icon colours: panel hidden / shown


def toolbar_icon(kind, color, size=20):
    """A small line icon for the panel buttons: 'editor' (a page of text) or 'shell'
    (a terminal prompt). Drawn large, then reduced, so the lines are smooth."""
    k = 8
    im = Image.new("RGBA", (size * k, size * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = size * k / 160.0
    w = max(1, round(11 * f))

    def pts(*p):
        return [(x * f, y * f) for x, y in p]

    if kind == "editor":
        d.line(pts((94, 16), (36, 16), (36, 144), (124, 144), (124, 46), (94, 16)),
               fill=color, width=w, joint="curve")
        d.line(pts((94, 16), (94, 46), (124, 46)), fill=color, width=w, joint="curve")
        for y, x1 in ((80, 104), (100, 104), (120, 84)):
            d.line(pts((56, y), (x1, y)), fill=color, width=w)
    elif kind == "screen":
        d.rounded_rectangle([14 * f, 24 * f, 146 * f, 108 * f], radius=12 * f,
                            outline=color, width=w)
        d.line(pts((80, 108), (80, 134)), fill=color, width=w)
        d.line(pts((50, 138), (110, 138)), fill=color, width=w)
        for x, y in ((46, 50), (70, 50), (94, 50), (58, 74), (82, 74), (106, 74)):   # pixels
            d.rectangle([x * f, y * f, (x + 12) * f, (y + 12) * f], fill=color)
    else:
        d.rounded_rectangle([12 * f, 28 * f, 148 * f, 132 * f], radius=18 * f,
                            outline=color, width=w)
        d.line(pts((40, 60), (66, 80), (40, 100)), fill=color, width=w, joint="curve")
        d.line(pts((78, 104), (110, 104)), fill=color, width=w)
    return im.resize((size, size), Image.LANCZOS)


# Speed menu choices, in percent of full speed.
SPEEDS = (100, 75, 50, 25, 10, 5, 2, 1)

# Screen size choices, in percent of the product photo (View > Screen size).
SIZES = tuple(range(50, 201, 10))

# Zoom choices for the large screen window: whole screen pixels per calculator pixel.
BIG_ZOOMS = (2, 3, 4, 5, 6)
THROTTLE_MS = 40    # length of one run/pause cycle when throttled

AC = 65    # raises KeyboardInterrupt in the program; never sent to getkey()

# Python heap. The device has no gc module, so mem_free() is unreadable, but the
# HWPROBE program (storage/probe) allocated a largest contiguous bytes() block of
# 978944 bytes on real hardware, so the usable Python heap is ~955 KB (docs/heap.md).
# --heap is in those calculator KB.
# The macOS and Windows builds are 64-bit and need 1.5 times as much for the same program
# (within 2 KB for every large game measured), plus room for the emulator's own casioplot,
# random and — when the program imports them — turtle and matplotlib.pyplot, which the calculator
# has in firmware for free. That room is a per-program reserve (HOST_BASE_KB plus the modules
# loaded) so the program keeps the full 1.5x heap whichever firmware it uses; bootstrap reports
# the exact amount as the \x01M baseline, which the measuring tools subtract.
CALC_HEAP_KB = 955
HOST_HEAP_FACTOR = 1.5
HOST_BASE_KB = 8                                       # casioplot + random + bootstrap's overhead
FIRMWARE_RESERVE_KB = {"turtle": 9, "matplotlib": 15}  # added only when the program loads them


def heap_kb(spec):
    """'62k', '62' or '1m' -> KB."""
    spec = str(spec).strip().lower()
    if spec.endswith("m"):
        return int(float(spec[:-1]) * 1024)
    return int(float(spec.rstrip("k")))


def host_heap(calc_kb, firmware=""):
    """-X heapsize for the 64-bit build that matches calc_kb on the calculator, with room for the
    firmware modules this program loads (firmware: the comma-separated list from firmware_modules),
    so the program itself keeps the full scaled calc_kb."""
    reserve = HOST_BASE_KB + sum(FIRMWARE_RESERVE_KB[m] for m in firmware.split(",")
                                 if m in FIRMWARE_RESERVE_KB)
    return "%dk" % (int(calc_kb * HOST_HEAP_FACTOR + 0.999) + reserve)
ON = 11    # has no getkey() code

# Mac keyboard -> getkey code.
KEYBOARD = {
    "0": 91, "1": 81, "2": 82, "3": 83, "4": 71, "5": 72, "6": 73,
    "7": 61, "8": 62, "9": 63, ".": 92, "+": 84, "-": 85, "*": 74, "/": 75,
    "(": 55, ")": 56, ",": 51, "^": 44,
}
KEYSYMS = {
    "Return": 95, "KP_Enter": 95, "BackSpace": 64, "Delete": 64,
    "Up": 14, "Down": 34, "Left": 23, "Right": 25, "space": 24,
    "Home": 12, "Prior": 16, "Next": 26, "Escape": AC,
}

BG = "#f4f4f6"      # window colour: the case sits on it like in the product photo
BODY = BG


def load_fonts():
    fonts = {}
    for size, px in FONT_PX.items():
        font = None
        for path in FONT_FILES:
            try:
                font = ImageFont.truetype(path, px)
                break
            except OSError:
                continue
        fonts[size] = font or ImageFont.load_default()
    return fonts


def draw_text(draw, x, y, text, colour, font, size):
    """Draw text one character per cell, like the calculator's fixed-width fonts."""
    cw, ch = CELL[size]
    for i, c in enumerate(text):
        if c != " ":
            left, top, right, bottom = draw.textbbox((0, 0), c, font=font)
            gx = x + i * cw + (cw - (right - left)) // 2 - left
            draw.text((gx, y + (ch - font.size * 1.18) / 2 if hasattr(font, "size") else y),
                      c, fill=colour, font=font)


def entry_file(folder):
    """The .py file to start in a program folder, or None.

    <folder>/<folder>.py if it exists; otherwise the only .py file that no
    other file in the folder imports (gravity_guy/gg.py imports gg_data.py).
    """
    name = os.path.basename(folder.rstrip("/"))
    if os.path.isfile(os.path.join(folder, name + ".py")):
        return os.path.join(folder, name + ".py")
    pys = sorted(f for f in os.listdir(folder) if f.endswith(".py"))
    sources = {}
    for f in pys:
        with open(os.path.join(folder, f), encoding="utf-8", errors="replace") as fh:
            sources[f] = fh.read()
    roots = [f for f in pys
             if not any(re.search(r"^\s*(from|import)\s+%s\b" % re.escape(f[:-3]), src, re.M)
                        for g, src in sources.items() if g != f)]
    return os.path.join(folder, roots[0]) if len(roots) == 1 else None


def find_program(target):
    """Return (main .py, folder) for a program folder or a .py file."""
    target = os.path.abspath(target)
    if os.path.isdir(target):
        main = entry_file(target)
        if not main:
            raise SystemExit("%s: cannot tell which .py file starts the program" % target)
        return main, target
    if os.path.isfile(target) and target.endswith(".py"):
        return target, os.path.dirname(target)
    raise SystemExit("not a program folder or .py file: %s" % target)


def main_guard(main):
    """True if the program only starts under if __name__ == "__main__"."""
    with open(main, encoding="utf-8", errors="replace") as f:
        return re.search(r"^if\s+__name__\s*==", f.read(), re.M) is not None


def run_mode(main):
    """How bootstrap.py starts a program: always "import", as the calculator
    does (manual p. 98). There __name__ is the module name, so code under
    if __name__ == "__main__": never runs; the emulator warns about it."""
    return "import"


# casioplot and random are always loaded into the baseline; turtle and matplotlib.pyplot are
# big to compile, so they are loaded only for a program that imports them (see firmware_modules).
OPTIONAL_FIRMWARE = ("turtle", "matplotlib")
_FIRMWARE_RE = re.compile(r"^\s*(?:import|from)\s+(turtle|matplotlib)\b", re.M)


def firmware_modules(folder):
    """The optional firmware modules (turtle, matplotlib) the program imports, so bootstrap can
    preload just those into the baseline. On the calculator all of casioplot, random, turtle and
    matplotlib.pyplot are firmware and cost no heap; the emulator loads them as Python modules, so
    it preloads the ones a program uses and reports their cost as the \\x01M baseline, which the
    measuring tools subtract. Loading turtle/matplotlib eagerly for every program would make
    simple programs fail to start in a small heap, since compiling those modules needs ~75 KB.
    Returns a comma-separated string, e.g. "turtle" or "turtle,matplotlib" or "".
    """
    used = set()
    try:
        paths = [os.path.join(r, n) for r, _, names in os.walk(folder)
                 for n in names if n.endswith(".py")]
    except OSError:
        return ""
    for p in paths:
        try:
            with open(p, encoding="utf-8", errors="replace") as f:
                used.update(_FIRMWARE_RE.findall(f.read()))
        except OSError:
            continue
    return ",".join(m for m in OPTIONAL_FIRMWARE if m in used)


def program_of(path):
    """(main .py, folder) to run for a file being edited: the program its folder holds
    (the file may be one of several modules), else the file itself."""
    folder = os.path.dirname(path)
    if os.path.realpath(folder) != os.path.realpath(STORAGE):
        try:
            main = entry_file(folder)
        except OSError:
            main = None
        if main:
            return main, folder
    return path, folder


def program_folders(top):
    """Program folders under top: a folder holding .py files is a program,
    any other folder is searched in turn."""
    out = []
    if not os.path.isdir(top):
        return out
    for name in sorted(os.listdir(top), key=str.lower):
        folder = os.path.join(top, name)
        if not os.path.isdir(folder) or name.startswith((".", "_")):
            continue
        if any(f.endswith(".py") for f in os.listdir(folder)):
            if entry_file(folder):
                out.append(folder)
        else:
            out.extend(program_folders(folder))
    return out


def storage_programs():
    """{category: [program folders]} for storage/. Folders directly in storage/ are listed
    under "" (no category); folders of program folders, if any, give a category each."""
    groups = {}
    for folder in program_folders(STORAGE):
        rel = os.path.relpath(os.path.dirname(folder), STORAGE)
        groups.setdefault("" if rel == "." else rel, []).append(folder)
    return groups


class Emulator:
    def __init__(self, root, micropython, calc_kb=CALC_HEAP_KB, host_heap_override=None,
                 scale=0, speed=100):
        self.root = root
        self.speed = max(1, min(100, speed))   # percent of full speed
        self.speed_var = tk.IntVar(value=self.speed)
        self.shell_var = tk.BooleanVar(value=False)   # Shell panel hidden until needed
        self.editor_var = tk.BooleanVar(value=False)  # Editor panel; main() shows it unless --no-editor
        self.big_var = tk.BooleanVar(value=False)     # screen panel: the drawing, magnified
        self.big_zoom = tk.IntVar(value=0)            # its zoom: whole screen pixels per pixel
        self.shell_user_hid = False    # user closed the panel during this run
        self.paused = False            # program process is suspended by the throttle
        self.status_text = ""          # state shown in the status bar, before the speed
        self.throttle_job = None
        self.micropython = micropython
        self.linter = lint.Linter(micropython)
        # The host heap is set per run from the calculator KB to emulate and the firmware the
        # program loads (see run()), unless --host-heap gives an exact size to use as is.
        self.calc_heap_kb = None if host_heap_override else calc_kb
        self.host_heap_override = host_heap_override
        self.scale = min(scale, self._max_scale()) if scale > 0 else self._fit_scale()
        self.size_var = tk.StringVar(value=self._size_key(self.scale))
        self.model_var = tk.StringVar(value=skin.model())
        self.pressed_code = None
        self._sprites = {}
        self.fonts = load_fonts()
        self.proc = None
        self.program = None            # (main, folder)
        self.events = queue.Queue()    # lines from the program, read on a thread
        # getkey() reports the key held down, as on the calculator. A press
        # released before the program looked is still reported once.
        self.held = None
        self.tap = None
        self.waiting_input = False
        self.generation = 0            # ignores lines from a stopped program
        self.debugging = False         # the current run is a debug run
        self.debug_stopped = False     # the program is parked at a line
        self.debug_main = None         # realpath of the (only) instrumented file
        self._instr_dir = None         # temp dir holding the instrumented copy

        self.back = Image.new("RGB", (LCD_W, LCD_H), WHITE)   # drawn into
        self.front = self.back.copy()                          # shown
        self.draw = ImageDraw.Draw(self.back)

        root.title("GRAPH MATH+ emulator")
        root.configure(bg=BODY)
        self._build_menu()
        self._build_body()
        self._apply_panels()
        root.bind("<KeyPress>", self._on_keyboard)
        root.bind("<KeyRelease>", self._on_keyboard_up)
        root.bind("<FocusIn>", lambda e: self.editor.check_external(), add="+")
        root.protocol("WM_DELETE_WINDOW", self.quit)
        self.refresh_lcd()
        root.after(5, self._pump)

    # ---- window ---------------------------------------------------------

    def _build_menu(self):
        bar = tk.Menu(self.root)
        f = tk.Menu(bar, tearoff=0)
        f.add_command(label="New program...", accelerator=MOD_NAME + "+N", command=self.new_program)
        f.add_command(label="Open program...", accelerator=MOD_NAME + "+O", command=self.open_dialog)
        f.add_command(label="Save", accelerator=MOD_NAME + "+S", command=self.save_file)
        f.add_separator()
        f.add_command(label="Run (the editor's program, else run again)",
                      accelerator=MOD_NAME + "+R", command=self.run_key)
        f.add_command(label="Debug the editor's program",
                      accelerator=MOD_NAME + "+D", command=self.debug_key)
        f.add_command(label="AC (interrupt)", accelerator="Esc", command=self.ac)
        f.add_command(label="Force stop", accelerator=MOD_NAME + "+.", command=self.stop)
        f.add_separator()
        f.add_command(label="Save screenshot...", accelerator="Shift+" + MOD_NAME + "+S",
                      command=self.save_screenshot)
        bar.add_cascade(label="File", menu=f)

        progs = tk.Menu(bar, tearoff=0, postcommand=lambda: self._fill_programs(progs))
        self._fill_programs(progs)
        bar.add_cascade(label="Programs", menu=progs)

        speed = tk.Menu(bar, tearoff=0)
        for pct in SPEEDS:
            speed.add_radiobutton(label="%d%%" % pct + ("  (full speed)" if pct == 100 else ""),
                                  variable=self.speed_var, value=pct,
                                  command=lambda p=pct: self.set_speed(p))
        bar.add_cascade(label="Speed", menu=speed)

        view = tk.Menu(bar, tearoff=0)
        view.add_checkbutton(label="Editor panel", accelerator=MOD_NAME + "+E",
                             variable=self.editor_var, command=self.toggle_editor)
        view.add_checkbutton(label="Shell panel", accelerator=MOD_NAME + "+L",
                             variable=self.shell_var, command=self.toggle_shell)
        view.add_checkbutton(label="Screen panel", accelerator=MOD_NAME + "+B",
                             variable=self.big_var, command=self.toggle_big)
        zoom = tk.Menu(view, tearoff=0, postcommand=lambda: self._enable_zooms(zoom))
        for z in BIG_ZOOMS:
            zoom.add_radiobutton(label="%d\u00d7  (%d \u00d7 %d)" % (z, 384 * z, 192 * z),
                                 variable=self.big_zoom, value=z,
                                 command=lambda z=z: self.set_big_zoom(z))
        view.add_cascade(label="Screen panel zoom", menu=zoom)
        view.add_separator()
        size = tk.Menu(view, tearoff=0)
        size.add_radiobutton(label="Fit to screen", variable=self.size_var, value="fit",
                             command=lambda: self.set_scale(0))
        for pct in SIZES:
            size.add_radiobutton(label="%d%%" % pct, variable=self.size_var, value=str(pct),
                                 command=lambda p=pct: self.set_scale(p / 100))
        size.configure(postcommand=lambda: self._enable_sizes(size))
        view.add_cascade(label="Calculator size", menu=size)
        view.add_command(label="Bigger", accelerator=MOD_NAME + "++", command=lambda: self.step_scale(1))
        view.add_command(label="Smaller", accelerator=MOD_NAME + "+-", command=lambda: self.step_scale(-1))
        view.add_separator()
        model = tk.Menu(view, tearoff=0)
        for mid, lbl in (("cg100", "GRAPH MATH+ (CG100)"), ("cg50", "fx-CG50")):
            model.add_radiobutton(label=lbl, variable=self.model_var, value=mid,
                                  command=lambda m=mid: self.set_model(m))
        view.add_cascade(label="Calculator model", menu=model)
        bar.add_cascade(label="View", menu=view)
        self.root.config(menu=bar)
        self.root.bind_all("<%s-n>" % MOD, lambda e: self.new_program())
        self.root.bind_all("<%s-o>" % MOD, lambda e: self.open_dialog())
        self.root.bind_all("<%s-s>" % MOD, lambda e: self.save_file())
        self.root.bind_all("<%s-S>" % MOD, lambda e: self.save_screenshot())
        self.root.bind_all("<%s-r>" % MOD, lambda e: self.run_key())
        self.root.bind_all("<%s-d>" % MOD, lambda e: self.debug_key())
        self.root.bind_all("<%s-period>" % MOD, lambda e: self.stop())
        for key in ("plus", "equal", "KP_Add"):
            self.root.bind_all("<%s-%s>" % (MOD, key), lambda e: self.step_scale(1))
        for key in ("minus", "KP_Subtract"):
            self.root.bind_all("<%s-%s>" % (MOD, key), lambda e: self.step_scale(-1))
        self.root.bind_all("<%s-b>" % MOD, lambda e: self.toggle_big(flip=True))
        self.root.bind_all("<%s-e>" % MOD, lambda e: self.toggle_editor(flip=True))
        self.root.bind_all("<%s-l>" % MOD, lambda e: self.toggle_shell(flip=True))

    def _fill_programs(self, progs):
        """(Re)build the Programs menu from storage/, which the editor can change."""
        progs.delete(0, tk.END)
        groups = storage_programs()
        for group, folders in groups.items():
            menu = progs
            if group:
                menu = tk.Menu(progs, tearoff=0)
                progs.add_cascade(label=group, menu=menu)
            for folder in folders:
                menu.add_command(label=os.path.basename(folder),
                                 command=lambda d=folder: self.select_program(*find_program(d)))
        if not groups:
            progs.add_command(label="(storage/ is empty)", state=tk.DISABLED)

    def _build_body(self):
        s = self.scale
        calc = tk.Frame(self.root, bg=BG)
        calc.pack(side=tk.LEFT, fill=tk.Y)
        width, height = skin.view_size(s)
        face = tk.Canvas(calc, width=width, height=height, bg=BG, highlightthickness=0)
        face.pack()
        self._build_toolbar(calc)
        self._body = ImageTk.PhotoImage(skin.render_body(s))
        self.body_item = face.create_image(0, 0, anchor="nw", image=self._body)
        lx, ly = skin.to_view(skin.LCD[0], skin.LCD[1])
        self.lcd_item = face.create_image(round(lx * s), round(ly * s), anchor="nw")
        self.press_item = face.create_image(0, 0, anchor="nw", state="hidden")
        face.bind("<ButtonPress-1>", self._mouse_down)
        face.bind("<ButtonRelease-1>", lambda e: self.release())
        self.top = face
        self.calc_width = width

        # The right-hand column holds the editor above the Shell; _apply_panels() shows
        # whichever are switched on and shares the height between them.
        self.right = tk.Frame(self.root, bg=BODY)
        self.right.columnconfigure(0, weight=1)
        self.right.grid_propagate(False)   # _apply_panels() sizes the column
        # The magnified screen: a canvas with a thin frame, above the Editor and Shell.
        self.screen_frame = tk.Frame(self.right, bg="#c8cbd2")
        self.big_canvas = tk.Canvas(self.screen_frame, bg="#000000", highlightthickness=0)
        self.big_canvas.pack(padx=1, pady=1)
        self.big_item = self.big_canvas.create_image(0, 0, anchor="nw")
        self.editor = editor.Editor(self.right, STORAGE, self.linter, on_run=self.run_editor,
                                    debug_cbs={"debug": self.debug_editor,
                                               "continue": lambda: self.debug_cmd("c"),
                                               "step": lambda: self.debug_cmd("s"),
                                               "next": lambda: self.debug_cmd("n"),
                                               "out": lambda: self.debug_cmd("o"),
                                               "stop": self.stop,
                                               "eval": self.debug_eval,
                                               "frame": self.debug_frame,
                                               "watch": self.debug_watch,
                                               "breakpoints": self.debug_breakpoints_changed},
                                    bg=BODY, mono=MONO, mod=MOD)
        shell = self.shell = tk.Frame(self.right, bg=BODY)
        tk.Label(shell, text="Shell", bg=BODY, fg="#555555", anchor="w",
                 font=("Helvetica", 12, "bold")).pack(fill=tk.X, pady=(0, 4))
        self.console = tk.Text(shell, height=7, width=46, bg="#ffffff", fg="#111111",
                               font=(MONO, 11), state=tk.DISABLED, wrap=tk.CHAR,
                               relief=tk.FLAT, highlightthickness=1,
                               highlightbackground="#c8cbd2")
        self.console.pack(fill=tk.BOTH, expand=True)
        row = tk.Frame(shell, bg=BODY)
        row.pack(fill=tk.X, pady=(6, 0))
        self.prompt = tk.Label(row, text="input()", bg=BODY, fg="#888888", font=(MONO, 11))
        self.prompt.pack(side=tk.LEFT)
        # A ttk entry: macOS dark mode paints a plain tk.Entry black whatever its bg. The editor
        # (built just before) has switched ttk to the clam theme, whose colours can be set.
        style = ttk.Style(self.root)
        style.configure("Shell.TEntry", fieldbackground="#ffffff", foreground="#111111",
                        bordercolor="#c8cbd2", lightcolor="#c8cbd2", darkcolor="#c8cbd2",
                        insertcolor="#111111", padding=3)
        style.map("Shell.TEntry", fieldbackground=[("disabled", "#f4f4f6")],
                  foreground=[("disabled", "#888888")], bordercolor=[("focus", "#1f4fb4")])
        self.entry = ttk.Entry(row, font=(MONO, 12), style="Shell.TEntry", state=tk.DISABLED)
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 0))
        self.entry.bind("<Return>", self._submit_input)

    def toggle_shell(self, flip=False):
        """View > Shell panel. The user's choice sticks for the rest of the
        run: output no longer reopens a panel they closed (input() still does)."""
        if flip:
            self.shell_var.set(not self.shell_var.get())
        self.shell_user_hid = not self.shell_var.get()
        self._apply_shell()

    def show_shell(self, force=False):
        """Open the panel for new output, an input() prompt or an error."""
        if self.shell_var.get() or (self.shell_user_hid and not force):
            return
        self.shell_var.set(True)
        self.shell_user_hid = False
        self._apply_shell()

    def _build_toolbar(self, parent):
        """Two buttons under the calculator that show or hide the Editor and Shell panels."""
        bar = tk.Frame(parent, bg=BG, height=TOOLBAR_H)
        bar.pack(fill=tk.X, side=tk.BOTTOM)
        bar.pack_propagate(False)
        bar.columnconfigure((0, 1, 2), weight=1, uniform="tb")
        bar.rowconfigure(0, weight=1)
        self._icons = {}
        self._toolbar = {}
        for col, (kind, label, var, flip) in enumerate((
                ("editor", "Editor", self.editor_var, self.toggle_editor),
                ("shell", "Shell", self.shell_var, self.toggle_shell),
                ("screen", "Screen", self.big_var, self.toggle_big))):
            for on, color in ((False, TOOLBAR_FG), (True, TOOLBAR_ON)):
                self._icons[kind, on] = ImageTk.PhotoImage(toolbar_icon(kind, color))
            b = tk.Label(bar, text=" " + label, image=self._icons[kind, False], compound=tk.LEFT,
                         font=("Helvetica", 12), cursor="hand2", bd=0, padx=4)
            b.grid(row=0, column=col, sticky="nsew", padx=(10 if col == 0 else 4, 10 if col == 2 else 4),
                   pady=6)
            b.bind("<ButtonPress-1>", lambda e, f=flip: f(flip=True))
            self._toolbar[kind] = b
            var.trace_add("write", lambda *a: self._sync_toolbar())
        self._sync_toolbar()

    def _sync_toolbar(self):
        """Show each button pressed while its panel is open, also when a menu or key changed it."""
        for kind, var in (("editor", self.editor_var), ("shell", self.shell_var),
                          ("screen", self.big_var)):
            on = var.get()
            self._toolbar[kind].configure(image=self._icons[kind, on],
                                          bg="#dbe5fb" if on else "#e4e5e9",
                                          fg=TOOLBAR_ON if on else TOOLBAR_FG)

    def _max_scale(self):
        """Biggest size whose window still fits this display (height and width)."""
        view_w, view_h = skin.VIEW[2] - skin.VIEW[0], skin.VIEW[3] - skin.VIEW[1]
        by_height = (self.root.winfo_screenheight() - WINDOW_MARGIN - TOOLBAR_H) / view_h
        panel = self._panel_width(self.big_zoom.get()) if self.big_var.get() else 0
        by_width = (self.root.winfo_screenwidth() - 40 - panel) / view_w
        return max(0.3, min(by_height, by_width))

    def toggle_big(self, flip=False):
        """View > Screen panel: the 384 x 192 drawing alone, magnified by a whole number so
        every calculator pixel is a crisp square, above the Editor and Shell."""
        if flip:
            self.big_var.set(not self.big_var.get())
        if self.big_var.get():
            if self.big_zoom.get() == 0:
                self.big_zoom.set(self._default_zoom())
            self.set_big_zoom(self.big_zoom.get())
        else:
            self._apply_panels()

    def _zoom_fits(self, z, min_scale, reserve=150):
        """Does zoom z fit this display next to a calculator drawn at least min_scale big,
        and still leave `reserve` px of height for the Editor or Shell?"""
        view_w = skin.VIEW[2] - skin.VIEW[0]
        width_left = self.root.winfo_screenwidth() - 40 - self._panel_width(z)
        height_ok = LCD_H * z + 2 <= self.root.winfo_screenheight() - WINDOW_MARGIN - 24 - reserve
        return height_ok and width_left >= min_scale * view_w

    @staticmethod
    def _panel_width(z):
        return LCD_W * z + 2 + 12      # the picture, its frame and the gap to the calculator

    def _default_zoom(self):
        """The biggest zoom that leaves the calculator at 70 % or more and, with the Editor
        open, 400 px of height to work in; at least 2x. View > Screen panel zoom can go further."""
        reserve = 400 if self.editor_var.get() else 150
        return max([z for z in BIG_ZOOMS if self._zoom_fits(z, 0.7, reserve)] or [BIG_ZOOMS[0]])

    def set_big_zoom(self, z):
        """Show the panel at zoom z, making the calculator smaller if it must give way."""
        z = max([x for x in BIG_ZOOMS if x <= z and self._zoom_fits(x, 0.5)] or [BIG_ZOOMS[0]])
        self.big_zoom.set(z)
        self.big_var.set(True)
        self.big_canvas.configure(width=LCD_W * z, height=LCD_H * z)
        self._render_big()
        self.set_scale(min(self.scale, self._max_scale()))   # shrinks the calculator if needed
        self._apply_panels()

    def _enable_zooms(self, menu):
        """Grey out the zooms that do not fit this display."""
        for i, z in enumerate(BIG_ZOOMS):
            menu.entryconfigure(i, state=tk.NORMAL if self._zoom_fits(z, 0.5) else tk.DISABLED)

    def _render_big(self):
        z = self.big_zoom.get()
        if not self.big_var.get() or z == 0:
            return
        self._big_photo = ImageTk.PhotoImage(self.front.resize((LCD_W * z, LCD_H * z), Image.NEAREST))
        self.big_canvas.itemconfigure(self.big_item, image=self._big_photo)

    def _fit_scale(self):
        """The default size: as big as fits the screen, but no more than 125%."""
        return max(0.3, min(1.25, self._max_scale()))

    def _enable_sizes(self, menu):
        """Grey out the sizes that are bigger than the display."""
        limit = self._max_scale() + 1e-6
        for i, pct in enumerate(SIZES, start=1):       # entry 0 is "Fit to screen"
            menu.entryconfigure(i, state=tk.NORMAL if pct / 100 <= limit else tk.DISABLED)

    @staticmethod
    def _size_key(scale):
        pct = round(scale * 100)
        return str(pct) if pct in SIZES else "fit"

    def set_scale(self, scale):
        """View > Screen size: redraw the calculator at another size (0 = fit the screen)."""
        fit = scale <= 0
        scale = self._fit_scale() if fit else max(0.3, min(self._max_scale(), scale))
        self.size_var.set("fit" if fit else self._size_key(scale))
        if abs(scale - self.scale) < 1e-6:
            return
        self.scale = scale
        self._sprites.clear()
        self.release()
        width, height = skin.view_size(scale)
        self.top.configure(width=width, height=height)
        self._body = ImageTk.PhotoImage(skin.render_body(scale))
        self.top.itemconfigure(self.body_item, image=self._body)
        lx, ly = skin.to_view(skin.LCD[0], skin.LCD[1])
        self.top.coords(self.lcd_item, round(lx * scale), round(ly * scale))
        self.calc_width = width
        self.refresh_lcd()
        self._apply_panels()

    def set_model(self, name):
        """View > Calculator model: swap the skin (CG100 procedural, CG50 image). The LCD,
        the keyboard and every panel carry over; the CG50's keys are played from the computer
        keyboard (it has no mouse hit-boxes yet)."""
        if name == skin.model():
            return
        skin.set_model(name)
        self.model_var.set(skin.model())
        self._sprites.clear()
        self.release()
        self.scale = max(0.3, min(self._max_scale(), self.scale))
        self.size_var.set(self._size_key(self.scale))
        width, height = skin.view_size(self.scale)
        self.top.configure(width=width, height=height)
        self._body = ImageTk.PhotoImage(skin.render_body(self.scale))
        self.top.itemconfigure(self.body_item, image=self._body)
        lx, ly = skin.to_view(skin.LCD[0], skin.LCD[1])
        self.top.coords(self.lcd_item, round(lx * self.scale), round(ly * self.scale))
        self.calc_width = width
        self.refresh_lcd()
        self._apply_panels()

    def step_scale(self, direction):
        """Next larger (+1) or smaller (-1) entry of the size list."""
        steps = [p / 100 for p in SIZES if p / 100 <= self._max_scale() + 1e-6] or [self._max_scale()]
        if direction > 0:
            bigger = [p for p in steps if p > self.scale + 1e-6]
            if bigger:
                self.set_scale(bigger[0])
        else:
            smaller = [p for p in steps if p < self.scale - 1e-6]
            self.set_scale(smaller[-1] if smaller else steps[0])

    def toggle_editor(self, flip=False):
        """View > Editor panel. Hiding it keeps the open file, but asks about unsaved changes."""
        if flip:
            self.editor_var.set(not self.editor_var.get())
        if not self.editor_var.get() and not self.editor.can_close():
            self.editor_var.set(True)
            return
        self._apply_panels()
        if self.editor_var.get():
            self.editor.refresh_tree()

    def _apply_panels(self):
        show_editor, show_shell = self.editor_var.get(), self.shell_var.get()
        show_screen = self.big_var.get() and self.big_zoom.get() > 0
        for w in (self.screen_frame, self.editor, self.shell):
            w.grid_remove()
        below = show_editor or show_shell
        if show_screen:
            self.screen_frame.grid(row=0, column=0, pady=(0, 8 if below else 0))
        if show_editor:
            self.editor.grid(row=1, column=0, sticky="nsew", pady=(0, 8 if show_shell else 0))
        if show_shell:
            self.shell.grid(row=2, column=0, sticky="nsew")
        self.right.rowconfigure(0, weight=0)
        self.right.rowconfigure(1, weight=3 if show_editor else 0)
        self.right.rowconfigure(2, weight=1 if show_shell else 0)
        # The column has a fixed size: as tall as the calculator, or taller when the screen
        # needs it, but never more than the display allows.
        width = max(740 if show_editor else 0, 420 if show_shell else 0,
                    LCD_W * self.big_zoom.get() + 2 if show_screen else 0)
        wanted = ((LCD_H * self.big_zoom.get() + 2 + (8 if below else 0)) if show_screen else 0) \
            + (250 if show_editor else 0) + (8 if show_editor and show_shell else 0) \
            + (150 if show_shell else 0)
        calc_h = skin.view_size(self.scale)[1] + TOOLBAR_H - 24
        limit = self.root.winfo_screenheight() - WINDOW_MARGIN - 24
        self.right.configure(width=width, height=max(calc_h, min(wanted, limit)))
        if show_screen or below:
            self.right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 12), pady=12)
        else:
            self.right.pack_forget()
        self.root.minsize(self.calc_width + (width + 12 if show_screen or below else 0), 600)
        self.root.geometry("")         # refit the window to its contents

    def _apply_shell(self):
        self._apply_panels()

    def _mouse_down(self, event):
        self.top.focus_set()           # the Mac keyboard now plays the calculator, not the editor
        x, y = skin.from_view(event.x, event.y, self.scale)
        code = skin.key_at(x, y)
        if code is not None:
            self.press(code)

    def _show_pressed(self, code):
        """Draw key `code` pushed in, on top of the body."""
        if code not in self._sprites:
            img, (ox, oy) = skin.key_sprite(code, self.scale)
            self._sprites[code] = (ImageTk.PhotoImage(img), ox, oy)
        photo, ox, oy = self._sprites[code]
        px, py = skin.to_view(ox, oy)
        self.top.coords(self.press_item, round(px * self.scale), round(py * self.scale))
        self.top.itemconfigure(self.press_item, image=photo, state="normal")

    def _hide_pressed(self):
        self.top.itemconfigure(self.press_item, state="hidden")

    # ---- keys and input ------------------------------------------------

    def _in_editor(self, widget):
        """True for the editor panel and everything in it: typing there is not calculator input."""
        name, panel = str(widget), str(self.editor)
        return name == panel or name.startswith(panel + ".")

    def _on_keyboard(self, event):
        if event.widget is self.entry or self._in_editor(event.widget):
            return None
        if event.state & MOD_MASK:      # Command/Ctrl held: leave it to the menu shortcuts
            return None
        code = KEYSYMS.get(event.keysym)
        if code is None and event.char:
            code = KEYBOARD.get(event.char)
        if code is not None:
            if code != self.held:      # ignore the keyboard's auto-repeat
                self.press(code)
            return "break"
        return None

    def _on_keyboard_up(self, event):
        if event.widget is not self.entry and not self._in_editor(event.widget):
            self.release()

    def press(self, code):
        if code in skin.KEY_BY_CODE:
            self._show_pressed(code)
        if code == AC:
            self.ac()
        elif code != ON:
            self.held = self.tap = code

    def release(self):
        self.held = None
        self._hide_pressed()

    def next_key(self):
        """What getkey() returns now: the held key, else an unseen press, else 0
        (sent as 0, returned to the program as None)."""
        if self.held is not None:
            self.tap = None
            return self.held
        key, self.tap = self.tap, None
        return key or 0

    def _submit_input(self, _event=None):
        if not self.waiting_input or not self.proc:
            return "break"
        text = self.entry.get()
        self.entry.delete(0, tk.END)
        self.write_console(text + "\n")
        self.waiting_input = False
        self.entry.configure(state=tk.DISABLED)
        self.prompt.configure(fg="#888888")
        self.reply(text)
        self.root.focus_set()
        return "break"

    # ---- program process ------------------------------------------------

    def open_dialog(self):
        path = filedialog.askopenfilename(
            initialdir=STORAGE if os.path.isdir(STORAGE) else ROOT,
            filetypes=[("Python", "*.py")])
        if path:
            self.select_program(*find_program(path))

    def select_program(self, main, folder):
        """Run a program picked from the Programs menu or a dialog. If the editor is
        showing, it switches to the program's file too, so what runs is what is shown."""
        if self.editor_var.get() and not self.editor.open_file(main):
            return          # cancelled at the editor's "unsaved changes" question
        self.run(main, folder)

    def restart(self):
        if self.program:
            self.run(*self.program)

    def run_key(self):
        """Cmd+R: run the program of the file in the editor, else the last program again."""
        if self.editor_var.get() and self.editor.python:
            self.run_editor()
        else:
            self.restart()

    def run_editor(self):
        """Save the editor's file and run its program."""
        if not self.editor.python or not self.editor.save():
            return
        self.run(*program_of(self.editor.path))
        self.top.focus_set()           # so the keyboard plays the program

    def debug_key(self):
        """Cmd+D: debug the editor's program (shows the editor panel if it is hidden)."""
        if not self.editor_var.get():
            self.editor_var.set(True)
            self._apply_panels()
        if self.editor.python:
            self.debug_editor()

    def save_file(self):
        if self.editor_var.get():
            self.editor.save()

    def new_program(self):
        if not self.editor_var.get():
            self.editor_var.set(True)
            self._apply_panels()
        self.editor.new_program()

    def show_error_in_editor(self):
        """After a run failed: open the file and line the traceback ends in, if it is in storage/."""
        if not self.editor_var.get():
            return
        text = self.console.get("1.0", tk.END)
        root = os.path.realpath(self.editor.storage)
        lines = [x for x in text.splitlines() if x.strip()]
        for path, line in reversed(re.findall(r'File "([^"]+)", line (\d+)', text)):
            real = os.path.realpath(path)
            if real.startswith(root + os.sep) and os.path.isfile(real):
                self.editor.show_runtime_error(real, int(line), lines[-1] if lines else "")
                return

    def run(self, main, folder, debug=False, instr_dir=None, init_line=None):
        self.stop(quiet=True)
        self.editor.clear_runtime_error()
        self.program = (main, folder)
        self.generation += 1
        self.paused = False
        self.held = self.tap = None
        self.debugging = debug
        self.debug_stopped = False
        self.debug_main = os.path.realpath(main) if debug else None
        self.back.paste(WHITE, (0, 0, LCD_W, LCD_H))
        self.front = self.back.copy()
        self.refresh_lcd()
        self.clear_console()
        self.shell_user_hid = False
        try:
            name = os.path.relpath(main, ROOT)
        except ValueError:           # a program on another drive (Windows)
            name = main
        self.root.title("GRAPH MATH+ emulator - %s" % name)
        self.set_status(("debugging %s" if debug else "running %s") % os.path.basename(main))
        firmware = firmware_modules(folder)
        if debug:
            # Instrumentation inflates the heap, so a debug run is not memory-faithful: give it
            # a large heap and leave the calculator-heap emulation to ordinary runs.
            cmd = [self.micropython, "-X", "heapsize=1024k",
                   BOOTSTRAP, RUNTIME, main, folder, "debug", firmware, instr_dir]
        else:
            heap = self.host_heap_override or host_heap(self.calc_heap_kb, firmware)
            cmd = [self.micropython, "-X", "heapsize=%s" % heap,
                   BOOTSTRAP, RUNTIME, main, folder, run_mode(main), firmware]
        try:
            self.proc = procctl.popen(cmd, cwd=folder)
        except OSError as exc:
            self.proc = None
            self.write_console("Cannot start MicroPython: %s\n" % exc)
            self.set_status("not running")
            return
        if debug:
            self.editor.start_debug()
            self.editor.set_debug_buttons(stopped=False)
            self.reply(init_line)        # breakpoints + run mode, read by _dbg.init()
        if main_guard(main) and not debug:
            self.write_console(
                "Note: this program starts under if __name__ == \"__main__\":. The calculator\n"
                "imports scripts, so __name__ is \"%s\" and that code does not run, here or\n"
                "on the calculator. Call main() at the end of the file instead.\n\n"
                % os.path.basename(main)[:-3])
        gen = self.generation
        threading.Thread(target=self._reader, args=(self.proc, gen), daemon=True).start()
        self._throttle_restart()

    # ---- debugger ------------------------------------------------------------

    def debug_editor(self):
        """Debug button: instrument the editor's program and run it under the debugger."""
        if not self.editor.python or not self.editor.save():
            return
        main, folder = program_of(self.editor.path)
        try:
            with open(main, encoding="utf-8", errors="replace") as f:
                source = f.read()
            instrumented, stop_lines = debugsource.instrument(source, main)
        except SyntaxError as exc:
            self.write_console("Cannot debug %s: %s\n" % (os.path.basename(main), exc))
            self.show_shell(force=True)
            return
        self.editor.set_stop_lines(main, stop_lines)
        instr_dir = self._debug_dir()
        name = os.path.basename(main)
        try:
            with open(os.path.join(instr_dir, name), "w", encoding="utf-8", newline="\n") as f:
                f.write(instrumented)
        except OSError as exc:
            self.write_console("Cannot prepare the debug run: %s\n" % exc)
            return
        bps = self.editor.breakpoints_for(main)
        mode = "run" if bps else "step"      # no breakpoints: stop at the first line
        init_line = " ".join([mode] + [str(n) for n in bps])
        self.run(main, folder, debug=True, instr_dir=instr_dir, init_line=init_line)
        self.top.focus_set()

    def _debug_dir(self):
        if self._instr_dir is None:
            import tempfile
            self._instr_dir = tempfile.mkdtemp(prefix="graphmath-debug-")
        else:
            for f in os.listdir(self._instr_dir):
                try:
                    os.remove(os.path.join(self._instr_dir, f))
                except OSError:
                    pass
        return self._instr_dir

    def debug_cmd(self, letter):
        """Continue / step / next / out: resume the parked program."""
        if not (self.debugging and self.debug_stopped):
            return
        self.debug_stopped = False
        self.editor.clear_debug_line()
        self.editor.set_debug_buttons(stopped=False)
        self.set_status("debugging (running)")
        self.reply(letter)

    def debug_eval(self, expr):
        if self.debugging and self.debug_stopped:
            self.reply("e " + expr)

    def debug_frame(self, index):
        """Select a stack frame: the hook resends that frame's variables and watch values."""
        if self.debugging and self.debug_stopped:
            self.reply("f %d" % index)

    def debug_watch(self, exprs):
        """Push the watch list to the hook, which evaluates it in the selected frame."""
        if self.debugging and self.debug_stopped:
            self.reply("w " + US.join(exprs))

    def debug_push_watches(self):
        exprs = list(self.editor.watches)
        if exprs:
            self.reply("w " + US.join(exprs))

    def debug_breakpoints_changed(self, path, lines):
        """A breakpoint was toggled. Only safe to send while parked: when the program runs
        free, stdin carries getkey/input answers. A toggle made while running is re-synced at
        the next stop (see the "D" handler)."""
        if self.debug_stopped and path == self.debug_main:
            self.reply("b " + " ".join(str(n) for n in lines))

    def _end_debug_ui(self):
        if self.debugging or self.debug_stopped:
            self.debugging = False
            self.debug_stopped = False
            self.editor.end_debug()

    def _reader(self, proc, gen):
        for line in proc.stdout:
            self.events.put((gen, line))
        proc.wait()
        self.events.put((gen, None))

    def ac(self):
        """AC: on the calculator it raises KeyboardInterrupt in the script,
        which stops it unless the script catches it (some games use AC as a
        button that way)."""
        if self.proc and self.proc.poll() is None:
            procctl.interrupt(self.proc)
            if self.paused:            # a stopped process only sees the signal once resumed
                self._resume()

    # ---- speed throttle ------------------------------------------------

    def set_speed(self, percent):
        """Run the program at percent of full speed. The MicroPython process is
        paused and resumed in a THROTTLE_MS cycle, so it
        runs for percent of each cycle. That slows everything, including loops
        that never call show_screen() or getkey()."""
        self.speed = max(1, min(100, int(percent)))
        self.speed_var.set(self.speed)
        self._show_status()
        self._throttle_restart()

    def _suspend(self):
        self._control(procctl.suspend)

    def _resume(self):
        self._control(procctl.resume)

    def _control(self, action):
        proc = self.proc
        if proc and proc.poll() is None:
            try:
                action(proc)
            except OSError:
                pass

    def _throttle_restart(self):
        if self.throttle_job:
            self.root.after_cancel(self.throttle_job)
            self.throttle_job = None
        if self.paused:
            self._resume()
            self.paused = False
        if self.speed < 100 and self.proc:
            self._throttle_tick()

    def _throttle_tick(self):
        self.throttle_job = None
        if not self.proc or self.proc.poll() is not None:
            self.paused = False
            return
        run_ms = max(1, round(THROTTLE_MS * self.speed / 100))
        if self.paused:
            self._resume()
            self.paused = False
            delay = run_ms
        else:
            self._suspend()
            self.paused = True
            delay = max(1, THROTTLE_MS - run_ms)
        self.throttle_job = self.root.after(delay, self._throttle_tick)

    def stop(self, quiet=False):
        proc, self.proc = self.proc, None
        self.paused = False
        self._end_input()
        self._end_debug_ui()
        if proc and proc.poll() is None:
            proc.kill()
            if not quiet:
                self.write_console("\n[Stopped]\n")
                self.set_status("stopped")
                self.show()

    def reply(self, text):
        proc = self.proc
        if proc and proc.poll() is None:
            try:
                proc.stdin.write(text + "\n")
                proc.stdin.flush()
            except (BrokenPipeError, OSError):
                pass

    def _end_input(self):
        self.waiting_input = False
        self.entry.configure(state=tk.DISABLED)
        self.prompt.configure(fg="#888888")

    # ---- protocol ------------------------------------------------------

    def _pump(self):
        dirty = False
        for _ in range(4000):
            try:
                gen, line = self.events.get_nowait()
            except queue.Empty:
                break
            if gen != self.generation:
                continue
            if line is None:
                self._finished()
                continue
            if line.startswith("\x01"):
                dirty |= self._command(line[1:].rstrip("\n"))
            else:
                self.write_console(line)
        if dirty:
            self.refresh_lcd()
        self.root.after(2 if not self.events.empty() else 5, self._pump)

    def _command(self, cmd):
        op = cmd[:1]
        if op == "P":
            _, x, y, r, g, b = cmd.split(" ")
            self.back.putpixel((int(x), int(y)), rgb565(int(r), int(g), int(b)))
        elif op == "T":
            _, x, y, size, r, g, b, text = cmd.split(" ", 7)
            draw_text(self.draw, int(x), int(y), text, rgb565(int(r), int(g), int(b)),
                      self.fonts[size], size)
        elif op == "C":
            self.back.paste(WHITE, (0, 0, LCD_W, LCD_H))
        elif op == "S":
            self.front = self.back.copy()
            return True
        elif op == "G":
            _, x, y = cmd.split(" ")
            self.reply("%d %d %d" % self.back.getpixel((int(x), int(y))))
        elif op == "K":
            self.reply(str(self.next_key()))
        elif op == "I":
            self.write_console(cmd[1:])
            self.show_shell(force=True)
            self.waiting_input = True
            self.prompt.configure(fg="#1f4fb4")
            self.entry.configure(state=tk.NORMAL)
            self.entry.focus_set()
        elif op == "E":
            self.set_status("finished")
        elif op == "X":
            self.set_status("stopped with an error")
            self.show_error_in_editor()
            if "MemoryError" in self.console.get("end-8l", "end"):
                kb = getattr(self, "calc_heap_kb", None)
                if kb == CALC_HEAP_KB:
                    self.write_console(
                        "\n[The emulator gives programs %d KB of heap: about what the real\n"
                        " calculator measured (docs/heap.md). A MemoryError here means the\n"
                        " program likely runs out on the device too. Run with a larger --heap\n"
                        " to confirm that is the cause.]\n" % kb)
        elif op == "A":
            self.set_status("stopped with AC")
        elif op == "D":                    # debugger: stopped at a line
            _, line, depth = cmd.split(" ")
            self.debug_stopped = True
            self.editor.show_debug_line(self.debug_main, int(line))
            self.editor.set_debug_buttons(stopped=True)
            self.set_status("stopped at line %s" % line)
            # Re-sync breakpoints: any toggled while the program ran free arrive now.
            self.reply("b " + " ".join(str(n) for n in self.editor.breakpoints_for(self.debug_main)))
            self.debug_push_watches()        # re-evaluate the watch list at this stop
        elif op == "S":                    # debugger: the call stack (name, line per frame)
            fields = cmd[1:].split(US)[1:]
            frames = [(fields[i], int(fields[i + 1])) for i in range(0, len(fields) - 1, 2)]
            self.editor.set_debug_stack(frames)
        elif op == "L":                    # debugger: the selected frame's variables
            fields = cmd[1:].split(US)[1:]
            pairs = [(fields[i], fields[i + 1]) for i in range(0, len(fields) - 1, 2)]
            self.editor.set_debug_locals(pairs)
        elif op == "W":                    # debugger: the watch expressions' results
            fields = cmd[1:].split(US)[1:]
            values = [(fields[i], fields[i + 1]) for i in range(0, len(fields) - 1, 2)]
            self.editor.set_watch_values(values)
        elif op == "V":                    # debugger: the result of an eval
            rest = cmd[1:].strip()
            ok, _, value = rest.partition(" ")
            self.editor.show_eval_result(value if ok == "ok" else "error: " + value)
        return False

    def _finished(self):
        # The calculator also updates the drawing screen when a script ends.
        self.show()
        self._end_input()
        self._end_debug_ui()
        if self.proc and self.proc.returncode not in (0, None):
            self.write_console("\n[MicroPython exited with code %d]\n" % self.proc.returncode)
            self.set_status("crashed")
        elif self.status_text.startswith(("running", "debugging", "stopped at line")):
            self.set_status("finished")
        self.proc = None

    def show(self):
        self.front = self.back.copy()
        self.refresh_lcd()

    # ---- output ----------------------------------------------------------

    def refresh_lcd(self):
        img = skin.render_lcd(self.front, self.scale, self.status_text, self.speed)
        self._photo = ImageTk.PhotoImage(img)
        self.top.itemconfigure(self.lcd_item, image=self._photo)
        self._render_big()

    def set_status(self, text):
        self.status_text = text
        self.refresh_lcd()

    def _show_status(self):
        self.refresh_lcd()

    def write_console(self, text):
        if text.strip():
            self.show_shell()
        self.console.configure(state=tk.NORMAL)
        self.console.insert(tk.END, text)
        # The calculator's Shell keeps the last 200 lines.
        lines = int(self.console.index("end-1c").split(".")[0])
        if lines > 200:
            self.console.delete("1.0", "%d.0" % (lines - 199))
        self.console.see(tk.END)
        self.console.configure(state=tk.DISABLED)

    def clear_console(self):
        self.console.configure(state=tk.NORMAL)
        self.console.delete("1.0", tk.END)
        self.console.configure(state=tk.DISABLED)

    def save_screenshot(self):
        path = filedialog.asksaveasfilename(defaultextension=".png",
                                            filetypes=[("PNG", "*.png")])
        if path:
            self.front.save(path)

    def quit(self):
        if not self.editor.can_close():
            return
        self.stop(quiet=True)
        if self._instr_dir:
            import shutil
            shutil.rmtree(self._instr_dir, ignore_errors=True)
        self.root.destroy()


def main(argv=None):
    p = argparse.ArgumentParser(description="GRAPH MATH+ Python app emulator")
    p.add_argument("program", nargs="?",
                   help="program folder (e.g. storage/metrodash) or .py file")
    p.add_argument("--micropython", default=os.environ.get("GRAPHMATH_MICROPYTHON",
                                                           DEFAULT_MICROPYTHON),
                   help="MicroPython 1.9.4 binary (default: %(default)s)")
    p.add_argument("--heap", default="%dk" % CALC_HEAP_KB,
                   help="calculator heap to emulate (default: %(default)s, the least the "
                        "calculator is known to have; see docs/heap.md)")
    p.add_argument("--host-heap", metavar="SIZE",
                   help="pass this -X heapsize to MicroPython as is, instead of converting --heap")
    p.add_argument("--scale", type=float, default=0,
                   help="size of the calculator: 1.0 is the size of the product photo, 870 px "
                        "tall (default: fit the screen height)")
    p.add_argument("--speed", type=int, default=100, metavar="PERCENT",
                   help="run the program at this percent of full speed, 1-100 "
                        "(default: 100). Also in the Speed menu.")
    p.add_argument("--no-editor", action="store_true",
                   help="start with the editor panel hidden (View > Editor panel shows it)")
    args = p.parse_args(argv)

    if not os.access(args.micropython, os.X_OK):
        sys.exit("MicroPython not found at %s\nBuild it with: %s"
                 % (args.micropython, BUILD_HINT))
    program = find_program(args.program) if args.program else None

    if FROZEN:
        appdata.prepare_process()
    if WINDOWS:     # draw at the real pixel size instead of letting Windows stretch the window
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass
    root = tk.Tk()
    emu = Emulator(root, args.micropython, heap_kb(args.heap), args.host_heap,
                   args.scale, args.speed)
    if not args.no_editor:          # the editor is open by default
        emu.editor_var.set(True)
        emu._apply_panels()
    if program:
        if emu.editor_var.get():
            emu.editor.open_file(program[0])
        emu.run(*program)
    else:
        emu.write_console("Choose a program from the Programs menu, or File > Open.\n")
        emu.set_status("no program")
    root.mainloop()


if __name__ == "__main__":
    main()
