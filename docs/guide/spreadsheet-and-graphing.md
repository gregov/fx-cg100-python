# Spreadsheet, graphing and sequences

Menu item names in italics or quoted in this chapter are English renderings of the French labels shown on the device; if a name differs slightly on your unit, the position in the menu is the same.

This chapter covers three apps that all work with tables of numbers: Spreadsheet (*Tableur*), Graph & Table (*Graph&Table*) and Sequences (*Suites*). Conventions follow the main [user guide](../user-guide.md): "SHIFT + x" is a key sequence, menu paths read HOME > app > menu, and TOOLS, SETTINGS, VARIABLE and CATALOG are the dedicated keys. In every app below, the tab keys move between tabs (see the user guide for one-way versus cyclic tabs).

---

## 1. Spreadsheet (*Tableur*)

HOME > Spreadsheet opens the *Spreadsheet* tab on a file called SHEET. SHEET is created automatically on first launch and is the fallback file for the app.

### Limits

* The grid is columns A-Z by rows 1-999, but the real capacity is a file size of roughly 30 KB. Large or heavily formatted sheets will run out of room before the grid does; free main memory also matters.
* Complex numbers cannot be entered in cells.
* A letter A-Z, r or θ typed as a constant or inside a formula (not as text) is read as the **alpha variable** of that name, not as a cell. The cell then shows that variable's value.

### Screen

The title shows the file name. Column letters and row numbers are highlighted for the cursor cell; the cursor is a heavy frame. The edit area shows the current cell's content, or the range when several cells are selected.

### Selecting cells

| To select | Do this |
|---|---|
| One cell | Cursor keys, or TOOLS > *Edit* > *Jump* > *Go to cell* and type A1-Z999 |
| A range | Move to a corner, press SHIFT + 0, move to the opposite corner. The frame becomes a double frame. BACK cancels. |
| A whole row | From column A, press left: the cursor jumps to the row header |
| A whole column | From row 1, press up: the cursor jumps to the column header |
| Entire sheet | Left while a whole column A is selected, or up while a whole row 1 is selected |

*Jump* also offers *First row*, *First column*, *Last row* and *Last column* (the first or last cell of the current column or row).

### What a cell can hold

| Kind | How you type it | Alignment |
|---|---|---|
| Constant | A number or an expression with no leading "=", for example `10+10`. It is evaluated once and the result kept. | Right |
| Formula | Starts with "=" (SHIFT + the `(` key), for example `=B1×2`. Re-evaluated when the sheet recalculates. | Right |
| Text | Starts with a double quote. A heavy bar appears on the left of the cell. | Left |

After EXE, the cursor moves to the next cell. The direction (down or right) is the *Move* entry in SETTINGS (see "Spreadsheet settings" below); OK does the same during paste.

### Cell references

* **Relative** (`A1`): stored as an offset. Copy `=A1` from C2 to D12 and it becomes `=B11`.
* **Absolute** (`$A$1`): never changes. `$A1` pins only the column; `A$1` pins only the row. Copying `A1` from C1 to D12 gives `B12`; `$A1` gives `$A12`; `A$1` gives `B$1`; `$A$1` stays.
* If copying pushes a relative reference off the grid, the offending letter or number becomes `?` and the cell shows ERROR.
* Type `$` from CATALOG > Spreadsheet > `$`.
* Two ways to enter a reference: type it (letters need ALPHA), or use the GRAB command: after typing "=", press TOOLS > *Grab*, move onto the wanted cell, press OK. While GRAB is waiting you can still use *Jump* from the TOOLS menu.

### Spreadsheet functions

Found under CATALOG > Spreadsheet. All range functions take `start:end`, with the colon typed using SHIFT + the comma key.

| Function | Result |
|---|---|
| `CellIf(condition, a, b)` | `a` if the equality or inequality is true, otherwise `b` |
| `CellMin(A3:C5)`, `CellMax(...)` | Smallest / largest value in the range |
| `CellMean(...)`, `CellMedian(...)` | Mean / median |
| `CellSum(...)`, `CellProd(...)` | Sum / product |

### Filling, copying and editing

