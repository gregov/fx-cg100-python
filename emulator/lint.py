"""Linter for GRAPH MATH+ programs. No Tk: the editor calls it, and so can a test.

    problems = Linter(micropython_binary).lint(source, path)

Three layers:

1. Syntax: the source is compiled by the real MicroPython 1.9.4 (runtime/syntaxcheck.py),
   so a syntax error is one the calculator would report too. Without the binary the
   host's own parser stands in.
2. The calculator's rules (docs/python-app.md): ASCII only, 300 lines of 255 characters,
   which modules exist, no `if __name__ == "__main__":`, a usable file name.
3. Mistakes that a Python 3 parser accepts: undefined names, names a module does not have
   (`random.shuffle`), unused imports, `getkey()` compared with 0, float coordinates and
   bad arguments to the casioplot functions.
"""

import ast
import collections
import os
import re
import subprocess
import warnings

ERROR, WARNING, INFO = "error", "warning", "info"

# line is 1-based; col and end are 0-based character columns, end exclusive
# (None: to the end of the line). code is a short stable id, e.g. "undefined-name".
Problem = collections.namedtuple("Problem", "line col end severity code message")

HERE = os.path.dirname(os.path.abspath(__file__))
RUNTIME = os.path.join(HERE, "runtime")
SYNTAXCHECK = os.path.join(RUNTIME, "syntaxcheck.py")

MAX_LINES = 300       # the editor opens at most this many lines ...
MAX_COLUMNS = 255     # ... of at most this many characters (manual p. 99, 106)

# Modules on the calculator (docs/python-app.md). All are emulated.
CALC_MODULES = ("math", "random", "casioplot", "turtle", "matplotlib")
# casioplot as the manual gives it (the emulator's own file also exposes `sys`).
CASIOPLOT_API = {"show_screen": (0, 0), "clear_screen": (0, 0), "getkey": (0, 0),
                 "set_pixel": (2, 3), "get_pixel": (2, 2), "draw_string": (3, 5)}
SIZES = ("small", "medium", "large")
# The functions turtle and matplotlib.pyplot give (software manual). Used to flag
# names the calculator's version of these modules does not have.
TURTLE_API = frozenset((
    "pendown penup isdown pencolor pensize width right left setheading forward backward "
    "goto setposition setx sety home circle write shape speed showturtle hideturtle "
    "isvisible xcor ycor position distance towards heading reset clear").split())
PYPLOT_API = frozenset("show plot scatter bar hist arrow text axis grid".split())
# Calculator modules whose names we can list, keyed by the dotted module name.
LISTABLE_MODULES = {"turtle": TURTLE_API, "matplotlib.pyplot": PYPLOT_API}
# Modules whose "no such name" message is worth qualifying with "on the calculator",
# because the calculator's version is a subset of a module that also exists on a PC.
_CALC_FIRMWARE = ("random", "turtle", "matplotlib.pyplot")
# Used when the MicroPython binary cannot be asked.
FALLBACK_MODULES = {
    "math": "acos acosh asin asinh atan atan2 atanh ceil copysign cos cosh degrees e erf erfc "
            "exp expm1 fabs floor fmod frexp gamma isfinite isinf isnan ldexp lgamma log log10 "
            "log2 modf pi pow radians sin sinh sqrt tan tanh trunc",
    "random": "choice getrandbits randint random randrange seed uniform",
}
FALLBACK_BUILTINS = (
    "ArithmeticError AssertionError AttributeError BaseException EOFError Ellipsis Exception "
    "GeneratorExit ImportError IndentationError IndexError KeyError KeyboardInterrupt "
    "LookupError MemoryError NameError NotImplemented NotImplementedError OSError "
    "OverflowError RuntimeError StopAsyncIteration StopIteration SyntaxError SystemExit "
    "TypeError UnicodeError ValueError ZeroDivisionError __build_class__ __import__ abs all "
    "any bin bool bytes callable chr classmethod compile complex delattr dict dir divmod "
    "enumerate eval exec filter float frozenset getattr globals hasattr hash hex id input "
    "int isinstance issubclass iter len list locals map max memoryview min next object oct "
    "open ord pow print property range repr reversed round set setattr slice sorted "
    "staticmethod str sum super tuple type zip")
