# Physics-Chemistry, finance and the data logger

Three apps for specific audiences: Physics-Chemistry (*Phys-Chimie*) for reference data,
Finance (*Finance*) for money calculations, and E-CON5, the controller for an external data
logger. Menu labels on the French-language device are given in *italics*; English labels for
menu items are descriptive translations where the device text was not checked.

---

# Part 1. Physics-Chemistry

**HOME > Physics-Chemistry** opens two items: *Periodic table* (*Tableau périodique*) and
*Fundamental constants* (*Constantes fondamentales*). OK or ▶ enters an item.

* Atomic weights follow IUPAC 2021, electron configurations a standard chemistry handbook, and
  constants CODATA 2022. These references change over time, which is why values are editable.
* Any atomic weight or constant can be saved into an **alpha variable** (A to Z) and used in
  Calculation or any other app that accepts variables.
* Your edits survive a software update. To pick up the new factory value you must **reset**
  the item.

## Periodic table

The cursor starts on hydrogen; a strip shows symbol, number and weight of the element under it.

| To do this | Do this |
|---|---|
| Jump to an element | TOOLS > *Search* > *Name*, *Symbol*, *Atomic no.* or *Mass*. Name and symbol give an alphabetical list (keys A to Z jump to a letter); the other two ask for a number. |
| Search by weight | Up to 12 characters including the decimal point. You land on the lightest element whose weight is greater than or equal to the value. |
| Highlight a family | TOOLS > *Element families* > Transition, Alkali metals, Alkaline earths, Halogens, Noble gases or Rare earths. TOOLS > *Clear* removes it. Families follow common usage, not a definitive standard. |
| Zoom | A zoom key magnifies around the cursor (the key is unclear in source); BACK or a zoom-out key restores the full table. TOOLS is disabled while zoomed. |
| Open the detail card | OK; BACK or OK returns. |
| Export as a spreadsheet | TOOLS > *Save*, name up to 8 characters. Columns A to D: atomic number, symbol, electron configuration, weight (edited weights included). |
| Undo all weight edits | TOOLS > *Reset mass*, confirm. |

**Detail card.** It shows number, symbol, name and properties, the electron configuration, a
picture with caption, and the weight. A weight in **square brackets** (such as `[209]`) is the
mass number of the longest-lived isotope of an element with no stable isotope, and the name
carries an asterisk. Thorium, protactinium and uranium are the exceptions: no brackets.

On the card:

* **Edit the weight**: TOOLS > *Edit*, or ▶, or type a digit. Move with ◀ ▶; digits and decimal
  point only, 12 characters at most. OK saves, BACK cancels.
* **Toggle the brackets**: TOOLS > the bracket-toggle item.
* **Store in a variable**: TOOLS > *Save*, then a letter A to Z.
* **Reset this element**: TOOLS > *Reset* (weight and bracket state).

## Fundamental constants

Categories: *Universal*, *Electromagnetic*, *Atomic and nuclear*, *Physico-chemical*, *Adopted
values*, plus *My drawer* (*Mon tiroir*) for favourites. Consult the CODATA publication for the
values themselves.

| To do this | Do this |
|---|---|
| Browse | OK or ▶ into a category, BACK out. |
| Name, symbol, unit | Highlight and press OK, or TOOLS > *Description*. |
| Edit a value | TOOLS > *Edit*, ▶, or type. Only 15 significant digits are kept. An invalid entry gives a Syntax or Math error. OK saves, BACK cancels. |
| Reset | TOOLS > *Reset* > *Select constant*, or *All* (confirmed). |
| Use in a calculation | TOOLS > *Save constant as var*, type a letter, OK; then use ALPHA + that letter in Calculation. |
| Add to favourites | TOOLS > *Save to my drawer*. |
| Remove from favourites | In *My drawer*: TOOLS > *Delete* > *Select constant* or *All* (confirmed). |

---

# Part 2. Finance

**HOME > Finance** lists nine calculation types. Choosing one opens a **Setup** tab: pick a
*Type* (the quantity to solve for), fill in the inputs, and press ▶ (or highlight the calculate
button and press OK). The answer is in the **Result** tab; some types add a **Table** and a
**Graph** tab. BACK or ◀ steps back.