| Task | Route |
|---|---|
| Same formula over a range | TOOLS > *Fill formula*. Enter the formula as written for the top-left cell and the range (or preselect it). Relative-reference rules match paste. |
| Fill a column from an expression | TOOLS > *Sequence*. Fields: *Expression*, *Variable*, start and end values, *Step*, and the first cell. Existing data in the target cells is overwritten. |
| Copy | Select, TOOLS > *Copy & paste*, move to the destination (top-left cell for a range), OK. Keep pressing OK to paste again; BACK ends paste mode. |
| Cut | TOOLS > *Cut & paste*. Same steps; the source is emptied. Even with auto-calculation off, pasted cells are recalculated. |
| Edit one cell | TOOLS > *Edit* > *Cell*, change the text, OK. |
| Sort | Select a one-row or one-column range, TOOLS > *Edit* > *Sort ascending* / *Sort descending*. |
| Delete / insert rows or columns | TOOLS > *Delete* or *Insert* > *Row* / *Column*. Several selected rows or columns are handled together. A header selected first also works. |
| Clear everything | AC, or TOOLS > *Delete* > *All*, then confirm. |
| Clear selected cells | TOOLS > *Clear* > *Content*, *Format* or *All*. |

Pitfall: inserting rows or columns can push occupied cells beyond A1:Z999, which raises a range error.

### Spreadsheet settings

SETTINGS has three entries specific to this app: *Auto calculate* (on/off), *Display* (show formula cells as their formula or as their value; the formula always appears while you edit) and *Move* (cursor goes down or right after entering or pasting).

### Files, CSV and colours

* TOOLS > *File*: *New*, *Open*, *Save as*, *Delete*. Typing an existing name in *New* just opens that file. Deleting the open file opens SHEET; deleting SHEET itself creates a fresh empty SHEET.
* CSV files can be imported into or exported from a sheet; the procedure is covered in the chapter on memory and file transfer.
* TOOLS > *Colour*: *Text colour*, *Fill colour* and *Paint style* (*Normal* or *Light*) for the selected cells; BACK applies. Formatting is ignored when cells are stored to variables.

### Moving data to and from variables

TOOLS > *Memory* > *Store* / *Recall*.

| Variable type | Store (needs this selection) | Recall (anchor cell) |
|---|---|---|
| Alpha (A-Z, r, θ) | One cell | Store only, no recall |
| List 1-26 | One row or one column | Top cell (if *Move* = down) or leftmost cell (if *Move* = right) |
| Vector A-Z | One row or one column | Top or leftmost cell |
| Matrix A-Z, List file 1-6 | A block spanning several rows and columns | Top-left cell |

* Storing an empty cell, text, or an ERROR cell: error for an alpha variable, writes 0 for the other types.
* A recall that would fall outside A1:Z999 is refused. Recalled data takes the destination cell's default format.

### Recalculation

With **Auto calculate** on (default), every formula recalculates when the file opens and after each edit. Large sheets can be slow; turn it off in SETTINGS and use TOOLS > *Recalculate* when needed. Even with it on, run *Recalculate* manually after changing the angle unit, or after a formula's alpha variable or function variable is updated elsewhere.

### Statistics and statistical graphs

**Data layout.** Put data in columns, then tell the app where it is.

| Data | Columns |
|---|---|
| 1-variable | X (optionally frequencies in the next column) |
| 2-variable | X, then Y (optionally frequencies in a third column) |

Frequencies must be 0 or positive; one negative value gives a domain error. Rows with frequency 0 are ignored when finding minimum and maximum.

