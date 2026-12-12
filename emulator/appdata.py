"""Support for the packaged app (made by packaging/build_app.py); not used when the
emulator runs from a checkout.

* programs_folder(): the app's own files are read-only (inside the .app, or under Program
  Files), but the editor writes the programs. So the bundled programs are copied once to
  ~/Documents/GRAPH MATH+ programs and edited there. A later version of the app leaves
  that folder alone, so edits are never overwritten.
* prepare_process(): what a double-clicked app on Windows lacks compared with a
  `python.exe` run from a terminal (see procctl.py: AC needs a console).
"""

import os
import shutil
import sys

FOLDER_NAME = "GRAPH MATH+ programs"


def programs_folder(bundled):
    """The writable programs folder, filled from the bundled `bundled` on first use."""
    docs = os.path.join(os.path.expanduser("~"), "Documents")
    base = docs if os.path.isdir(docs) else os.path.expanduser("~")
    folder = os.path.join(base, FOLDER_NAME)
    if not os.path.isdir(folder):
        try:
            shutil.copytree(bundled, folder)
        except OSError:
            os.makedirs(folder, exist_ok=True)
    return folder


def prepare_process():
    if sys.platform != "win32":
        return
    # The windowed .exe has no console and no stdout/stderr; a stray print() must not crash it.
    for name in ("stdout", "stderr"):
        if getattr(sys, name) is None:
            setattr(sys, name, open(os.devnull, "w"))
    # AC is CTRL_BREAK_EVENT, which only reaches processes on the sender's console. Give the
    # app a hidden one: MicroPython children inherit it, so no console window appears for them.
    import ctypes
    kernel32 = ctypes.windll.kernel32
    if not kernel32.GetConsoleWindow():
        if kernel32.AllocConsole():
            hwnd = kernel32.GetConsoleWindow()
            if hwnd:
                ctypes.windll.user32.ShowWindow(hwnd, 0)    # SW_HIDE
