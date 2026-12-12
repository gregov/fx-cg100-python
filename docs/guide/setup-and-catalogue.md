# Setup menu and function catalogue

Two menus you will use in almost every app: **Setup** (SETTINGS key), which holds the current
app's options, and **Catalogue** (CATALOG key), which lists every function, command, app
variable and symbol. French labels of the device are given in *italics*.

## Setup menu

Press SETTINGS inside an app to open its setup menu. Which items appear depends on the app.
Highlight an item and press OK to cycle or open it. Items are grouped by the apps they serve:

| Group | Appears in |
|---|---|
| General | Most apps |
| Graph | Graph & Table; also some of the items in Sequences, 3D Graph, Dynamic Graph, Conics, Stats, Probability, Finance and Geometry |
| Stats | Stats |
| Spreadsheet, Finance, Simulations, Dynamic Graph, 3D Graph, Geometry | The app of the same name |
| App-specific | A few particular apps (named in the table below) |

In the tables, **bold** marks the factory default. Settings return to default through
Settings app → Reset → Setup (see the user guide).

### General settings

| Setting (French) | Options | Effect |
|---|---|---|
| Angle (*Angle*) | **Degrees**, Radians, Grads | Angle unit for input and output. Geometry has no Grads. |
| Complex format (*Forme complexe*) | **Real**, a+bi, r∠θ | Real: real-only range (an error if a real-argument function would give an imaginary result; if you enter a complex argument, complex calculation is still done and shown as a+bi). a+bi: complex range, rectangular results. r∠θ: complex range, polar results. |
| Display (*Affichage*) | Fix0 to Fix9; Sci1 to Sci10; **Norm1**, Norm2 | Result format. Fix: number of decimals (0 to 9), rounded. Sci: significant digits (1 to 10) in exponent form. Norm1 and Norm2: automatic switch to exponent form outside a range (Norm1 below 10^-2 or from 10^10 up; Norm2 below 10^-9 or from 10^10 up). |
| Engineering symbols (*Symbole ingénieur*) | On, **Off** | Show results with the suffixes m, μ, n, p, f, k, M, G, T, P, E. Lives inside the Display setting. |
| Fraction result (*Résultat fraction*) | **Improper**, Mixed | Form of fraction results. (The two options are shown as small icons; which is which is inferred from the default being improper.) |
| ×10 key (*Touche* ...) | three options, first is default | What the ×10ˣ key types: the plain ×10^ entry (default), or one of two function-style entries that apply 10^n to the value before and after it. The exact notation is partly unclear in source. |
| Show option numbers (*Afficher ...*) | **On**, Off | Show the number/letter in front of menu and dialog items. The shortcuts work even when hidden. |

### Calculation-type apps

| Setting (French) | Options | Apps | Effect |
|---|---|---|---|
| π result (*Résultat π*) | **On**, Off | Calculation, Inequalities, Equations | On: show results with √ and/or π where possible. Off: decimals. |
| Simplify (*Simplifier*) | **Auto**, Manual | Calculation | Auto reduces fraction results. Manual leaves them unreduced; you can reduce later with ISimp (below). |
| Σ display (*Affichage Σ*) | On, **Off** | Sequences | Show a column of cumulative sums in the Table tab. |

With complex format a+bi or r∠θ, fraction results are always simplified, even if Simplify is Manual.

### Graph settings

