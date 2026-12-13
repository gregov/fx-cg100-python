# Debugger hook, run inside MicroPython 1.9.4 by the emulator.
#
# The program's source is rewritten on the host (emulator/debugsource.py) to call
# _dbg(line, frame) before every statement, _dbg_push()/_dbg_pop() around each
# function body, and to mirror each local binding into the `frame` dict (MicroPython's
# locals() returns the module globals inside a function, so it cannot be used).
#
# When a breakpoint is hit or a step finishes, _dbg parks the program: it sends the line,
# depth and the frame's variables to the window, then blocks reading commands on stdin
# until told to continue, step, or stop. While parked the program makes no casioplot or
# getkey calls, so this shares stdin/stdout with runtime/casioplot.py without clashing.
#
# Protocol (each child->host line starts with \x01, as casioplot's do):
#   D line depth           stopped at a line
#   L name<US>repr<US>...   the frame's variables (<US> = chr(31)); may be just "L"
#   V ok repr | V err repr  result of an `e <expr>` command
# Host->child lines (plain text):
#   <mode> <bp...>   initial line read by init(): mode is "run" or "step"
#   c s n o q        continue / step / step-in-next / step-out / quit
#   b <lines...>     replace the breakpoint set
#   e <expr>         evaluate expr in the stopped frame, reply with V

import sys

US = "\x1f"
_MAXLEN = 200            # cap each value's repr so one stuck line can't flood the window

# All mutable state in one dict, so the helper functions need no `global` declarations.
S = {"bp": set(), "mode": "run", "target": 0, "depth": 0, "G": None}


def _send(msg):
    sys.stdout.write("\x01" + msg + "\n")


def _readline():
    # One command line. AC (SIGINT) makes the read fail with OSError(EINTR) on this
    # build; retry so the KeyboardInterrupt it queues fires here and propagates out,
    # stopping the program as AC does elsewhere.
    while True:
        try:
            return sys.stdin.readline()
        except OSError:
            pass


def init():
    """Read the first host line: the run mode and the initial breakpoints."""
    line = _readline()
    if not line:
        return
    parts = line.split()
    if parts:
        S["mode"] = parts[0] if parts[0] in ("run", "step") else "run"
        S["bp"] = set(int(x) for x in parts[1:] if x)


def _dbg_push():
    S["depth"] += 1


def _dbg_pop():
    S["depth"] -= 1


def _trunc(s):
    if len(s) > _MAXLEN:
        return s[:_MAXLEN] + "..."
    return s


def _is_shown(name, value):
    if name.startswith("__"):
        return False
    if name in ("_dbg", "_dbg_push", "_dbg_pop", "_dbgf"):
        return False
    t = type(value).__name__
    if t in ("function", "module", "type", "closure", "generator"):
        return False
    return True


def _locals_line(frame):
    parts = ["L"]
    for name in frame:
        value = frame[name]
        if not _is_shown(name, value):
            continue
        try:
            r = _trunc(repr(value))
        except Exception:
            r = "<unreprable>"
        parts.append(name)
        parts.append(r)
    _send(US.join(parts))


def _eval(expr, frame):
    try:
        value = eval(expr, S["G"], frame)
        _send("V ok " + _trunc(repr(value)))
    except Exception as e:
        _send("V err " + _trunc(repr(e)))


def _stop(line, frame):
    _send("D %d %d" % (line, S["depth"]))
    _locals_line(frame)
    while True:
        cmd = _readline()
        if not cmd:                      # the window has gone
            raise SystemExit
        cmd = cmd.rstrip("\r\n")
        op = cmd[:1]
        if op == "c":
            S["mode"] = "run"
            return
        if op == "s":
            S["mode"] = "step"
            return
        if op == "n":
            S["mode"] = "next"
            S["target"] = S["depth"]
            return
        if op == "o":
            S["mode"] = "out"
            S["target"] = S["depth"]
            return
        if op == "q":
            raise SystemExit
        if op == "b":
            S["bp"] = set(int(x) for x in cmd[1:].split() if x)
        elif op == "e":
            _eval(cmd[2:], frame)


def _dbg(line, frame):
    if S["G"] is None:
        S["G"] = frame                   # the first call is at module level: the program's globals
    mode = S["mode"]
    stop = line in S["bp"]
    if not stop:
        if mode == "step":
            stop = True
        elif mode == "next":
            stop = S["depth"] <= S["target"]
        elif mode == "out":
            stop = S["depth"] < S["target"]
    if stop:
        _stop(line, frame)
