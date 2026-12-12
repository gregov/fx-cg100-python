# User guide

How the GRAPH MATH+ software is organised: keys, the HOME screen, apps, menus, settings,
memory, exam mode. Written for this project as a map of the device, not as a full manual. The
menu labels on the French-language device are given in *italics* where they help you
find things. For hardware and batteries see [device-guide.md](device-guide.md); for
programming see [python-app.md](python-app.md). Chapters on each app are in
[guide/](guide/README.md).

## Keys

* **SHIFT** (blue) and **ALPHA** (red) give each key two more functions, printed in
  the same colour above and to the left or right of the key. Press SHIFT or ALPHA, then
  the key. In this repo, "SHIFT + x" means that sequence.
* SHIFT + ALPHA locks alpha mode so you can type letters continuously; ALPHA unlocks it.
* **OK** and **EXE** do the same thing in most places. By convention, OK selects an item or
  confirms a setting and EXE runs a calculation.
* **Cursor keys** (▲ ▼ ◀ ▶) move the cursor or highlight. Two further keys at the top right
  page up and down. ⇤ and ⇥ switch tabs (see below).
* **AC** interrupts a long calculation. SHIFT + AC switches the calculator off.
* **HOME** returns to the app list. **BACK** goes back one level or closes a menu.
  **SETTINGS** opens the current app's setup menu.

Keypad layout:

```
 ON    HOME   ⇤    ▲    ⇥    ⇑ page up
 SETTINGS BACK ◀   OK   ▶    ⇓ page down
 SHIFT ALPHA  VARIABLE  ▼  CATALOG  TOOLS
 x θ T   template  √   power  x²   eˣ
 ,     sin    cos   tan    (     )
 7     8      9     DEL    AC
 4     5      6     ×      ÷
 1     2      3     +      −
 0     .      ×10ˣ  FORMAT EXE
```

## HOME screen and apps

Press HOME to see the apps. Move the highlight with the cursor keys and press OK, or press the
number or letter shown at the corner of an app's icon. From HOME, SETTINGS shows a
"getting started" screen with a QR code, a link to the online guides, and the calculator's
8-character ID. BACK returns to HOME.

| App (French label) | What it does |
|---|---|
| Calculation (*Calculs*) | Everyday maths: scientific functions, prime factorisation, complex numbers, vectors, matrices, lists, unit conversion. |
| Stats (*Stats*) | Data lists, summary statistics, regression, statistical graphs, hypothesis tests, confidence intervals. |
| Probability (*Probabilités*) | Binomial, normal, Poisson, geometric, hypergeometric, Student, χ² and F distributions. |
| Spreadsheet (*Tableur*) | Cells with formulas, plus statistics and graphs from them. |
| Graph & Table (*Graph&Table*) | Plot functions and see tables of values. |
| Python (*Python*) | Editor and Shell for MicroPython scripts. See [python-app.md](python-app.md). |
| Equations (*Équations*) | Simultaneous linear equations, higher-degree polynomials, and a solver for one equation. |
| Inequalities (*Inéquations*) | Solve inequalities of degree 2 to 4. |
| Sequences (*Suites*) | Sequence formulas with a table. |
| Base-N (*Base-N*) | Binary, octal, decimal and hexadecimal arithmetic, with logical operations. |
| Simulations (*Simulations*) | Coin toss, die roll, spinner wheel, balls, card draw and random integers, with 1 to 999 trials. |
| Physics-Chemistry (*Phys-Chimie*) | Periodic table and fundamental constants. |
| Finance (*Finance*) | Financial calculations. |
| 3D Graph (*Graphe 3D*) | Plot functions of two variables. |
| Geometry (*Géométrie*) | Construct and animate geometric figures, with measurements. |
| Conics (*Coniques*) | Plot conic sections and solve graphically. |
| Dynamic Graph (*Graph dyna*) | Vary a coefficient and watch the graph change. |
| E-CON5 | Controller for a data logger and sensors: set up, measure, analyse. |
| Memory (*Mémoire*) | Manage the two memory areas and files. |
| Settings (*Paramètres*) | System settings and resets. |
| Exam mode (*Mode examen*) | Locks features for tests. |

Per-app chapters: [calculation and Base-N](guide/calculation.md) ·
[stats, probability, simulations](guide/stats-and-probability.md) ·
[spreadsheet, graphing, sequences](guide/spreadsheet-and-graphing.md) ·
[equations, 3D, geometry, conics](guide/algebra-and-geometry.md) ·
[physics-chemistry, finance, data logger](guide/science-finance-datalogger.md) ·
[setup menu and catalogue](guide/setup-and-catalogue.md).

