# Debugger hook, run inside MicroPython 1.9.4 by the emulator.
#
# The program's source is rewritten on the host (emulator/debugsource.py) to call
# _dbg(line, frame) before every statement, _dbg_push(name, frame)/_dbg_pop() around each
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
#   S name<US>line<US>...   the call stack, outermost first (name, current line per frame)
#   L name<US>repr<US>...   the selected frame's variables (<US> = chr(31)); may be just "L"
#   W ok<US>repr<US>...     the watch expressions' results, in order (ok|err, repr pairs)
#   V ok repr | V err repr  result of an `e <expr>` command
# Host->child lines (plain text):
#   <mode> <bp...>   initial line read by init(): mode is "run" or "step"
#   c s n o q        continue / step / step-in-next / step-out / quit
#   b <lines...>     replace the breakpoint set
#   e <expr>         evaluate expr in the selected frame, reply with V
#   f <index>        select a stack frame (0 = outermost): resend L and W for it
#   w <expr<US>...>  replace the watch list, evaluate it in the selected frame, reply W

import sys

US = "\x1f"
_MAXLEN = 200            # cap each value's repr so one stuck line can't flood the window

# All mutable state in one dict, so the helper functions need no `global` declarations.
# "stack" is the live call stack: a list of {"name", "frame", "line"}, outermost first,
# with the module itself as the base frame. "sel" is the frame the views currently show.
S = {"bp": set(), "mode": "run", "target": 0, "depth": 0, "G": None,
     "stack": [], "sel": 0, "watch": []}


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


def _dbg_push(name, frame):
    S["depth"] += 1
    if not S["stack"]:                   # a call before the module's first stop: seed the base
        S["stack"].append({"name": "<module>", "frame": S["G"] or {}, "line": 0})
    S["stack"].append({"name": name, "frame": frame, "line": 0})


def _dbg_pop():
    S["depth"] -= 1
    if len(S["stack"]) > 1:              # keep the module base frame
        S["stack"].pop()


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


def _stack_line():
    parts = ["S"]
    for fr in S["stack"]:
        parts.append(fr["name"])
        parts.append(str(fr["line"]))
    _send(US.join(parts))


def _watch_line(frame):
    parts = ["W"]
    for expr in S["watch"]:
        try:
            value = eval(expr, S["G"], frame)
        except Exception as e:
            parts.append("err")
            parts.append(_trunc(repr(e)))
        else:
            parts.append("ok")
            parts.append(_trunc(repr(value)))
    _send(US.join(parts))


def _sel_frame():
    stack = S["stack"]
    i = S["sel"]
    if 0 <= i < len(stack):
        return stack[i]["frame"]
    return stack[-1]["frame"] if stack else {}


def _stop(line):
    _send("D %d %d" % (line, S["depth"]))
    _stack_line()
    S["sel"] = len(S["stack"]) - 1       # the views start on the innermost frame
    _locals_line(_sel_frame())
    _watch_line(_sel_frame())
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
            _eval(cmd[2:], _sel_frame())
        elif op == "f":
            try:
                i = int(cmd[1:])
            except ValueError:
                i = len(S["stack"]) - 1
            S["sel"] = max(0, min(i, len(S["stack"]) - 1))
            _locals_line(_sel_frame())
            _watch_line(_sel_frame())
        elif op == "w":
            raw = cmd[2:]
            S["watch"] = [x for x in raw.split(US) if x] if raw else []
            _watch_line(_sel_frame())


def _dbg(line, frame):
    if S["G"] is None:
        S["G"] = frame                   # the first call is at module level: the program's globals
    if not S["stack"]:                   # seed the base frame (the module) on the first stop
        S["stack"].append({"name": "<module>", "frame": frame, "line": line})
    else:
        S["stack"][-1]["line"] = line    # keep the top frame's current line up to date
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
        _stop(line)