Treat results as reference values and verify them against your financial institution's
figures. **Signs matter**: money paid out is negative, money received is positive, and the right
sign for PV or the purchase price depends on the calculation. (Depositing 3000 at simple
interest is entered as PV = -3000 to get a positive FV.)

| Type | Solves |
|---|---|
| Simple interest (*Intérêt simple*) | Interest and total on a deposit, by number of days. |
| Compound interest (*Intérêt composé*) | n, I%, PV, PMT or FV, with your payment and compounding frequencies. |
| Cash flow (*Flux de trésorerie*) | Uneven payment streams: NPV, NFV, IRR, payback period. |
| Amortization (*Amortissement*) | Interest and principal share of one payment or a range, and the balance. |
| Conversion (*Conversion*) | Effective vs nominal (annual) rate for n compoundings per year. |
| Cost/Sell/Margin (*Coût/Vente/Marge*) | Any one of cost, selling price, margin from the other two. |
| Day count (*Calcul jours*) | Days between dates, or a date a number of days before or after another. |
| Depreciation (*Dépréciation*) | Yearly expense under straight-line, fixed-percentage, sum-of-years-digits or declining-balance. |
| Bond calculation (*Calcul obligation*) | Bond price or annual yield. |

The full *Type* list of each tab is not reproduced here; open the menu to see it.

## Settings that change answers

SETTINGS inside Finance has three app-specific items. Check them first.

| Setting | Values | Affects |
|---|---|---|
| *Payment* (*Versement*) | Begin / End of period | Compound interest, Amortization |
| *Days/Year* (*Nombre de Jours/An*) | 365 / 360 | Simple interest, Day count, Bond |
| *Interest paid* (*Intérêt payé*) | Annual / Semi-annual | Bond |

## Graphs, tables and memo

* Simple interest has a Graph tab. Set TOOLS > *Graph colour* before graphing. TOOLS > *Trace
  curve* adds a crosshair; ▶ cycles PV, SI, FV (◀ goes back); BACK leaves.
* Depreciation adds a Table tab with the expense and remaining value for every year; ▶ then
  shows the graph.
* Bond results have a memo screen (TOOLS > memo display) showing the day counts used. From it,
  TOOLS > *Show coupon payment* steps through coupon dates with OK (365-day mode only).

## Terms and formulas

| Term | Meaning |
|---|---|
| n | Periods, payments, compoundings or years of life (days in simple interest). |
| I% | Annual rate (nominal); in depreciation, the rate or factor. |
| PV, FV, PMT | Present value, future value, payment. For depreciation: original cost, residual value. |
| P/Y, C/Y | Payments and compoundings per year. |
| PM1, PM2 | First and last payment of an amortization range. |
| INT, PRN, BAL, ΣINT, ΣPRN | Interest, principal, balance; the two sums over PM1 to PM2. |
| CF0 ... CFn | Cash flows; CF0 is time zero. n is at most 254. |
| NPV, NFV, IRR, PBP | Net present value, net future value, internal rate of return, payback period. |
| j, Y-1 | Depreciation year, and months of depreciation in the first year. |
| SL, FP, SYD, DB | The four depreciation methods; RDV is the remaining depreciable value. |
| PRC, CPN, YLD, CST, INT, RDV | Bond: price per 100, coupon rate, yield, price with accrued interest, accrued interest, redemption price. |
| PRD, N, A, B, D | Bond memo: days j1 to j2, coupons to maturity, days accrued, days to next coupon, days in the coupon period (B = D - A). |

Key relations (plain text, i = I%/100):

* **Simple interest**: SI' = n x PV x i / (365 or 360); SI = -SI'; FV = -PV + SI'.
* **Compound interest**: PV + alpha x PMT + beta x FV = 0, with beta = (1+i)^-n and alpha =
  (1 + i x S)(1 - beta)/i; S = 0 for End, 1 for Begin. If P/Y or C/Y is not 1 the nominal rate is
  first converted to an effective per-payment rate. I% is solved by **Newton's method**, so it
  is approximate. Entering both PV and FV requires opposite signs.
