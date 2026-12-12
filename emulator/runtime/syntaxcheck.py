# Syntax check for the emulator's editor. Runs inside MicroPython 1.9.4, the
# calculator's interpreter, so the verdict is the calculator's too.
#
# Usage: micropython syntaxcheck.py < source.py
#
# Compiles the source from stdin without running it. Prints "OK", or the
# traceback MicroPython gives, which names the line: File "<editor>", line N.

import sys

try:
    compile(sys.stdin.read(), "<editor>", "exec")
except Exception as e:
    sys.print_exception(e)
else:
    print("OK")
