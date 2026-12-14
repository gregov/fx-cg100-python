# Entry point run by MicroPython 1.9.4 inside the GRAPH MATH+ emulator.
#
# Usage: micropython -X heapsize=N bootstrap.py RUNTIME_DIR PROGRAM.py PROGRAM_DIR [MODE [FIRMWARE [INSTR_DIR]]]
#
# FIRMWARE is a comma-separated list of the optional firmware modules (turtle, matplotlib) the
# program imports; the host (graphmath.firmware_modules) works it out. casioplot and random are
# always loaded. See the note at the baseline imports below.
#
# MODE "import" (default) imports the program as a module, as the calculator
# does ("module.py est importe dans Shell", manual p. 98). The file is read
# as a stream, so its source text never sits in the heap. MODE "main" reads
# and runs it with __name__ == "__main__", for programs that check that.
# MODE "debug" imports an instrumented copy of the program (held in INSTR_DIR
# under the program's own name, built by the host's debugsource.py) with the
# debugger hook active; see runtime/_dbg.py.

import sys
# The device has no gc module, so the build registers it privately as _emu_gc
# (see build_micropython.sh); a program's own `import gc` raises ImportError,
# as on hardware. The harness still needs it to measure the heap baseline below.
import _emu_gc as gc

runtime_dir = sys.argv[1]
path = sys.argv[2]
prog_dir = sys.argv[3]
mode = sys.argv[4] if len(sys.argv) > 4 else "import"
firmware = sys.argv[5] if len(sys.argv) > 5 else ""
instr_dir = sys.argv[6] if len(sys.argv) > 6 else None

sys.path.insert(0, prog_dir)
sys.path.insert(0, runtime_dir)
if mode == "debug" and instr_dir:
    # The instrumented entry file shadows the real one under the same module name;
    # siblings still come from prog_dir, the runtime modules from runtime_dir.
    sys.path.insert(0, instr_dir)

import builtins


def _input(prompt=""):
    sys.stdout.write("\x01I" + str(prompt) + "\n")
    line = casioplot._read()    # AC at the prompt raises KeyboardInterrupt here
    if not line:
        raise SystemExit
    if line.endswith("\n"):
        line = line[:-1]
    return line


builtins.input = _input

# Built into the calculator's firmware; here they are Python modules on the heap. Load them
# first and report what they take (the \x01M baseline), so tools can subtract it. On the device
# all four are firmware and cost no heap, so none should be charged to the program; here we
# preload the ones the program imports (FIRMWARE, from the host) so their cost is in the baseline
# and not the program. turtle and matplotlib.pyplot are not loaded for a program that does not
# use them, because compiling those modules needs ~75 KB and would stop a simple program from
# starting in a small heap.
import casioplot
import random
_firmware = firmware.split(",")
if "turtle" in _firmware:
    import turtle
if "matplotlib" in _firmware:
    import matplotlib.pyplot

gc.collect()
sys.stdout.write("\x01M %d\n" % gc.mem_alloc())

# The real fx-CG100 firmware lacks these builtins, though this emulator's fuller MicroPython
# build provides several of them. Replace each with a stub that raises NameError, so a program
# that uses one fails here just as it does on the device (the linter flags them too).
# storage/probe measured the device's set. MicroPython will not let a core builtin be deleted
# (delattr raises KeyError), but it does allow overriding one, which `input` above also relies on.
# This runs after the firmware imports, which use none of them. compile() is in the set, but the
# "main" mode below still needs it, so capture the real one before it is replaced.
_compile = getattr(builtins, "compile", None)


def _absent(_name):
    def _stub(*a, **k):
        raise NameError("name '%s' isn't defined" % _name)
    return _stub


for _n in ("bytearray", "memoryview", "frozenset", "enumerate", "filter",
           "reversed", "property", "compile", "format"):
    if hasattr(builtins, _n):
        setattr(builtins, _n, _absent(_n))

name = path.replace("\\", "/").rsplit("/", 1)[-1]   # also split Windows paths
if name.endswith(".py"):
    name = name[:-3]
if name in ("casioplot", "random", "bootstrap") and mode != "debug":
    mode = "main"

try:
    if mode == "main":
        with open(path) as f:
            source = f.read()
        code = _compile(source, path, "exec")
        del source
        gc.collect()
        exec(code, {"__name__": "__main__"})
    else:
        if mode == "debug":
            import _dbg
            _dbg.init()        # read the breakpoints and run mode from the window
        __import__(name)
except SystemExit:
    pass
except KeyboardInterrupt:
    # AC pressed and not caught by the program.
    sys.stdout.write("KeyboardInterrupt\n\x01A\n")
except Exception as e:
    sys.print_exception(e)
    sys.stdout.write("\x01X\n")
else:
    sys.stdout.write("\x01E\n")
