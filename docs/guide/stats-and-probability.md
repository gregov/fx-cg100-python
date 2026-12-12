# Statistics, probability and simulations

This chapter covers three apps on the GRAPH MATH+ (fx-CG100): **Stats** (*Stats*),
**Probability** (*Probabilités*) and **Simulations** (*Simulations*), plus how to move list
data in and out as CSV files. Key notation follows the rest of the guide: "SHIFT + x" for
shifted keys, and TOOLS, VARIABLE, CATALOG, SETTINGS, OK, EXE, BACK, HOME for the named keys.
French menu labels appear in *italics* where they help you find an item on a French-language
device.

## 1. Stats app

### 1.1 Layout and the basic workflow

Open it with HOME > Stats. It has four kinds of tab, walked through with the tab keys
(one-way, not cyclic):

| Tab | Purpose |
|---|---|
| List Editor (*Éditeur Listes*) | Type and edit data. Always the first screen. |
| Setup (*Configuration*) | Choose the job, then fill in its parameters. |
| Results (*Résultats*) | Numbers produced by the calculation. |
| Graph / Regression graph (*Graphe*, *Graphe régress*) | The picture. |

To choose a job:

1. In the List Editor, press the right tab key. If a "select type" menu appears, go to step 3.
   Otherwise highlight the first row of the Setup tab and press OK.