| Setting (French) | Options | Effect |
|---|---|---|
| Show window (*Afficher fenêtre*) | **On**, Off | On: the View Window dialog opens before each graph is drawn. Off: the current window values are used straight away. |
| Table with graph (*Table avec graphe*) | On, **Off** | Show the graph next to the table in the Table tab. |
| Coord (*Coordonnées*) | **On**, Off | Show the coordinates of the trace pointer. |
| Show equation (*Afficher équation*) | **On**, Off | Show the equation of the graph under the trace pointer. |
| Grid (*Grille*) | On (dots), **Line**, Off | Grid style. Geometry defaults to Off. |
| Axes (*Axes*) | On, Off, **Scaled** | Axes without scale, hidden, or with tick scale. Geometry defaults to Off. |
| Label (*Label*) | **On**, Off | Labels for the x axis, y axis and origin. |
| Simul graph (*Graphes simultanés*) | On, **Off** | On: all graphs are drawn at the same time. Off: one after another. |
| Construction (*Construction*) | Black, Blue, Red, Magenta, **Green**, Cyan, Yellow | Colour of points and lines made by plot and sketch tools. |
| Line type (*Type de ligne*) | **Normal**, Thick, Broken, Dotted, Thin | Line style of sketch tools. |
| Plot type (*Type de tracé*) | **Continuous**, Dotted | Draw graphs as a line or as separate points. |
| Inequality type (*Type d'inéquation*) | Intersection, **Union** | How several inequality graphs are shaded: only where all hold, or where any holds. |
| Derivative (*Dérivée*) | On, **Off** | Add a derivative column to the Graph & Table Table tab and show the derivative at the trace pointer (Graph & Table and Conics). The pointer value also needs Coord on. |
| Background (*Fond d'écran*) | **None**, Open | Open picks a background image from storage memory (a `.g4p` or `.g3p` file). |

### Stats settings

| Setting (French) | Options | Effect |
|---|---|---|
| Graph window (*Fenêtre graphique*) | **Auto**, Manual | Auto: the window is set to suit each graph type. Manual: your window is used, except for pie charts and hypothesis-test graphs, which always use an automatic window. |
| Q1Q3 type (*Type Q1Q3*) | Standard, **On data** | Standard: split at the median, then take the medians of the two halves. On data: pick the data value just above the 25 % and 75 % cumulative-frequency points. |
| Sub-name (*Sous-Titre*) | **On**, Off | Show the sub-name row of the List editor. |
| List file (*Fichier de listes*) | **File1** to File6 | Which of the six list files is active. |

### Spreadsheet settings

| Setting (French) | Options | Effect |
|---|---|---|
| Auto calc (*Calcul automatique*) | **On**, Off | Recalculate formulas whenever data is entered. |
| Show (*Afficher*) | **Formula**, Value | What the edit box shows when the cursor is on a formula cell. |
| Move (*Déplacement*) | **Down**, Right | Where the cursor goes after an entry or paste. |

### Finance settings

| Setting (French) | Options | Effect |
|---|---|---|
| Payment (*Versement*) | Begin, **End** | Payment at the start or end of each period. Affects compound interest and amortization. |
| Days/year (*Nombre de Jours/An*) | **365**, 360 | Affects simple interest, day count and bond calculations. |
| Interest paid (*Intérêt payé*) | **Annual**, Semiannual | Coupon interval for bond calculations. |

### Simulations, Dynamic Graph, 3D Graph, Geometry

| Setting (French) | Options | App | Effect |
|---|---|---|---|
| Show max (*Afficher le max*) | On, **Off** | Simulations | Show the maximum of the vertical axis on the Result graph. |
| Animation (*Animation*) | **On**, Off | Simulations | Play an animation before showing the result. |
| Loop (*En boucle*) | On, **Off** | Dynamic Graph | On: keep drawing until you press AC. Off: return to the Setup tab after 10 increase/decrease cycles of the coefficient. |
| Locus (*Lieu*) | On, **Off** | Dynamic Graph | Show the loci of drawn graphs. |
| Draw speed (*Vitesse de tracé*) | Fast, **Normal** | Dynamic Graph | Fast plots every second x point. Only applies to y= type functions. |
| Axes (*Axes*) | **On**, Off | 3D Graph | Show the Cartesian axes. |
| Box (*Boîte*) | **On**, Off | 3D Graph | Show the bounding box axes. |
| Label (*Label*) | **On**, Off | 3D Graph | Show axis labels. |
| Angle unit (*Unité d'angle*) | **On**, Off | Geometry | Show units on angles. |
| Length unit (*Unité de longueur*) | mm, cm, m, km, in, ft, yd, mile, **Off** | Geometry | Unit shown on lengths. |
| Scale (*Graduation*) | 0.01 to 1000 in steps of 0.01; default **1** | Geometry | Spacing of grid points and lines. |

## Catalogue menu

CATALOG opens a full list of functions, commands, app variables and symbols that you can drop
into the expression you are typing. In the Python app and Base-N, CATALOG shows a catalogue
specific to that app instead (see those chapters).

### Top level

| Entry | Contents |
|---|---|
| *Historique* (history) | Your last 10 functions and commands inserted from the Catalogue, plus pinned items. |
| *Tout* (All) | Alphabetical list of everything (A to Z) and a Symbols page. Press the letter key to jump to items starting with that letter. |
| Category entries | The groups listed below. |
| *Données variables* (variable data) | Input and result variables of the apps (see below). |

Anything not listed under a letter is under All → Symbols.

### Input history

* Shows up to 10 recently used items.
* **Pin:** highlight an item and press TOOLS. A pin icon appears at its left, and pinned items
  go to the top of the list next time. Pinned items count toward the 10.
* **Unpin:** highlight a pinned item and press TOOLS again.

### Names and syntax conventions

* Category menus show friendly names (for example "Integral"). The All list and the history
  show the one-line form, with empty argument slots (for example `∫(,,)`).
* Some functions have both a natural-input form (textbook layout) and a line form; you get
  the textbook layout in natural input mode and the one-line form in linear mode.
* Optional arguments are written in square brackets. For `∫(f(x),a,b[,tol])` the tolerance may
  be left out.
* Many analysis functions (derivative, integral, Σ, FMin, FMax, Solve and so on) cannot be
  nested inside each other's first argument.
* When the function is trigonometric, set the angle unit to Radians before using calculus
  functions on it.
* Some functions accept a list wherever a single number is expected, and return a list.
* Variable forms: lists are `List 1` to `List 26` or `List Ans`; matrices and vectors are
  `Mat A` to `Mat Z` or `Mat Ans` (`Vct` for vectors). Type the letter or Ans after the prefix.

### Categories and representative items

| Category | Representative items |
|---|---|
| Function analysis (*Étude de fonction*) | d/dx, d²/dx², ∫, Σ, SolveN, Solve, Rmdr, Int÷, ISimp, FMin, FMax, log, ln, log with base |
| Probability (*Probabilités*) | !, nPk (permutations), nCk (combinations), Ran#, RanInt#, RanNorm#, RanBin#, RanList#, RanSamp# |
| Numerical calculation (*Calcul numérique*) | GCD, LCM, Abs, Int, Frac, Intg, Rnd, RndFix, MOD, MOD_Exp |
| Unit conversions (*Conversions d'unité*) | Unit commands joined by the conversion arrow; see below |
| Variable data (*Données variables*) | Stats, distribution, table, sequence and equation result variables |
| Vector (*Vecteur*) | DotP, CrossP, Angle, UnitV, Norm |
| Matrix (*Matrice*) | Det, Trn, Identity, Ref, Rref, Augment, Fill, Dim, inverse |
| Complex number (*Nombre complexe*) | Abs, Arg, Conjg, ReP, ImP, i, conversions to polar and rectangular |
| Statistics (*Statistiques*) | Min, Max, Mean, Median, StdDev, Variance, Seq, Cuml, Percent, Sum, Prod, ΔList, List→Mat, Mat→List, regression estimates |
| Angle/Coord/Sexa | °, r, g, DMS conversion, Pol, Rec, sexagesimal entry |
| Distributions, standard normal (*Lois de probabilités*) | P(, Q(, R(, normalized variable t( |
| Distributions, general | Normal, Student t, χ², F, binomial, Poisson, geometric and hypergeometric families |
| Hyperbolic function | sinh, cosh, tanh and their inverses |
| Unit prefixes | m, μ, n, p, f, k, M, G, T, P, E (engineering prefixes) |
| Symbols | ^, <, >, ≤, ≥, ≠, =, parentheses, brackets, braces, quotes, comma, colon, ∠ |

### Notes on a few items

**Calculus and solving**

* Derivatives and integrals are numerical approximations; accuracy drops at discontinuities,
  sharp changes, extrema or inflection points in the interval, and for results near zero. For
  an integral over an awkward interval, splitting it into parts can improve accuracy.
* `Σ(f(x),x,a,b[,n])`: any alpha variable may be used, n is the step (default 1).
* `SolveN` returns up to 10 solutions as a list, with the right-hand side defaulting to 0 and
  the variable to x. `Solve` finds one solution from a starting estimate and optional bounds.
* `FMin` and `FMax` return a list with the coordinates; the optional last argument (1 to 9)
  trades speed for precision.
* ISimp reduces a fraction by the smallest prime divisor, or by a divisor you give. It is used
  in the Calculation app when Simplify is set to Manual and complex format is Real.

**Random numbers**

* `Ran#` returns a 10-digit number between 0 and 1. With an integer argument 1 to 9 it follows a
  fixed repeatable sequence; `Ran# 0` resets the sequences.
* `RanInt#(n,m[,count])`, `RanNorm#(σ,μ[,count])`, `RanBin#(n,p[,count])` and
  `RanList#(count[,seq])` return lists when a count is given.
* `RanSamp#(list,n[,m])` samples from a list: m = 0 (default) allows repeats, m = 1 does not.

**Rounding**

* `Rnd` rounds the last result (Ans) to the current Display setting, so later calculations use
  the rounded value. `RndFix(n[,m])` rounds to m decimals (0 to 9), or to the Display setting if
  m is omitted.

**Distributions**

* Three function types exist for each family. PD: probability density or probability of a value.
  CD: cumulative probability between Lower and Upper. Inv...CD: the inverse.
* The result goes into variable `p` (or `xInv`, `x1InvN`, `x2InvN`, `zLow`, `zUp`, `tLow`, `tUp`
  for inverse cases) and also into Ans; a list argument gives a list result in List Ans.
* For example `NormCD(-1,1)` is about 0.6827.
* The P/Q/R functions of the standard normal distribution are meant to be used after one-variable
  statistics, together with the normalized variable t.

**Unit conversions**

Syntax: a value, a unit command, the conversion arrow, then another unit command from the same
group. A list of values is accepted. Groups: length, area, volume, time, temperature, speed,
mass, force, pressure, energy, power. Example: `25.4 [cm]→[in]` gives 10.

**Variable data**

* Statistics: x-data results (count, mean, σ, s, min, max, sums), y-data results, graph results
  (median, quartiles, mode, regression coefficients a to e, r, r², MSe), median-median summary
  points, test inputs and test and confidence-interval results.
* Probability: p, xInv, x1InvN, x2InvN, zLow, zUp, tLow, tUp.
* Table and Sequences: the table contents as a matrix.
* Equation: polynomial and simultaneous-equation coefficients and solutions as matrices.

### Items where the source text was unclear

* Fraction-result and ×10 key option labels are icons and could not be read exactly.
* The regression-estimate functions (estimated x from y and y from x) are symbol-only names.
