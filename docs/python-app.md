# Python app reference

How the GRAPH MATH+ Python app behaves: the runtime, the `casioplot` drawing module, the
`getkey()` key codes, and limits that matter when writing programs. Facts marked
*(inferred)* come from a diagram or the keypad layout rather than from text; everything under
"Confirmed on the device" comes from programs known to run on real hardware.

## Runtime

| Item | Value |
|---|---|
| Interpreter | MicroPython 1.9.4, adapted by the manufacturer. Not all MicroPython modules are present. |
| Modules in the catalogue | built-ins, `math`, `random`, `matplotlib.pyplot`, `turtle`, `casioplot` |
| Script size | 300 lines × 255 characters per file |
| Character set | ASCII only. Files in other encodings show as blanks or garbage. |
| Tabs and newlines | Tabs become two spaces; newlines become CR+LF when the app opens a file. |
| Larger files | A file over the limits cannot be opened in the editor but can be imported: `from name import *` |
| File names | ASCII only, none of `\ / : * ? " < > \| .` in the name. Shown truncated to 8 characters on the storage screen (`AAAABBBBCC.py` → `AAAABB~1.py`). |
| Files saved by the calculator | ASCII, CR+LF newlines, two-space indentation |
| Storage memory | 4.5 MB (shared with everything else) |
| Shell history | Last 200 lines. Input up to 255 characters; result lines up to 509 characters. |
| Shell heap | Cleared ("* SHELL Initialized *") each time you return from Shell to the editor. |
| Default file | `module.py`, opened every time the app starts; recreated if deleted. |
| In exam mode | File names of up to 5 lowercase letters or digits, kept in main memory. |

## Running a script on the calculator

1. HOME → Python. The editor opens `module.py`.
2. TOOLS → File → Open to open another `.py` file. To get files onto the calculator, see
   [transfer.md](transfer.md).
3. Run it with the run key (shown as `>`) or TOOLS → Run. The script is imported into the
   Shell.
4. Press **AC** to stop a running script. Press **BACK** to leave the drawing screen and
   return to the Shell.

## `casioplot` module

Drawing goes to an off-screen buffer that is shown by `show_screen()`, and also when the
script ends. The drawing area is **384 × 192 pixels**: `0 ≤ x ≤ 383`, `0 ≤ y ≤ 191`,
origin at the top left.

| Function | Behaviour |
|---|---|
| `show_screen()` | Show the drawing screen with everything drawn so far. |
| `clear_screen()` | Clear the drawing screen (to white). |
| `set_pixel(x, y[, colour])` | Set one pixel. `x` and `y` are integers. Out-of-range coordinates are ignored without an error. |
| `get_pixel(x, y)` | Return the pixel's colour as an `(r, g, b)` tuple of 0–255 values. Returns `None` out of range. |
| `draw_string(x, y, s[, colour[, size]])` | Draw ASCII text with its top-left corner at `(x, y)`. `size` is `"large"`, `"medium"` (default) or `"small"`. Text that starts in range is clipped at the edge; text that starts out of range is ignored. |
| `getkey()` | Return the code of the key held down when it is called (see below), or `None` when no key is down. |

