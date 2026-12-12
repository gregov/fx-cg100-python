# Copying files to and from the calculator

The calculator appears on your computer as a USB drive that mirrors its **storage memory**.
This is how Python programs get onto the device. The calculator's own file rules are in
[user-guide.md](user-guide.md#memory-and-files).

## Connect

1. Use a USB cable that carries data (some cables only charge). The calculator's port is USB-C.
2. Plug it in. A **connection mode** dialog appears on the calculator.
3. Choose **USB Flash** and press OK. The calculator shows "USB preparing"; do not touch it.
4. When the connection is up, the calculator's storage shows as a removable drive on the
   computer (macOS: on the desktop; Windows: under This PC). Open it.
5. Copy, move or delete files as you would on any USB stick.
6. Eject the drive from the computer (eject on macOS, "Safely remove" on Windows). The
   calculator reconnects to its normal state.

Don't touch the cable's contacts or the calculator's screen while data is moving.

## What you will see on the drive

| Item | Meaning |
|---|---|
| `@MainMem/` | A copy of main memory, refreshed from the calculator every time it is connected. |
| `Capt/` | Screenshots, created the first time you take one. `.bmp` files open on a computer directly. |
| `module.py` | The Python app's default file. Created the first time the app starts. |
| Your folders and files | `.py` programs, `.csv` data, `.g4m` memory backups, `.g4p` images. |

## Copying a Python program

1. Check the program fits the calculator ([python-app.md](python-app.md#runtime)):
   ASCII only, at most 300 lines of 255 characters, a file name without spaces or odd symbols.
2. Copy the `.py` file(s) to the drive. Put extra modules next to the main file.
3. Eject the drive.
4. On the calculator: HOME → Python → TOOLS → File → Open, and pick the file.

The calculator shows only the first eight characters of a long file name (for example
`AAAABBBBCC.py` shows as `AAAABB~1.py`), and keeps only three characters of the extension.
Use short names.

## Things that go wrong

* **Never format the drive** from the computer. It wipes the calculator's storage. If the
  connection ends abnormally the calculator may report a file-system error.
* **The first copy can pause for several minutes.** The calculator tidies its storage
  before accepting data. This is normal.
* **The connection may drop** if the computer sleeps or enters power-saving mode.
* **"Storage memory full"** when connecting: delete files you no longer need from the
  calculator (Memory app, Storage tab) and try again.
* **No connection dialog** appears if the busy icon is showing or a graph is still
  blinking. Wait for it to finish, or stop the drawing, then plug in again.
* **Low batteries:** transfers are refused after the low-battery warning. Change the batteries first.

## Operating-system updates

The same connection dialog has an **OS update** entry. Follow the manufacturer's release notes
for the version you are installing; the update procedure is not described here.
