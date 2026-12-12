#!/bin/sh
# Double-click in Finder to open the GRAPH MATH+ emulator.
# Uses the project's .venv (see README: Requirements) if it exists, else python3.
cd "$(dirname "$0")" || exit 1
PY=python3
[ -x ../.venv/bin/python ] && PY=../.venv/bin/python
exec "$PY" graphmath.py "$@"
