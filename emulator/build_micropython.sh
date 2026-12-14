#!/bin/sh
# Build the emulator's MicroPython 1.9.4 (the version of the calculator's Python app).
# The source is cloned from github.com/micropython/micropython (tag v1.9.4) into
# emulator/build/micropython-upstream on first use; set MICROPYTHON_SRC to use another tree.
#
#   sh emulator/build_micropython.sh           this machine's binary -> emulator/build/micropython-macos
#                                              (Linux: micropython-linux; in an MSYS2 MinGW 64-bit
#                                              shell on Windows: micropython-windows.exe)
#   sh emulator/build_micropython.sh --windows Windows 64-bit .exe, cross-compiled with mingw in Docker
#                                              -> emulator/build/micropython-windows.exe
#   sh emulator/build_micropython.sh --arm32   also 32-bit ARM in Docker -> emulator/build/micropython-arm32/micropython
#
# Changes to the unix port, to build on macOS and behave like the calculator:
#
# * py/persistentcode.c: mp_raw_code_save_file is also enabled on __APPLE__.
#
# * MICROPY_ASYNC_KBD_INTR 0. The unix port raises KeyboardInterrupt straight
#   from the SIGINT handler, wherever the C code is (inside malloc or the GC),
#   which corrupts memory: pressing AC twice could crash with SIGSEGV. With 0,
#   the interrupt is raised between bytecodes, as on small-device ports.
# * MICROPY_PY_URANDOM_EXTRA_FUNCS 1. randint, choice, etc. in C, as in the
#   calculator's random module (the -D flag alone is overridden by the port).
# * Windows port (ports/windows): the same URANDOM change, -Werror removed (new compilers warn
#   about old code), and its console handler also reacts to CTRL_BREAK_EVENT, which is how the
#   emulator sends AC (Ctrl+C cannot be sent to another process), and ignores a repeated AC
#   instead of exiting.
# * No bytearray built-in. The calculator has none:
#   programs that use it stop with "NameError: bytearray is not defined"
#   (seen on a CG100, ayush-jha-ai/Casio-CG100-Games commit 9c0e2f9).
# * No gc module. The calculator does not expose it, so a program's `import gc`
#   must raise ImportError (confirmed on a real CG100). The module's code is kept
#   but registered under the private name _emu_gc, so the harness
#   (runtime/bootstrap.py) can still read the heap for its baseline while
#   `import gc` from a program fails exactly as on the device. The garbage
#   collector itself (py/gc.c) is unaffected; only the Python-facing name changes.

set -e
HERE=$(cd "$(dirname "$0")" && pwd)
SRC=${MICROPYTHON_SRC:-"$HERE/build/micropython-upstream"}
BUILD="$HERE/build"
WORK="$BUILD/src"

if [ ! -d "$SRC/py" ]; then
    echo "Fetching MicroPython 1.9.4 source..."
    mkdir -p "$BUILD"
    git clone --quiet --depth 1 --branch v1.9.4 \
        https://github.com/micropython/micropython.git "$SRC"
fi

rm -rf "$WORK"
mkdir -p "$WORK"
# Tracked files as they are on disk, without any object files of earlier builds.
(cd "$SRC" && git ls-files -z | xargs -0 tar cf -) | tar -x -C "$WORK"

# macOS: enable the unix file-saving code (idempotent, so also fine on a tree that has it).
sed -i.orig 's/^#if defined(__i386__) || defined(__x86_64__) || defined(__unix__)$/& || defined(__APPLE__)/' "$WORK/py/persistentcode.c"
grep -q "defined(__unix__) || defined(__APPLE__)" "$WORK/py/persistentcode.c"

CFG="$WORK/ports/unix/mpconfigport.h"
sed -i.orig \
    -e 's/^#define MICROPY_ASYNC_KBD_INTR *(1)/#define MICROPY_ASYNC_KBD_INTR      (0)/' \
    -e 's/^#define MICROPY_PY_URANDOM *(1)/#define MICROPY_PY_URANDOM          (1)\
#define MICROPY_PY_URANDOM_EXTRA_FUNCS (1)/' "$CFG"
# No bytearray: remove the name from the built-ins (the type itself stays,
# as 1.9.4's array code needs it), so using it raises NameError.
sed -i.orig '/MP_QSTR_bytearray), MP_ROM_PTR(&mp_type_bytearray)/d' "$WORK/py/modbuiltins.c"
! grep -q "MP_QSTR_bytearray), MP_ROM_PTR" "$WORK/py/modbuiltins.c"
# No gc module for programs: register it under the private name _emu_gc instead
# of gc, so `import gc` raises ImportError (as on the device) while the harness
# reaches the heap functions via `import _emu_gc`. The collector itself is kept.
sed -i.orig 's/{ MP_ROM_QSTR(MP_QSTR_gc), MP_ROM_PTR(&mp_module_gc) }/{ MP_ROM_QSTR(MP_QSTR__emu_gc), MP_ROM_PTR(\&mp_module_gc) }/' "$WORK/py/objmodule.c"
grep -q "MP_QSTR__emu_gc), MP_ROM_PTR" "$WORK/py/objmodule.c"
! grep -q "MP_QSTR_gc), MP_ROM_PTR(&mp_module_gc)" "$WORK/py/objmodule.c"
grep -q "MICROPY_ASYNC_KBD_INTR      (0)" "$CFG"
grep -q "URANDOM_EXTRA_FUNCS (1)" "$CFG"

