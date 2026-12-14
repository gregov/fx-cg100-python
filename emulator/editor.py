"""Editor panel of the GRAPH MATH+ emulator.

A file tree of storage/, a text editor for the files in it with Python colours, line
numbers and the linter's findings (lint.py), and Run / Save / New buttons. Everything
the panel reads or writes lies under the storage folder it is given.

graphmath.py puts the panel in its window and supplies what Run does.
"""

import bisect
import os
import re
import shutil
import subprocess
import sys
import time
import tkinter as tk
import tkinter.font as tkfont
from tkinter import filedialog, messagebox, simpledialog, ttk

import lint

TEXT_BG = "#ffffff"
TEXT_FG = "#1d1f23"
GUTTER_BG = "#f1f2f5"
GUTTER_FG = "#9aa0aa"
CURLINE_BG = "#f3f6fb"
SEL_BG = "#c9dcfa"
SEVERITY_COLOUR = {lint.ERROR: "#d62f2f", lint.WARNING: "#c98a00", lint.INFO: "#6b7a8c"}
RANK = {lint.ERROR: 0, lint.WARNING: 1, lint.INFO: 2}
SYNTAX_COLOURS = {
    "kw": "#9a2fb0", "builtin": "#0b6aa8", "string": "#2a7a3b", "comment": "#8a8f98",
    "number": "#b5541c", "defname": "#1b5fc1", "deco": "#b5541c",
}
KEYWORDS = frozenset(
    "and as assert async await break class continue def del elif else except finally for from "
    "global if import in is lambda nonlocal not or pass raise return try while with yield "
    "None True False".split())

TOKEN = re.compile(r'''
      (?P<comment>\#[^\n]*)
    | (?P<tstring>[rRbBuU]{0,2}(?:"""(?:[^\\]|\\.)*?(?:"""|\Z)|\'\'\'(?:[^\\]|\\.)*?(?:\'\'\'|\Z)))
    | (?P<string>[rRbBuU]{0,2}(?:"(?:[^"\\\n]|\\.)*(?:"|$)|'(?:[^'\\\n]|\\.)*(?:'|$)))
    | (?P<number>\b(?:0[xX][0-9a-fA-F]+|0[bB][01]+|0[oO][0-7]+|\d+\.?\d*(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?)j?)
    | ^[ \t]*(?P<deco>@[\w.]+)
    | (?P<name>[A-Za-z_]\w*)
''', re.X | re.M | re.S)

NEW_PROGRAM = '''from casioplot import *


def main():
    clear_screen()
    draw_string(8, 8, "%s", (0, 0, 0), "medium")
    show_screen()


main()
'''
FORBIDDEN = '\\/:*?"<>|'
IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")


class _Text(tk.Text):
    """A Text that tells its owner about changes: <<Change>> when the content changes,
    <<Cursor>> when the insertion point moves, <<Scroll>> when the view moves.

    The events are queued (when="tail"), not delivered synchronously (when="now").
    `edit undo`/`edit redo` replay their changes by calling this widget's own
    insert/delete/mark-set subcommands, which pass back through this proxy; delivering
    the notification synchronously would re-enter the widget in the middle of the undo
    and send its internal walk into an infinite loop (a double Ctrl+Z froze the editor).
    Queuing lets the undo finish first, then runs the handler on the settled buffer."""

    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        self._orig = self._w + "_orig"
        self.tk.call("rename", self._w, self._orig)
        self.tk.createcommand(self._w, self._proxy)

    def _proxy(self, *args):
        try:
            result = self.tk.call((self._orig,) + args)
        except tk.TclError:
            # `edit undo`/`edit redo` on an empty stack raises here. Tk's own
            # <<Undo>> binding wraps it in a Tcl `catch`, but across this Python
            # proxy command the error escapes that catch and crashes the app
            # (a second Ctrl+Z, with nothing left to undo, quit it). Swallow only
            # that case, as the binding meant to; let every other error through.
            if args[:2] in (("edit", "undo"), ("edit", "redo")):
                return ""
            raise
        what = args[0] if args else ""
        if what in ("insert", "delete", "replace"):
            self.event_generate("<<Change>>", when="tail")
        elif args[:3] == ("mark", "set", "insert"):
            self.event_generate("<<Cursor>>", when="tail")
        elif what in ("xview", "yview") and len(args) > 1:
            self.event_generate("<<Scroll>>", when="tail")
        return result


class _Tooltip:
    """A small label shown under a widget on hover, so icon-only buttons stay discoverable."""

    def __init__(self, widget, text):
        self.widget, self.text, self.tip, self.job = widget, text, None, None
        widget.bind("<Enter>", self._schedule, add="+")
        widget.bind("<Leave>", self._hide, add="+")
        widget.bind("<ButtonPress>", self._hide, add="+")

    def _schedule(self, _e=None):
        self._cancel()
        self.job = self.widget.after(450, self._show)

    def _show(self):
        if self.tip or not self.widget.winfo_ismapped():
            return
        x = self.widget.winfo_rootx() + 4
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 3
        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)
        self.tip.wm_geometry("+%d+%d" % (x, y))
        tk.Label(self.tip, text=self.text, bg="#2b2f36", fg="#ffffff",
                 font=("Helvetica", 10), padx=6, pady=2).pack()

    def _hide(self, _e=None):
        self._cancel()
        if self.tip:
            self.tip.destroy()
            self.tip = None

    def _cancel(self):
        if self.job:
            self.widget.after_cancel(self.job)
            self.job = None


