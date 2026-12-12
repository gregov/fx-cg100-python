# Calculation and Base-N

Reference for two apps on the GRAPH MATH+ (fx-CG100): **Calculation** (*Calculs*), the
general-purpose calculator, and **Base-N**, for binary, octal, decimal and hexadecimal
arithmetic. The last sections cover evaluation order, numeric limits and the most common
error messages. For keys, menus and the HOME screen see [../user-guide.md](../user-guide.md).

Notation: "SHIFT + x" means press SHIFT, then x. **SETTINGS** is the Setup menu of the
current app. French labels are in *italics*.

---

# Part 1: Calculation app

HOME > Calculation. It works with real and complex numbers, vectors, matrices and lists. The
main screen is the **Calc** tab; the **Vector** and **Matrix** tabs are editors for the
variables of those types.

## Basics

* Type the expression, press EXE. The result appears on the next line, right-aligned.
* **AC** clears the expression being typed. On an empty input line, AC clears the whole Calc
  tab (the history).
* **Ans** holds the last result. Insert it with SHIFT + (the key labelled Ans). It is also
  inserted for you when:
  * a new line starts with an operator (`+ - × ÷`), so `÷4` becomes `Ans ÷ 4`;
  * you press the square or power key at the start of a line;
  * you open a function that takes its argument first, such as `n!` or `nPr`.
* Assigning to a variable (`value → variable`) also updates Ans.
* The store arrow `→` is a SHIFT function (see the key legend). A negative number is typed
  with the separate (−) key, not the subtraction key.

## History

The Calc tab keeps the **30 most recent** entries (expression plus result).

| Goal | How |
|---|---|
| Edit and re-run an old line | Highlight it with ▲/▼, press ◀/▶ to get a cursor, edit, press EXE. All later lines are recalculated. |
| Reuse a result in a new expression | Highlight the numeric result line and press OK; it is copied to the clipboard and can be pasted. Not possible for vector/matrix/list results (OK opens the Ans window instead) or for results that cannot be typed back in (for example some ISimp outputs). |
| Delete one entry | Highlight it, TOOLS > *Supprimer la ligne*. |
| Delete all history | TOOLS > *Tout supprimer*. |

Changing the **π result** setting in SETTINGS also wipes the history.

## Result format (FORMAT key)

After a result is shown, press FORMAT to re-display it. The same change applies to the
detail view of a cell.

| Item | Effect |
|---|---|
| Standard / Decimal (*Standard ⇄ Décimal*) | Toggles between a symbolic result (fraction, root, π) and a decimal. A decimal can be turned back into a fraction when the conversion is possible. Standard form needs the *Result π* setting on. |
| Mixed / improper fraction | Toggles how a fractional result is written (offered for fractional results). |
| Sexagesimal (*Sexagésimal*) | Shows degrees-minutes-seconds. |
| Engineering notation, and its inverse | Rewrites as a × 10^n with n a multiple of 3. Each press shifts the exponent down by 3 (or up by 3 for the inverse). |

Shortcut: end an entry with SHIFT + EXE instead of EXE to get the decimal result directly.

### When a result stays a fraction

A fractional result is kept as a fraction only if its linear form fits in **10 characters**
(integer part, numerator, denominator and the two separators all count; a proper fraction
costs three places for the separator plus digits, an improper mixed number five). Longer
results fall back to a decimal. Symbolic results mixing fractions, roots and π are likewise only shown inside limited ranges.

## Variables

| Kind | Names | Notes |
|---|---|---|
| Alpha variables | A to Z, r, θ (28 in all) | Hold numbers. Browse with VARIABLE > *Alpha*. The calculator's `x` key and variable X are the same. |
| Function variables | y1, y2, ... | Functions stored in the Graph & Table app. VARIABLE > *Fonction*. Typing just `y1` evaluates it at the current value of x. Functions entered through Graph & Table's linear-equation templates cannot be recalled here. |
| Vector variables | Vct A to Vct Z, Vct Ans | See below. `Vct x` and `Vct X` are the same variable. |
| Matrix variables | Mat A to Mat Z, Mat Ans | See below. |
| List variables | List 1 to List 26, List Ans | See below. |

* **Store:** `value → variable`. You can fill several consecutive alpha variables at once:
  `10 → A ~ F` (the `~` is in CATALOG > *Symboles*).
* A stored value is converted according to the angle unit and complex format in force when it
  is stored.

## Scientific functions and ×10^x

