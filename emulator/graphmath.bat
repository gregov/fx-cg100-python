@echo off
rem Double-click to open the GRAPH MATH+ emulator. Needs Python 3.10+ with Pillow (pip install pillow).
cd /d "%~dp0"
where py >nul 2>&1 && (py -3 graphmath.py %*) || (python graphmath.py %*)
if errorlevel 1 pause