* **Cash flow**: NPV = CF0 + sum CFk/(1+i)^k; NFV = NPV x (1+i)^n; IRR is the rate where NPV
  = 0 (iterative, so NPV never lands exactly on zero).
* **Amortization**: interest = previous balance x effective rate; principal = PMT minus that.
  With End, BAL0 = PV; with Begin, payment 1 is all principal.
* **Depreciation**: straight line (PV - FV)/n; fixed percentage takes I% of what remains; SYD
  weights years in reverse order; declining balance takes I%/n of what remains. First-year
  amounts scale by (Y-1)/12, and a final partial year absorbs the rest when Y-1 is not 12.
* **Bond**: M = coupons per year (1 or 2). Price discounts redemption value and coupons at
  YLD/M per period; INT = -A/D x CPN/M; CST = PRC + INT. YLD is also iterative and approximate.

---

# Part 3. E-CON5 data-logger controller

E-CON5 makes the calculator the control panel and viewer for a **CLAB** data logger (third
party): three sensor inputs (CH1 to CH3) and a built-in three-axis accelerometer. The calculator
sets up the measurement, collects data, draws graphs and tables, analyses and saves. **It does
nothing useful without a logger.** Third-party sensors are supported; some are auto-recognised,
others come from a library or are defined by you. Familiarity with the logger's own manual is
assumed, and its firmware should be current.

## Connecting

1. **HOME > E-CON5**. *CLAB disconnected* means no link yet.
2. Join the calculator's 2.5 mm jack to the logger's calculator port with the 2.5 mm cable
   (found in an optional kit that also holds a USB cable).
3. Switch the logger on: LED blinks red with a beep, then turns green.
4. Plug sensors into inputs 1 to 3 (they map to CH1 to CH3).

The order of steps 1 to 3 is free. If the message persists, re-seat both ends of the cable.

## Layout

| Tab | Purpose |
|---|---|
| **Preparation** (main screen) | Live readings, sensors, measurement method, setup memory, Start. |
| **Analysis** | Graph and table of the last run, analysis tools, custom graphs, saving. |

◀ ▶ switch tabs (not with a menu or dialog open). A finished measurement always opens the
Analysis graph.

On the main screen, the **first row** shows which accelerometer axes are on; OK there opens the
**Setup menu**: *Accelerometer*, *Measurement method*, *Setup memory*, *Sensor info*, *CLAB
version*. Below it come the channel rows (CH1 to CH3, A-X to A-Z when enabled) with live
values. An icon at the left of each row shows graph style and colour and whether the sensor was
**auto-detected** or **set manually** (library, custom, or restored from a setup). A Start
button begins a measurement; an Analysis button opens the last graph.

**Channel menu** (TOOLS on a channel row):

| Item | Use |
|---|---|
| *Sensor menu* > *Library*, *Custom sensor*, *Select range*, *Information*, *Delete sensor* | Assign, define, re-range, inspect or clear the channel's sensor. |
| *Decimals* | Display digits, 0 to 7 (default 2). |
| *Change value* > *New value*, *Reset to zero*, *Reset value* | Offset a reading, tare it, or undo both. |
| *Line type*, *Line colour* | Graph style for the channel. |

## Workflow

1. **Prepare**: connect; make sure each needed sensor shows a live value (library or custom
   sensor if not); enable accelerometer axes if wanted.
2. **Method**: Setup menu > *Measurement method*; BACK when done.
3. **Measure**: highlight Start, OK. AC stops early and asks whether to keep the partial data.
4. **Analyse**: graph, table, *Analyze graph*.
5. **Save**: to lists or CSV; save the setup if you will repeat the experiment.

Starting a measurement (also via TOOLS > *Start measurement* on the graph or table) **deletes
the previous data**. For long runs check the battery first: if it dies mid-run, the calculator
switches off and the run is lost.

## Sensors