MODULE_GLOBALS = ("__name__", "__file__", "__class__")
# Builtins the real fx-CG100 firmware lacks (measured by HWPROBE, storage/probe), even
# though the emulator's fuller MicroPython 1.9.4 build provides several of them. Flagged so
# code that would crash on the device is caught here too. (bytearray is already missing from
# the emulator's own build, so it raised "undefined name" before; listing it here gives the
# clearer "not on the calculator" message instead.)
DEVICE_MISSING_BUILTINS = frozenset(
    "bytearray memoryview frozenset enumerate filter reversed property compile format".split())

MAIN_GUARD_MSG = ('The calculator imports scripts, so __name__ is the module name and this '
                  'block never runs. Call main() at the end of the file instead.')


def _p(line, col, end, severity, code, message):
    return Problem(line, col, end, severity, code, message)


class Linter:
    def __init__(self, micropython=None, runtime=RUNTIME):
        self.micropython = micropython if micropython and os.access(micropython, os.X_OK) else None
        self.runtime = runtime
        self._info = None          # (builtins, {module: names}), asked of MicroPython once
        self._sibling_cache = {}   # path -> (mtime, names or None)

    # ---- entry point ----------------------------------------------------

    def lint(self, source, path=None):
        """Problems in `source`, sorted by position. `path` (optional) is where the file
        lives: its name is checked and its folder's other .py files are the modules it
        may import."""
        lines = source.split("\n")
        problems = []
        problems += self._file_name(path)
        problems += self._text_rules(lines)
        syntax = self._syntax(source, lines)
        problems += syntax
        if not any(p.severity == ERROR and p.code == "syntax" for p in syntax):
            tree = self._parse(source)
            if tree is not None:
                problems += _Checker(self, tree, lines, path).run()
        problems.sort(key=lambda p: (p.line, p.col, p.code))
        return problems

    # ---- layer 1: syntax ------------------------------------------------

    def _syntax(self, source, lines):
        if self.micropython:
            try:
                run = subprocess.run([self.micropython, SYNTAXCHECK], input=source.encode("utf-8", "replace"),
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=10)
            except (OSError, subprocess.SubprocessError):
                run = None
            if run is not None:
                out = run.stdout.decode("utf-8", "replace").replace("\r\n", "\n")
                if out.strip() == "OK":
                    return []
                m = re.search(r'File "<editor>", line (\d+)\n(\w+)(?:: (.*))?', out)
                if m:
                    return [self._syntax_problem(int(m.group(1)), m.group(2), m.group(3) or "", lines)]
                if "MemoryError" in out:
                    return [_p(1, 0, None, WARNING, "memory",
                               "MicroPython ran out of memory compiling this file.")]
                # No answer we understand: fall back to the host parser below.
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                ast.parse(source)
        except SyntaxError as e:
            return [self._syntax_problem(e.lineno or 1, "IndentationError" if isinstance(e, IndentationError)
                                         else "SyntaxError", e.msg or "invalid syntax", lines)]
        except ValueError:
            return [_p(1, 0, None, ERROR, "syntax", "The source contains a null byte.")]
        return []

    def _syntax_problem(self, line, kind, msg, lines):
        text = lines[line - 1] if 0 < line <= len(lines) else ""
        hint = None
        if re.search(r"""(?<![\w.])[fF][rR]?["']""", text):
            hint = "f-strings are not supported by MicroPython 1.9.4; use '%d' % x or '{}'.format(x)"
        elif ":=" in text:
            hint = "the := operator is not supported by MicroPython 1.9.4"
        elif re.match(r"\s*print\s+[^\s(=]", text):
            hint = "print is a function: write print(...)"
        elif kind == "SyntaxError" and msg == "invalid syntax":
            hint = "invalid syntax (if the line looks right, look at the line above: an unclosed bracket?)"
        message = hint or ("%s: %s" % (kind, msg) if msg else kind)
        if hint is None and kind != "SyntaxError":
            message = "%s: %s" % (kind, msg)
        indent = len(text) - len(text.lstrip())
        return _p(line, indent, None, ERROR, "syntax", message)

    def _parse(self, source):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                return ast.parse(source)
        except (SyntaxError, ValueError, RecursionError, MemoryError):
            return None

    # ---- layer 2: the calculator's rules --------------------------------

    def _file_name(self, path):
        if not path:
            return []
        name = os.path.basename(path)
        if not name.endswith(".py"):
            return []
        stem = name[:-3]
        out = []
        if re.search(r'[\\/:*?"<>|.]', stem):
            out.append(_p(1, 0, 0, ERROR, "file-name",
                          'The file name may not contain \\ / : * ? " < > | or a dot (manual p. 105).'))
        if any(ord(c) > 126 for c in stem):
            out.append(_p(1, 0, 0, ERROR, "file-name", "The file name must be ASCII (manual p. 106)."))
        if stem[:1].isdigit():
            out.append(_p(1, 0, 0, ERROR, "file-name",
                          "A name starting with a digit cannot be imported (SyntaxError): "
                          "the calculator runs scripts by importing them."))
        if stem in CALC_MODULES + ("builtins", "sys"):
            out.append(_p(1, 0, 0, WARNING, "file-name",
                          "This file name hides the '%s' module from the program's other files." % stem))
        if len(stem) > 8:
            out.append(_p(1, 0, 0, INFO, "file-name",
                          "The storage screen shows names longer than 8 characters shortened "
                          "(%s~1.py); the file itself keeps its name." % stem[:6]))
        return out

    def _text_rules(self, lines):
        out = []
        n = len(lines) - (1 if lines and lines[-1] == "" else 0)
        if n > MAX_LINES:
            out.append(_p(MAX_LINES + 1, 0, None, WARNING, "too-many-lines",
                          "The file has %d lines. The calculator's editor opens at most %d "
                          "(a longer file can still be imported)." % (n, MAX_LINES)))
        tab_lines, space_lines = [], 0
        for i, text in enumerate(lines, 1):
            if len(text) > MAX_COLUMNS:
                out.append(_p(i, MAX_COLUMNS, len(text), WARNING, "line-too-long",
                              "The line has %d characters. The calculator's editor opens at most %d "
                              "(a longer line can still be imported)." % (len(text), MAX_COLUMNS)))
            m = re.search(r"[^\x00-\x7f]+", text)
            if m:
                out.append(_p(i, m.start(), m.end(), WARNING, "non-ascii",
                              "Non-ASCII character %r (U+%04X). The calculator shows non-ASCII text "
                              "as blanks or garbage (manual p. 106)." % (m.group()[0], ord(m.group()[0]))))
            lead = re.match(r"[ \t]*", text).group()
            if "\t" in lead:
                tab_lines.append(i)
            elif lead and text.strip():
                space_lines += 1
        if tab_lines and space_lines:
            for i in tab_lines:
                out.append(_p(i, 0, len(re.match(r"[ \t]*", lines[i - 1]).group()), WARNING, "mixed-indent",
                              "Tabs and spaces are both used to indent. The calculator turns each tab "
                              "into two spaces, which can change the block structure."))
        return out

    # ---- what the modules offer ----------------------------------------

    def module_names(self, module):
        """Public names of a calculator module, or None for one we cannot list."""
        if module == "casioplot":
            return set(CASIOPLOT_API)
        if module in LISTABLE_MODULES:
            return set(LISTABLE_MODULES[module])
        names = self._module_info()[1].get(module)
        return names

    def builtin_names(self):
        return self._module_info()[0]

    def _module_info(self):
        if self._info is None:
            builtins = set(FALLBACK_BUILTINS.split())
            mods = {m: set(v.split()) for m, v in FALLBACK_MODULES.items()}
            if self.micropython:
                env = dict(os.environ, MICROPYPATH=self.runtime)
                code = ("import builtins, math, random\n"
                        "print(' '.join(dir(builtins)))\n"
                        "print(' '.join(n for n in dir(math) if n[0] != '_'))\n"
                        "print(' '.join(n for n in dir(random) if n[0] != '_'))\n")
                try:
                    run = subprocess.run([self.micropython, "-c", code], env=env, timeout=10,
                                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
                    rows = run.stdout.decode("utf-8", "replace").splitlines()
                    if run.returncode == 0 and len(rows) == 3:
                        builtins = set(rows[0].split())
                        mods = {"math": set(rows[1].split()), "random": set(rows[2].split())}
                except (OSError, subprocess.SubprocessError):
                    pass
            self._info = (builtins, mods)
        return self._info

    def sibling(self, folder, name):
        """Top-level names of folder/name.py (None if it does not exist or cannot be read).
        A star import it makes is followed. The entry `None` inside the set means a name
        could not be worked out (a star import of something unknown)."""
        if not folder:
            return None
        path = os.path.join(folder, name + ".py")
        try:
            mtime = os.stat(path).st_mtime
        except OSError:
            return None
        hit = self._sibling_cache.get(path)
        if hit and hit[0] == mtime:
            return hit[1]
        names = None
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    tree = ast.parse(f.read())
            names = set(_binds(tree.body))
            self._sibling_cache[path] = (mtime, names)       # guards against import cycles
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.level == 0 and \
                        any(a.name == "*" for a in node.names):
                    names |= self.star_names(node.module, folder)
        except (OSError, SyntaxError, ValueError, RecursionError):
            names = None
        self._sibling_cache[path] = (mtime, names)
        return names

    def star_names(self, module, folder):
        """Names `from module import *` brings in; {None} when they cannot be known."""
        if module == "casioplot":
            return set(CASIOPLOT_API)
        if module in LISTABLE_MODULES:
            return set(LISTABLE_MODULES[module])
        if module in ("math", "random"):
            return set(self.module_names(module) or ()) or {None}
        names = self.sibling(folder, module) if module else None
        if names is None:
            return {None}
        return {n for n in names if n is None or not n.startswith("_")}


# ---- helpers on the syntax tree -------------------------------------------------

_SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda,
           ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)