class Editor(tk.Frame):
    def __init__(self, master, storage, linter, on_run=None, debug_cbs=None,
                 on_root_change=None, bg="#f4f4f6", mono="Menlo", mod="Command"):
        """`on_run()` is called by the Run button. `debug_cbs` is a dict of callbacks for the
        debugger (keys: debug, continue, step, next, out, stop, eval, frame, watch,
        breakpoints), supplied by graphmath.py. `on_root_change(path)` is called when the user
        picks a different root folder (so the host can remember it). `mono` is the monospace
        font family and `mod` the Tk name of the shortcut key (Command on macOS, Control
        elsewhere).

        The tree is browsed by LOGICAL path (symlinks left unresolved), so a folder may be
        rooted anywhere and symlinked subfolders expand in place."""
        super().__init__(master, bg=bg)
        self.bg = bg
        self.mod = mod
        self.default_root = os.path.abspath(storage)
        self.storage = self.default_root   # the current root; may be changed by the user
        self.linter = linter
        self.on_run = on_run
        self.on_root_change = on_root_change
        self.debug_cbs = debug_cbs or {}
        self.watches = []              # watch expressions, shown while a debug run is stopped
        self.debug_stack = []          # the stopped program's call stack: (name, line) per frame
        self.breakpoints = {}          # realpath -> set of line numbers
        self.stop_lines = None         # lines that carry a stop point in the current debug run
        self.debug_at = None           # (realpath, line) the debugger is stopped at, or None
        self.path = None               # file in the buffer
        self.crlf = False              # the file uses CR+LF newlines: keep them on save
        self.mtime = None              # its modification time when read or written
        self.indent = 4                # spaces per indent step, from the file
        self.problems = []
        self.runtime_problem = None    # the last run's error, until the next edit or run
        self.python = False
        self._lint_job = self._hl_job = self._gutter_job = None
        self._loading = False          # the buffer is being replaced, not edited
        self._tree_sig = None
        self._last_focus_check = 0.0
        self._builtins = None

        self.font = tkfont.Font(family=mono, size=12)
        self.small = tkfont.Font(family=mono, size=10)
        self.small_bold = tkfont.Font(family=mono, size=10, weight="bold")
        self._build()
        self._apply_files_pane()       # show the file panel; the debug pane stays hidden until a run
        self._update_root_button()
        self.refresh_tree(force=True)
        self._show_buffer_state()

    # ---- layout ---------------------------------------------------------

    def _build(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        bar = tk.Frame(self, bg=self.bg)
        bar.grid(row=0, column=0, sticky="ew", pady=(0, 4))
        self._tips = []
        # Icon toolbar, to save width. Each button carries a hover tooltip. The two side-panel
        # toggles use half-filled squares to hint which side they control (left files, right debug).
        self.files_shown = tk.BooleanVar(value=True)
        self.debug_shown = tk.BooleanVar(value=False)
        self.files_toggle = ttk.Checkbutton(bar, text="◧", width=3, style="Toolbutton",
                                             variable=self.files_shown, command=self._apply_files_pane)
        self.files_toggle.pack(side=tk.LEFT, padx=(0, 8))
        self._tip(self.files_toggle, "File panel")
        self.debug_toggle = ttk.Checkbutton(bar, text="◨", width=3, style="Toolbutton",
                                             variable=self.debug_shown, command=self._apply_debug_pane)
        self._tip(self.debug_toggle, "Debug panel")

        def tbutton(icon, tip, command, pad=(0, 0)):
            b = ttk.Button(bar, text=icon, width=3, command=command)
            b.pack(side=tk.LEFT, padx=pad)
            self._tip(b, tip)
            return b

        self.run_button = tbutton("▶", "Run", self._run_clicked)
        self.debug_button = tbutton("🐞", "Debug", self._debug_clicked, pad=(4, 0))
        tbutton("💾", "Save", self.save, pad=(4, 0))
        tbutton("＋", "New…", self._new_menu, pad=(12, 0))

        # Debugger controls (icons), hidden until a debug run starts: Continue, Step over,
        # Step into, Step out, Stop.
        self.debug_ctrls = tk.Frame(bar, bg=self.bg)
        self._dbg_buttons = {}
        for key, icon, tip in (("continue", "▶", "Continue"), ("next", "↷", "Step over"),
                               ("step", "↳", "Step into"), ("out", "↰", "Step out"),
                               ("stop", "■", "Stop")):
            b = ttk.Button(self.debug_ctrls, text=icon, width=3,
                           command=lambda k=key: self._debug_cmd(k))
            b.pack(side=tk.LEFT, padx=(0, 3))
            self._tip(b, tip)
            self._dbg_buttons[key] = b
        self.title_label = tk.Label(bar, bg=self.bg, fg="#333333", anchor="e", font=("Helvetica", 11, "bold"))
        self.title_label.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(8, 0))

        self.panes = panes = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        panes.grid(row=1, column=0, sticky="nsew")

        self.files_frame = left = tk.Frame(panes, bg=self.bg)
        style = ttk.Style(self)
        # The native macOS theme follows the system's dark mode and cannot be recoloured, which
        # left dark scrollbars and buttons beside the light editor. clam can be.
        style.theme_use("clam")
        style.configure("TScrollbar", background="#c9cdd5", troughcolor=GUTTER_BG, bordercolor=GUTTER_BG,
                        lightcolor="#c9cdd5", darkcolor="#c9cdd5", arrowcolor="#6b7280", relief="flat")
        style.map("TScrollbar", background=[("active", "#aab0bb"), ("pressed", "#9aa1ad")])
        style.configure("TButton", background="#e6e8ee", foreground=TEXT_FG, bordercolor="#c8cbd2",
                        lightcolor="#e6e8ee", darkcolor="#e6e8ee", focuscolor="#e6e8ee", padding=(8, 3))
        style.map("TButton", background=[("active", "#d9dce4"), ("pressed", "#cdd1da")],
                  foreground=[("disabled", "#a0a5af")])
        # The panel-collapse toggles: flat, and tinted when their panel is shown (selected).
        style.configure("Toolbutton", background="#e6e8ee", foreground=TEXT_FG, bordercolor="#c8cbd2",
                        lightcolor="#e6e8ee", darkcolor="#e6e8ee", focuscolor="#e6e8ee", padding=(8, 3), relief="flat")
        style.map("Toolbutton", background=[("selected", "#c9dcfa"), ("active", "#d9dce4")],
                  foreground=[("disabled", "#a0a5af")])
        style.configure("TEntry", fieldbackground=TEXT_BG, foreground=TEXT_FG, bordercolor="#c8cbd2")
        # Explicit colours: the system's dark mode would otherwise make these two lists dark
        # next to the light editor and Shell.
        for name, height in (("Files", 20), ("Problems", 18)):
            style.configure(name + ".Treeview", rowheight=height, font=("Helvetica", 11),
                            background=TEXT_BG, fieldbackground=TEXT_BG, foreground=TEXT_FG)
            style.map(name + ".Treeview", background=[("selected", SEL_BG)],
                      foreground=[("selected", TEXT_FG)])
        style.configure("Problems.Treeview.Heading", background=GUTTER_BG, foreground="#555555")
        # Root bar: which folder the file tree shows. Defaults to storage; the user can point
        # it at any folder and come back to the default.
        rootbar = tk.Frame(left, bg=self.bg)
        rootbar.pack(side=tk.TOP, fill=tk.X, pady=(0, 3))
        self.root_button = ttk.Button(rootbar, command=self._choose_root, style="Root.TButton")
        self.root_button.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.root_home = ttk.Button(rootbar, text="⌂", width=2, command=self._root_to_default)
        self.root_home.pack(side=tk.LEFT, padx=(3, 0))
        style.configure("Root.TButton", anchor="w", padding=(6, 3))

        self.tree = ttk.Treeview(left, show="tree", selectmode="browse", style="Files.Treeview", height=10)
        self.tree.column("#0", width=150, minwidth=100)
        tree_scroll = ttk.Scrollbar(left, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=tree_scroll.set)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.tree.tag_configure("other", foreground="#8a8f98")
        self.tree.bind("<ButtonRelease-1>", self._tree_click)
        self.tree.bind("<Return>", self._tree_open)
        self.tree.bind("<Button-2>", self._tree_menu)
        self.tree.bind("<Button-3>", self._tree_menu)
        self.tree.bind("<Control-Button-1>", self._tree_menu)

        self.center_frame = right = tk.Frame(panes, bg=self.bg)
        right.columnconfigure(0, weight=1)
        right.rowconfigure(1, weight=1)
        panes.add(right, weight=1)        # the editor stays; the side panes are added/removed

        # find bar (hidden until Cmd+F)
        self.find_bar = tk.Frame(right, bg=self.bg)
        self.find_var = tk.StringVar()
        self.find_entry = ttk.Entry(self.find_bar, textvariable=self.find_var, width=24)
        self.find_entry.pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(self.find_bar, text="Next", width=5, command=lambda: self.find_step(1)).pack(side=tk.LEFT)
        ttk.Button(self.find_bar, text="Prev", width=5, command=lambda: self.find_step(-1)).pack(side=tk.LEFT, padx=(2, 0))
        self.find_count = tk.Label(self.find_bar, bg=self.bg, fg="#666666", font=("Helvetica", 11))
        self.find_count.pack(side=tk.LEFT, padx=8)
        ttk.Button(self.find_bar, text="Done", width=5, command=self.hide_find).pack(side=tk.RIGHT)
        self.find_var.trace_add("write", lambda *_: self.find_update(jump=True))
        self.find_entry.bind("<Return>", lambda e: self.find_step(1) or "break")
        self.find_entry.bind("<Shift-Return>", lambda e: self.find_step(-1) or "break")
        self.find_entry.bind("<Escape>", lambda e: self.hide_find() or "break")

        body = tk.Frame(right, bg=TEXT_BG, highlightthickness=1, highlightbackground="#c8cbd2")
        body.grid(row=1, column=0, sticky="nsew")
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)
        self.gutter = tk.Canvas(body, width=52, bg=GUTTER_BG, highlightthickness=0)
        self.gutter.grid(row=0, column=0, sticky="ns")
        self.text = _Text(body, wrap=tk.NONE, undo=True, autoseparators=True, maxundo=-1,
                          font=self.font, bg=TEXT_BG, fg=TEXT_FG, insertbackground="#111111",
                          selectbackground=SEL_BG, selectforeground=TEXT_FG,
                          inactiveselectbackground=SEL_BG, relief=tk.FLAT, highlightthickness=0,
                          padx=6, pady=2, width=60, height=12, tabs=(self.font.measure("  "),),
                          exportselection=False)
        self.text.grid(row=0, column=1, sticky="nsew")
        key = "Cmd" if self.mod == "Command" else "Ctrl"
        self.hint = tk.Frame(body, bg=TEXT_BG)          # shown over the text area while no file is open
        tk.Label(self.hint, text="No file open", bg=TEXT_BG, fg="#6b7280",
                 font=("Helvetica", 14, "bold")).grid(row=0, column=0, columnspan=2, sticky="w")
        tk.Label(self.hint, text="Click a file in the list to edit it.", bg=TEXT_BG, fg="#8a8f98",
                 font=("Helvetica", 12)).grid(row=1, column=0, columnspan=2, sticky="w", pady=(6, 14))
        for row, (keys, what) in enumerate((("N", "new program"), ("R", "save and run the open file"),
                                            ("S", "save"), ("F", "find"), ("E", "hide this panel")), 2):
            tk.Label(self.hint, text="%s+%s" % (key, keys), bg=TEXT_BG, fg="#6b7280", anchor="w",
                     font=("Helvetica", 12, "bold")).grid(row=row, column=0, sticky="w", padx=(0, 16))
            tk.Label(self.hint, text=what, bg=TEXT_BG, fg="#8a8f98", anchor="w",
                     font=("Helvetica", 12)).grid(row=row, column=1, sticky="w")
        vbar = ttk.Scrollbar(body, orient=tk.VERTICAL, command=self.text.yview)
        hbar = ttk.Scrollbar(body, orient=tk.HORIZONTAL, command=self.text.xview)
        vbar.grid(row=0, column=2, sticky="ns")
        hbar.grid(row=1, column=0, columnspan=2, sticky="ew")
        self.text.configure(yscrollcommand=lambda a, b: (vbar.set(a, b), self._schedule_gutter()),
                            xscrollcommand=hbar.set)

        self.message = tk.Label(right, bg=self.bg, fg="#555555", anchor="w", justify=tk.LEFT,
                                font=("Helvetica", 11), wraplength=520)
        self.message.grid(row=2, column=0, sticky="ew", pady=(3, 0))

        plist = tk.Frame(right, bg=self.bg)
        plist.grid(row=3, column=0, sticky="ew", pady=(3, 0))
        self.plist = ttk.Treeview(plist, columns=("line", "message"), show="headings", height=4,
                                  selectmode="browse", style="Problems.Treeview")
        self.plist.heading("line", text="Line")
        self.plist.heading("message", text="Problems")
        self.plist.column("line", width=48, minwidth=40, stretch=False, anchor="e")
        self.plist.column("message", width=400, minwidth=100)
        pscroll = ttk.Scrollbar(plist, orient=tk.VERTICAL, command=self.plist.yview)
        self.plist.configure(yscrollcommand=pscroll.set)
        pscroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.plist.pack(side=tk.LEFT, fill=tk.X, expand=True)
        for sev, colour in SEVERITY_COLOUR.items():
            self.plist.tag_configure(sev, foreground=colour)
        self.plist.bind("<<TreeviewSelect>>", self._problem_selected)

        self.status = tk.Label(right, bg=self.bg, fg="#555555", anchor="w", font=("Helvetica", 11))
        self.status.grid(row=4, column=0, sticky="ew", pady=(3, 0))

        # Debug panel: a collapsible pane on the right with the call stack, variables, watch
        # and eval. Added to the PanedWindow only while a debug run is active.
        self.debug_frame = tk.Frame(panes, bg=self.bg)
        dbghead = tk.Frame(self.debug_frame, bg=self.bg)
        dbghead.pack(side=tk.TOP, fill=tk.X)
        tk.Label(dbghead, text="Debugger", bg=self.bg, fg="#333333", anchor="w",
                 font=("Helvetica", 11, "bold")).pack(side=tk.LEFT)
        ttk.Button(dbghead, text="⟩", width=2,
                   command=lambda: (self.debug_shown.set(False), self._apply_debug_pane())
                   ).pack(side=tk.RIGHT)
        self.debug_panel = tk.Frame(self.debug_frame, bg=self.bg)
        self.debug_panel.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=(4, 0))
        self.debug_panel.columnconfigure(0, weight=1)

        def heading(row, text, pady=(0, 0)):
            tk.Label(self.debug_panel, text=text, bg=self.bg, fg="#555555", anchor="w",
                     font=("Helvetica", 11, "bold")).grid(row=row, column=0, columnspan=2,
                                                           sticky="ew", pady=pady)

        heading(0, "Call stack")
        self.stack_view = ttk.Treeview(self.debug_panel, columns=("frame", "line"), show="headings",
                                       height=4, selectmode="browse", style="Problems.Treeview")
        self.stack_view.heading("frame", text="Frame")
        self.stack_view.heading("line", text="Line")
        self.stack_view.column("frame", width=150, minwidth=80)
        self.stack_view.column("line", width=44, minwidth=38, stretch=False, anchor="e")
        sscroll = ttk.Scrollbar(self.debug_panel, orient=tk.VERTICAL, command=self.stack_view.yview)
        self.stack_view.configure(yscrollcommand=sscroll.set)
        self.stack_view.grid(row=1, column=0, sticky="ew")
        sscroll.grid(row=1, column=1, sticky="ns")
        self.stack_view.bind("<<TreeviewSelect>>", self._stack_selected)

        heading(2, "Variables", pady=(6, 0))
        self.vars = ttk.Treeview(self.debug_panel, columns=("name", "value"), show="headings",
                                 height=5, selectmode="browse", style="Problems.Treeview")
        self.vars.heading("name", text="Variable")
        self.vars.heading("value", text="Value")
        self.vars.column("name", width=90, minwidth=50, stretch=False, anchor="w")
        self.vars.column("value", width=150, minwidth=80)
        vscroll = ttk.Scrollbar(self.debug_panel, orient=tk.VERTICAL, command=self.vars.yview)
        self.vars.configure(yscrollcommand=vscroll.set)
        self.vars.grid(row=3, column=0, sticky="ew")
        vscroll.grid(row=3, column=1, sticky="ns")

        watchhead = tk.Frame(self.debug_panel, bg=self.bg)
        watchhead.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        tk.Label(watchhead, text="Watch", bg=self.bg, fg="#555555", anchor="w",
                 font=("Helvetica", 11, "bold")).pack(side=tk.LEFT)
        self.watch_var = tk.StringVar()
        self.watch_entry = ttk.Entry(watchhead, textvariable=self.watch_var, font=self.small, width=18)
        self.watch_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(8, 4))
        self.watch_entry.bind("<Return>", lambda e: self._watch_add())
        ttk.Button(watchhead, text="＋", width=2, command=self._watch_add).pack(side=tk.LEFT)
        self.watch_view = ttk.Treeview(self.debug_panel, columns=("expr", "value"), show="headings",
                                       height=3, selectmode="browse", style="Problems.Treeview")
        self.watch_view.heading("expr", text="Expression")
        self.watch_view.heading("value", text="Value")
        self.watch_view.column("expr", width=90, minwidth=50, stretch=False, anchor="w")
        self.watch_view.column("value", width=150, minwidth=80)
        wscroll = ttk.Scrollbar(self.debug_panel, orient=tk.VERTICAL, command=self.watch_view.yview)
        self.watch_view.configure(yscrollcommand=wscroll.set)
        self.watch_view.grid(row=5, column=0, sticky="ew")
        wscroll.grid(row=5, column=1, sticky="ns")
        self.watch_view.bind("<BackSpace>", lambda e: self._watch_remove())
        self.watch_view.bind("<Delete>", lambda e: self._watch_remove())
        self.watch_view.tag_configure("err", foreground=SEVERITY_COLOUR[lint.ERROR])

        evalrow = tk.Frame(self.debug_panel, bg=self.bg)
        evalrow.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        tk.Label(evalrow, text="eval:", bg=self.bg, fg="#555555", font=("Helvetica", 11)).pack(side=tk.LEFT)
        self.eval_var = tk.StringVar()
        self.eval_entry = ttk.Entry(evalrow, textvariable=self.eval_var, font=self.small)
        self.eval_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(4, 4))
        self.eval_entry.bind("<Return>", lambda e: self._eval_submit())
        self.eval_result = tk.Label(self.debug_panel, bg=self.bg, fg="#333333", anchor="w",
                                    justify=tk.LEFT, font=self.small, wraplength=240)
        self.eval_result.grid(row=7, column=0, columnspan=2, sticky="ew")

        # tags, lowest priority first
        t = self.text
        t.tag_configure("curline", background=CURLINE_BG)
        for name, colour in SYNTAX_COLOURS.items():
            t.tag_configure(name, foreground=colour)
        t.tag_configure("runerr", background="#ffe3e3")
        t.tag_configure("debugline", background="#d6f0cf")
        for sev, colour in SEVERITY_COLOUR.items():
            t.tag_configure("lint_" + sev, underline=True, underlinefg=colour)
        t.tag_configure("find", background="#fff1a8")
        t.tag_configure("findcur", background="#ffc83d")
        t.tag_raise("sel")

        t.bind("<<Change>>", self._changed)
        t.bind("<<Cursor>>", self._cursor_moved)
        t.bind("<<Scroll>>", lambda e: self._schedule_gutter())
        t.bind("<Configure>", lambda e: self._schedule_gutter())
        t.bind("<Motion>", self._hover)
        t.bind("<Leave>", lambda e: self._cursor_moved())
        t.bind("<Return>", self._key_return)
        t.bind("<Tab>", self._key_tab)
        t.bind("<Shift-Tab>", self._key_backtab)
        t.bind("<ISO_Left_Tab>", self._key_backtab)
        t.bind("<BackSpace>", self._key_backspace)
        t.bind("<%s-slash>" % self.mod, self._toggle_comment)
        t.bind("<%s-f>" % self.mod, lambda e: self.show_find() or "break")
        self.gutter.bind("<Button-1>", self._gutter_click)
        t.bind("<FocusIn>", lambda e: self.check_external())

    # ---- state ----------------------------------------------------------

    @property
    def dirty(self):
        return bool(self.path) and bool(self.text.edit_modified())

    def inside(self, path):
        # Logical containment, so a file reached through a symlinked subfolder of the root
        # still counts as inside it (its real target may live elsewhere).
        p = os.path.abspath(path)
        return p == self.storage or p.startswith(self.storage + os.sep)

    def _show_buffer_state(self):
        if self.path:
            rel = os.path.relpath(self.path, self.storage)
            self.title_label.configure(text=rel + ("  ●" if self.dirty else ""))
        else:
            self.title_label.configure(text="No file open")
        self.run_button.state(["!disabled"] if self.python else ["disabled"])
        self.debug_button.state(["!disabled"] if self.python else ["disabled"])
        if self.path:                  # no file: the text area shows a hint and takes no typing
            self.hint.place_forget()
            self.text.configure(state=tk.NORMAL)
        else:
            self.text.configure(state=tk.DISABLED)
            self.hint.place(in_=self.text, relx=0.5, rely=0.42, anchor="center")
            self.hint.lift()
        self._update_status()

    def _update_status(self):
        if not self.path:
            self.status.configure(text="Click a file in the list to edit it.", fg="#555555")
            return
        t = self.text
        line, col = t.index("insert").split(".")
        n = self.line_count()
        parts = ["Ln %s, Col %d" % (line, int(col) + 1)]
        if self.python:
            parts.append("%d/%d lines" % (n, lint.MAX_LINES))
            e = sum(1 for p in self.problems if p.severity == lint.ERROR)
            w = sum(1 for p in self.problems if p.severity == lint.WARNING)
            parts.append("no problems" if not self.problems else
                         ", ".join(x for x in ("%d error%s" % (e, "" if e == 1 else "s") if e else "",
                                               "%d warning%s" % (w, "" if w == 1 else "s") if w else "") if x)
                         or "%d hint%s" % (len(self.problems), "" if len(self.problems) == 1 else "s"))
        parts.append("indent %d" % self.indent)
        if self.crlf:
            parts.append("CR+LF")
        worst = min((RANK[p.severity] for p in self.problems), default=3)
        colour = {0: "#b42323", 1: "#8a6100"}.get(worst, "#555555")
        self.status.configure(text="   ".join(parts), fg=colour)

    def line_count(self):
        src = self.text.get("1.0", "end-1c")
        return src.count("\n") + (0 if src.endswith("\n") or not src else 1)

    # ---- files ----------------------------------------------------------

    def open_file(self, path, line=None, col=0):
        """Show `path` in the editor. False if the user cancelled (unsaved changes in the
        file that is open); True otherwise, also when the file cannot be shown."""
        path = os.path.abspath(path)
        if not self.inside(path) or not os.path.isfile(path):
            self.message.configure(text="Only files in the storage folder can be edited here.", fg="#8a6100")
            return True
        if path == self.path:
            if line:
                self.goto(line, col)
            return True
        try:
            with open(path, "rb") as f:
                raw = f.read()
            source = raw.decode("utf-8")
        except UnicodeDecodeError:
            messagebox.showerror("Cannot open", "%s is not a UTF-8 text file." % os.path.basename(path),
                                 parent=self)
            return True
        except OSError as exc:
            messagebox.showerror("Cannot open", str(exc), parent=self)
            return True
        if not self.can_close():
            return False
        self.clear_runtime_error()
        self.path = path
        self.mtime = os.stat(path).st_mtime
        self.python = path.endswith(".py")
        self.crlf = raw.count(b"\r\n") * 2 > raw.count(b"\n")
        source = source.replace("\r\n", "\n")
        self.indent = self._detect_indent(source)
        self._loading = True
        self.text.configure(state=tk.NORMAL)
        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", source)
        self._loading = False
        self.text.edit_reset()
        self.text.edit_modified(False)
        self.text.mark_set("insert", "1.0")
        self.text.yview_moveto(0)
        self.text.xview_moveto(0)
        self._reveal(path)
        self._settle()
        if line:
            self.goto(line, col)
        return True

    def _detect_indent(self, source):
        votes = {}
        prev = None
        for text in source.split("\n"):
            if not text.strip():
                continue
            lead = len(text) - len(text.lstrip(" "))
            if prev is not None and prev[1] and lead > prev[0] and "\t" not in text[:lead]:
                votes[lead - prev[0]] = votes.get(lead - prev[0], 0) + 1
            prev = (lead, text.rstrip().endswith(":"))
        best = [k for k in sorted(votes, key=lambda k: -votes[k]) if k in (2, 3, 4, 8)]
        return best[0] if best else 4

    def save(self):
        """Write the buffer to its file. True if there is nothing to save or it was saved."""
        if not self.path:
            return True
        if not self.dirty:
            return True
        try:
            if os.path.getmtime(self.path) != self.mtime:
                if not messagebox.askyesno("File changed on disk",
                                           "%s was changed by another program since it was opened.\n\n"
                                           "Overwrite it with the editor's text?" % os.path.basename(self.path),
                                           parent=self):
                    return False
        except OSError:
            pass            # deleted meanwhile: saving recreates it
        text = self.text.get("1.0", "end-1c")
        if self.crlf:
            text = text.replace("\n", "\r\n")
        tmp = self.path + ".saving~"
        try:
            with open(tmp, "w", encoding="utf-8", newline="") as f:
                f.write(text)
            if os.path.exists(self.path):
                shutil.copymode(self.path, tmp)
            os.replace(tmp, self.path)
        except OSError as exc:
            try:
                os.remove(tmp)
            except OSError:
                pass
            messagebox.showerror("Cannot save", str(exc), parent=self)
            return False
        self.mtime = os.stat(self.path).st_mtime
        self.text.edit_modified(False)
        self._show_buffer_state()
        self.refresh_tree()
        return True

    def can_close(self):
        """True if the buffer holds no unsaved work, or the user saved or dropped it."""
        if not self.dirty:
            return True
        answer = messagebox.askyesnocancel(
            "Unsaved changes", "Save the changes to %s?" % os.path.basename(self.path), parent=self)
        if answer is None:
            return False
        return self.save() if answer else True

    def check_external(self):
        """When the app is activated: reload a file another program changed (if the buffer
        has no edits of its own) and refresh the list of files."""
        now = time.time()
        if now - self._last_focus_check < 0.5:
            return
        self._last_focus_check = now
        self.refresh_tree()
        if not self.path:
            return
        try:
            mtime = os.path.getmtime(self.path)
        except OSError:
            return
        if mtime != self.mtime and not self.dirty:
            line = int(self.text.index("insert").split(".")[0])
            path, self.path = self.path, None
            self.open_file(path, line)

    def close_file(self):
        self.path = None
        self.python = False
        self.problems = []
        self._loading = True
        self.text.configure(state=tk.NORMAL)
        self.text.delete("1.0", tk.END)
        self._loading = False
        self.text.edit_reset()
        self.text.edit_modified(False)
        self._settle()

    # ---- root folder ----------------------------------------------------

    def _choose_root(self):
        start = self.storage if os.path.isdir(self.storage) else self.default_root
        chosen = filedialog.askdirectory(title="Choose a folder to edit", initialdir=start, parent=self)
        if chosen:
            self.set_root(chosen)

    def _root_to_default(self):
        self.set_root(self.default_root)

    def set_root(self, path):
        """Point the file tree at `path` (its subfolders, symlinks included, expand in place)."""
        new = os.path.abspath(path)
        if not os.path.isdir(new) or new == self.storage:
            return
        self.storage = new
        self._tree_sig = None
        self.refresh_tree(force=True)
        self._update_root_button()
        if self.on_root_change:
            self.on_root_change(new)

    def _update_root_button(self):
        name = os.path.basename(self.storage) or self.storage
        self.root_button.configure(text="📁 " + name)
        at_default = self.storage == self.default_root
        self.root_home.state(["disabled"] if at_default else ["!disabled"])

    # ---- toolbar helpers ------------------------------------------------

    def _tip(self, widget, text):
        self._tips.append(_Tooltip(widget, text))

    def _new_menu(self):
        """The ＋ toolbar button: a small menu, since New program/file/folder share one icon."""
        menu = tk.Menu(self, tearoff=0)
        menu.add_command(label="New program…", command=self.new_program)
        menu.add_command(label="New file…", command=self.new_file)
        menu.add_command(label="New folder…", command=self.new_folder)
        menu.tk_popup(self.winfo_pointerx(), self.winfo_pointery())

    # ---- collapsible side panels ----------------------------------------

    def _apply_files_pane(self):
        """Show or hide the left file panel, following the Files toggle."""
        present = str(self.files_frame) in self.panes.panes()
        if self.files_shown.get() and not present:
            self.panes.insert(0, self.files_frame, weight=0)   # always the leftmost pane
        elif not self.files_shown.get() and present:
            self.panes.forget(self.files_frame)

    def _apply_debug_pane(self):
        """Show or hide the right debug panel, following the Debug toggle."""
        present = str(self.debug_frame) in self.panes.panes()
        if self.debug_shown.get() and not present:
            self.panes.add(self.debug_frame, weight=0)         # always the rightmost pane
        elif not self.debug_shown.get() and present:
            self.panes.forget(self.debug_frame)

    # ---- file tree ------------------------------------------------------

    def _scan(self):
        rows = []
        seen = set()                       # real paths of folders entered, to break symlink loops

        def walk(folder, depth):
            try:
                entries = sorted(os.scandir(folder), key=lambda e: (not e.is_dir(), e.name.lower()))
            except OSError:
                return
            for e in entries:
                if e.name.startswith(".") or e.name == "__pycache__":
                    continue
                isdir = e.is_dir()         # follows symlinks: a link to a folder reads as a folder
                rows.append((folder, e.path, e.name, isdir))
                if isdir and depth < 24:
                    real = os.path.realpath(e.path)
                    if real not in seen:
                        seen.add(real)
                        walk(e.path, depth + 1)
        seen.add(os.path.realpath(self.storage))
        walk(self.storage, 0)
        return rows

    def refresh_tree(self, force=False):
        rows = self._scan()
        sig = tuple((r[1], r[3]) for r in rows)
        if sig == self._tree_sig and not force:
            return
        self._tree_sig = sig
        opened = {i for i in self._all_items() if str(self.tree.item(i, "open")) in ("1", "True", "true")}
        selected = self.tree.selection()
        self.tree.delete(*self.tree.get_children())
        for parent, path, name, isdir in rows:
            self.tree.insert("" if parent == self.storage else parent, "end", iid=path, text=name,
                             open=path in opened, tags=() if isdir or name.endswith(".py") else ("other",))
        if selected and self.tree.exists(selected[0]):
            self.tree.selection_set(selected[0])
        if self.path:
            self._reveal(self.path, select=not selected)

    def _all_items(self, parent=""):
        for i in self.tree.get_children(parent):
            yield i
            yield from self._all_items(i)

    def _reveal(self, path, select=True):
        if not self.tree.exists(path):
            return
        parent = self.tree.parent(path)
        while parent:
            self.tree.item(parent, open=True)
            parent = self.tree.parent(parent)
        if select:
            self.tree.selection_set(path)
        self.tree.see(path)

    def _selected_path(self):
        sel = self.tree.selection()
        return sel[0] if sel else None

    def _target_folder(self):
        """Folder new things go into: the selected folder, or the selected file's folder."""
        sel = self._selected_path()
        if sel is None and self.path:
            sel = self.path
        if sel is None:
            return self.storage
        return sel if os.path.isdir(sel) else os.path.dirname(sel)

    def _tree_open(self, event=None):
        path = self._selected_path()
        if path and os.path.isfile(path):
            if not self.open_file(path):
                self._reveal(self.path)         # cancelled: selection goes back to the open file
            else:
                self.text.focus_set()
            return "break"
        return None

    def _tree_click(self, event):
        if event.state & 0x4:                   # Control-click is the context menu on macOS
            return None
        row = self.tree.identify_row(event.y)
        if row and self.tree.identify_region(event.x, event.y) in ("tree", "cell"):
            return self._tree_open()
        return None

    def _tree_menu(self, event):
        row = self.tree.identify_row(event.y)
        if row:
            self.tree.selection_set(row)
        path = self._selected_path()
        menu = tk.Menu(self, tearoff=0)
        menu.add_command(label="New program...", command=self.new_program)
        menu.add_command(label="New file...", command=self.new_file)
        menu.add_command(label="New folder...", command=self.new_folder)
        if path:
            menu.add_separator()
            menu.add_command(label="Rename...", command=self.rename)
            menu.add_command(label="Move to Trash", command=self.trash)
            menu.add_command(label="Show in Finder" if sys.platform == "darwin" else "Show in file manager",
                             command=lambda: self._reveal_in_file_manager(path))
        menu.tk_popup(event.x_root, event.y_root)
        return "break"

    @staticmethod
    def _reveal_in_file_manager(path):
        try:
            if sys.platform == "darwin":
                subprocess.run(["open", "-R", path])
            elif sys.platform == "win32":
                subprocess.run(["explorer", "/select,", os.path.normpath(path)])
            else:
                subprocess.run(["xdg-open", os.path.dirname(path)])
        except OSError:
            pass

    def _ask_name(self, title, prompt, initial=""):
        return simpledialog.askstring(title, prompt, initialvalue=initial, parent=self)

    def _check_name(self, name, python):
        """The reason `name` cannot be used, or None."""
        if not name or name in (".", ".."):
            return "The name is empty."
        if any(c in FORBIDDEN for c in name.replace(".", "")) or any(ord(c) > 126 or ord(c) < 32 for c in name):
            return 'Use ASCII letters and digits, without \\ / : * ? " < > |.'
        if name.startswith("."):
            return "A name may not start with a dot."
        if python:
            stem = name[:-3] if name.endswith(".py") else name
            if not IDENT.match(stem):
                return ("A program's name must be a Python identifier: letters, digits and _, "
                        "not starting with a digit. The calculator imports it.")
        return None

    def _create(self, path, content=""):
        if os.path.exists(path):
            messagebox.showerror("Already exists", "%s already exists." % os.path.basename(path), parent=self)
            return False
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(content)
        except OSError as exc:
            messagebox.showerror("Cannot create", str(exc), parent=self)
            return False
        return True

    def new_program(self):
        """A folder <name>/ with <name>.py in it, in storage."""
        base = self.storage
        name = self._ask_name("New program", "Program name (created in storage/):")
        if name is None:
            return
        name = name.strip()
        if name.endswith(".py"):
            name = name[:-3]
        problem = self._check_name(name, True)
        if problem:
            messagebox.showerror("New program", problem, parent=self)
            return
        path = os.path.join(base, name, name + ".py")
        if self._create(path, NEW_PROGRAM % name):
            self.refresh_tree(force=True)
            self.open_file(path)
            self.text.focus_set()

    def new_file(self):
        folder = self._target_folder()
        rel = os.path.relpath(folder, self.storage)
        name = self._ask_name("New file", "File name in %s/ (.py is added when there is no extension):"
                              % ("storage" if rel == "." else "storage/" + rel))
        if name is None:
            return
        name = name.strip()
        if "." not in name:
            name += ".py"
        problem = self._check_name(name, name.endswith(".py"))
        if problem:
            messagebox.showerror("New file", problem, parent=self)
            return
        path = os.path.join(folder, name)
        if self._create(path):
            self.refresh_tree(force=True)
            self.open_file(path)
            self.text.focus_set()

    def new_folder(self):
        folder = self._target_folder()
        name = self._ask_name("New folder", "Folder name:")
        if name is None:
            return
        name = name.strip()
        problem = self._check_name(name, False)
        if problem:
            messagebox.showerror("New folder", problem, parent=self)
            return
        path = os.path.join(folder, name)
        if os.path.exists(path):
            messagebox.showerror("Already exists", "%s already exists." % name, parent=self)
            return
        try:
            os.makedirs(path)
        except OSError as exc:
            messagebox.showerror("Cannot create", str(exc), parent=self)
            return
        self.refresh_tree(force=True)
        self._reveal(path)

    def _affects_buffer(self, path):
        return bool(self.path) and (self.path == path or self.path.startswith(path + os.sep))

    def rename(self):
        path = self._selected_path()
        if not path:
            return
        old = os.path.basename(path)
        name = self._ask_name("Rename", "New name:", old)
        if name is None or name.strip() == old:
            return
        name = name.strip()
        problem = self._check_name(name, name.endswith(".py"))
        if problem:
            messagebox.showerror("Rename", problem, parent=self)
            return
        new = os.path.join(os.path.dirname(path), name)
        if os.path.exists(new):
            messagebox.showerror("Already exists", "%s already exists." % name, parent=self)
            return
        reopen = None
        if self._affects_buffer(path):
            if not self.can_close():
                return
            reopen = new + self.path[len(path):]
            self.close_file()
        try:
            os.rename(path, new)
        except OSError as exc:
            messagebox.showerror("Cannot rename", str(exc), parent=self)
            return
        self.refresh_tree(force=True)
        if reopen:
            self.open_file(reopen)
        self._reveal(new)

    def trash(self):
        """Move the selected file or folder to the Trash (nothing here is deleted for good).
        Off macOS the Trash is storage/.trash/, which the editor and the Programs menu skip."""
        path = self._selected_path()
        if not path:
            return
        name = os.path.basename(path)
        kind = "folder and everything in it" if os.path.isdir(path) else "file"
        extra = "\n\nIts unsaved changes will be lost." if self.dirty and self._affects_buffer(path) else ""
        if not messagebox.askyesno("Move to Trash", "Move the %s %s to the Trash?%s" % (kind, name, extra),
                                   parent=self):
            return
        trash = os.path.expanduser("~/.Trash") if sys.platform == "darwin" else \
            os.path.join(self.storage, ".trash")
        dest = os.path.join(trash, name)
        if os.path.exists(dest):
            stem, ext = os.path.splitext(name)
            dest = os.path.join(trash, "%s %s%s" % (stem, time.strftime("%H.%M.%S"), ext))
        try:
            os.makedirs(trash, exist_ok=True)
            shutil.move(path, dest)
        except (OSError, shutil.Error) as exc:
            messagebox.showerror("Cannot move to Trash", str(exc), parent=self)
            return
        if self._affects_buffer(path):
            self.close_file()
        self.refresh_tree(force=True)

    # ---- running ----------------------------------------------------------

    def _run_clicked(self):
        if self.on_run:
            self.on_run()

    # ---- the buffer changed -------------------------------------------------

    def _settle(self):
        """Redo everything derived from the text: colours, lint, line numbers."""
        self._cancel_jobs()
        self.highlight()
        self.run_lint()
        self._show_buffer_state()
        self._cursor_moved()
        self._draw_gutter()

    def _cancel_jobs(self):
        for name in ("_lint_job", "_hl_job"):
            job = getattr(self, name)
            if job:
                self.after_cancel(job)
                setattr(self, name, None)

    def _changed(self, event=None):
        if self._loading:
            return
        if self.runtime_problem:
            self.clear_runtime_error()
        if self._hl_job is None:
            self._hl_job = self.after(60, self._do_highlight)
        if self._lint_job:
            self.after_cancel(self._lint_job)
        self._lint_job = self.after(450, self._do_lint)
        self._show_buffer_state()
        self._cursor_moved()
        self._schedule_gutter()

    def _do_highlight(self):
        self._hl_job = None
        self.highlight()

    def _do_lint(self):
        self._lint_job = None
        self.run_lint()

    def highlight(self):
        t = self.text
        for tag in SYNTAX_COLOURS:
            t.tag_remove(tag, "1.0", tk.END)
        if not self.python:
            return
        if self._builtins is None:
            self._builtins = frozenset(n for n in self.linter.builtin_names() if not n.startswith("_"))
        src = t.get("1.0", "end-1c")
        starts = [0] + [m.end() for m in re.finditer("\n", src)]

        def index(offset):
            line = bisect.bisect_right(starts, offset) - 1
            return "%d.%d" % (line + 1, offset - starts[line])

        ranges = {tag: [] for tag in SYNTAX_COLOURS}
        after_def = False
        for m in TOKEN.finditer(src):
            kind = m.lastgroup
            if kind == "name":
                word = m.group()
                if after_def:
                    tag = "defname"
                elif word in KEYWORDS:
                    tag = "kw"
                elif word in self._builtins:
                    tag = "builtin"
                else:
                    tag = None
                after_def = word in ("def", "class")
            else:
                after_def = False
                tag = "string" if kind == "tstring" else kind
            if tag:
                ranges[tag] += [index(m.start(kind)), index(m.end(kind))]
        for tag, pairs in ranges.items():
            if pairs:
                t.tag_add(tag, *pairs)

    def run_lint(self):
        if self.python:
            self.problems = self.linter.lint(self.text.get("1.0", "end-1c"), self.path)
        else:
            self.problems = []
        self._show_problems()

    def _all_problems(self):
        extra = [self.runtime_problem] if self.runtime_problem else []
        return extra + self.problems

    def _show_problems(self):
        t = self.text
        for sev in SEVERITY_COLOUR:
            t.tag_remove("lint_" + sev, "1.0", tk.END)
        t.tag_remove("runerr", "1.0", tk.END)
        self.plist.delete(*self.plist.get_children())
        for i, p in enumerate(self._all_problems()):
            line_end = int(t.index("%d.end" % p.line).split(".")[1])
            col, end = p.col, line_end if p.end is None else min(p.end, line_end)
            if p.code == "runtime":
                t.tag_add("runerr", "%d.0" % p.line, "%d.end" % p.line)
            elif end > col:
                t.tag_add("lint_" + p.severity, "%d.%d" % (p.line, col), "%d.%d" % (p.line, end))
            self.plist.insert("", "end", iid=str(i), values=(p.line, p.message), tags=(p.severity,))
        t.tag_raise("sel")
        self._update_status()
        self._cursor_moved()
        self._draw_gutter()

    def line_problems(self, line):
        return [p for p in self._all_problems() if p.line == line]

    def _cursor_moved(self, event=None, line=None):
        t = self.text
        if line is None:
            line = int(t.index("insert").split(".")[0])
        t.tag_remove("curline", "1.0", tk.END)
        if not t.tag_ranges("sel"):
            t.tag_add("curline", "insert linestart", "insert lineend+1c")
        here = self.line_problems(line)
        if here:
            worst = min(here, key=lambda p: RANK[p.severity])
            self.message.configure(text="\n".join(p.message for p in here[:3]), fg=SEVERITY_COLOUR[worst.severity])
        else:
            self.message.configure(text="")
        self._update_status()

    def _hover(self, event):
        line = int(self.text.index("@%d,%d" % (event.x, event.y)).split(".")[0])
        if self.line_problems(line):
            self._cursor_moved(line=line)

    def _problem_selected(self, event=None):
        sel = self.plist.selection()
        if not sel:
            return
        probs = self._all_problems()
        p = probs[int(sel[0])]
        self.goto(p.line, p.col, focus=False)

    def goto(self, line, col=0, focus=True):
        t = self.text
        line = max(1, min(line, int(t.index("end-1c").split(".")[0])))
        t.mark_set("insert", "%d.%d" % (line, col))
        t.tag_remove("sel", "1.0", tk.END)
        t.see("insert")
        self._schedule_gutter()
        if focus:
            t.focus_set()

    # ---- run errors ---------------------------------------------------------

    def show_runtime_error(self, path, line, message):
        """Mark `line` of `path` as where the last run failed (opening the file, unless that
        would discard unsaved work in another one)."""
        path = os.path.realpath(path)
        if path != self.path and (self.dirty or not self.open_file(path)):
            return
        if path != self.path:
            return
        self.runtime_problem = lint.Problem(line, 0, None, lint.ERROR, "runtime", "Run error: " + message)
        self._show_problems()
        self.goto(line, focus=False)

    def clear_runtime_error(self):
        if self.runtime_problem:
            self.runtime_problem = None
            if self.path:
                self._show_problems()

    # ---- debugger ------------------------------------------------------------

    def _debug_clicked(self):
        if self.debug_cbs.get("debug"):
            self.debug_cbs["debug"]()

    def _debug_cmd(self, key):
        if self.debug_cbs.get(key):
            self.debug_cbs[key]()

    def _eval_submit(self):
        expr = self.eval_var.get().strip()
        if expr and self.debug_cbs.get("eval"):
            self.debug_cbs["eval"](expr)

    def toggle_breakpoint(self, line):
        """Add or remove a breakpoint on `line` of the open file, snapping a line with no stop
        point to the next one that has one when the valid lines are known."""
        if not self.path:
            return
        if self.stop_lines and line not in self.stop_lines:
            later = [n for n in self.stop_lines if n >= line]
            if not later:
                return
            line = min(later)
        key = os.path.realpath(self.path)
        bps = self.breakpoints.setdefault(key, set())
        if line in bps:
            bps.discard(line)
        else:
            bps.add(line)
        self._draw_gutter()
        if self.debug_cbs.get("breakpoints"):
            self.debug_cbs["breakpoints"](key, sorted(bps))

    def breakpoints_for(self, path):
        return sorted(self.breakpoints.get(os.path.realpath(path), set()))

    def set_stop_lines(self, path, lines):
        """Record the lines that carry a stop point, so breakpoints snap to them, and drop any
        breakpoints that fell on a line without one."""
        self.stop_lines = set(lines)
        key = os.path.realpath(path)
        if key in self.breakpoints:
            self.breakpoints[key] = {n for n in self.breakpoints[key] if n in self.stop_lines}
        if self.path and os.path.realpath(self.path) == key:
            self._draw_gutter()

    def show_debug_line(self, path, line):
        """Mark the line the debugger has stopped at, opening its file if need be."""
        path = os.path.realpath(path)
        if self.path is None or os.path.realpath(self.path) != path:
            if not self.open_file(path):
                return
        self.text.tag_remove("debugline", "1.0", tk.END)
        self.text.tag_add("debugline", "%d.0" % line, "%d.0 lineend+1c" % line)
        self.debug_at = (path, line)
        self.goto(line, focus=False)
        self._draw_gutter()

    def clear_debug_line(self):
        self.debug_at = None
        self.text.tag_remove("debugline", "1.0", tk.END)
        self._draw_gutter()

    def set_debug_locals(self, pairs):
        self.vars.delete(*self.vars.get_children())
        for name, value in pairs:
            self.vars.insert("", tk.END, values=(name, value))

    def set_debug_stack(self, frames):
        """Fill the call-stack view. `frames` is (name, line) per frame, outermost first (as
        the hook sends it); the view shows the innermost frame at the top and selects it."""
        self.debug_stack = list(frames)
        self._stack_selecting = True
        self.stack_view.delete(*self.stack_view.get_children())
        for i in range(len(frames) - 1, -1, -1):        # innermost (most recent) at the top
            name, line = frames[i]
            self.stack_view.insert("", tk.END, iid=str(i), values=(name, line))
        inner = len(frames) - 1
        if inner >= 0:
            self.stack_view.selection_set(str(inner))
        self._stack_selecting = False

    def _stack_selected(self, event=None):
        if getattr(self, "_stack_selecting", False):
            return
        sel = self.stack_view.selection()
        if not sel:
            return
        idx = int(sel[0])
        if self.debug_cbs.get("frame"):
            self.debug_cbs["frame"](idx)             # ask the hook for that frame's variables
        if 0 <= idx < len(self.debug_stack):
            self.goto(self.debug_stack[idx][1], focus=False)

    # ---- watch ----------------------------------------------------------------

    def _watch_add(self):
        expr = self.watch_var.get().strip()
        if not expr or expr in self.watches:
            return
        self.watches.append(expr)
        self.watch_var.set("")
        self._refresh_watch_view()
        self._push_watches()

    def _watch_remove(self):
        sel = self.watch_view.selection()
        if not sel:
            return
        i = int(sel[0])
        if 0 <= i < len(self.watches):
            del self.watches[i]
            self._refresh_watch_view()
            self._push_watches()
        return "break"

    def _refresh_watch_view(self, values=None):
        """Redraw the watch rows. `values` is (ok|err, repr) per watch from the hook; without
        it the values show as pending."""
        self.watch_view.delete(*self.watch_view.get_children())
        for i, expr in enumerate(self.watches):
            if values and i < len(values):
                ok, text = values[i]
                tags = () if ok == "ok" else ("err",)
            else:
                text, tags = "…", ()
            self.watch_view.insert("", tk.END, iid=str(i), values=(expr, text), tags=tags)

    def set_watch_values(self, values):
        self._refresh_watch_view(values)

    def _push_watches(self):
        if self.debug_cbs.get("watch"):
            self.debug_cbs["watch"](list(self.watches))

    def show_eval_result(self, text):
        self.eval_result.configure(text=text)

    def start_debug(self):
        """Show the debugger controls and open the debug pane."""
        self.debug_ctrls.pack(side=tk.LEFT, padx=(12, 0))
        self.debug_toggle.pack(side=tk.LEFT, padx=(0, 8))   # let the user collapse/expand the pane
        self.debug_shown.set(True)
        self._apply_debug_pane()
        self.eval_result.configure(text="")
        self.set_debug_locals([])
        self.stack_view.delete(*self.stack_view.get_children())
        self._refresh_watch_view()               # keep the watch list; its values are pending

    def end_debug(self):
        """Hide the debugger UI and clear its marks."""
        self.clear_debug_line()
        self.debug_ctrls.pack_forget()
        self.debug_shown.set(False)
        self._apply_debug_pane()
        self.debug_toggle.pack_forget()
        self.debug_stack = []

    def set_debug_buttons(self, stopped):
        """Enable the step buttons only while stopped at a line; Stop is always available."""
        for key, b in self._dbg_buttons.items():
            if key == "stop":
                continue
            b.state(["!disabled"] if stopped else ["disabled"])

    # ---- line numbers ---------------------------------------------------------

    def _schedule_gutter(self):
        if self._gutter_job is None:
            self._gutter_job = self.after_idle(self._draw_gutter)

    def _draw_gutter(self):
        self._gutter_job = None
        c, t = self.gutter, self.text
        c.delete("all")
        if not self.path:
            return
        worst = {}
        for p in self._all_problems():
            if RANK[p.severity] < RANK.get(worst.get(p.line), 9):
                worst[p.line] = p.severity
        bps = self.breakpoints.get(os.path.realpath(self.path), set())
        stop_line = self.debug_at[1] if self.debug_at and self.debug_at[0] == os.path.realpath(self.path) else None
        index = t.index("@0,0")
        while True:
            info = t.dlineinfo(index)
            if info is None:
                break
            line = int(index.split(".")[0])
            y = info[1] + info[3] / 2
            if line in bps:                            # a breakpoint: a red dot in the click strip
                c.create_oval(3, y - 4, 11, y + 4, fill="#d62f2f", outline="")
            if line == stop_line:                      # the debugger's current line: a green arrow
                c.create_polygon(14, y - 5, 14, y + 5, 23, y, fill="#2f9e2f", outline="")
            # A lint/run problem tints the line number (error red, warning orange) instead of a dot.
            fill, font = GUTTER_FG, self.small
            if line in worst:
                fill, font = SEVERITY_COLOUR[worst[line]], self.small_bold
            c.create_text(48, y, text=str(line), anchor="e", font=font, fill=fill)
            nxt = t.index("%s+1line" % index)
            if nxt == index or int(nxt.split(".")[0]) == line:
                break
            index = nxt

    def _gutter_click(self, event):
        line = int(self.text.index("@0,%d" % event.y).split(".")[0])
        if event.x <= 14:                   # the left strip toggles a breakpoint
            self.toggle_breakpoint(line)
        else:
            self.goto(line, focus=True)

    # ---- editing keys -----------------------------------------------------------

    def _selection_lines(self):
        t = self.text
        if t.tag_ranges("sel"):
            first = int(t.index("sel.first").split(".")[0])
            last_index = t.index("sel.last")
            last = int(last_index.split(".")[0])
            if last_index.endswith(".0") and last > first:
                last -= 1
        else:
            first = last = int(t.index("insert").split(".")[0])
        return first, last

    def _key_return(self, event):
        t = self.text
        if not self.path:
            return "break"
        if t.tag_ranges("sel"):
            t.delete("sel.first", "sel.last")
        before = t.get("insert linestart", "insert")
        lead = re.match(r"[ \t]*", before).group()
        code = before.split("#")[0] if "'" not in before and '"' not in before else before
        code = code.rstrip()
        extra = " " * self.indent if code.endswith(":") else ""
        if not extra and re.match(r"\s*(return|pass|break|continue|raise)\b", before) and lead.startswith(" " * self.indent):
            lead = lead[:-self.indent]
        t.insert("insert", "\n" + lead + extra)
        t.see("insert")
        return "break"

    def _key_tab(self, event):
        t = self.text
        if not self.path:
            return "break"
        if t.tag_ranges("sel") and t.index("sel.first").split(".")[0] != t.index("sel.last").split(".")[0]:
            self._shift_lines(1)
            return "break"
        if t.tag_ranges("sel"):
            t.delete("sel.first", "sel.last")
        col = int(t.index("insert").split(".")[1])
        t.insert("insert", " " * (self.indent - col % self.indent))
        return "break"

    def _key_backtab(self, event):
        if self.path:
            self._shift_lines(-1)
        return "break"

    def _shift_lines(self, direction):
        t = self.text
        first, last = self._selection_lines()
        t.edit_separator()
        for line in range(first, last + 1):
            text = t.get("%d.0" % line, "%d.end" % line)
            if direction > 0:
                if text.strip():
                    t.insert("%d.0" % line, " " * self.indent)
            else:
                lead = len(text) - len(text.lstrip(" "))
                if text.startswith("\t"):
                    t.delete("%d.0" % line, "%d.1" % line)
                elif lead:
                    t.delete("%d.0" % line, "%d.%d" % (line, min(lead, self.indent)))
        t.edit_separator()

    def _key_backspace(self, event):
        t = self.text
        if t.tag_ranges("sel"):
            return None
        before = t.get("insert linestart", "insert")
        if before and not before.strip() and "\t" not in before:
            n = len(before) % self.indent or self.indent
            t.delete("insert-%dc" % n, "insert")
            return "break"
        return None

    def _toggle_comment(self, event=None):
        if not self.path:
            return "break"
        t = self.text
        first, last = self._selection_lines()
        lines = [t.get("%d.0" % n, "%d.end" % n) for n in range(first, last + 1)]
        body = [x for x in lines if x.strip()]
        uncomment = bool(body) and all(x.lstrip().startswith("#") for x in body)
        t.edit_separator()
        for n, text in zip(range(first, last + 1), lines):
            if not text.strip():
                continue
            lead = len(text) - len(text.lstrip())
            if uncomment:
                rest = text[lead + 1:]
                cut = 2 if rest.startswith(" ") else 1
                t.delete("%d.%d" % (n, lead), "%d.%d" % (n, lead + cut))
            else:
                t.insert("%d.%d" % (n, lead), "# ")
        t.edit_separator()
        return "break"

    # ---- find ---------------------------------------------------------------------

    def show_find(self):
        self.find_bar.grid(row=0, column=0, sticky="ew", pady=(0, 4))
        t = self.text
        if t.tag_ranges("sel"):
            picked = t.get("sel.first", "sel.last")
            if "\n" not in picked:
                self.find_var.set(picked)
        self.find_entry.focus_set()
        self.find_entry.selection_range(0, tk.END)
        self.find_update()

    def hide_find(self):
        self.find_bar.grid_remove()
        self.text.tag_remove("find", "1.0", tk.END)
        self.text.tag_remove("findcur", "1.0", tk.END)
        self.find_count.configure(text="")
        self.text.focus_set()

    def _matches(self):
        needle = self.find_var.get()
        if not needle:
            return []
        t, out, start = self.text, [], "1.0"
        while len(out) < 2000:
            pos = t.search(needle, start, tk.END, nocase=True)
            if not pos:
                break
            end = "%s+%dc" % (pos, len(needle))
            out.append((pos, end))
            start = end
        return out

    def find_update(self, jump=False):
        t = self.text
        t.tag_remove("find", "1.0", tk.END)
        t.tag_remove("findcur", "1.0", tk.END)
        found = self._matches()
        for pos, end in found:
            t.tag_add("find", pos, end)
        if jump and found:
            after = [m for m in found if t.compare(m[0], ">=", "insert")] or found
            self._select_match(after[0], len(found), found.index(after[0]))
        else:
            self.find_count.configure(text="%d found" % len(found) if self.find_var.get() else "")

    def _select_match(self, match, total, number):
        t = self.text
        t.tag_remove("findcur", "1.0", tk.END)
        t.tag_add("findcur", *match)
        t.mark_set("insert", match[0])
        t.see(match[0])
        self.find_count.configure(text="%d of %d" % (number + 1, total))

    def find_step(self, direction):
        found = self._matches()
        if not found:
            self.find_count.configure(text="not found" if self.find_var.get() else "")
            return
        t = self.text
        if direction > 0:
            cand = [m for m in found if t.compare(m[0], ">", "insert")] or found
            match = cand[0]
        else:
            cand = [m for m in found if t.compare(m[0], "<", "insert")] or found
            match = cand[-1]
        self._select_match(match, len(found), found.index(match))