**Auto-detected and library.** A recognised sensor shows its reading at once. If the row does
not change, highlight the channel, TOOLS > *Sensor menu* > *Library*: an alphabetical list of
the logger maker's sensors, filterable by typing the start of a name. *Select range* changes
the range and display unit; for a detected sensor the entry marked EEPROM is its factory
default. For a library sensor you can set the range with nothing plugged in. *Sensor info*
(Setup menu) lists each channel's model, *Custom* for custom sensors, and the on/off state of
each accelerometer axis.

**Accelerometer.** Reads x, y and z within +/-20 m/s² (default) or +/-40 m/s². Face up with the
power-button side on top it reads about 0, 0, -9.8. Enable axes individually in Setup menu >
*Accelerometer*; each adds a row and a graph (▲ ▼ switch graphs).

**Custom sensors.** For sensors neither detected nor in the library. The channel must be empty
or already hold a library or custom assignment. TOOLS > *Sensor menu* > *Custom sensor* >
*New custom sensor*, fill in Properties, calibrate, then press OK on the save button. In the
list, TOOLS offers *Use custom sensor* (assign to the channel), edit and delete.

| Property | Notes |
|---|---|
| *Name* | Up to 8 characters. |
| *Type* | Input span: 0 to 5 V (default) or -10 to +10 V. |
| *Quantity*, *Unit* | Up to 8 characters each, blank by default. |
| *Minimum*, *Maximum* | Displayed range, -500 000 to 500 000 (defaults 0 and 5). |
| *Digits* | 0 to 7, default 2. |
| *Convert* | Voltage x to reading y: `ax + b` (default), `ax² + bx + c`, or `a ln x + b`; coefficients between -1 000 000 and 1 000 000. |

**Calibration.** With the sensor on the input matching the channel, open *Calibration*. Point1
shows the live voltage; when it settles press OK, type the true value (Quantity1), OK. Repeat
for Point2 (a quadratic needs Point3 too). Coefficients are computed for you; press ▲ to see
them. Losing power or the cable mid-way gives *Calibration failed*; start again.

**Offset and tare.** *New value* shows the current reading and shifts later readings by the
difference to what you type; *Reset to zero* tares; *Reset value* restores original calibration.

## Measurement method

| Logger mode | Behaviour |
|---|---|
| **Connected** (default) | Cable stays attached; the app drives the logger; data goes to the calculator. Time-based, Manual or Interval. |
| **Stand-alone** | Send the setup, unplug, measure on the logger alone, reconnect and download. For long or outdoor runs. Time-based only. |

| Type | Collects |
|---|---|
| **Time-based** | Samples at a fixed rate for a set time, ending by itself. |
| **Manual** (Connected only) | One sample per OK press, up to a count; you can also type values by hand with each (for example gas pressure from a sensor plus a volume you read yourself). |
| **Interval** (Connected only) | Time between two threshold crossings on one channel. |

Manual and Interval exist only in Connected mode, so Stand-alone is effectively Time-based.

**Time-based items.** *Unit* (time unit msec/sec/min/hour with matching rate unit; changing it
rescales values), *Duration* (default 10 s), *Frequency* (default 1/s), *Samples* (default
11), *Trigger*. Duration, Frequency and Samples are linked: edit one and another is recomputed
from the other two.

| Trigger | Connected | Stand-alone |
|---|---|---|
| *None* / *CLAB button* | Starts when you select Start. | Unplug, then press the logger's power button. |
| *CH1*, *CH2*, *CH3* | Starts when that channel crosses *Level*; *Direction* Up, Down or Both. | Same after unplugging; the button can still force a start. |
| *OK* | Standby screen, OK starts. | n/a |
| *Countdown* | Starts after 1 to 3599 s (default 10). | n/a |

**Manual items.** *Samples* (10), *Entries* (*None*, 1, 2 or 3 values per sample), and for each
entry *Quantity* and *Unit* (up to 8 characters; defaults q1 and u1 and so on) and *Digits* (0
to 7, default 2, rounding on entry). These become axis and column labels.

