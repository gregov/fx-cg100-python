"""Starting, interrupting, pausing and stopping the MicroPython child process,
the same way on macOS, Linux and Windows.

The emulator talks to MicroPython with lines of text on stdin and stdout, and
needs three things from the operating system:

* AC: raise KeyboardInterrupt in the program. POSIX: SIGINT. Windows has no
  signals for other processes; the child is started in its own process group
  and gets CTRL_BREAK_EVENT, which the Windows build of MicroPython (see
  build_micropython.sh) treats as Ctrl+C. This needs the emulator to run with a
  console, i.e. started with python.exe, not pythonw.exe.
* Speed throttle: pause and resume the process. POSIX: SIGSTOP and SIGCONT.
  Windows: NtSuspendProcess and NtResumeProcess.
* Lines that end in "\\n" in both directions. Python's text mode would write
  "\\r\\n" to the child on Windows, so the pipes are wrapped by hand.
"""

import io
import os
import signal
import subprocess

WINDOWS = os.name == "nt"


def popen(cmd, cwd=None):
    """Start cmd with text pipes: stdin gets "\\n" line ends, stdout merges stderr
    and accepts "\\n" or "\\r\\n" (the Windows build writes "\\r\\n")."""
    kw = {}
    if WINDOWS:
        kw["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, cwd=cwd, bufsize=0, **kw)
    proc.stdin = io.TextIOWrapper(proc.stdin, encoding="utf-8", newline="\n",
                                  write_through=True)
    proc.stdout = io.TextIOWrapper(io.BufferedReader(proc.stdout), encoding="utf-8",
                                   errors="replace")
    return proc


def interrupt(proc):
    """AC: ask the program to raise KeyboardInterrupt."""
    if WINDOWS:
        proc.send_signal(signal.CTRL_BREAK_EVENT)
    else:
        proc.send_signal(signal.SIGINT)


def _nt(name, proc):
    import ctypes
    from ctypes import wintypes
    fn = getattr(ctypes.windll.ntdll, name)
    fn.argtypes = [wintypes.HANDLE]
    fn.restype = ctypes.c_long
    fn(int(proc._handle))


def suspend(proc):
    if WINDOWS:
        _nt("NtSuspendProcess", proc)
    else:
        proc.send_signal(signal.SIGSTOP)


def resume(proc):
    if WINDOWS:
        _nt("NtResumeProcess", proc)
    else:
        proc.send_signal(signal.SIGCONT)