def _binds(body):
    """Names bound directly in a scope: assignments, loops, imports, defs, `as` names.
    Does not look inside nested functions, classes or comprehensions."""
    names = []
    stack = list(body) if isinstance(body, list) else [body]
    while stack:
        n = stack.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.append(n.name)
            continue
        if isinstance(n, _SCOPES):
            continue
        if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            names.append(n.id)
        elif isinstance(n, ast.Import):
            names += [(a.asname or a.name).split(".")[0] for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            names += [a.asname or a.name for a in n.names if a.name != "*"]
        elif isinstance(n, ast.ExceptHandler) and n.name:
            names.append(n.name)
        stack.extend(ast.iter_child_nodes(n))
    return names


def _arg_names(args):
    out = [a.arg for a in args.posonlyargs + args.args + args.kwonlyargs]
    out += [a.arg for a in (args.vararg, args.kwarg) if a]
    return out


class _Scope:
    def __init__(self, kind, names, parent):
        self.kind, self.names, self.parent = kind, set(names), parent


class _Checker(ast.NodeVisitor):
    """Walks one parsed file: names, imports, calls."""

    def __init__(self, linter, tree, lines, path):
        self.linter, self.tree, self.lines = linter, tree, lines
        self.folder = os.path.dirname(os.path.abspath(path)) if path else None
        self.out = []
        self.builtins = (linter.builtin_names() - DEVICE_MISSING_BUILTINS) | set(MODULE_GLOBALS)
        self.scope = None
        self.names_unknown = False      # a star import we cannot list: do not report names
        self.used = set()               # every name loaded anywhere
        self.module_alias = {}          # "random" -> "random" for `import random`
        self.cp_funcs = {}              # local name -> casioplot function it stands for
        self.defs = set()               # functions and classes the file defines itself
        self.optional = 0               # inside try: ... except ImportError
        self.getkey_names = set()       # names that are only ever assigned getkey()
        self.imports = []               # (node, alias, bound name, optional)
        self.bad_imports = set()        # id(alias) of imports already reported as errors
        self.star_bound = set()         # names that star imports bring in
        self.rebound = set()            # names assigned, or defined, besides an import

    # -- bookkeeping --

    def err(self, node, severity, code, message, whole_line=False):
        line = node.lineno
        text = self.lines[line - 1] if line <= len(self.lines) else ""
        col, end = self._cols(node, text)
        if whole_line:
            col, end = len(text) - len(text.lstrip()), None
        self.out.append(_p(line, col, end, severity, code, message))

    @staticmethod
    def _cols(node, text):
        """ast columns are UTF-8 byte offsets; the editor wants character columns."""
        raw = text.encode("utf-8", "replace")
        col = len(raw[:node.col_offset].decode("utf-8", "replace"))
        end = None
        if getattr(node, "end_lineno", node.lineno) == node.lineno and node.end_col_offset is not None:
            end = len(raw[:node.end_col_offset].decode("utf-8", "replace"))
        return col, end

    def run(self):
        tree = self.tree
        self.prepare(tree)
        names = set(_binds(tree.body)) | self.star_bound
        for n in ast.walk(tree):                         # `global x` in a function binds x here
            if isinstance(n, ast.Global):
                names.update(n.names)
        self.scope = _Scope("module", names, None)
        for stmt in tree.body:
            self.visit(stmt)
        self.unused_imports()
        return self.out

    def prepare(self, tree):
        """Facts needed before the walk: what `getkey()` is assigned to, own definitions."""
        kinds = collections.defaultdict(set)
        handled = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Assign) and self.is_call(n.value, "getkey"):
                for t in n.targets:
                    if isinstance(t, ast.Name):
                        kinds[t.id].add("getkey")
                        handled.add(id(t))
            elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                self.defs.add(n.name)
                if not isinstance(n, ast.ClassDef):
                    for a in _arg_names(n.args):
                        kinds[a].add("other")
            elif isinstance(n, ast.Lambda):
                for a in _arg_names(n.args):
                    kinds[a].add("other")
        for n in ast.walk(tree):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and id(n) not in handled:
                kinds[n.id].add("other")
        self.getkey_names = {k for k, v in kinds.items() if v == {"getkey"}}
        self.rebound = {k for k, v in kinds.items() if "other" in v}
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                self.rebound.add(n.name)
            elif isinstance(n, ast.Import):
                for a in n.names:
                    if a.name == "matplotlib.pyplot" and a.asname:
                        self.module_alias[a.asname] = "matplotlib.pyplot"
                        continue
                    top = a.name.split(".")[0]
                    if "." not in a.name and self.module_kind(top):
                        self.module_alias[a.asname or top] = top
            elif isinstance(n, ast.ImportFrom) and n.level == 0:
                module = n.module or ""
                kind = self.module_kind(module.split(".")[0])
                for a in n.names:
                    if a.name == "*":
                        names = self.linter.star_names(module, self.folder) if kind else {None}
                        if None in names:
                            self.names_unknown = True
                        self.star_bound.update(x for x in names if x)
                        if module == "casioplot":
                            self.cp_funcs.update((x, x) for x in CASIOPLOT_API)
                    elif module == "casioplot" and a.name in CASIOPLOT_API:
                        self.cp_funcs[a.asname or a.name] = a.name

    @staticmethod
    def is_call(node, name):
        return isinstance(node, ast.Call) and (
            (isinstance(node.func, ast.Name) and node.func.id == name) or
            (isinstance(node.func, ast.Attribute) and node.func.attr == name))

    # -- scopes and names --

    def lookup(self, name):
        s, first = self.scope, True
        while s:
            if (first or s.kind != "class") and name in s.names:
                return True
            first, s = False, s.parent
        return name in self.builtins

    def push(self, kind, names):
        self.scope = _Scope(kind, names, self.scope)

    def pop(self):
        self.scope = self.scope.parent

    def visit_Name(self, node):
        if isinstance(node.ctx, ast.Load):
            self.used.add(node.id)
            if not self.names_unknown and not self.lookup(node.id):
                if node.id in DEVICE_MISSING_BUILTINS:
                    self.err(node, ERROR, "undefined-name",
                             "'%s' is not a builtin on the calculator; its MicroPython lacks it."
                             % node.id)
                else:
                    self.err(node, ERROR, "undefined-name", "Undefined name '%s'." % node.id)

    def visit_FunctionDef(self, node):
        for d in node.decorator_list:
            self.visit(d)
        self.visit(node.args)            # defaults and annotations run in the enclosing scope
        if node.returns:
            self.visit(node.returns)
        self.push("function", _arg_names(node.args) + _binds(node.body))
        for stmt in node.body:
            self.visit(stmt)
        self.pop()

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_arguments(self, node):
        for d in node.defaults + [d for d in node.kw_defaults if d]:
            self.visit(d)
        for a in node.posonlyargs + node.args + node.kwonlyargs + [x for x in (node.vararg, node.kwarg) if x]:
            if a.annotation:
                self.visit(a.annotation)

    def visit_Lambda(self, node):
        self.visit(node.args)
        self.push("function", _arg_names(node.args))
        self.visit(node.body)
        self.pop()

    def visit_ClassDef(self, node):
        for e in node.decorator_list + node.bases + [k.value for k in node.keywords]:
            self.visit(e)
        self.push("class", _binds(node.body))
        for stmt in node.body:
            self.visit(stmt)
        self.pop()

    def _comprehension(self, node):
        names = []
        for g in node.generators:
            names += _binds(g.target)
        self.push("function", names)
        for g in node.generators:
            self.visit(g.iter)
            for c in g.ifs:
                self.visit(c)
        for e in ([node.key, node.value] if isinstance(node, ast.DictComp) else [node.elt]):
            self.visit(e)
        self.pop()

    visit_ListComp = visit_SetComp = visit_DictComp = visit_GeneratorExp = _comprehension

    def visit_Try(self, node):
        optional = any(self._catches_import_error(h) for h in node.handlers)
        self.optional += optional
        for stmt in node.body:
            self.visit(stmt)
        self.optional -= optional
        for part in (node.handlers, node.orelse, node.finalbody):
            for stmt in part:
                self.visit(stmt)

    @staticmethod
    def _catches_import_error(handler):
        t = handler.type
        if t is None:
            return True
        for n in (t.elts if isinstance(t, ast.Tuple) else [t]):
            if isinstance(n, ast.Name) and n.id in ("ImportError", "Exception", "BaseException"):
                return True
        return False

    # -- language features MicroPython 1.9.4 lacks (the host parser may accept them) --

    def visit_JoinedStr(self, node):
        self.err(node, ERROR, "syntax", "f-strings are not supported by MicroPython 1.9.4; "
                                         "use '%d' % x or '{}'.format(x)")

    def visit_NamedExpr(self, node):
        self.err(node, ERROR, "syntax", "the := operator is not supported by MicroPython 1.9.4")
        self.generic_visit(node)

    # -- imports --

    def visit_Import(self, node):
        for a in node.names:
            self.imports.append((a, a.asname or a.name.split(".")[0], self.optional > 0))
            self.check_module(a, a.name, [a])

    def visit_ImportFrom(self, node):
        names = [a for a in node.names if a.name != "*"]
        if node.level:
            if not self.optional:
                self.err(node, ERROR, "import", "Relative imports do not work: the calculator has no packages.")
            self.bad_imports.update(id(a) for a in names)
            return
        module = node.module or ""
        kind = self.check_module(node, module, names)
        for a in names:
            self.imports.append((a, a.asname or a.name, self.optional > 0))
            if kind in ("math", "random", "casioplot", "sibling", "calc") and not self.optional:
                have = self.module_members(kind, module)
                if have is not None and a.name not in have:
                    self.bad_imports.add(id(a))
                    self.err(a, ERROR, "import", "Module '%s' has no name '%s'%s." % (
                        module, a.name, " on the calculator" if module in _CALC_FIRMWARE else ""))

    def module_members(self, kind, module):
        if kind == "sibling":
            names = self.linter.sibling(self.folder, module)
            return None if names is None or None in names else names
        return self.linter.module_names(module)

    def module_kind(self, top):
        """"math"/"random"/"casioplot" for those modules, "calc" for the other calculator
        modules (turtle, matplotlib), "sibling" for a .py file in the program's folder, else
        None. Listable names come from module_names(), not from this kind."""
        if top in ("math", "random", "casioplot"):
            return top
        if top in CALC_MODULES:
            return "calc"
        if self.folder and os.path.isfile(os.path.join(self.folder, top + ".py")):
            return "sibling"
        return None

    def check_module(self, node, dotted, aliases):
        """Report a module the calculator lacks; return module_kind() of it."""
        top = dotted.split(".")[0]
        kind = self.module_kind(top)
        if self.optional:
            return kind
        if kind == "calc":
            if top == "matplotlib" and dotted not in ("matplotlib", "matplotlib.pyplot"):
                self.bad_imports.update(id(a) for a in aliases)
                self.err(node, ERROR, "import", "Only matplotlib.pyplot exists on the calculator.")
        elif kind is None:
            if top == "time":
                msg = "The calculator has no time module; programs pace themselves with empty loops."
            else:
                msg = ("No module named '%s' on the calculator. It has math, random, casioplot, turtle, "
                       "matplotlib.pyplot%s." % (top, ", and the .py files stored next to the program"
                                                 if self.folder else ""))
            self.bad_imports.update(id(a) for a in aliases)
            self.err(node, ERROR, "import", msg)
        return kind

    def unused_imports(self):
        for alias, bound, optional in self.imports:
            if bound in self.used or optional or id(alias) in self.bad_imports or self.is_exported(bound):
                continue
            what = alias.name if not alias.asname else "%s as %s" % (alias.name, alias.asname)
            self.err(alias, WARNING, "unused-import",
                     "'%s' is imported but never used (every import takes up heap)." % what)

    def is_exported(self, name):
        for n in self.tree.body:
            if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "__all__" for t in n.targets):
                return any(isinstance(e, ast.Constant) and e.value == name
                           for e in ast.walk(n.value))
        return False

    # -- attributes, calls, comparisons --

    def visit_Attribute(self, node):
        base = node.value
        if isinstance(base, ast.Name) and isinstance(node.ctx, ast.Load):
            module = self.module_alias.get(base.id)
            if module and self.only_binding(base.id):
                kind = "sibling" if self.module_kind(module.split(".")[0]) == "sibling" else module
                have = self.module_members(kind, module)
                if have is not None and node.attr not in have and not node.attr.startswith("__"):
                    self.err(node, ERROR, "no-attribute", "Module '%s' has no attribute '%s'%s." % (
                        module, node.attr, " on the calculator" if module in _CALC_FIRMWARE else ""))
        self.generic_visit(node)

    def only_binding(self, name):
        """True if `name` is bound only by its import (never reassigned, a parameter or a def)."""
        return name not in self.rebound

    def visit_Call(self, node):
        name = None
        f = node.func
        if isinstance(f, ast.Name) and self.cp_funcs.get(f.id) and f.id not in self.defs:
            name = self.cp_funcs[f.id]
        elif isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.attr in CASIOPLOT_API \
                and self.module_alias.get(f.value.id) == "casioplot":
            name = f.attr
        if name:
            self.check_casioplot_call(node, name)
        self.generic_visit(node)

    def check_casioplot_call(self, node, name):
        lo, hi = CASIOPLOT_API[name]
        if any(isinstance(a, ast.Starred) for a in node.args) or any(k.arg is None for k in node.keywords):
            return
        count = len(node.args) + len(node.keywords)
        if not lo <= count <= hi:
            want = str(lo) if lo == hi else "%d to %d" % (lo, hi)
            self.err(node, ERROR, "call", "%s() takes %s arguments, not %d." % (name, want, count))
            return
        order = {"set_pixel": "x y colour", "get_pixel": "x y",
                 "draw_string": "x y s colour size"}.get(name, "").split()
        args = dict(zip(order, node.args))
        args.update({k.arg: k.value for k in node.keywords})
        for key in ("x", "y"):
            if key in args:
                bad = self.floaty(args[key])
                if bad is not None:
                    self.err(bad, WARNING, "float-coordinate",
                             "%s may be a float (/ gives a float): coordinates must be int. "
                             "Use // or int()." % key)
        if "s" in args and isinstance(args["s"], ast.Constant) and not isinstance(args["s"].value, str):
            self.err(args["s"], ERROR, "call", "draw_string's text must be a str; use str(...).")
        if "colour" in args:
            self.check_colour(args["colour"])
        if "size" in args and isinstance(args["size"], ast.Constant) and args["size"].value not in SIZES:
            self.err(args["size"], ERROR, "call", "size must be 'small', 'medium' or 'large'.")

    def floaty(self, node):
        """The part of an expression that makes it a float, looking through arithmetic
        but not into calls (int(x / 2) is fine)."""
        if isinstance(node, ast.Constant) and isinstance(node.value, float):
            return node
        if isinstance(node, ast.BinOp):
            if isinstance(node.op, ast.Div):
                return node
            return self.floaty(node.left) or self.floaty(node.right)
        if isinstance(node, ast.UnaryOp):
            return self.floaty(node.operand)
        if isinstance(node, ast.IfExp):
            return self.floaty(node.body) or self.floaty(node.orelse)
        return None

    def check_colour(self, node):
        if isinstance(node, (ast.Tuple, ast.List)):
            if len(node.elts) != 3:
                self.err(node, ERROR, "call", "A colour is three numbers (r, g, b).")
                return
            for e in node.elts:
                if isinstance(e, ast.Constant) and isinstance(e.value, (int, float)):
                    if isinstance(e.value, float) or not 0 <= e.value <= 255:
                        self.err(e, ERROR, "call", "Colour components are integers from 0 to 255.")
                else:
                    bad = self.floaty(e)
                    if bad is not None:
                        self.err(bad, WARNING, "float-coordinate", "Colour components must be int.")
        elif isinstance(node, ast.Constant):
            self.err(node, ERROR, "call", "A colour is a tuple (r, g, b), not %s." % type(node.value).__name__)

    def visit_Compare(self, node):
        left = node.left
        for op, right in zip(node.ops, node.comparators):
            for a, b in ((left, right), (right, left)):
                if not (self.is_call(a, "getkey") or (isinstance(a, ast.Name) and a.id in self.getkey_names)):
                    continue
                if not (isinstance(b, ast.Constant) and type(b.value) is int):
                    continue
                if isinstance(op, (ast.Eq, ast.NotEq)) and b.value == 0:
                    self.err(node, WARNING, "getkey-none",
                             "getkey() returns None, not 0, when no key is down: this test is "
                             "always %s. Test for None, or just `if k:`." % ("False" if isinstance(op, ast.Eq) else "True"))
                elif isinstance(op, (ast.Lt, ast.LtE, ast.Gt, ast.GtE)):
                    self.err(node, WARNING, "getkey-none",
                             "getkey() returns None when no key is down, and comparing None with "
                             "a number raises TypeError. Check `k is not None` first.")
                break
            left = right
        self.generic_visit(node)

    def visit_If(self, node):
        t = node.test
        if self.scope.kind == "module" and isinstance(t, ast.Compare) and len(t.ops) == 1 \
                and isinstance(t.ops[0], ast.Eq):
            sides = [t.left, t.comparators[0]]
            if any(isinstance(s, ast.Name) and s.id == "__name__" for s in sides) and \
                    any(isinstance(s, ast.Constant) and s.value == "__main__" for s in sides):
                self.err(node, WARNING, "main-guard", MAIN_GUARD_MSG, whole_line=True)
        self.generic_visit(node)