Every built-in function is in the CATALOG; the commonly used ones are on the keys. Set the
**Angle** (SETTINGS) before using trig functions.

The ×10ˣ key behaves according to a setting (SETTINGS, the ×10 key item):

| Setting | What the key types | Consequence |
|---|---|---|
| ×10^□ (default) | The same as typing `× 10 ^` | Plain left-to-right evaluation. |
| A function form `a ×10 n` | A dedicated operator taking a mantissa and an integer exponent | Binds tightly: it is evaluated before `×` and `÷` (see order of operations). |
| The same, wrapped in parentheses | Like the above, with parentheses added automatically (not when a sexagesimal mark follows immediately) | Same priority as above. |

So `100 ÷ 2 ×10 2` gives `5000` with the default and `0.5` with either function form. If
a formula behaves oddly, check this setting first.

## Prime factorisation

Compute an integer (2 or more, **fewer than 10 digits**), then TOOLS > *Décomp. facteurs
premiers*. The same menu works on any integer result line highlighted in the history. The
dialog is display-only; BACK or AC closes it.

## Complex numbers

* Rectangular entry: `1 + i` (the `i` is a SHIFT function). Polar entry: `2 ∠ 45`, with ∠
  also a SHIFT function.
* How an imaginary result is shown depends on SETTINGS > *Complex format*:

| Format | Behaviour for a square root of −1 |
|---|---|
| Real (*Réels*) | Non-real error (when the argument was real). Complex arguments behave as in a+bi. |
| a+bi | Rectangular: `i`. |
| r∠θ | Polar: `1∠90` (in degrees). |

* The angle in polar results lies in (−180°, 180°], (−π, π] or (−200, 200] grad.
* Absolute value, argument, conjugate, real/imaginary parts and polar/rectangular conversion
  are in CATALOG > *Nombre complexe*.

## Vectors and matrices

Capacity: matrices up to **999 × 999**; vectors are a single row (1 × up to 999) or a single
column (up to 999 × 1).

### Filling a variable

1. In the Calc tab, switch tab (⇥ opens Vector, ⇤ opens Matrix).
2. Highlight Vct A or Mat A, TOOLS > *Dimension*, enter rows and columns (EXE between
   them, then OK).
3. The input grid opens: type each element followed by EXE, then BACK or OK to return to the list.

Other ways to get values in:

