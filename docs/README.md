# docs/

Reference material for the **GRAPH MATH+** graphing calculator (sold outside France as the
fx-CG100), the device the emulator in [../emulator/](../emulator/) imitates. All of it is in
English and was written for this project.

## Start here

| If you need… | Read |
|---|---|
| To write or run a Python program: `casioplot`, `getkey()` key codes, file and size limits | [python-app.md](python-app.md) |
| How much memory a program may use | [heap.md](heap.md) |
| What each program in `storage/` is, and what is wrong with it | [programs/](programs/README.md) |
| To copy a program onto the calculator over USB | [transfer.md](transfer.md) |
| What the apps, menus, settings, memory and exam mode do | [user-guide.md](user-guide.md) |
| How a specific app works (Stats, Graph & Table, Geometry, Finance, E-CON5…) | [guide/](guide/README.md) |
| Batteries, first-time setup, reset procedure, specifications | [device-guide.md](device-guide.md) |
| What the keypad looks like | The text diagram in [user-guide.md](user-guide.md#keys) |

## Files

| File | What it is |
|---|---|
| `python-app.md` | The Python app: runtime limits, the `casioplot` API, key-code table, and behaviour confirmed on the device. |
| `heap.md` | How much Python heap the calculator has (~955 KB, measured on hardware by HWPROBE), and what each program needs. Measured for this project. |
| `transfer.md` | Connecting by USB and copying files. |
| `user-guide.md` | A map of the software: keys, apps, menus, settings, memory and files, exam mode. |
| `guide/` | One reference chapter per group of apps, plus the Setup menu and the function catalogue. |
| `device-guide.md` | Hardware: setup, power, resetting, specifications, care. |

## Where the facts come from

* The behaviour of the Python app and the limits in `python-app.md` come from the
  manufacturer's documentation plus testing on a real calculator (games that run on it).
* `user-guide.md`, `guide/` and `device-guide.md` summarise the manufacturer's manuals in new
  words. They are a map, not a replacement: menus and apps have more options than listed here.
  The official manuals are available in several languages from the manufacturer's education
  website, and the calculator's *Getting started* screen (HOME → SETTINGS) has a QR code to them.
* Facts marked *(inferred)* come from a diagram or the keypad, not from text.
