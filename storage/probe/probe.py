# HWPROBE - measures the real GRAPH MATH+ / fx-CG100 specs the docs leave open.
# Run it, then photograph each page (L/R or UP/DOWN turn pages). OK opens a live
# key-code test; AC quits. It also prints everything to the Shell (press BACK to
# read it there). No digits-first name, no time module, ASCII only: runs on the device.
from casioplot import *
W0, H0 = 384, 192
BK, WH = (0, 0, 0), (255, 255, 255)
R = []                                   # result lines, shown on screen and printed
def sec(t):
    R.append("")
    R.append("== " + t + " ==")
def kv(k, v):
    R.append(k + ": " + str(v))
def safe(f):
    try:
        return f()
    except Exception as e:
        return "ERR " + repr(e)
# gc is not importable on every CASIO build; degrade to a no-op, not a crash.
try:
    import gc
except ImportError:
    gc = None
def gc_collect():
    gc and gc.collect()
def add_list(label, items):
    line = label + ": "
    if not items:
        R.append(line + "(none)")
        return
    for it in items:
        if len(line) + len(it) + 1 > 45:
            R.append(line)
            line = "  "
        line += it + " "
    R.append(line)
# A "please wait" splash: the get_pixel scans below take a few seconds.
clear_screen()
draw_string(60, 80, "Probing hardware...", BK, "medium")
draw_string(60, 100, "please wait", BK, "small")
show_screen()
# ---- HEAP (the headline unknown) -------------------------------------------
sec("HEAP (the key number)")
gc_collect()
kv("gc.mem_free() after collect", safe(gc.mem_free) if gc else "n/a (no gc)")
kv("gc.mem_alloc()", safe(gc.mem_alloc) if gc and hasattr(gc, "mem_alloc") else "n/a")
def maxblock():
    # Largest bytes() that still allocates: the biggest contiguous free block.
    n, lo, hi = 1024, 0, 0
    while True:
        gc_collect()
        try:
            b = bytes(n)
            del b
        except MemoryError:
            hi = n
            break
        lo = n
        n *= 2
        if n > 4000000:
            hi = n
            break
    while lo + 256 < hi:
        mid = (lo + hi) // 2
        gc_collect()
        try:
            b = bytes(mid)
            del b
            lo = mid
        except MemoryError:
            hi = mid
    gc_collect()
    return lo
kv("largest bytes() block", safe(maxblock))
# ---- SYS / runtime ----------------------------------------------------------
sec("RUNTIME")
try:
    import sys
    kv("sys.version", getattr(sys, "version", "?"))
    kv("sys.implementation", str(getattr(sys, "implementation", "?")))
    kv("sys.platform", getattr(sys, "platform", "?"))
    kv("sys.byteorder", getattr(sys, "byteorder", "?"))
    kv("sys.maxsize", getattr(sys, "maxsize", "?"))
    kv("len(sys.modules)", safe(lambda: len(sys.modules)))
    kv("sys.path", safe(lambda: str(sys.path)))
except Exception as e:
    kv("sys", "ERR " + repr(e))
# ---- MODULES ----------------------------------------------------------------
sec("MODULES")
mods = ["gc", "sys", "time", "utime", "os", "uos", "math", "cmath", "random",
        "urandom", "array", "struct", "ustruct", "collections", "ucollections",
        "json", "ujson", "re", "ure", "select", "uselect", "io", "uio",
        "builtins", "micropython", "machine", "framebuf", "hashlib", "binascii",
        "errno", "matplotlib.pyplot", "turtle", "casioplot"]
have, miss = [], []
for m in mods:
    try:
        __import__(m)
        have.append(m)
    except Exception:
        miss.append(m)
add_list("present", have)
add_list("absent", miss)
# ---- BUILTINS / language features ------------------------------------------
sec("BUILTINS")
feats = ["bytearray", "bytes", "memoryview", "set", "frozenset", "complex",
         "round", "pow", "divmod", "bin", "oct", "hex", "enumerate", "zip",
         "map", "filter", "reversed", "sorted", "min", "max", "sum", "abs",
         "slice", "property", "classmethod", "staticmethod", "super", "eval",
         "exec", "compile", "open", "input", "globals", "locals", "dir",
         "getattr", "setattr", "hasattr", "id", "hash", "iter", "next", "repr",
         "format", "chr", "ord", "callable", "__import__"]
