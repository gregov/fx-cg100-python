# Entry point run by MicroPython 1.9.4 inside the GRAPH MATH+ emulator.
#
# Usage: micropython -X heapsize=N bootstrap.py RUNTIME_DIR PROGRAM.py PROGRAM_DIR [MODE]
#
# MODE "import" (default) imports the program as a module, as the calculator
# does ("module.py est importe dans Shell", manual p. 98). The file is read
# as a stream, so its source text never sits in the heap. MODE "main" reads
# and runs it with __name__ == "__main__", for programs that check that.

import sys
import gc

runtime_dir = sys.argv[1]
path = sys.argv[2]
prog_dir = sys.argv[3]
mode = sys.argv[4] if len(sys.argv) > 4 else "import"

sys.path.insert(0, prog_dir)
sys.path.insert(0, runtime_dir)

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

# Built into the calculator's firmware; here they are Python modules on the
# heap. Load them first and report what they take, so tools can subtract it.
# turtle and matplotlib.pyplot are loaded too (not only when the program imports
# them) so their cost is in the baseline and never charged to the program, as on
# the device where all four are firmware.
import casioplot
import random
import turtle
import matplotlib.pyplot

gc.collect()
sys.stdout.write("\x01M %d\n" % gc.mem_alloc())

name = path.replace("\\", "/").rsplit("/", 1)[-1]   # also split Windows paths
if name.endswith(".py"):
    name = name[:-3]
if name in ("casioplot", "random", "bootstrap"):
    mode = "main"

try:
    if mode == "main":
        with open(path) as f:
            source = f.read()
        code = compile(source, path, "exec")
        del source
        gc.collect()
        exec(code, {"__name__": "__main__"})
    else:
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
