"""Source instrumentation for the emulator's debugger (runs on the host, CPython 3.10+).

MicroPython 1.9.4 has no ``sys.settrace``, ``locals()`` inside a function returns the
module globals (not the function's locals), and exceptions carry no frame. So a debugger
cannot run inside the interpreter and there is no way to read a frame after the fact. The
host side instead rewrites the program's source before running it:

* a hook ``_dbg(line, frame)`` is inserted before every statement, so the running program
  stops itself at breakpoints and while stepping;
* because ``locals()`` is unusable, every local binding is mirrored into a per-function
  dict ``_dbgf`` (seeded with the parameters, updated after each assignment), which the
  hook hands back for the variables view and uses as the namespace for ``eval``;
* the hook is given the ORIGINAL line number as a literal, so breakpoints and the
  current-line marker use the real source lines and no line map is needed;
* ``_dbg_push(name, _dbgf)``/``_dbg_pop()`` maintain the call stack (each frame's name
  and its mirror dict), for Step Over, Step Out and the stack-trace view.

The transformed text is fed straight to MicroPython (bootstrap.py "debug" mode); it is
never shown to the user, who always sees the original file. The MicroPython side of the
hook is emulator/runtime/_dbg.py.

Only the entry file is instrumented; imported modules run unchanged (v1).

    new_source, stop_lines = instrument(source, path)
"""

import ast

FRAME = "_dbgf"          # per-function mirror dict of locals (single leading _: no name-mangling in methods)
MODULE_FRAME = "globals()"   # at module level the "locals" are the globals themselves

_PRELUDE = "from _dbg import _dbg, _dbg_push, _dbg_pop\n"


def instrument(source, path="<program>"):
    """Return (instrumented_source, stop_lines).

    stop_lines is the sorted set of original line numbers that carry a stop point, so the
    editor can snap a breakpoint set on a blank or comment line to the next real line.
    Raises SyntaxError if the source does not parse.
    """
    tree = ast.parse(source, path)
    inst = _Instrumenter()
    tree.body = inst.body(tree.body, MODULE_FRAME, in_func=False)
    ast.fix_missing_locations(tree)
    return _PRELUDE + ast.unparse(tree) + "\n", sorted(inst.stop_lines)


def _stmt(src):
    """Parse a one-statement snippet into its AST node."""
    return ast.parse(src).body[0]


def _target_names(node):
    """Simple Name ids bound by an assignment/for target, one level of tuple/list unpack."""
    if isinstance(node, ast.Name):
        return [node.id]
    if isinstance(node, (ast.Tuple, ast.List)):
        names = []
        for elt in node.elts:
            if isinstance(elt, ast.Name):
                names.append(elt.id)
            elif isinstance(elt, ast.Starred) and isinstance(elt.value, ast.Name):
                names.append(elt.value.id)
        return names
    return []


def _bound_names(stmt):
    """Top-level local names a leaf statement binds (for the locals mirror)."""
    if isinstance(stmt, ast.Assign):
        names = []
        for t in stmt.targets:
            names += _target_names(t)
        return names
    if isinstance(stmt, ast.AugAssign):
        return _target_names(stmt.target)
    if isinstance(stmt, ast.AnnAssign):
        return _target_names(stmt.target) if stmt.value is not None else []
    if isinstance(stmt, ast.Import):
        return [(a.asname or a.name.split(".")[0]) for a in stmt.names]
    if isinstance(stmt, ast.ImportFrom):
        return [(a.asname or a.name) for a in stmt.names if a.name != "*"]
    if isinstance(stmt, (ast.FunctionDef, ast.ClassDef)):
        return [stmt.name]
    return []


class _Instrumenter:
    def __init__(self):
        self.stop_lines = set()

    def body(self, stmts, frame, in_func):
        """Instrument a list of statements: a stop point before each, locals mirrored after."""
        out = []
        for s in stmts:
            self.stop_lines.add(s.lineno)
            out.append(_stmt("_dbg(%d, %s)" % (s.lineno, frame)))
            out.append(self.transform(s, frame, in_func))
            if in_func:
                for name in _bound_names(s):
                    out.append(_stmt("%s[%r] = %s" % (FRAME, name, name)))
                if isinstance(s, ast.Delete):
                    for t in s.targets:
                        if isinstance(t, ast.Name):
                            out.append(_stmt("%s.pop(%r, None)" % (FRAME, t.id)))
        return out

    def transform(self, s, frame, in_func):
        """Recurse into a statement's own sub-bodies; leaf statements pass through."""
        if isinstance(s, ast.FunctionDef):
            return self._function(s)
        if isinstance(s, ast.ClassDef):
            # Don't stop at class-body statements (no usable namespace), but do
            # instrument the methods defined inside.
            s.body = [self._function(n) if isinstance(n, ast.FunctionDef) else n
                      for n in s.body]
            return s
        if isinstance(s, ast.For):
            s.body = self._loop_body(s.target, s.body, frame, in_func)
            s.orelse = self.body(s.orelse, frame, in_func)
            return s
        if isinstance(s, ast.While):
            s.body = self.body(s.body, frame, in_func)
            s.orelse = self.body(s.orelse, frame, in_func)
            return s
        if isinstance(s, ast.If):
            s.body = self.body(s.body, frame, in_func)
            s.orelse = self.body(s.orelse, frame, in_func)
            return s
        if isinstance(s, ast.With):
            prefix = self._with_mirrors(s.items, frame, in_func)
            s.body = prefix + self.body(s.body, frame, in_func)
            return s
        if isinstance(s, ast.Try):
            s.body = self.body(s.body, frame, in_func)
            s.orelse = self.body(s.orelse, frame, in_func)
            s.finalbody = self.body(s.finalbody, frame, in_func)
            s.handlers = [self._handler(h, frame, in_func) for h in s.handlers]
            return s
        return s

    def _function(self, f):
        params = [a.arg for a in getattr(f.args, "posonlyargs", [])] + \
                 [a.arg for a in f.args.args] + [a.arg for a in f.args.kwonlyargs]
        if f.args.vararg:
            params.append(f.args.vararg.arg)
        if f.args.kwarg:
            params.append(f.args.kwarg.arg)
        seed = "{%s}" % ", ".join("%r: %s" % (p, p) for p in params)
        inner = self.body(f.body, FRAME, in_func=True)
        try_node = _stmt("try:\n pass\nfinally:\n _dbg_pop()")
        try_node.body = inner
        f.body = [_stmt("%s = %s" % (FRAME, seed)),
                  _stmt("_dbg_push(%r, %s)" % (f.name, FRAME)), try_node]
        return f

    def _loop_body(self, target, body, frame, in_func):
        body = self.body(body, frame, in_func)
        if in_func:
            mirrors = [_stmt("%s[%r] = %s" % (FRAME, n, n)) for n in _target_names(target)]
            return mirrors + body
        return body

    def _with_mirrors(self, items, frame, in_func):
        if not in_func:
            return []
        out = []
        for it in items:
            if it.optional_vars is not None:
                for n in _target_names(it.optional_vars):
                    out.append(_stmt("%s[%r] = %s" % (FRAME, n, n)))
        return out

    def _handler(self, h, frame, in_func):
        inner = self.body(h.body, frame, in_func)
        if in_func and h.name:
            inner = [_stmt("%s[%r] = %s" % (FRAME, h.name, h.name))] + inner
        h.body = inner
        return h