yes, nope = [], []
for f in feats:
    try:
        eval(f)
        yes.append(f)
    except Exception:
        nope.append(f)
add_list("have", yes)
add_list("MISSING", nope)
# ---- INT / FLOAT ------------------------------------------------------------
sec("INT / FLOAT")
kv("2**62", safe(lambda: 2 ** 62))
kv("2**63", safe(lambda: 2 ** 63))
kv("2**100", safe(lambda: 2 ** 100))
kv("type(2**100)", safe(lambda: type(2 ** 100).__name__))
kv("repr(0.1)", safe(lambda: repr(0.1)))
kv("repr(1/3)", safe(lambda: repr(1 / 3)))
kv("repr(0.1+0.2)", safe(lambda: repr(0.1 + 0.2)))
kv("2.0**53 == 2.0**53+1", safe(lambda: 2.0 ** 53 == 2.0 ** 53 + 1))
kv("repr(1e39)", safe(lambda: repr(1e39)))
kv("repr(1e308)", safe(lambda: repr(1e308)))
# ---- SCREEN geometry (via get_pixel out-of-range -> None) ------------------
sec("SCREEN")
def inrange(x, y):
    return get_pixel(x, y) is not None
kv("get_pixel(383,0) in range", safe(lambda: inrange(383, 0)))
kv("get_pixel(384,0) in range", safe(lambda: inrange(384, 0)))
kv("get_pixel(0,191) in range", safe(lambda: inrange(0, 191)))
kv("get_pixel(0,192) in range", safe(lambda: inrange(0, 192)))
def maxcoord(axis):
    lo, hi = 0, 4096
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        p = get_pixel(mid, 0) if axis == 0 else get_pixel(0, mid)
        if p is None:
            hi = mid
        else:
            lo = mid
    return lo
mx = safe(lambda: maxcoord(0))
my = safe(lambda: maxcoord(1))
kv("max x in range", mx)
kv("max y in range", my)
kv("=> width x height", str(mx + 1 if type(mx) is int else mx) + " x " +
   str(my + 1 if type(my) is int else my))
# ---- COLOUR read-back (reveals the panel's bit depth) ----------------------
sec("COLOUR set -> get")
clear_screen()
cx = 1
for c in [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 255),
          (127, 127, 127), (8, 8, 8), (4, 4, 4), (1, 1, 1),
          (33, 66, 99), (200, 100, 50)]:
    set_pixel(cx, 1, c)
    R.append(str(c) + " -> " + str(safe(lambda c=c: get_pixel(cx, 1))))
    cx += 1
# ---- draw_string cell metrics (ink bounding box) ---------------------------
sec("draw_string INK SIZE")
def inkbox(x0, y0, w, h):
    minx = miny = 9999
    maxx = maxy = -1
    for yy in range(y0, y0 + h):
        for xx in range(x0, x0 + w):
            p = get_pixel(xx, yy)
            if p is not None and p != WH:
                if xx < minx:
                    minx = xx
                if xx > maxx:
                    maxx = xx
                if yy < miny:
                    miny = yy
                if yy > maxy:
                    maxy = yy
    if maxx < 0:
        return None
    return (minx, miny, maxx, maxy)
for size, sw, sh in [("small", 34, 24), ("medium", 48, 32), ("large", 70, 46)]:
    clear_screen()
    draw_string(1, 1, "Hg", BK, size)
    bb = safe(lambda sw=sw, sh=sh: inkbox(0, 0, sw, sh))
    if type(bb) is tuple:
        R.append(size + " 'Hg' w=" + str(bb[2] - bb[0] + 1) + " h=" +
                 str(bb[3] - bb[1] + 1) + " box=" + str(bb))
    else:
        R.append(size + ": " + str(bb))