2. Pick one of four jobs: **Statistical calculations** (*Calculs statistiques*),
   **Graph** (*Graphique*), **Hypothesis test** (*Test d'hypothèse*) or
   **Confidence interval** (*Intervalle de confiance*). Press OK.
3. The Setup tab now shows that job's parameters. Fill them in, then press the right tab key
   (or highlight the Calc/Plot button and press OK) to run it.

### 1.2 List Editor

* Up to **26 lists** (List 1 to List 26) are open at once. The calculator keeps **six list
  files** (File 1 to File 6), so up to 156 lists in memory; switch file with
  SETTINGS > *Fichier de listes*.
* Which lists you need depends on the data:

| Data | Lists assigned in Setup |
|---|---|
| One variable, no frequencies | XList |
| One variable with frequencies | XList + Freq (*Eff*) |
| Two variables | XList + YList |
| Two variables with frequencies | XList + YList + Freq |

* A frequency list may contain only 0 or positive values; a single negative value gives a
  domain error. Rows with frequency 0 are ignored when finding the minimum and maximum.
* Entering data: type a value and press EXE (a calculation is evaluated on EXE and its
  numeric result is stored). To fill a whole list at once, highlight the list name and enter
  a brace list, for example via CATALOG > Statistics > `{}` then `1,2,3,4,5` and EXE.
  You can also assign a list expression to a list name, for example `List 1 + 2` typed with
  VARIABLE > List.
* Calculation-style list manipulation also works from the Calculation app.

TOOLS actions in the List Editor:

| Goal | How |
|---|---|
| Overwrite a cell | Highlight it and type. |
| Edit a cell's content | TOOLS > Edit. |
| Delete | TOOLS > Delete > One value (rows below move up), One list, or All lists. |
| Insert a cell | TOOLS > Insert (a 0 is inserted, rows below move down). |
| Sub-name (up to 8 characters) | Highlight the ST row of a list and type. The row is hidden when SETTINGS > *Sous-Titre* is off. |
| Colour | TOOLS > Colour on a cell, or on a list name to recolour the whole list (the sub-name keeps its colour; later entries in empty cells revert to black). |
| Sort | TOOLS > Sort/Skip > ascending or descending. Choose how many lists (up to 6), then the base list and the others in turn. |

Sorting fails if the same list is chosen twice or if the lists differ in length.

### 1.3 Summary statistics and regression

Choose **Statistical calculations**, then open the second row of the Setup tab to pick the
type:

* **1-variable stats** (*Stats à 1 variable*)
* **2-variable stats** (*Stats à 2 variables*)
* A **regression model** (applied to two-variable data):

| Family | Models |
|---|---|
| Linear | a·x+b, a+b·x, Med-Med |
| Polynomial | quadratic, cubic, quartic |
| Other | a+b·ln(x), a·e^(bx), a·b^x, a·x^b, sinusoidal, logistic |

Assign data lists if the defaults (the XList/YList/Freq rows of the Setup tab) are not what you
want, then run. Output:

* **1-variable results:** mean, Σx, Σx², population and sample standard deviation (σx, Sx),
  n, minX, Q1, median, Q3, maxX, mode, and the mode's count and frequency. How Q1 and Q3
  are computed depends on SETTINGS > *Type Q1Q3*.
* **2-variable results:** the same for x and for y (mean, sums, sums of squares, σ, S, min,
  max, n), plus Σxy.
* **Regression results** (name and formula shown at the top):

| Model | Values shown |
|---|---|
| Linear (both forms), a+b·ln x, a·e^(bx), a·b^x, a·x^b | a, b, r, r², MSE |
| Med-Med | a, b |
| Quadratic | a, b, c, r², MSE |
| Cubic | a, b, c, d, r², MSE |
| Quartic | a, b, c, d, e, r², MSE |
| Sinusoidal | a, b, c, d, MSE |
| Logistic | a, b, c, MSE |

Every value is stored in a variable you can insert from VARIABLE or CATALOG > variable data >
statistics (groups for X, Y, graph/regression, input, test results, and the three
summary points of a Med-Med fit).

While regression results are showing, TOOLS offers:

* **Save function** (*Enregistrer la fonction*): copy the equation into a function slot.
  Only an empty slot can be chosen; there is no overwrite.
* **Store residuals** (*Stocker rsidu ds mém list*): write y − ŷ for each data point into a
  list. Again the target list must be empty.

### 1.4 Statistical graphs

Choose **Graph**. The Setup tab lists three independent graph set-ups, Graph1, Graph2 and
Graph3. Graph1 defaults to a scatter plot; the other two default to None. Open one, press OK
again on its first row to pick the type, then assign lists, colours and options, and plot.

**One-variable types:** box-and-whisker, histogram, broken-line (frequency polygon), pie
chart, bar chart, normal probability plot, normal density curve.

**Two-variable types:** scatter plot, xy line plot, and a graph of any of the regression
models listed above.

| Type | Data setting | Notes and options |
|---|---|---|
| Box plot, histogram, broken line, normal density | XList, Freq | Histogram and broken line ask for a start value and a bin width before drawing. |
| Normal probability plot | XList | No frequency list. Marker shape and colour are options. |
| Pie chart | Data (one list) | At most 20 rows. Display as percentages or values. |
| Bar chart | Data1, Data2, Data3 | Up to three lists of equal length (otherwise a dimension error). Use Data1 then Data2; Data1 plus Data3 with Data2 = None is an error. Vertical or horizontal bars. |
| Scatter, xy line | XList, YList, Freq | Marker type and colour. |
| Sinusoidal and logistic regression graphs | XList, YList | These two cannot use a frequency list. |

Box plot options: show or hide outliers; colours for the box outline, whiskers, outliers and
fill; the fill can be *Auto* (blue from Q1 to median, yellow from median to Q3) and normal or
light density. Histograms, pie and bar charts have an area colour (*Auto* cycles blue, red,
green, magenta, cyan, yellow), a fill density and a border colour that can be cleared.

**Typical sequence for two-variable data:** plot the graph, press the right tab key and choose
a model (or "2-variable stats" for just the scatter), then press the tab key again to draw
the regression curve on top. In the Regression graph tab, TOOLS > *Tracer graphe régression*
adds further models, so several fits can be compared on the same scatter.

**Several set-ups at once:** from the Graph tab the right tab key opens a menu to pick which
set-up the Results show. A one-variable and a two-variable set-up cannot be drawn together.
Pie and bar charts must be the only active set-up (set the others to None).

**TOOLS in the graph window:**

| Item | Effect |
|---|---|
| Trace (*Parcourir courbe*) | Crosshair; left/right moves along the graph, up/down switches between graphs, BACK exits. |
| Zoom | Same zoom menu as elsewhere, but no Auto zoom. The + and − keys also zoom in and out. |
| Graph window (*Fenêtre graphique*) | View range. Editable only when SETTINGS > *Fenêtre graphique* is *Manuel*; the default *Automatique* fits the data. |
| Sketch (*Constructions*) | Clear screen, point, segment, circle, vertical line, horizontal line, pen, text. |
| Plot function | Overlay a function from the Graph & Table app (two-variable graphs). |
| Graph solve > y-image | On a regression graph, enter x and read y at that point. |
| Background fade | Background image opacity. |
| %/Data, Store % in list | Pie chart only: toggle the labels, or save the percentages into a list. |

Cursor keys pan the view. Pie charts and all test graphs ignore the Manual window setting.

### 1.5 Hypothesis tests

Choose **Hypothesis test**; the second Setup row picks the test.

| Family | Tests |
|---|---|
| Z | 1-sample, 2-sample, 1-proportion, 2-proportion |
| t | 1-sample, 2-sample, linear regression t-test |
| χ² | goodness of fit, two-way (contingency table) |
| Other | 2-sample F test, ANOVA (one-way or two-way) |

Set-up:

* **Data source** for sample tests (Z, t, F): *List* (assign lists, with optional frequency
  lists) or *Variable* (type mean, standard deviation and n yourself; the Z tests need no
  sample standard deviation since σ is given).
* **Alternative hypothesis:** a row of the form μ ≠ μ0, < or > (similarly p, ρ/β, σ1 versus σ2,
  μ1 versus μ2). The choice gives a two-sided, lower-tail or upper-tail test.
* **Other parameters:** population σ for Z tests, sample count and success count for
  proportion tests (x is an integer ≥ 0, n a positive integer, expected proportion strictly
  between 0 and 1), and the **pooled** switch for the 2-sample t test.
* **χ² goodness of fit:** a list of observed counts (positive integers), a list of expected
  frequencies, the degrees of freedom, and an optional list to receive each cell's
  contribution (CNTRB).
* **χ² two-way:** observed and expected matrices (Mat A to Mat Z), each at least 2 × 2; the
  observed matrix holds positive integers.
* **Linear regression t-test:** XList, YList and optional Freq.
* **ANOVA:** choose 1 or 2 factors. Lists are FactorA (and FactorB) with level numbers, and
  Dependent holding the observations, one row per observation.
* Colour of the test graph is selectable (not used for the regression t-test or one-way
  ANOVA).

Results tab: the test statistic (z, t, χ², F), p-value, estimated proportions, degrees of
freedom, a and b (regression t-test), and the summary statistics of the samples (means,
standard deviations, pooled S, sizes, standard error, r, r²). ANOVA results appear as a
textbook table (df, sum of squares, mean squares, F, p) for A, B, A×B (omitted if each cell
has a single observation) and error; the table is wider than the screen and scrolls.
TOOLS > *Stocker rés ds mém list* saves the displayed numbers into an empty list (ANOVA
uses five consecutive lists, so the start must be List 1 to 22). Alternative-hypothesis
settings are not saved.

Graph tab (all tests except two-way ANOVA): the distribution with the p region shaded. TOOLS
has *Calculer la valeur P* and the matching statistic item (Z, T, CHI or F) that puts a
crosshair on the statistic (both points for a two-sided test; invisible if outside the
window). Results land in the variables Z/T/C/F and P. Two-way ANOVA draws an interaction
plot (x from factor A, one curve per level of B, y is the cell mean), navigated with Trace.

### 1.6 Confidence intervals

Choose **Confidence interval**; the second Setup row picks the type.

| Family | Intervals |
|---|---|
| Z | 1-sample, 2-sample, 1-proportion, 2-proportion |
| t | 1-sample, 2-sample (with a pooled option) |

Data entry is as for tests (list or variable). The **C-Level** is a number between 0 and 1
(0.95 and 0.99 are typical). The Results tab shows the lower and upper limits (Lower, Upper),
degrees of freedom or estimated proportions where relevant, and the sample summary.
TOOLS > *Stocker rés ds mém list* stores the displayed values in an empty list.

## 2. Probability app

HOME > Probability opens a distribution menu.

| Kind | Distributions |
|---|---|
| Discrete | Binomial, Poisson, Geometric, Hypergeometric |
| Continuous | Normal, Student, χ², Fisher (F) |

Each distribution is also available as a function in the Calculation app via the catalogue.

**Three steps** (tabs *Select*, *Setup*, *Results*):

1. Choose a distribution with OK or the right tab key.
2. In Setup:
   * **Type** (tail): lower tail (P(X ≤ x)), interval (P(Inf ≤ X ≤ Sup)), upper tail
     (P(X ≥ x)), or single value P(X = x), the last for discrete distributions only. The
     tail symbols are shown as icons that did not survive in the source text, so the order
     in the menu is unclear.
   * **Data:** *Variable* for one value (x, or Inf and Sup), or *List* for many values
     (List, or L.List and U.List); with a list, TOOLS > *Modifier les listes* opens the List
     Editor and *Sélectionner la liste* picks the list number.
   * **Parameters:**

| Distribution | Parameters |
|---|---|
| Binomial | Number of trials, p (0 to 1) |
| Normal | μ, σ (> 0), and a "show Z" switch. When it is on, μ = 0 and σ = 1 are used. |
| Poisson | λ (> 0) |
| Geometric | p (> 0 up to 1) |
| Hypergeometric | n, M, N (N is the population size; n ≤ N and M ≤ N, integers). Roles of n and M are garbled in the source. |
| Student | df (> 0) |
| χ² | df (positive integer) |
| Fisher | numerator df, denominator df (positive integers) |

   * Graph colour can be set (Variable mode only). TOOLS > *Description des paramètres* explains
     each parameter on screen.
3. Run with the right tab key or the Calc button.

In Results with *Variable* data you can change x (or Inf/Sup) and recompute p, or change p and
get the corresponding x (inverse). Select the value and type a number, or use TOOLS >
*Modifier/Afficher la valeur*. The inverse works for lower and upper tails, and for the
interval type only with the normal distribution. It is unavailable for the single-value
type on a discrete distribution, and a discrete inverse returns an integer (precision drops
if p has 10 or more digits). TOOLS > Type changes the tail; TOOLS > *Fenêtre graphique* shows the
view range (viewing only; edits have no effect); TOOLS > *Fondu arrière-plan* sets background opacity; with
*List* data, TOOLS > *Stocker proba dans une liste* saves every computed p.

**Limits.** Open-ended tails are computed as ±9.99 × 10^99. A domain error occurs for:

* Binomial: trials ≥ 100 000, or p within 0.00001 of 0 or 1.
* Normal: a data value (and probably μ) of 1×10^10 or more, or −1×10^10 or less (unclear in source), or σ ≥ 1×10^10.
* Poisson: λ ≥ 1000.
* Geometric: p ≤ 0.00001, or p ≥ 0.99999 below 1.
* Hypergeometric: n ≥ 201, or M or N ≥ 100 000.
* χ²: df ≥ 1×10^16.
* Fisher: either df ≥ 2 000 001.

## 3. Simulations app

Six experiments, chosen from the menu at HOME > Simulations: **coin toss**, **die roll**,
**spinner wheel**, **balls**, **card draw** and **random integers**.

Setup tab:

| Experiment | Settings |
|---|---|
| All | Number of trials (integer, 1 to 999); refresh rate (after 1, 20, 50 trials or after the last); random seed (1 to 99999). |
| Coin | 1, 2 or 3 coins. |
| Die | 1, 2 or 3 dice; 4, 6, 8, 12 or 20 faces. |
| Wheel | 2 to 8 sectors. |
| Balls | 2 to 5 ball types (A to E); with or without replacement. |
| Cards | 1, 2 or 3 decks; deck of 32 or 52 cards; with or without replacement. |
| Random integers | How many numbers (1 to 6); range start (0 to 98) and end (up to 99); allow repeats or not. With repeats off, the range must be larger than the count. |

TOOLS > Reset restores all defaults. For coin, die, wheel and balls, TOOLS > **Weights**
biases the outcomes: for coin, die and wheel, each outcome has a weight (0 to 999, default 1)
and a probability (up to four decimals); changing one recomputes the others. For balls the
weight is the number of balls of each type (0 to 999, default 10). BACK closes the editor.

Run with the right tab key or the Calc button. In the Result tab:

* The left column counts trials. Up/down scrolls the table, left/right scrolls a graph.
* OK repeats the same number of trials; typing a number (or TOOLS > *Ajouter (n) essais*) runs
  that many more.
* TOOLS > *Affichage des résultats* picks table, graph or both (coin, die, wheel and balls only).
  In graph mode, Trace gives the frequency and probability of each bar.
* TOOLS > Save writes each result column to a list; you choose a target list number per row.
  A number already used by another row gives a "data in use" message. For cards, rank and
  suit go to separate lists (A=1, J=11, Q=12, K=13; suits are numbered 1 to 4). Check the
  lists in the Stats app.
* TOOLS > Delete clears the results and returns to Setup; so does BACK (confirm with OK).

What the table shows: for one coin, the cumulative count of heads; for several coins, heads per
toss; for dice and the wheel, the number or total per throw; for balls, the type drawn; for
cards, rank and suit; for random integers, the integers generated. The graph shows frequency
by outcome (cumulative heads count for multi-coin tosses; no graph for cards or random
integers).

Two extra SETTINGS items exist for this app: *Afficher le max* (show the maximum on the
vertical axis) and *Animation* (play an animation before results).

## 4. Working with CSV files

CSV files live in **storage memory**. You can save and load them from the List Editor (Stats),
the Matrix tab (Calculation) and the Spreadsheet app.

**What can be imported:**

* Delimiter comma or semicolon; decimal point or decimal comma. Tab-delimited files are not
  supported. Set the delimiter and decimal separator in the Settings app > *Régler Format CSV*
  before saving or loading.
* Line endings CR, LF or CRLF.
* File names of up to 8 single-byte characters.
* Limits: a matrix up to 999 × 999; a list file or spreadsheet up to 26 columns and 999 rows.
  Larger files give an invalid-size error. A cell that cannot be converted (an expression or
  string) stops the import with a message naming the row and column.

**What happens on export:** fractions are written as a formula (for example `=2+3/4`);
values containing π or roots become decimals; for complex numbers only the real part is kept.
Spreadsheet export saves results, not formulas, and error cells become blank. Recalculate
first (TOOLS > *Recalculer*) because saving does not recompute formulas.

**Saving:** TOOLS > CSV > *Enregistrer sous*, choose the folder (ROOT or a subfolder: highlight
it, OK to enter, then highlight its name and OK again), then type a file name.
In the List Editor this saves the currently open list file (all 26 lists).

**Loading:**

| Where | How |
|---|---|
| Matrix (Calculation app) | Highlight the target matrix (existing data is overwritten), TOOLS > CSV > *Charger*, pick the file. |
| List Editor, replace everything | TOOLS > CSV > *Charger* > *Fichier*. |
| List Editor, start at a column | Put the cursor in the starting column, TOOLS > CSV > *Charger* > *Liste*; columns are replaced to match the file's width. |
| Spreadsheet | TOOLS > CSV > *Charger*. |

**The first row and the sub-name row.** The setting *Régler Format CSV* > *Importer sous-nom*
(on/off) controls the list sub-name row.

* **On:** export writes the sub-names in double quotes as the first row; import treats the
  first row as sub-names only if every column's first cell is a quoted string (double or single
  quotes). If the first row is numeric it is treated as data and the sub-name row stays
  empty.
* **Off:** export writes data only; on import a first row of quoted strings is skipped and
  loading starts at row 2.
* Files from general spreadsheet programs may not satisfy the all-columns-quoted rule; if
  the sub-names do not come in, add the quotes in a text editor first.
* For matrices, a first row of quoted strings is likewise skipped.