## Anatomy of an app screen

* **Status bar** (top): battery level, current angle/number-format settings, state icons,
  help messages.
* **Window** (middle): the app's work area.
* **Tabs** (bottom): some apps have several. The active tab is white on black.
  * *One-way* apps (for example Probability) walk through the tabs in order: ⇥ moves
    right, ⇤ moves left, until you reach the first or last tab.
  * *Cyclic* apps (for example Graph & Table and Python) wrap around: ⇥ always goes to the
    next tab to the right and returns to the first after the last.
  * Arrow marks at the edge of the tab row show that more tabs exist in that direction.
* While a graph is showing, one key hides the tabs to give the graph more room; a hidden-tabs
  icon in the status bar means the same key brings them back (not available in E-CON5).

## Entering expressions and text

* **Natural input** shows fractions, roots, integrals and matrices as in a textbook.
  **Linear input** keeps everything on one line. The input style is a setting; they behave
  differently for fractions, roots, some functions, vectors and matrices.
* **Pulling a value into a function** (natural input only): SHIFT + INS (INS is printed above
  DEL) moves a value you already typed into the argument slot of the function you just opened.
* **Insert/overwrite** (linear input only): SHIFT + INS toggles between them. The cursor shape
  shows which mode you are in.
* **Letters:** ALPHA then a key with a red letter. Spaces and quotes are also on ALPHA
  keys. Other symbols: CATALOG → Symbols. SHIFT + ALPHA locks alpha mode. In the Python editor
  alpha lock is on by default, lowercase.
* **Copy, cut and paste:** put the cursor at one end of the range, press SHIFT + 0 (the key
  with the dotted-box icon), move to the other end, press OK, and choose Copy or Cut.
  Paste with SHIFT + the `.` key. The clipboard is shared between apps.
* **Slow calculations** show a spinner top-right. Integrals, big matrices, systems with three
  or more unknowns, and regressions with lots of data take time. AC aborts.

## Common menus

| Key | Menu | Use |
|---|---|---|
| SETTINGS | Setup | The current app's settings (angle unit, complex form, display, fraction and π output, and so on). Items with a switch toggle on OK. |
| VARIABLE | Variable | Insert a variable: alpha, function, vector, matrix or list. Each entry shows what it currently holds. |
| CATALOG | Catalogue | Every function, command, app variable and symbol. In the Python app and Base-N it shows that app's own catalogue. |
| TOOLS | Tools | Actions for the current app or tab. If a highlighted item has an arrow, TOOLS offers actions for that row. |
| FORMAT | Format | Change how the result or cell is displayed. |

### Choosing by number

Every menu or dialog item can be chosen either with ▲/▼ and OK, or by pressing the number or
letter in front of the item (its *option number*). Letters A–L are typed without ALPHA;
M–Z need ALPHA first. Option numbers show only if Setup → *Show option numbers*
(*Afficher …*) is on (the default), but they work even when hidden. They do not work
while a setting that expects a typed number is highlighted: the keypress opens an input
box instead, and the numbers appear greyed out.

## Screenshots

SHIFT + the key with the camera icon (above ×10ˣ) saves what is on screen. A message
`Capt01` (01 to 20) confirms it. Images go in the `Capt` folder of storage memory, as `.g4p`
(default, can be used as a graph background) or `.bmp` (readable on a computer). Choose the
format in Settings → *Capture setting*. Capture fails when storage is full, when all 20 names
of that type are in use, when the battery is low, and in exam mode.

## Settings app

HOME → Settings opens the *System manager* menu.

| Item (French label) | What it does |
|---|---|
| Reset (*Réinitialisation*) | **Setup** resets app settings; **Main memory** clears main memory; **Storage memory** clears storage; **Main & storage** clears both; **Reset all** does that and also restores display, power, battery type, CSV and capture settings. |
| Version | Shows the OS version. From there TOOLS offers OS update. |
| Language (*Langue*) | Display language. |
| Display (*Réglages Affichage*) | Brightness: ◀ darker, ▶ lighter. Shares the setting with the getting-started screen. |
| Power (*Prop Alimentation*) | Auto power-off (10 or 60 min) and backlight time (30 s, 1 min, 3 min). |
| Battery type (*Réglages piles*) | Alkaline or Ni-MH. Set it again after every battery change. |
| CSV format (*Régler Format CSV*) | Delimiter (comma or semicolon), decimal separator (point or comma; not both commas), and whether the sub-name row of a list is imported/exported. |
| Capture setting (*Réglage Capture*) | `.g4p` (called *Mémoire*) or `.bmp` (*Bitmap*). |
| User name (*Nom utilisateur*) | Up to 19 characters each for a user and an organisation. Shown when the calculator turns off. The device ID is at the bottom. |