Colours are `(r, g, b)` tuples or `[r, g, b]` lists with values 0–255. The default is
black `(0, 0, 0)`. The screen may show an approximation of the colour. Printable
characters for `draw_string`: `A-Z a-z 0-9 ! " # $ % & ' ( ) * + , - . / : ; < = > ? @ [ \ ] ^ _ ` { | } ~` and space.

The drawing screen is cleared by `clear_screen()` and when the Shell is initialised.

## `getkey()` key codes

The code is `10 × row + column`, counted on the keypad from the top left. The key names
below come from matching the code diagram in the manufacturer's manual to the keypad
layout *(inferred)*; the layout itself is drawn in
[user-guide.md](user-guide.md#keys).

| Row | Codes and keys |
|---|---|
| 1 | 11 ON *(no code: shaded in the diagram)* · 12 HOME · 13 ⇤ · 14 ▲ · 15 ⇥ · 16 page up (top of the tall key) |
| 2 | 21 SETTINGS · 22 BACK · 23 ◀ · 24 OK · 25 ▶ · 26 page down (bottom of the tall key) |
| 3 | 31 SHIFT · 32 ALPHA · 33 VARIABLE · 34 ▼ · 35 CATALOG · 36 TOOLS |
| 4 | 41 x θ T · 42 template key *(uncertain)* · 43 √ · 44 power (▭^▭) · 45 x² · 46 eˣ |
| 5 | 51 `,` · 52 sin · 53 cos · 54 tan · 55 `(` · 56 `)` |
| 6 | 61 7 · 62 8 · 63 9 · 64 DEL · 65 AC *(shaded: AC stops the script)* |
| 7 | 71 4 · 72 5 · 73 6 · 74 × · 75 ÷ |
| 8 | 81 1 · 82 2 · 83 3 · 84 + · 85 − |
| 9 | 91 0 · 92 . · 93 ×10ˣ · 94 FORMAT · 95 EXE |

The manual's own example confirms one value: holding **5** makes `getkey()` return `72`.

Note that these are **not** ASCII codes: the key **1** returns 81, not 49.

## `turtle` module

Casio's own `turtle`, not PC Python's: the coordinates are fixed and only the functions
below exist (software manual, "turtle Module"). It draws to the same screen as `casioplot`.
The origin is at the centre, `x` from −192 to 191 and `y` from −95 to 96, with `y` pointing
up. East is heading 0, north 90, west 180, south 270; turns are counterclockwise.

| Group | Functions |
|---|---|
| Pen | `pendown()`, `penup()`, `isdown()`, `pencolor(name)` / `pencolor([r,g,b])` (0–1) / `pencolor()`, `pensize(n)` / `width(n)` / `pensize()` (0–5) |
| Move | `forward(n)`, `backward(n)`, `right(a)`, `left(a)`, `setheading(a)`, `goto(x,y)` / `setposition(x,y)`, `setx(x)`, `sety(y)`, `home()` |
| Draw | `circle(radius[,extent=360])` (counterclockwise), `write(text)` |
| Shape | `shape("classic"/"turtle")` / `shape()`, `speed(0..10` or keyword`)` / `speed()`, `showturtle()`, `hideturtle()`, `isvisible()` |
| Status | `xcor()`, `ycor()`, `position()`, `distance(x,y)`, `towards(x,y)`, `heading()` |
| Reset | `reset()` (clear + default state), `clear()` (clear, keep state) |

Colour names: black, blue, green, red, cyan, yellow, magenta, white, orange, purple, brown,
pink, grey. Defaults after `reset()`: position (0, 0), heading 0 (east), colour black, pen
down, width 1, speed 5, shown, shape "classic". The status functions print nothing from a
`.py` file unless wrapped in `print()` (an ordinary expression statement, as in any script).

## `matplotlib.pyplot` module

Casio's own small `matplotlib.pyplot`, not PC Python's (software manual, "matplotlib.pyplot
Module"). Drawing calls are stored and rendered on the `casioplot` screen by `show()`, which
maps the data to the 384 × 192 area using the current axis range, then clears the drawing and
resets the axis, grid and automatic colour. Point markers are always `+`; the axis and
`text` are always black.

| Function | Behaviour |
|---|---|
| `show()` | Draw everything stored since the last `show()`, then reset. |
| `plot([x,]y[,color])` | A point, or a polyline. `x` defaults to `[0,1,2,…]`. |
| `scatter(x,y)` | Points (`+` markers). |
| `bar(x,y[,width=0.8])` | Bars from the x-axis. |
| `hist(x[,bins=10])` | Histogram; `bins` is a count or a list of edges. |
| `arrow(x,y,dx,dy[,edgecolor,facecolor,head_width,head_length])` | An arrow from (x, y). |
| `text(x,y,s)` | Text at (x, y). |
| `axis([xmin,xmax,ymin,ymax])` / `axis("on"/"off"/"auto")` / `axis()` | Set, show/hide, or read the axis range (default `[0,1,0,1]`). |
| `grid(option[,color=…])` / `grid()` | Turn the grid on/off (toggles with no argument). |

The axis auto-adjusts to the data for `plot`, `scatter`, `bar` and `hist` when `axis()` was
not called; `arrow` and `text` do not adjust it. When a colour is omitted the automatic
sequence blue, red, green, magenta, black, cyan, yellow is used, reset by each `show()`.
Colour keywords and one-letter abbreviations: b/blue, r/red, g/green, m/magenta, k/black,
c/cyan, y/yellow, w/white, grey, orange, purple, brown, pink.

## Confirmed on the device

These come from games that run on a CG100 / GRAPH MATH+ and from fixes made after testing
on one. Sources: community games that run on the calculator (this project's `storage/`
held 28 of them earlier; [../storage/](../storage/) now has only `metrodash`) and the commit history
of [ayush-jha-ai/Casio-CG100-Games](https://github.com/ayush-jha-ai/Casio-CG100-Games), a
community games repository (commit ids in brackets).

| Fact | Evidence |
|---|---|
| `getkey()` returns `None`, not 0, when no key is down. `while k == 0: k = getkey()` exits at once, and comparing `None` with `<` raises `TypeError`. | [9c0e2f9] |
| `getkey()` reports the key *held*: a game loop sees one press several times unless it waits for release (`while getkey(): pass`). | [753329c], and most games here |
| Key codes 14/34/23/25 (arrows), 24 (OK), 95 (EXE), 12 (HOME) as in the table above. | constants in all working games |
| **AC raises `KeyboardInterrupt`** in the running script. A script can catch it: `gravity_guy` and `etiord` use AC as their only button. | the Gravity Guy and Escape from Etiord City games |
| A script is run by **importing it as a module**. `__name__` is the module name, so `if __name__ == "__main__":` blocks never run, and a file name starting with a digit (`2048.py`) is a `SyntaxError`. | [ebc69eb], [fe993ea] |
| No `bytearray`: `NameError: bytearray is not defined`. | [9c0e2f9] |
| No `time` module; games pace themselves with empty `for` loops. | that repository's README |
| `draw_string` character cells: about **8 px** wide for `"small"`, **12 px** for `"medium"`, **18 px** for `"large"`; heights about 10 and 17 px for small and medium. | text centring in game2048, flap2048, connect4, breakout, drugwars; [753329c] |
| The drawing area is 384 × 192. Only the third-party PythonExtra add-in gives 396 × 224. | `etiord.py` |
| Files over the editor limits still run when imported: Gravity Guy's `gg_data.py` has a 5,496-character line. CRLF files work (`etiord.py`). | the Gravity Guy and Escape from Etiord City games |

### Python heap

No heap size is published, but the HWPROBE program measured a largest contiguous
`bytes()` block of ~955 KB on a real fx-CG100, so the calculator gives a program
**roughly 955 KB** of heap. (Games that run on it need up to 62 KB, the former lower
bound.) Method and per-program figures: [heap.md](heap.md).

## Input keys in the editor and Shell

| Key | Inserts | Key | Inserts |
|---|---|---|---|
| 0–9 | 0–9 | `,` | `,` |
| x² | `**2` | × | `*` |
| power key | `**` | ÷ | `/` |
| x θ T | `x` | ×10ˣ | `*10**` |
| sin / cos / tan | `sin()` `cos()` `tan()` | √ | `sqrt()` |
| eˣ | `exp()` | SHIFT eˣ (ln) | `log()` |
| SHIFT log | `log10()` | SHIFT , | `:` |
| SHIFT ( | `=` | SHIFT 4 / SHIFT 5 | `[` / `]` |
| SHIFT π key | `pi` | SHIFT 9 | `1j` |

In the editor, alpha lock is on by default and types lowercase. CATALOG opens the Python
app's own catalogue of functions rather than the general one.