**Workflow.** Optionally select the data range, then press the right tab key to reach the *Setup* tab (the app's setup tab, not the SETTINGS menu). If the first row there is highlighted, press OK to open the *Select type* menu: *Stat calculation* or *Graph*.

* **Stat calculation.** Row 2 chooses 1-variable stats, 2-variable stats, or one regression: linear (ax+b), linear (a+bx), Med-Med, quadratic, cubic, quartic, logarithmic, exponential (a·e^bx), exponential (a·b^x), power, sinusoidal, logistic. Set the cell ranges (*CellX 1Var* and *Freq 1Var*, or *CellX 2Var*, *CellY 2Var* and *Freq 2Var*), where for frequencies you choose `1` (no frequency column) or *Range*. Move right again to run and read the *Results* tab (scroll with up and down).
* **Graph.** Choose *Graph1* (up to three graph slots exist), press OK twice to pick the type, then set the ranges.

| Graph family | Types | Ranges to set |
|---|---|---|
| 1-variable | Box plot, histogram, broken line, pie, bar, normal probability plot, normal density curve | *CellX range* and *Frequency* (no frequency for the probability plot). Pie: *Category* and *Data*. Bar: *Category* and up to *Data1-Data3*. |
| 2-variable | Scatter, xy line, and regression graphs | *CellX range*, *CellY range*, *Frequency* (not for sinusoidal or logistic) |

* Bar charts: every data set must have the same number of rows (dimension error otherwise). With two sets, use *Data1* and *Data2*; *Data1* plus *Data3* with *Data2* empty gives a condition error.
* Histogram and broken line ask for a start value and a width when you plot.
* For scatter and xy line you also choose a point type; each graph has a colour.
* After plotting, the right tab key opens the *Results* tab for summary stats (not for pie charts). For 2-variable data, pick the regression there and OK; the next tab (*Reg graph*) draws that regression over the data. To overlay more models, TOOLS > *Draw regression graph* and pick another.
* Graph-window settings are set automatically for statistical graphs.

---

## 2. Graph & Table (*Graph&Table*)

Three tabs: *Function*, *Graph*, *Table*. Typical flow: enter functions, press the right tab key (opens the Graph window menu, then draws), and press it again for the table. BACK or the left tab key returns.

* Functions entered here are shared with the Dynamic Graph app, and vice versa.
* If nothing falls inside the window when plotting, a *Plot out of range* warning offers *Graph window*, *Auto zoom* (fit and plot) or *Cancel* (show an empty window).

### Function tab

Up to 20 functions. Highlight the first row and press OK (or press up to reach it) to open the setup menu.

| Setup item | Purpose |
|---|---|
| *Type* | Type of the next function you enter. Existing rows keep their type. |
| *Graph window* | Display range (section below) |
| *Table setup* | Table domain (see Table tab) |

Types: `y=`, `r=` (polar, in θ), *Param* (Xt and Yt in T), `X=` (in Y), and the inequalities `y>`, `y<`, `y≥`, `y≤` and `X>`, `X<`, `X≥`, `X≤`. The X variable key types x, θ, T or Y according to the type.

Handy entry forms:

| Goal | Entry |
|---|---|
| Composite | `y1(y2)` on another row, via VARIABLE > *Function*. Nesting up to 5 levels. |
| Several graphs from one formula | `Ax²-1, [A=1,2,3]`. Brackets must hold numbers, and only one alpha variable may be assigned. A single value can use `(A=1)`. |
| List in a formula | `{1,2,3}x²`. If you use several lists they must be the same length (dimension error otherwise). |
| Restricted domain | `x², [0,2]` |
| Straight line | TOOLS > *Linear eq. (templates)* > `ax+by+c=0` or point-slope form. With b=0 the row becomes an `X=` function. |
| Preset coefficient forms | TOOLS > *Built-in functions*: Ax+B, A(x-B)²+C, Ax²+Bx+C, cubic, A·sin(Bx+C), A·cos, A·tan |

Graphs created from a list or multiple alpha values cannot have their line style or colour changed.

**Editing.** Press left, right or EXE on a row to edit; typing a new character overwrites. Edits are final only after EXE; BACK before EXE cancels. TOOLS > *Change symbol* swaps the relation sign of `y=`-family or inequality rows. For a `Param` function, highlight the Xt or Yt line.

**Deleting.** DEL on a highlighted row, or TOOLS > *Delete* > *Delete equation*. AC or TOOLS > *Delete* > *Delete all* clears the tab.

**Per-row options (TOOLS).** *Line type*, *Line colour* (shown as icons left of the row), and *Select*, which switches a row on or off for both graph and table. Every selected function is plotted whatever its type, but only `y=`, `r=` and *Param* rows can feed a table. Selecting an `X=` function (or a b=0 line) and opening a table gives *Invalid graph type*.

**Inequalities.** In SETTINGS, *Inequality type* is *Union* (default; shade where any condition holds) or *Intersection* (shade only where all hold).

**Related SETTINGS entries**: *Show window* (turn off to skip the Graph window menu before plotting), *Derivative* (adds y′ values to the table and to trace read-outs), *Table with graph*, *Background* (picture), and the construction and line-type options.

### Graph tab

* Press down to hide the tabs and enlarge the graph; press up to bring them back. OK, AC and most other keys also hide them.
* Cursor keys pan the window; + and - zoom.
* Pasting: copy an expression `f(x)` or equation `y=f(x)` from another app (for example Calculation) and, in the graph, paste it with SHIFT + `.` to plot it.

**TOOLS menu on the graph.**

| Item | Use |
|---|---|
| *Graph window* | Set ranges |
| *Zoom* | Zoom options |
| *Drag screen* | Grab a point with an arrow pointer (OK), turning it into a hand; move, OK to drop; BACK to finish |
| *Background fade* | Left and right adjust picture opacity (only for a 16-bit colour background image) |
| *Graph solve* | Analysis |
| *Trace* | Reading coordinates |
| *Modify* | Change coefficients live |
| *Sketch* | Draw tangents, lines, text |

#### Graph window

Fields: Xmin, Xmax, X scale, Ymin, Ymax, Y scale, plus X dot (value per pixel; changing it updates Xmax). For polar and parametric plots also set the minimum and maximum of T,θ and the **pitch** of T,θ: a smaller pitch gives a smoother curve. With tabs hidden, Ymin is the bottom edge of the whole screen.

Presets (*Graph window* > *Presets*): *Initialise* (factory), *Trigonometric* (follows the angle unit), *Standard (-10;10)*, and *Orthonormal* with *Base Y* or *Base X* (keeps one axis and rescales the other for equal scales).

The same window menu is used by Dynamic Graph and Sequences.

#### Zoom

| Item | Effect |
|---|---|
| *Auto zoom* | Fit the Y range to the graph |
| *Box zoom* | Mark two opposite corners with OK |
| *Zoom in* / *Zoom out* | Around the centre, by the factor in *Zoom factor* |
| *Square zoom* | Make x and y scales 1:1 |
| *Integer zoom* | Trace x values become integers; pick the point to centre on |
| *Round zoom* | Trace x values are rounded to sensible digits |
| *Original zoom* | Return to the settings before zooming started |
| *Previous zoom* | Undo the last zoom |

#### Graph solve

TOOLS > *Graph solve*. When several curves are plotted, one flashes: choose with up and down, press OK. Left and right step between results; BACK leaves.

| Result | Item | Applies to |
|---|---|---|
| Roots, local max, local min | *Roots*, *Local maximum*, *Local minimum* | |
| Intersection of two graphs | *Intersection* | `y=` and inequality graphs |
| Integral over a range | *∫dx* > *∫dx* | `y=` only |
| Integral and area between roots, between intersections, or one of each | *∫dx* > *Roots* / *Intersection* / *Mixed* | `y=` only |
| Y-intercept | *Y intercept* | |
| x for a given y | *x (preimage)* | Not parametric |
| y for a given x | *y (image)* | |

* Between-roots and between-intersections integrals error out if there are more than 21 roots or intersections between the two chosen. Numbers can be typed to give an arbitrary x limit in place of a root or intersection.
* Accuracy drops, or no solution is found, at tangent points (graph to graph, or graph to the x axis) and near inflection points.

#### Trace

TOOLS > *Trace*. Left and right move along the curve; up and down switch curves; type a number and OK to jump to an x; OK drops a marker (solid dot if on the graph, hollow circle if off); BACK exits. With *Derivative* on, derivative values show too.

#### Modify

Enter a function with alpha coefficients, for example from *Built-in functions*, and give the variables starting values beforehand. Switch off other functions, plot, then TOOLS > *Modify*. The lower left shows variable values and the step. Up and down choose the variable, left and right change it by the step (or type a value), BACK exits. Up to five variables are supported. While modifying, TOOLS > *Copy* stores the displayed function into another function row, which is not one in use for the plot.

#### Sketch

TOOLS > *Sketch*: *Clear screen*, *Tangent*, *Normal line*, *Inverse* (leaves sketch mode afterward), *Point*, *Segment*, *Circle* (centre and a circumference point), *Vertical line*, *Horizontal line*, *Pencil* (freehand with the cursor keys), *Text* (from the pointer to the right edge). Tangent starts at x=0: left and right move the point of tangency, OK shows its coordinates and fixes the line. Style follows the construction and line-type settings.

### Table tab

The table lists x (or θ or T) and the function values. Type over an x value in the first column to change it. TOOLS menu:

| Item | Use |
|---|---|
| *Table setup* | Domain: *Range* (start, end, step) or *List* (take x values from one of List 1-26) |
| *Plot points* / *Broken line* | Plot the table as dots or joined segments, via the Graph window menu |
| *Graph window* | Set ranges |
| *Insert row* | *Add* (below the cursor) or *Insert* (above) |
| *Edit* | Edit the x value |
| *Delete* | *Row* or *Table* (the latter also returns to the Function tab) |
| *Store list* | Copy the cursor's column to a list you number |

A plotted table behaves like the Graph tab, except for *Graph solve* and *Modify*.

**Table with graph** (SETTINGS): the table sits on the right and the graph on the left. Nothing is plotted at first: use TOOLS > *Change active window* or *Plot points* / *Broken line*. *Change active window* toggles which pane responds. In the table pane you can set the domain, edit rows, store a list and use *Trace points*. *Trace points* (available once a graph exists) places a crosshair on the graph matching the table cursor and follows up and down. In the graph pane you have the Graph tab actions except *Drag screen* and *Background fade*.

---

## 3. Sequences (*Suites*)

Sequences generates tables from general terms or recurrence relations, plots them, and can draw phase diagrams and cobweb (spider) plots. Tabs: *Sequence*, *Table*.

### Choosing a type

HOME > Sequences. In the Sequence tab, highlight the first row, press OK for the setup menu.

| *Type* | Contents |
|---|---|
| `un` | General term; up to three of un, vn, wn |
| `un+1` | Two-term recurrence; up to three of un+1, vn+1, wn+1 |
| `un+2` | Three-term recurrence (such as Fibonacci); up to three |
| `un,vn` | Two general terms |
| `un,vn+1` | General un with recurrence vn+1 |
| `un+1,vn` | Recurrence un+1 with general vn |
| `un+1,vn+1` | Two recurrences |

* *First term*: `u0` or `u1`. Required for every recurrence type; for `un+2` you enter the first two terms.
* *Table setup*: *Start* (0 or a positive integer) and *End* (a positive integer greater than Start). End may not exceed Start+998 or 1×10⁶.
* Enter n, un, un+1, vn... using CATALOG > Sequences. Edit a row by pressing OK, right or left on it.
* In mixed types (`un,vn`, `un,vn+1`, `un+1,vn`, `un+1,vn+1`), a sequence may not refer to the other sequence in the same equation pair, and w is not allowed. These entries are accepted in the Sequence tab but fail when the table is built: circular error and syntax error respectively.

### Table tab

* Open it with the right or left tab key, or the on-screen button. Only rows switched on with TOOLS > *Select* are included. Deleting a formula, and choosing its line type and colour, work as in Graph & Table.
* Columns: n, then un, vn, wn. With SETTINGS > *Σ display* on, running-sum columns Σun, Σvn, Σwn are added. For general-term types the sum starts at the Start value of n; for recurrence types it starts at the first term (u0 or u1).
* TOOLS in the table view: *Table setup*, *Plot points*, *Broken line*, *Cobweb*, *Phase diagram*, *Graph window*, *Store list*, *Delete* (clears the table and returns to the Sequence tab). Plots use n as the x axis and the term as y.
* TOOLS in a graph view: *Graph window*, *Trace*, *Zoom*, *Sketch*, *Drag screen*, *Background fade*, working as in Graph & Table.
* *Table with graph* and *Change active window* work as described above (the graph starts empty; plot or toggle first).

### Phase diagram

Available for types `un`, `un+1`, `un+2`. TOOLS > *Phase diagram* plots one sequence on the x axis against another on the y axis.

* The upper formula in the list is the x axis and the lower is y. The curve takes the colour of the upper formula.
* With three sequences selected, a menu asks which pair: un-vn, vn-wn or un-wn.
* With *Σ display* on, you are asked whether to plot the terms or their running sums.
* Set the Graph window yourself before plotting.

### Cobweb (spider) plot

For type `un+1` only. It draws y = f(x) (where un+1 is y and un is x) and the line y = x, then steps between them to show convergence or divergence.

1. In setup, choose *Define cobweb* and set the start coordinate (*un Start*). Make it equal to the first term.
2. In the Table tab choose TOOLS > *Cobweb*, set the Graph window, plot.
3. Press OK once to place the flashing start marker, then OK repeatedly: each press draws more of the web. BACK ends it.

Line type and colour for the plotted y = f(x) can be changed as in Graph & Table.
