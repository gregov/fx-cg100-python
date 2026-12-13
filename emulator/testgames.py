#!/usr/bin/env python3
"""Play-test GRAPH MATH+ programs without a window, and measure their heap.

Each program runs in MicroPython 1.9.4 through the same runtime as the
emulator. A seeded script presses keys (arrows, OK, EXE, digits) and answers
input(), so a run is repeatable: the same program, seed and heap give the
same result. A run ends after a number of getkey() calls, or a time limit.

    python3 emulator/testgames.py storage                  # everything
    python3 emulator/testgames.py --min-heap storage
    python3 emulator/testgames.py --docker32 --min-heap storage/metrodash

--min-heap searches for the smallest heap each program survives the script
in. --docker32 runs a 32-bit ARM build in Docker, whose object sizes match
the calculator's 32-bit CPU (the macOS build is 64-bit and needs roughly
twice the heap). Build it once with --build-docker32.
"""

import argparse
import concurrent.futures
import itertools
import json
import os
import random
import subprocess
import sys
import threading
import time

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import graphmath as gm  # noqa: E402  (fonts, paths, run_mode)
import procctl  # noqa: E402

HOST_NAME = {"darwin": "macOS", "win32": "Windows"}.get(sys.platform, "Linux")
DOCKER_IMAGE = "arm32v7/debian:bookworm-slim"
DOCKER32_DIR = os.path.join(HERE, "build", "micropython-arm32")

# Keys the script presses, with weights. HOME (12) and AC are left out
# because many games quit on them.
KEYS = [(14, 6), (34, 6), (23, 6), (25, 6), (24, 5), (95, 5),
        (81, 1), (82, 1), (83, 1), (71, 1), (72, 1), (73, 1), (61, 1), (91, 1)]


class KeyScript:
    """getkey() answers: a key held for a few calls, then released."""

    def __init__(self, seed):
        self.rng = random.Random(seed)
        self.pending = []
        self.calls = 0

    def next(self):
        self.calls += 1
        if not self.pending:
            codes, weights = zip(*KEYS)
            key = self.rng.choices(codes, weights)[0]
            self.pending = [key] * self.rng.randint(1, 3) + [0] * self.rng.randint(2, 25)
        return self.pending.pop(0)


def uses_ac(folder):
    """True if the program catches KeyboardInterrupt, i.e. uses AC as a key."""
    for f in os.listdir(folder):
        if f.endswith(".py"):
            with open(os.path.join(folder, f), encoding="utf-8", errors="replace") as fh:
                if "KeyboardInterrupt" in fh.read():
                    return True
    return False