**Interval items.** *Samples* (10); *Source* (red *None* if nothing suitable is plugged in);
*Threshold* (default 50% of the source's range); *Edge* (Rise-Rise default, Fall-Fall,
Rise-Fall, Fall-Rise, Both); *Repeat* (off by default; on asks whether to gather another batch,
appended to the first). Use a single analogue-range sensor as source; certain photogates and
radiation sensors also work, with 0 to 5 V and 2.5 V applied. The screen says *Waiting for
sample* until the first qualifying edge, then plots Δt against index n.

### Flows

* **Time-based or Manual, Connected**: prepare, set method, Start. At high rates the graph is
  not live; a download progress screen appears instead. In Manual, each OK takes a sample and
  opens an input box per entry.
* **Stand-alone**: set Stand-alone, duration, frequency, trigger. Start, then *Send config to
  CLAB*. The logger's right LED turns blue (armed). Unplug; you may switch things off or use
  other apps. Press the logger's power button to run (green blinking; press again to stop).
  Steady green means data is stored. Reconnect, Start, *Get measured data*. Meanwhile **do not**
  reset the calculator's main memory or switch to Connected mode, or the data cannot be
  downloaded.
* **From a saved setup**: connect, Setup menu > *Setup memory*, pick a file, TOOLS > *Open
  memory*, confirm, BACK, plug in the sensors it names, start. A restored detected sensor shows
  **red** until the real sensor is attached.

## Setup memory

A **setup** bundles sensor assignments, accelerometer state, method settings and graph
settings; the live setup updates as you change them. Setup menu > *Setup memory* shows files.
On the top row OK offers *Save current setup* (name up to 8 characters) and *Init current
setup* (reset to initial state, confirmed). On a file, TOOLS has *Open memory*, *Information*
and *Delete memory*.

## Analysis

**Graphs.** Each channel in use gets a **standard graph** (CH1 to CH3, A-X to A-Z, Manual1 to
Manual3); you can add up to three **custom graphs**. ▲ ▼ switch graphs; cursor keys scroll;
zoom keys (symbols unclear in source) zoom both axes, vertically, or horizontally; AC restores
the original view. TOOLS: *Show table*, *Analyze graph*, *Show graph*, *Create custom graph*,
*Delete custom graph*, *Save format* (*List* or *CSV*), *Start measurement*.

**Table.** First column is X: `t(s)` for time-based runs, index `n` otherwise; other columns
carry quantity and unit (`T(°C)`, `ax(m/s2)`, `Δt(s)`). BACK, ◀ and ▶ return to the graph. To
choose what to save: cursor on a column's top cell and ▲ selects that column; select the whole
left column and press ◀ to select all. TOOLS: *Save format*, *Start measurement*, *Advanced
function* > *Ball bounce*.

**Analysis tools** (TOOLS > *Analyze graph*; BACK exits; the last pointer position is
remembered, so a tool may start at the end point):

| Tool | Behaviour |
|---|---|
| *Trace* | Pointer steps sample to sample with ◀ ▶ and shows coordinates. |
| *Average* | Mean between two points: move, OK to fix the start, move, OK for the end; OK toggles which end you move. |
| *Variation* | Change in X and Y between two points. |
| *Slope* | Tangent and slope at the pointer. A local smoothing average is used, so noisy data can give surprising values. |
| *Integral* | Area between curve and X axis over a chosen interval. |
| *Fit* | Fit over a chosen range to: line through origin, `ax + b`, quadratic, exponential, sinusoidal. TOOLS picks the model, ◀ ▶ and OK set the range, BACK, then TOOLS > *Information* shows coefficients. |

For richer regression, save to a list and use Stats, or save a CSV and import it into
Spreadsheet.

**Display properties** (TOOLS > *Show graph*; the first row names the graph and OK switches
graph; AC resets axis limits):

| Item | Notes |
|---|---|
| *Name* | Up to 8 characters, shown in the status bar. |
| *X axis* | Time-based: unit ms, s (default), min, hour. Manual and Interval: Index(n). Min/Max -360 000 to 360 000. |
| *Order* | Manual and Interval: *By time* (default) or *By value*. |
| *Y axis* | Min/Max -100 000 to 100 000, *Style*, *Colour*. |
| *Y2 axis* | Custom graphs only: second series (default none). |
| *Grid* | On by default. |