* **In an expression:** the name (CATALOG > *Vecteur*/*Matrice* then a letter, or VARIABLE),
  a **template** (TOOLS > *m×n*, up to 6 × 6; vectors up to 6), or **linear entry** with
  square brackets: matrices as rows of comma-separated elements, vectors as a flat list.
* **Assign between variables:** `Vct A → Vct D`, `Mat A → Mat D`. A 1-row or 1-column matrix
  can be stored in a vector variable and the reverse.
* **Single element:** `value → Mat A[row,col]` to write, `Mat A[row,col]` to read (vectors
  use the same two-index form; lists use one index).
* **CSV:** in the Matrix tab, TOOLS > *CSV* > *Charger* / *Enregistrer sous* loads or saves
  the highlighted matrix.

### Arithmetic and functions

* `+ − ×`, scalar multiplication, square, powers, absolute value and complex arithmetic work
  directly on matrices; `+ − ×` and scalar multiplication on vectors.
* Dot and cross products, norm, angle between vectors, unit vector are under CATALOG >
  *Vecteur*. Inverse, determinant, transpose, identity, row-echelon and reduced row-echelon
  forms are under *Matrice*.
* Displayed results are accurate to ±1 in the last digit.

### Tab operations

| Where | Operations (TOOLS) |
|---|---|
| Vector/Matrix list | *Dimension*, *Supprimer* (clear this one), *Tout supprimer* (clear all). Matrix list also *CSV*. |
| Input grid (both) | *Ligne* and *Colonne*: *Supprimer*, *Insérer* (before), *Ajouter* (after). *Modifier* edits the cell. |
| Input grid (matrix only) | *Opération sur ligne*: *Échanger* (swap rows), **\*Ligne** (scale a row), **\*Ligne+** (add a multiple of one row to another), **Ligne+** (add one row to another). A dialog asks for the rows and factor. |

### Ans variables and big results

`Vct Ans`, `Mat Ans` and `List Ans` store the last result of their type. A vector result also
overwrites `Mat Ans`, and a 1-row/1-column matrix result also overwrites `Vct Ans`. Storing
one variable into another does *not* change the Ans variables. Results of **256 bytes or
more** open in a separate Ans window; BACK returns to the Calc tab where the line reads
"Result Mat/Vct" or "Result List". A result too large to fit in its Ans variable gives an error.

## Lists

`List 1` to `List 26` plus `List Ans`, each up to 999 elements. Ways to fill them:

1. The list editor of the Stats app.
2. In Calculation: `{1,2,3} → List 1`, or `List 1 → List 2`.
3. From a single column of a table in Graph & Table or Sequences.

Entering a list in an expression: VARIABLE > *Liste*, or CATALOG > *Statistiques* > *Liste*
and a number (or a quoted **sub-name** as set in the Stats editor), or the brace form
CATALOG > *Statistiques* > *{ }* with comma-separated items. Element access is
`List 1[n]`, and writing is `value → List 1[n]`.

Lists support element-wise arithmetic with a number or another list, and functions with a list
as argument (`{1,2,3}+{4,5,6}`, `{1,2,3}²`). List-building and summary functions (sum, mean,
sequence...) are under CATALOG > *Statistiques*.

## Unit conversion

CATALOG > *Conversions d'unité*: choose a category and a source unit, then the conversion
command, then the target unit, then EXE. Both units must be in the same category and must be
different, or a Conversion error occurs.

---

# Part 2: Base-N app

HOME > Base-N. The app works in 32-bit integers and shows each result in all four bases
(Hex, Dec, Oct, Bin).

## Using it

1. Press **FORMAT** to choose the input base. Each press cycles Decimal, Hexadecimal, Binary,
   Octal; the current base is shown on the second line of the screen.
2. Type the expression and press EXE.

* **Hex digits A-F** are typed with the red-letter keys (ALPHA not needed) or from CATALOG >
  *Valeur hexadécimale*.
* **Base prefixes** `d`, `h`, `b`, `o` (CATALOG > *Préfixe de base*) force the base of
  one value inside an expression, whatever the current input base. This lets you mix bases:
  in decimal mode, `10 + h10 + b10` adds ten, sixteen and two.
* No decimal fractions or exponents. A fractional result is truncated.
* **Ans** (SHIFT + the Ans key) is separate from the Calculation app's Ans. FORMAT clears the
  screen but Ans survives; leaving Base-N resets Ans to 0.

## Logic and negative numbers

CATALOG > *Opération logique*:

| Item | Meaning |
|---|---|
| `Neg(n)` | Negative of n (two's complement). |
| `Not(n)` | Bitwise complement (one's complement). |
| `n and m`, `n or m`, `n xor m` | Bitwise AND, OR, exclusive OR. |
| `n xnor m` | Bitwise negation of exclusive OR. |

Negative binary, octal and hex numbers are shown as the two's complement of a 32-bit value
converted to that base; in decimal they carry a minus sign.

## Input and output ranges (32 bits)

| Base | Positive | Negative |
|---|---|---|
| Binary | 0 to 01111111111111111111111111111111 | 10000000000000000000000000000000 to 11111111111111111111111111111111 |
| Octal | 0 to 17777777777 | 20000000000 to 37777777777 |
| Decimal | 0 to 2147483647 | −2147483648 to −1 |
| Hexadecimal | 0 to 7FFFFFFF | 80000000 to FFFFFFFF |

---

# Part 3: Reference

## Order of operations

Evaluation is left to right, subject to the priority below (1 is evaluated first).

| Priority | Items |
|---|---|
| 1 | Parenthesised expressions |
| 2 | Functions with bracketed arguments (`sin(`, `log(`, `d/dx(`...), the `List`, `Mat`, `Vct` prefixes, composite function references (y1, r1, Xt1...) |
| 3 | Postfix functions: `x²`, `x⁻¹`, `x!`, degree/minute/second marks, angle-unit suffixes (° r g), engineering symbols |
| 4 | Powers and roots |
| 5 | Fractions |
| 6 | Implicit multiplication before π, a memory or variable name (`2π`, `5A`) |
| 7 | Negative sign (−); prefix functions (list delta, base prefixes d h b o) |
| 8 | Implicit multiplication before a bracketed function, a prefix function or a parenthesis (`2(3)`, `A log(2)`) |
| 9 | `nPr`, `nCr`, complex polar symbol ∠ |
| 10 | Unit-conversion commands |
| 11 | `×`, `÷`, integer division, remainder |
| 12 | `+`, `−` |
| 13 | Relational operators `= ≠ > < ≥ ≤` |
| 14 | Logical `And`; bitwise `and` |
| 15 | Logical `Or`, `Xor`; bitwise `or`, `xor`, `xnor` |

* Operators of equal priority in series, and composed functions, evaluate right to left.
* **Negative values and powers:** `x²` outranks the minus sign, so `−2²` is −4. Write `(−2)²` for 4.
* The ×10ˣ key setting changes the priority of what the key types (see above).

## Calculation range and precision

| Item | Value |
|---|---|
| Range | ±1 × 10⁻⁹⁹ to ±9.999999999 × 10⁹⁹, or 0 |
| Internal digits | 15 |
| Accuracy | Normally ±1 at the 10th digit for a single operation; ±1 on the last displayed digit in exponent display. Errors accumulate over chained calculations. |

Input limits of selected functions:

| Function | Valid input |
|---|---|
| sin, cos | \|x\| < 9×10⁹ (degrees), < 5×10⁷π (radians), < 1×10¹⁰ (grads) |
| tan | Same as sin, excluding odd multiples of 90° (π/2, 100 grad) |
| sin⁻¹, cos⁻¹ | \|x\| ≤ 1 |
| tan⁻¹, tanh, sinh⁻¹ | \|x\| < 1×10¹⁰⁰ |
| sinh, cosh | \|x\| ≤ 230.9516564 |
| cosh⁻¹ | 1 ≤ x < 1×10¹⁰⁰ |
| tanh⁻¹ | \|x\| < 1 |
| log, ln | 1×10⁻⁹⁹ ≤ x < 1×10¹⁰⁰ |
| 10ˣ | −1×10¹⁰⁰ < x < 100 |
| eˣ | −1×10¹⁰⁰ < x ≤ 230.2585092 |
| √x | 0 ≤ x < 1×10¹⁰⁰ |
| x² | \|x\| < 1×10⁵⁰ |
| 1/x | \|x\| < 1×10¹⁰⁰, x ≠ 0 |
| x! | integer, 0 ≤ x ≤ 69 |
| nPr, nCr | integers, 0 ≤ r ≤ n, n < 1×10¹⁰ (and the result below 1×10¹⁰⁰) |
| Pol(x,y) | x² + y² < 1×10¹⁰⁰ |
| Rec(r,θ) | \|r\| < 1×10¹⁰⁰; θ as for sin/cos/tan |
| Mixed fraction | total digits of integer, numerator and denominator at most 10, separators included |

Powers and roots (x^y, ˣ√y) also have sign and integrality conditions on their arguments
(for example, a negative base needs an integer exponent) and the result must stay in range.
Log, ln, 10ˣ, eˣ, √, x², 1/x, powers and roots accept complex arguments. Powers, roots,
factorials, nPr and nCr chain several internal steps, so rounding error accumulates there,
most of all near a function's singular and inflection points.

## Common errors

Each message shows an error dialog; BACK shows the position of the problem in the expression
so you can fix it.

| Cause | Message | What to do |
|---|---|---|
| Malformed expression | *ERREUR syntaxe* (Syntax) | Correct the expression. |
| Result or intermediate value out of range, division by zero | *ERREUR mathématique* (Math) | Check values against the ranges above. |
| Expression too complex | *ERREUR pile* (Stack) | Simplify, or split into two or more calculations. |
| A function got the wrong type of argument | *L'argument doit être un entier / une matrice / une liste / un nombre réel* | Supply the type asked for. |
| Complex result while Complex format is Real | *ERREUR non réel* | Change SETTINGS > *Complex format* to a+bi or r∠θ. |
| Vector, matrix or list dimensions do not match | *ERREUR dimension* | Check dimensions. |
| A list, matrix or vector holds complex numbers in an operation that needs reals | *Nombre complexe dans la liste/matrice* | Replace the elements with real numbers. |
| Too many elements | *Mauvais nombre d'éléments* | Lists are limited to 999 items, matrices to 999 × 999, vectors to 1 × 999 or 999 × 1. |
| Unit conversion misused | *ERREUR Conversion* | Use two different units of the same category. |
| Solver could not converge | *Impossible de résoudre!* / *Hors délai* | Adjust the initial guess or bounds. |

Other messages belong to individual apps (Equations: *Infinité de solutions*, *Aucune
solution*, *Pas de variable*; graphing apps: *ERREUR plage*, *ERREUR circulaire*, *Aucun
élément sélectionné*). Look in that app's chapter.
