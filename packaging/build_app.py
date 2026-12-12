#!/usr/bin/env python3
"""Builds the double-clickable app for the OS this runs on, with PyInstaller.

    python3 packaging/build_app.py VERSION [--micropython PATH] [--out DIR]

  macOS    GRAPH MATH+.app, ad-hoc signed, in a .dmg to drag to Applications
  Windows  GRAPH MATH+\\GRAPH MATH+.exe in a .zip (no installer: unzip anywhere and run)

The app contains Python, Tk, Pillow, the emulator, runtime/ and the MicroPython 1.9.4 binary,
so the user installs nothing else. PyInstaller cannot cross-compile: run this on each OS
(release.yml does). Needs `pip install pyinstaller pillow` in a Python that has tkinter.
Build the MicroPython binary first (emulator/build_micropython.sh).
"""

import argparse
import os
import platform
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EMU = os.path.join(ROOT, "emulator")
APP = "GRAPH MATH+"
BUNDLE_ID = "io.github.fx-cg100-python.graphmath"
WINDOWS = sys.platform == "win32"
MACOS = sys.platform == "darwin"


def run(*cmd, **kw):
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True, **kw)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("version")
    p.add_argument("--micropython", help="MicroPython binary to bundle "
                   "(default: emulator/build/micropython-macos or micropython-windows.exe)")
    p.add_argument("--out", default=os.path.join(ROOT, "dist-app"), help="where the archive goes")
    args = p.parse_args()
    if not (WINDOWS or MACOS):
        sys.exit("The app is built for macOS and Windows only.")

    binary = args.micropython or os.path.join(
        EMU, "build", "micropython-windows.exe" if WINDOWS else "micropython-macos")
    if not os.path.isfile(binary):
        sys.exit("MicroPython not found at %s\nBuild it with emulator/build_micropython.sh" % binary)

    work = os.path.join(ROOT, "build-app")          # PyInstaller's scratch space
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work)
    os.makedirs(args.out, exist_ok=True)
    out = os.path.abspath(args.out)

    # Files that go into the app, laid out as the emulator expects (see graphmath.py: FROZEN).
    res = os.path.join(work, "resources")
    os.makedirs(os.path.join(res, "build"))
    os.makedirs(os.path.join(res, "licenses"))
    shutil.copy2(binary, os.path.join(res, "build", os.path.basename(binary)))
    shutil.copy2(os.path.join(ROOT, "LICENSE"), os.path.join(res, "licenses", "LICENSE"))
    for cand in (os.path.join(EMU, "build", "MICROPYTHON-LICENSE"),
                 os.path.join(EMU, "build", "micropython-upstream", "LICENSE")):
        if os.path.isfile(cand):
            shutil.copy2(cand, os.path.join(res, "licenses", "MICROPYTHON-LICENSE"))
            break
    else:
        sys.exit("MicroPython's licence file not found (emulator/build/MICROPYTHON-LICENSE)")

    icons = os.path.join(work, "icons")
    run(sys.executable, os.path.join(HERE, "make_icon.py"), icons)

    sep = os.pathsep
    cmd = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--windowed",
           "--name", APP,
           "--distpath", os.path.join(work, "dist"), "--workpath", os.path.join(work, "pyi"),
           "--specpath", work,
           "--paths", EMU,
           "--icon", os.path.join(icons, "icon.icns" if MACOS else "icon.ico"),
           "--add-data", os.path.join(EMU, "runtime") + sep + "runtime",
           "--add-data", os.path.join(ROOT, "storage") + sep + "storage",
           "--add-data", os.path.join(res, "licenses") + sep + "licenses",
           "--add-binary", os.path.join(res, "build", os.path.basename(binary)) + sep + "build",
           "--exclude-module", "numpy", "--exclude-module", "matplotlib"]
    if MACOS:
        cmd += ["--osx-bundle-identifier", BUNDLE_ID]
    cmd.append(os.path.join(EMU, "graphmath.py"))
    run(*cmd)

    dist = os.path.join(work, "dist")
    arch = {"x86_64": "x64", "AMD64": "x64", "arm64": "arm64"}.get(platform.machine(),
                                                                   platform.machine())
    name = "fx-cg100-python-%s-%s-%s" % (args.version, "macos" if MACOS else "windows", arch)

    if MACOS:
        app = os.path.join(dist, APP + ".app")
        # Apple silicon refuses unsigned code; an ad-hoc signature is enough to run it.
        # (Without a paid Developer ID there is no notarization: see the README.)
        run("codesign", "--force", "--deep", "--sign", "-", app)
        stage = os.path.join(work, "dmg")
        os.makedirs(stage)
        run("ditto", app, os.path.join(stage, APP + ".app"))
        os.symlink("/Applications", os.path.join(stage, "Applications"))
        target = os.path.join(out, name + ".dmg")
        if os.path.exists(target):
            os.remove(target)
        run("hdiutil", "create", "-volname", APP, "-srcfolder", stage, "-format", "UDZO",
            "-ov", target)
    else:
        target = shutil.make_archive(os.path.join(out, name), "zip", dist, APP)
    print("built", target)


if __name__ == "__main__":
    main()