## Memory and files

The calculator has two storage areas, managed from the Memory app (tabs *Mémoire princi* and
*Mémoire stock*).

| Area | Holds |
|---|---|
| **Main memory** | Your input data, variables and per-app settings. |
| **Storage memory** | Larger files: images, Python scripts, backups. This is what a computer sees over USB. |

### Main memory tab

Lists data by name:

| Name | Contents |
|---|---|
| ALPHA MEM | Alpha variables |
| LISTFILE / LIST n | List variables (1 to 26 and Ans) and list files (1 to 6) |
| MAT_VCT | Matrix and vector variables (A to Z and Ans) |
| STAT, TABLE, Y=DATA, RECURSION, EQUATION, NUMINEQ, DIST, CONICS, DYNA MEM, FINANCE, PROBSIM, 3DGRAPH | Data of the apps that share those names |
| S-SHEET | Spreadsheet settings and sheets |
| GEOM, DBASE, E-CON5 | Geometry figures, Physics-Chemistry data, data-logger data |
| SETUP | Settings and other configuration |
| SYSTEM | OS data and shared app data: clipboard, calculation history |

* **Back up everything:** TOOLS → Backup → Save backup. The file is always `BACKUP.g4m`, saved
  in the folder you pick (create the folder first, in the Storage tab). **Restore:** TOOLS →
  Backup → Load backup, pick the folder, confirm to overwrite.
* **Save one item or group:** highlight it, TOOLS → Save as, choose a folder and a name of up
  to eight characters. The extension is `.g4m`.
* **Delete:** highlight, TOOLS → Delete, confirm.

### Storage memory tab

| Extension | Meaning |
|---|---|
| `.g4m` | Main-memory data (backup or single item) |
| `.g4p` | Screenshot, or a Geometry figure with its background |
| `.bmp` | Bitmap image |
| `.g3p` | Screenshot from an older colour graphing calculator |
| `.py` | Python script |
| `.csv` | CSV data |
| `.s4n`, `.s4t`, `.dat` | E-CON5 sensor settings, installers, measurement data |

Other file types are not supported but can be deleted here. Loading a `.g4m` file: highlight
it, TOOLS → Load. Duplicates of some data (Dynamic Graph, lists, matrices, vectors, spreadsheet,
Physics-Chemistry, Geometry) trigger an overwrite confirmation; settings-like data (alpha
variables, SETUP, STAT, SYSTEM, TABLE and so on) are overwritten silently.

File and folder rules:

* A name longer than eight characters is shortened to eight, with `~1` (so `AAAABBBBCC.py`
  shows as `AAAABB~1.py`), and anything past the third character of the extension is dropped.
* At most **200 files per folder** are listed. Split bigger sets across folders.
* Folders nest more than three levels on a computer, but only the first three are shown.
* Allowed characters: `A-Z a-z 0-9 ! # $ % , ( ) + - . ; = @ [ ] ^ _ \`` and space. Names are
  not case-sensitive.

## Exam mode

Exam mode restricts the calculator so it can be used in a test. Enter it only for a test.

* **What changes:** some apps and functions are disabled (the in-app help lists them). Your
  main memory is saved when you enter and restored when you leave; anything created inside
  exam mode is deleted on exit. A green frame surrounds the screen, an icon blinks (more
  slowly after about 15 minutes), and the LED on top blinks. Auto power-off is fixed at
  60 minutes, and the user and organisation names are blank, until you exit.
* **Python inside exam mode:** file names up to five lowercase letters or digits, files kept in
  main memory. If memory is low you will see a memory error: delete unneeded files.
* **Battery:** the LED and a backlight that never turns fully off drain the batteries faster;
  use fresh ones and exit as soon as the test ends.
* **Enter:** HOME → Exam mode → Enter exam mode, and confirm twice.
* **You cannot leave from the calculator itself.** Either connect it to a computer by USB and
  choose the USB-flash/unlock option, then end the connection on the computer; or link it
  with a 2.5 mm cable to another calculator that is not in exam mode, choose Unlock on the
  locked unit and the matching option on the other. The calculator restarts out of exam mode
  with its earlier data back.
* **What survives:** switching off and on keeps exam mode and your data. RESTART, removing the
  batteries or deleting main memory keep exam mode but lose the data you entered.
* **Re-entering** from inside exam mode resets everything to how it was on first entry (only
  the battery type is kept) and restarts the calculator.

## Computer connection

See [transfer.md](transfer.md).
