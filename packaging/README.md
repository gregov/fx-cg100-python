# Packaging the app

`build_app.py` turns the emulator into an app you start with an icon, using
[PyInstaller](https://pyinstaller.org). The app contains Python, Tk, Pillow, the emulator,
`emulator/runtime/`, the starter programs and the MicroPython 1.9.4 binary.

| OS | Result | Contents |
|---|---|---|
| macOS | `fx-cg100-python-VERSION-macos-arm64.dmg` | `GRAPH MATH+.app` (ad-hoc signed) and an Applications link |
| Windows | `fx-cg100-python-VERSION-windows-x64.zip` | the folder `GRAPH MATH+` with `GRAPH MATH+.exe` |

PyInstaller cannot cross-compile, so each one is built on its own OS. `release.yml` does it on
GitHub runners for every tag.

```sh
sh emulator/build_micropython.sh            # once; on Windows the .exe comes from --windows (Docker) or MSYS2
python3 -m venv /tmp/pv && /tmp/pv/bin/pip install pyinstaller pillow   # Python with tkinter
/tmp/pv/bin/python packaging/build_app.py 1.0.0       # -> dist-app/
```

`make_icon.py` draws the icon (`.icns` and `.ico`) at build time, so there is no image to maintain.

## What differs from running the source

* The app's files are read-only, so the programs are copied on first start to
  `~/Documents/GRAPH MATH+ programs` and edited there ([appdata.py](../emulator/appdata.py)).
* On Windows the app has no console window, but AC needs one (the emulator sends
  `CTRL_BREAK_EVENT`). `appdata.prepare_process()` creates a hidden console at start;
  MicroPython inherits it.

## Not done

* **No code signing.** Without an Apple Developer ID the app cannot be notarized and Gatekeeper
  asks for approval on first start; without a Windows certificate SmartScreen warns. Both are
  explained in the main README. With the certificates, sign in `build_app.py` after PyInstaller
  (`codesign --options runtime` and `xcrun notarytool` on macOS; `signtool` on Windows).
* macOS Intel and Linux have no app (Linux keeps the tar.gz that runs with Python).
* The Windows build has not been run on a Windows machine yet (only built on macOS and the
  Windows paths read through): check the hidden console and AC on the first release.
