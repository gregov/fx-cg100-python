# casioplot for the GRAPH MATH+ emulator. Runs inside MicroPython 1.9.4.
#
# Every call is sent to the emulator window as one line on stdout that
# starts with \x01. Calls that return a value (getkey, get_pixel) then read
# the answer as one line on stdin. Behaviour follows the software manual,
# pages 102-105 (see docs/python-app.md).

import sys

_W = 384
_H = 192
_SIZES = ("small", "medium", "large")


def _send(msg):
    sys.stdout.write("\x01" + msg + "\n")


def _read():
    # One line from stdin, retried when AC interrupts the read.
    #
    # AC is a SIGINT. If it arrives while we wait here, read() fails with
    # OSError(EINTR) and the KeyboardInterrupt that AC queued is raised at the
    # next opcode. Left alone that opcode is inside the program's (or the
    # bootstrap's) `except` clause matching, so the exception escapes the
    # program's try/except, and a second AC makes the interpreter exit(1).
    # Retrying makes it fire inside this function, in the program's try block.
    while True:
        try:
            return sys.stdin.readline()
        except OSError:
            pass


def _drain():
    # AC interrupted a request: its answer is still on its way. Read it so the
    # next request does not get this one's answer. Waits at most a second, in
    # case the request was never sent.
    try:
        import uselect
        poll = uselect.poll()
        poll.register(0, uselect.POLLIN)      # stdin
    except (ImportError, AttributeError, OSError):
        return
    try:
        if poll.poll(1000):
            _read()
    except OSError:
        pass


def _ask(msg):
    # Send a request and return the emulator's one-line answer. End of input
    # means the window has gone.
    try:
        _send(msg)
        line = _read()
    except KeyboardInterrupt:
        _drain()
        raise
    if not line:
        raise SystemExit
    return line


def _int(name, v):
    if type(v) is not int:
        raise TypeError("%s must be int, not %s" % (name, type(v).__name__))


def _colour(c):
    if type(c) not in (tuple, list) or len(c) != 3:
        raise TypeError("colour must be (r, g, b), not %r" % (c,))
    for p in c:
        _int("colour component", p)
        if p < 0 or p > 255:
            raise ValueError("colour component %d is outside 0..255" % p)
    return "%d %d %d" % (c[0], c[1], c[2])


def _on_screen(x, y):
    return 0 <= x < _W and 0 <= y < _H


def show_screen():
    _send("S")


def clear_screen():
    _send("C")


def set_pixel(x, y, colour=(0, 0, 0)):
    _int("x", x)
    _int("y", y)
    rgb = _colour(colour)
    if _on_screen(x, y):
        _send("P %d %d %s" % (x, y, rgb))


def get_pixel(x, y):
    _int("x", x)
    _int("y", y)
    if not _on_screen(x, y):
        return None
    parts = _ask("G %d %d" % (x, y)).split()
    return (int(parts[0]), int(parts[1]), int(parts[2]))


def draw_string(x, y, s, colour=(0, 0, 0), size="medium"):
    _int("x", x)
    _int("y", y)
    if type(s) is not str:
        raise TypeError("s must be str, not %s" % type(s).__name__)
    for ch in s:
        if ord(ch) < 32 or ord(ch) > 126:
            raise ValueError("draw_string: only printable ASCII is supported")
    rgb = _colour(colour)
    if size not in _SIZES:
        raise ValueError("size must be 'large', 'medium' or 'small'")
    if _on_screen(x, y):
        _send("T %d %d %s %s %s" % (x, y, size, rgb, s))


def getkey():
    # The code of the key held down, or None when there is none (as on the
    # calculator; some programs compare with 0 and break there too).
    k = int(_ask("K"))
    return k if k else None