def run_once(cmd, calls, seconds, seed, answer, shot=None, ac=False, container=None):
    """Run one program. Returns a dict describing what happened.

    With ac=True the script also presses AC (SIGINT) every few screens."""
    img = Image.new("RGB", (gm.LCD_W, gm.LCD_H), gm.WHITE)
    draw = ImageDraw.Draw(img)
    fonts = gm.load_fonts()
    keys = KeyScript(seed)
    res = {"result": "?", "calls": 0, "inputs": 0, "shows": 0, "base": None,
           "error": "", "text": [], "acs": 0}
    ac_rng = random.Random(seed + 1)
    next_ac = ac_rng.randint(3, 40) if ac else None
    proc = procctl.popen(cmd)
    def press_ac():
        # SIGINT, which MicroPython turns into KeyboardInterrupt. A Docker
        # client gives up after three of them, so signal the container itself.
        if container:
            subprocess.Popen(["docker", "kill", "--signal", "INT", container],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            procctl.interrupt(proc)

    timer = threading.Timer(seconds, proc.kill)
    timer.start()
    start = time.time()
    last = [start]           # time of the last line from the program

    def idle_ac():
        # A program that waits for AC in a busy loop sends nothing: press AC.
        while proc.poll() is None:
            time.sleep(0.2)
            if time.time() - last[0] > 0.7 and proc.poll() is None:
                res["acs"] += 1
                last[0] = time.time()
                press_ac()

    if ac:
        threading.Thread(target=idle_ac, daemon=True).start()

    def reply(s):
        proc.stdin.write(s + "\n")
        proc.stdin.flush()

    try:
        for line in proc.stdout:
            last[0] = time.time()
            if not line.startswith("\x01"):
                res["text"].append(line)
                continue
            c = line[1:].rstrip("\n")
            op = c[:1]
            if op == "P":
                _, x, y, r, g, b = c.split(" ")
                img.putpixel((int(x), int(y)), (int(r), int(g), int(b)))
            elif op == "T":
                _, x, y, size, r, g, b, s = c.split(" ", 7)
                gm.draw_text(draw, int(x), int(y), s, (int(r), int(g), int(b)), fonts[size], size)
            elif op == "C":
                img.paste(gm.WHITE, (0, 0, gm.LCD_W, gm.LCD_H))
            elif op == "S":
                res["shows"] += 1
                if next_ac is not None and res["shows"] >= next_ac:
                    res["acs"] += 1
                    if res["acs"] > calls // 10:
                        res["result"] = "survived"
                        proc.kill()
                        break
                    press_ac()
                    next_ac = res["shows"] + ac_rng.randint(3, 40)
            elif op == "G":
                _, x, y = c.split(" ")
                reply("%d %d %d" % img.getpixel((int(x), int(y))))
            elif op == "K":
                if keys.calls >= calls:
                    res["result"] = "survived"
                    proc.kill()
                    break
                reply(str(keys.next()))
            elif op == "I":
                res["inputs"] += 1
                if res["inputs"] > 50:
                    res["result"] = "survived"
                    proc.kill()
                    break
                reply(answer)
            elif op == "M":
                res["base"] = int(c.split()[1])
            elif op == "E":
                res["result"] = "finished"
            elif op == "X":
                res["result"] = "error"
            elif op == "A":
                res["result"] = "AC exit"
    except (BrokenPipeError, OSError):
        pass
    finally:
        timer.cancel()
        if container and proc.poll() is None:
            # Killing the docker client does not stop the container, and a
            # program in a busy loop would run on forever.
            subprocess.run(["docker", "kill", container],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        proc.kill()
        proc.wait()
    res["calls"] = keys.calls
    res["code"] = proc.returncode
    res["seconds"] = round(time.time() - start, 1)
    text = "".join(res["text"])
    res["text"] = text
    if res["result"] == "?" and "KeyboardInterrupt" in text:
        res["result"] = "AC exit"      # AC pressed again while the first was handled
    if res["result"] == "?":
        res["result"] = "timeout" if time.time() - start >= seconds - 0.5 else "crashed"
    if res["result"] == "error":
        lines = [ln for ln in text.strip().splitlines() if ln.strip()]
        res["error"] = lines[-1] if lines else "error"
        if "MemoryError" in res["error"]:
            res["result"] = "memory"
    if shot:
        img.save(shot)
    return res


def command(args, heap_kb, main, folder, container=None):
    mode = gm.run_mode(main)
    firmware = gm.firmware_modules(folder)   # preload only the firmware the program uses
    if args.docker32:
        mounts = []
        for p in sorted({gm.RUNTIME, folder, DOCKER32_DIR}):
            mounts += ["-v", "%s:%s:ro" % (p, p)]
        return (["docker", "run", "--rm", "-i", "--name", container,
                 "--platform", "linux/arm/v7"] + mounts +
                [DOCKER_IMAGE, os.path.join(DOCKER32_DIR, "micropython"),
                 "-X", "heapsize=%dk" % heap_kb, gm.BOOTSTRAP, gm.RUNTIME, main, folder, mode, firmware])
    return [args.micropython, "-X", "heapsize=%dk" % heap_kb,
            gm.BOOTSTRAP, gm.RUNTIME, main, folder, mode, firmware]


def test(args, target):
    main, folder = target
    name = os.path.relpath(main, os.getcwd())
    shot = None
    if args.screens:
        os.makedirs(args.screens, exist_ok=True)
        shot = os.path.join(args.screens, os.path.basename(main)[:-3] + ".png")

    ac = uses_ac(folder)

    def go(kb, save=None):
        container = "testgames-%d-%d" % (os.getpid(), next(_ids)) if args.docker32 else None
        return run_once(command(args, kb, main, folder, container), args.calls, args.seconds,
                        args.seed, args.answer, save, ac, container)

    top = go(args.heap, shot)
    row = {"name": name, "main": main, "top": top, "min": None}
    loose = ("timeout", "AC exit")      # endings that depend on timing

    def passes(r):
        # A run passes if it ends the way the full-heap run did. A smaller
        # heap fails with MemoryError, or earlier still, before the runtime
        # has loaded ("crashed").
        if top["result"] in loose or r["result"] in loose:
            return r["result"] in ("survived", "finished") + loose
        return r["result"] == top["result"]

    if args.min_heap and top["result"] in ("survived", "finished") + loose:
        lo, hi = 1, args.heap          # lo fails (assumed), hi passes
        hint = args.hints.get(main)
        if hint:
            # A 32-bit build never needs more than the 64-bit one did.
            if passes(go(hint)):
                lo, hi = max(1, int(hint * 0.3)), hint
                if passes(go(lo)):
                    lo, hi = 1, lo
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if passes(go(mid)):
                hi = mid
            else:
                lo = mid
        row["min"] = hi
    return row


_ids = itertools.count()


def expand(paths):
    """Programs named on the command line: .py files, program folders, or
    folders of program folders (such as storage)."""
    out = []
    for p in paths:
        p = os.path.abspath(p)
        if os.path.isdir(p):
            if any(f.endswith(".py") for f in os.listdir(p)):
                out.append(gm.find_program(p))
            else:
                out.extend((gm.entry_file(f), f) for f in gm.program_folders(p))
        elif p.endswith(".py"):
            out.append((p, os.path.dirname(p)))
    return out


def build_docker32():
    subprocess.run(["sh", os.path.join(HERE, "build_micropython.sh"), "--arm32"], check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("paths", nargs="*", help="program folders or .py files")
    p.add_argument("--heap", type=int, default=256, help="heap in KB for the main run (default 256)")
    p.add_argument("--min-heap", action="store_true", help="find the smallest heap that works")
    p.add_argument("--calls", type=int, default=3000, help="getkey() calls per run (default 3000)")
    p.add_argument("--seconds", type=float, default=60, help="time limit per run (default 60)")
    p.add_argument("--seed", type=int, default=1, help="key script seed (default 1)")
    p.add_argument("--answer", default="1", help="what input() receives (default 1)")
    p.add_argument("--screens", help="folder to save each program's last screen in")
    p.add_argument("--jobs", type=int, default=4, help="programs tested at once (default 4)")
    p.add_argument("--micropython", default=gm.DEFAULT_MICROPYTHON)
    p.add_argument("--docker32", action="store_true", help="use the 32-bit ARM build in Docker")
    p.add_argument("--build-docker32", action="store_true", help="build that binary and exit")
    p.add_argument("--json", help="also write the results to this JSON file")
    p.add_argument("--strict", action="store_true",
                   help="exit with status 1 if any program ends with error, memory, crashed or timeout (for CI)")
    p.add_argument("--hints", help="JSON from an earlier --min-heap run; its minimums bound the search")
    args = p.parse_args()

    hints_path, args.hints = args.hints, {}
    if hints_path:
        with open(hints_path) as f:
            args.hints = {r["main"]: r["min_kb"] for r in json.load(f) if r["min_kb"]}
    if args.build_docker32:
        build_docker32()
        return
    if args.docker32 and not os.path.isfile(os.path.join(DOCKER32_DIR, "micropython")):
        sys.exit("No 32-bit build yet: run with --build-docker32 first.")
    targets = expand(args.paths)
    if not targets:
        p.error("no programs given")

    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        rows = list(pool.map(lambda t: test(args, t), targets))
    if args.json:
        with open(args.json, "w") as f:
            json.dump([{"name": r["name"], "main": r["main"], "min_kb": r["min"],
                        "runtime_bytes": r["top"]["base"],
                        "result": r["top"]["result"], "error": r["top"]["error"],
                        "build": "arm32" if args.docker32 else HOST_NAME} for r in rows], f, indent=1)

    word = "32-bit ARM (Docker)" if args.docker32 else "64-bit " + HOST_NAME
    print("MicroPython 1.9.4, %s build; %d getkey() calls, seed %d, heap %d KB\n"
          % (word, args.calls, args.seed, args.heap))
    hdr = "%-34s %-9s %6s %6s %6s" % ("program", "result", "keys", "shows", "secs")
    if args.min_heap:
        hdr += " %9s %9s" % ("min heap", "program")
    print(hdr + "  detail")
    for row in rows:
        t = row["top"]
        line = "%-34s %-9s %6d %6d %6.1f" % (row["name"][-34:], t["result"], t["calls"],
                                            t["shows"], t["seconds"])
        if args.min_heap:
            if row["min"]:
                base = t["base"] or 0
                line += " %8dK %8.1fK" % (row["min"], row["min"] - base / 1024.0)
            else:
                line += " %9s %9s" % ("-", "-")
        print(line + "  " + t["error"])
    if args.min_heap:
        print("\nmin heap: smallest -X heapsize that survives the script."
              "\nprogram:  min heap less what the emulator's own Python modules hold"
              " (built into the calculator).")
    if args.strict:
        bad = [r["name"] for r in rows if r["top"]["result"] in ("error", "memory", "crashed", "timeout")]
        if bad:
            sys.exit("\n%d program(s) failed: %s" % (len(bad), ", ".join(bad)))


if __name__ == "__main__":
    main()