# ---- SPEED / timing ---------------------------------------------------------
sec("SPEED")
def get_clock():
    for mod in ("time", "utime"):
        try:
            m = __import__(mod)
        except Exception:
            continue
        if hasattr(m, "ticks_ms") and hasattr(m, "ticks_diff"):
            return (mod + ".ticks_ms", m.ticks_ms,
                    lambda a, b, m=m: m.ticks_diff(b, a))
        for fn in ("monotonic_ns", "monotonic", "time"):
            if hasattr(m, fn):
                f = getattr(m, fn)
                sc = 1e-6 if fn == "monotonic_ns" else 1000.0
                return (mod + "." + fn, f, lambda a, b, sc=sc: (b - a) * sc)
    return (None, None, None)
cname, now, diff = get_clock()
kv("clock", cname or "NONE (no time module)")
if now:
    def rate(label, count, work):
        gc_collect()
        t0 = now()
        for i in range(count):
            work()
        ms = diff(t0, now())
        per = int(count * 1000.0 / ms) if ms > 0 else "inf"
        R.append(label + ": " + str(count) + " in " + str(ms) + " ms = " +
                 str(per) + "/s")
    gc_collect()
    t0 = now()
    for i in range(200000):
        pass
    ms = diff(t0, now())
    R.append("empty loop: 200000 in " + str(ms) + " ms = " +
             (str(int(200000000.0 / ms)) if ms > 0 else "inf") + "/s")
    rate("int add", 100000, lambda: 1 + 1)
    clear_screen()
    rate("set_pixel", 3000, lambda: set_pixel(1, 1, BK))
    rate("getkey", 3000, lambda: getkey())
    clear_screen()
    rate("draw_string small", 400, lambda: draw_string(1, 1, "test", BK, "small"))
else:
    R.append("Cannot measure loop speed without a clock.")
    R.append("Report whether a game paced by empty for-loops feels")
    R.append("fast or slow, and roughly how many iterations/frame.")
# ---- Print everything to the Shell as a text backup ------------------------
print("")
print("==== fx-CG100 / GRAPH MATH+ hardware probe ====")
for ln in R:
    print(ln)
print("==== end; the same pages are on the drawing screen ====")
# ---- Paged, photographable viewer ------------------------------------------
HEAD = ["fx-CG100 PROBE - photograph every page.",
        "L/R or UP/DOWN: turn pages.  OK: key test.  AC: quit.", ""]
LINES = HEAD + R
PER = 14
pages = [LINES[i:i + PER] for i in range(0, len(LINES), PER)]
def wait_key():
    while getkey() is not None:          # wait for release
        pass
    k = None
    while k is None:                     # wait for a press
        k = getkey()
    return k
def draw_page(idx):
    clear_screen()
    draw_string(2, 2, "PROBE  page " + str(idx + 1) + "/" + str(len(pages)),
                BK, "small")
    y = 16
    for ln in pages[idx]:
        draw_string(2, y, ln[:47], BK, "small")
        y += 11
    draw_string(2, 180, "L/R:page  OK:key test  AC:quit", BK, "small")
    show_screen()
def key_test():
    hist = []
    while True:
        clear_screen()
        draw_string(2, 2, "KEY TEST", BK, "medium")
        draw_string(2, 22, "Press each key; note its code. AC quits.", BK, "small")
        y = 42
        for i, c in enumerate(hist):
            draw_string(2, y, "#" + str(i + 1) + "  getkey() = " + str(c),
                        BK, "medium")
            y += 17
        show_screen()
        k = wait_key()
        hist.insert(0, k)
        hist = hist[:8]
try:
    p = 0
    while True:
        draw_page(p)
        k = wait_key()
        if k in (25, 34, 95):            # RIGHT / DOWN / EXE
            p = min(len(pages) - 1, p + 1)
        elif k in (23, 14):              # LEFT / UP
            p = max(0, p - 1)
        elif k == 24:                    # OK
            key_test()
except KeyboardInterrupt:                # AC
    pass