**Custom graphs.** TOOLS > *Create custom graph* (not offered when three exist; delete one
first). Choose X, Y and optional Y2 from what was measured: channel values, typed entries,
first and second time derivatives of any channel, velocity and acceleration from motion
sensors (needs two), and combined acceleration (needs two or more axes). Default style Line;
default colours black, blue, red for Custom 1 to 3. **Derived series are not shown in the
table, so save them from the graph screen.**

## Saving data

| Target | How |
|---|---|
| **List variable** | TOOLS > *Save format* > *List*, then *Replace* (writes from List 1) or *Select 1st list*. Two columns use two consecutive lists. A list holds 999 items at most; extra samples are cut with a warning. |
| **CSV file** | TOOLS > *Save format* > *CSV*, name up to 8 characters. Delimiter and decimal point follow the system CSV setting; row 1 holds quantity and unit labels, and symbols such as the degree sign may display badly on a computer. |

From the graph screen the current graph's data is saved. From the table: a single cell or all
cells saves every column; the whole left column saves X only; any other whole column saves X
plus that column.

## Ball bounce

A ready-made analysis for a ball dropped onto the floor under a motion sensor, which **must be
on input 1 (CH1)**. Typical method: Connected, Time-based, 5 s at 30/s, trigger *OK*. Start,
hold the ball under the sensor, press OK and release. In the table choose TOOLS > *Advanced
function* > *Ball bounce*, confirm CH1, accept the warning, enter the ball's mass in
**kilograms**, and pick Distance, Velocity and/or Acceleration graphs (at least one).

**This overwrites List 1 to List 9 and changes Stats graph settings.** Then open Stats: lists
hold raw time and distance (1, 2), corrected time (3), height above floor (4), velocity (5),
acceleration (6), and potential, kinetic and mechanical energy (7, 8, 9). Graph1 to Graph3 are
set for the chosen graphs; set two of them to *None* to view one alone.

## Limits

| Item | Maximum |
|---|---|
| Duration | 162 000 s (45 h) |
| Samples | 30 000 |
| Rate, 1 / 2 / 3 sensors | 100 000 / 50 000 / 15 000 per s |
| Rate, motion sensors 1 / 2 / 3 | 100 / 20 / 5 per s |
| Rate, counting sensor / tilt sensor / built-in accelerometer | 2 500 / 100 / 800 per s |

Set two of Duration, Frequency and Samples and the third follows. If the sensors in use at Start
conflict with the method screen, a warning appears and the rate is corrected (1000/s with the
accelerometer on becomes 800/s). For live graphing keep the rate within 400/s (one sensor),
200/s (two) or 100/s (three). Long runs drain the battery faster.

## Where the data lives

Main memory (E-CON5 group) holds the method settings and latest measurement; a very large run
is stored as `sample.dat` instead. Storage memory has an E-CON5 folder with subfolders for
exports (`.csv`), custom sensors (`.s4n`) and setups (`.s4t`).

## Error messages

| Message (approximate) | Meaning and remedy |
|---|---|
| CLAB not connected | An operation needed the logger. Connect, power on, re-seat the cable. |
| Measurement interrupted, save data? | AC pressed, or the link dropped during a Manual run. Yes keeps partial data. |
| Data read error, download error, can't save file/sensor, nothing to download | Link lost during a Connected time-based run or a download; a setup or sensor could not be saved (check settings and free storage); or a stand-alone run stored no samples (check the sensor). Check the link and retry or re-measure. |
| Invalid type | A `.s4t` or `.s4n` file has the wrong contents. Use a correct file. |
| Nothing to measure: no sensor detected (and "no entry defined") | Nothing plugged in, or required typed values missing in a Manual run. |
| No interval source specified / unavailable | Choose a Source and plug in that sensor. |
| Calibration failed | Logger off or cable out mid-calibration. Reconnect and restart. |
| Screen-receiver mode | Cannot delete a setup or sensor while the screen is mirrored to a computer. Disconnect first. |
