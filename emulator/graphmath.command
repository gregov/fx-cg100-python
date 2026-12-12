#!/bin/sh
# Double-click in Finder to open the GRAPH MATH+ emulator.
cd "$(dirname "$0")" && exec python3 graphmath.py "$@"