# Windows port patches (harmless for the other builds, which do not compile ports/windows).
WCFG="$WORK/ports/windows/mpconfigport.h"
sed -i.orig 's/^#define MICROPY_PY_URANDOM  *(1)/#define MICROPY_PY_URANDOM          (1)\
#define MICROPY_PY_URANDOM_EXTRA_FUNCS (1)/' "$WCFG"
sed -i.orig 's/ -Werror//' "$WORK/ports/windows/Makefile"
python3 - "$WORK/ports/windows/windows_mphal.c" <<'PY'
import sys
p = sys.argv[1]
s = open(p).read()
a = s.index("BOOL WINAPI console_sighandler")
b = s.index("void mp_hal_set_interrupt_char")
s = s[:a] + """BOOL WINAPI console_sighandler(DWORD evt) {
    // AC: the emulator sends CTRL_BREAK_EVENT (Ctrl+C cannot be sent to another
    // process group). A repeated AC is ignored instead of exiting.
    if (evt == CTRL_C_EVENT || evt == CTRL_BREAK_EVENT) {
        if (MP_STATE_VM(mp_pending_exception) != MP_OBJ_FROM_PTR(&MP_STATE_VM(mp_kbd_exception))) {
            mp_obj_exception_clear_traceback(MP_OBJ_FROM_PTR(&MP_STATE_VM(mp_kbd_exception)));
            MP_STATE_VM(mp_pending_exception) = MP_OBJ_FROM_PTR(&MP_STATE_VM(mp_kbd_exception));
        }
        return TRUE;
    }
    return FALSE;
}

""" + s[b:]
open(p, "w").write(s)
PY
grep -q "URANDOM_EXTRA_FUNCS (1)" "$WCFG"
grep -q "CTRL_BREAK_EVENT" "$WORK/ports/windows/windows_mphal.c"

FLAGS="PYTHON=python3 CWARN=-Wall MICROPY_PY_FFI=0 MICROPY_PY_BTREE=0 MICROPY_PY_USSL=0 MICROPY_PY_THREAD=0 MICROPY_PY_TERMIOS=0"

case "$(uname)" in
MINGW*|MSYS*)
    # Windows, in an MSYS2 "MinGW x64" shell with: pacman -S make mingw-w64-x86_64-gcc python git
    # (-static: the .exe needs no MinGW DLLs.)
    make -C "$WORK/ports/windows" -j4 LDFLAGS_MOD=-static >/dev/null 2>"$BUILD/win.log" || { tail -20 "$BUILD/win.log"; exit 1; }
    rm -f "$BUILD/micropython-windows.exe"
    cp "$WORK/ports/windows/micropython.exe" "$BUILD/micropython-windows.exe"
    ;;
Darwin|Linux)
    if [ "$(uname)" = "Darwin" ]; then OUT=micropython-macos; else OUT=micropython-linux; fi
    make -C "$WORK/mpy-cross" -j4 PYTHON=python3 CWARN=-Wall >/dev/null 2>"$BUILD/mac.log" || { tail -20 "$BUILD/mac.log"; exit 1; }
    make -C "$WORK/ports/unix" -j4 $FLAGS >/dev/null 2>"$BUILD/mac.log" || { tail -20 "$BUILD/mac.log"; exit 1; }
    # Replace, not overwrite: macOS kills a signed binary rewritten in place.
    rm -f "$BUILD/$OUT"
    cp "$WORK/ports/unix/micropython" "$BUILD/$OUT"
    "$BUILD/$OUT" -c "import urandom, sys; print('built $OUT:', sys.implementation, 'randint' in dir(urandom), 'bytearray' in dir(__import__('builtins')))"
    ;;
esac

if [ "$1" = "--windows" ]; then
    mkdir -p "$BUILD/win-out"
    docker run --rm -v "$WORK:/src:ro" -v "$BUILD/win-out:/out" debian:bookworm-slim sh -c "
        set -e
        apt-get update -qq >/dev/null
        apt-get install -y -qq --no-install-recommends gcc make libc6-dev python3 gcc-mingw-w64-x86-64 >/dev/null 2>&1
        mkdir /tmp/mp && cd /src && tar cf - . | tar xf - -C /tmp/mp && cd /tmp/mp
        make -C ports/windows -j4 CROSS_COMPILE=x86_64-w64-mingw32- PYTHON=python3 LDFLAGS_MOD=-static >/tmp/log 2>&1 || (tail -20 /tmp/log; exit 1)
        cp ports/windows/micropython.exe /out/micropython.exe"
    rm -f "$BUILD/micropython-windows.exe"
    mv "$BUILD/win-out/micropython.exe" "$BUILD/micropython-windows.exe"
    rmdir "$BUILD/win-out"
    echo "built Windows: $BUILD/micropython-windows.exe"
fi

if [ "$1" = "--arm32" ]; then
    mkdir -p "$BUILD/micropython-arm32"
    docker run --rm --platform linux/arm/v7 \
        -v "$WORK:/src:ro" -v "$BUILD/micropython-arm32:/out" \
        arm32v7/debian:bookworm-slim sh -c "
        set -e
        apt-get update -qq >/dev/null
        apt-get install -y -qq --no-install-recommends gcc make libc6-dev python3 >/dev/null 2>&1
        mkdir /tmp/mp && cd /src && tar cf - . | tar xf - -C /tmp/mp && cd /tmp/mp
        make -C mpy-cross clean >/dev/null; make -C ports/unix clean >/dev/null
        make -C mpy-cross -j4 CWARN=-Wall PYTHON=python3 >/tmp/log 2>&1 || (tail -20 /tmp/log; exit 1)
        make -C ports/unix -j4 PYTHON=python3 $FLAGS >/tmp/log 2>&1 || (tail -20 /tmp/log; exit 1)
        cp ports/unix/micropython /out/micropython
        /out/micropython -c \"import urandom, sys; print('built arm32:', sys.implementation, sys.maxsize, 'randint' in dir(urandom), 'bytearray' in dir(__import__('builtins')))\""
fi
