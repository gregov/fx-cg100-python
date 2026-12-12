# Equations, 3D graphs, geometry and conics

Reference for six apps on the GRAPH MATH+ (fx-CG100): **Equations**, **Inequalities**,
**3D Graph**, **Geometry**, **Conics** and **Dynamic Graph**. Menu labels on the French-language
device are given in *italics*. "SHIFT + x" means press SHIFT, then x. For keys, tabs, TOOLS and
SETTINGS in general, see [../user-guide.md](../user-guide.md).

Conventions: HOME > *app* means press HOME and open the app; "TOOLS > A > B" is a path through the
TOOLS menu.

## Part 1. Equations (*Équations*)

The app has three modes, chosen in the first tab (*Type*): simultaneous linear systems,
polynomial equations, and a general-purpose solver.

| Mode | What you choose next | Result |
|---|---|---|
| System (*Système*) | Number of unknowns, 2 to 6 | All unknowns |
| Polynomial (*Polynomiale*) | Degree, 2 to 6 | All roots (real and complex) |
| Solver (*Solveur*) | Type an equation | One value of one variable |

### Systems and polynomials

Tab flow: *Type*, then *Unknowns* (or *Degree*), then *Editor*, then *Result*.

1. HOME > Equations. In *Type* pick System or Polynomial and press OK or right.
2. Pick the number of unknowns, or the degree (the list shows the general form, for example
   a2X2+a1X+a0=0).
3. In the editor, type each coefficient and press EXE; the cursor moves to the next cell. Use
   SHIFT + the minus key (the negative sign) for a negative coefficient.
4. Press right or OK to solve. The *Result* tab lists the solutions; the cell under the cursor
   is shown in full in the lower right corner.

Things to know:

* The SETTINGS result option picks exact form (fractions, roots, π where possible) or decimal.
  Complex roots follow the *Complex format* setting.
* A system with infinitely many solutions says so. Solving uses the inverse of the coefficient
  matrix, so accuracy drops as its determinant nears 0.
* A quadratic also shows its discriminant Δ (it may read ERROR for extreme coefficients).
* A repeated root is listed once with its multiplicity beside it; polynomials with multiple roots
  can give imprecise results or an error.
* SHIFT keys are ignored in the *Result* tab; use them in the *Editor*.

### Solver

Use it when the unknown is buried in a formula and you do not want to rearrange it.

1. In *Type* choose Solver. In the *Setup* tab type the equation on the *Eq* line, then OK.
   Letters come from the ALPHA keys.
2. The calculator lists every variable it found. Press OK on the one to solve for.
3. Fill in values for the other variables. The value you give the unknown is its **initial
   guess**. Optional *Upper* and *Lower* lines bound the search.
4. Press right (or choose the solve command on the tab) to see the *Result* tab.

Behaviour:

* Lower- and upper-case x and X are the same variable.
* An expression without "=" is treated as "expression = 0".
* TOOLS > Recall pastes a function stored in Graph & Table onto the *Eq* line.
* The method is Newton's approximation and returns **one** solution only. The result tab shows
  *Lhs=* and *Rhs=* (left and right sides evaluated at the answer); the closer they are, the
  better the answer. A warning button appears when convergence is judged poor. For several
  roots of a polynomial use the Polynomial mode instead; to find another root of the same
  equation, change the initial guess or the bounds.

## Part 2. Inequalities (*Inéquations*)

Solves polynomial inequalities of degree 2, 3 or 4.

1. HOME > Inequalities. Choose the degree (for example a2X2+a1X+a0).
2. Choose the type: the symbol and its direction (>, <, ≥, ≤) are part of the template, such as
   a2X2+a1X+a0≥0.
3. Type the coefficients in the *Editor*, pressing EXE after each.
4. Press right or EXE for the *Result* tab. The cell under the cursor is spelled out at lower right.

The result is a set of intervals; the special messages are "No solution" and "All real numbers".
Display and SHIFT-key behaviour are as in Equations.

## Part 3. 3D Graph (*Graphe 3D*)

Plots lines, planes, spheres, cylinders and cones from built-in templates, or surfaces and solids
of revolution from functions you type. Tabs: *Function* (list), *Graph*.

### The Function tab

The list holds **at most three** entries in total (templates and functions mixed). Each row has a
line colour, a fill colour (*Area colour*) and an on/off mark; TOOLS > Select toggles a row,
TOOLS > Line colour and TOOLS > Area colour change colours. Edit and delete rows as in Graph &
Table.

**Entering an entry.** Highlight a row, then press OK on an empty row, or use TOOLS > Enter
equation (*Saisir l'équation*) on a filled one.

| Entry type | Menu path | Notes |
|---|---|---|
| Template (*Modèles*) | Line, Plane, Sphere, Cylinder, Cone | Fill in the template's values, then OK (for Cylinder and Cone, highlight the confirm button and press OK) |
| Z= | f(X, Y) | Press the X key for X; Y and S come from ALPHA keys or CATALOG |
| Parametric (*Paramétrique*) | X(S,T), Y(S,T), Z(S,T) | Three expressions in two parameters |
| Rotation about X axis | Y=f(X) | Curve in the XY plane spun 360 degrees around the x axis |
| Rotation about Y axis | Y=f(X) | Same, around the y axis |

CATALOG offers only the absolute-value and hyperbolic function categories while entering a 3D
function.

**Template forms:**

| Shape | Forms available |
|---|---|
| Line | Symmetric form (X−X0)/a = (Y−Y0)/b = (Z−Z0)/c; vector form r = r0 + t v; through two points; point plus direction vector |
| Plane | aX+bY+cZ+d=0; vector form r = r0 + s u + t v; through three points |
| Sphere | (X−a)²+(Y−b)²+(Z−c)²=r²; or X²+Y²+Z²+aX+bY+cZ+d=0 |
| Cylinder, Cone | Their own value screens (the radius and the Z range are among the inputs) |

**Degenerate inputs give an error:** a zero denominator (a, b or c = 0) or zero direction vector
for a line; identical or collinear points; a plane with a, b, c all 0 or with zero or parallel u
and v; a radius of 0 or less; a Zmin equal to Zmax; an expanded sphere where a²+b²+c² is not
greater than 4d.

To change a template, highlight it, press OK, edit the values, and confirm.

### Graph window (TOOLS > Graph window, *Fenêtre graphique*)

Pressing right from the *Function* tab shows this window first; turn off the SETTINGS item
*Show window* to skip it.

* Axis ranges: min and max for x, y and z. Values must have an absolute value below 1×10^98.
* Grid x, grid y: the number of calculation points per axis, from 2 to 50. A higher grid gives
  more detail but takes longer; too low a grid may prevent plotting. For spheres and some other
  shapes the grid counts divisions of the shape itself.
* For parametric graphs, min, max and grid for S and for T as well.
* Viewpoint angles: θ (-180 to 180, clockwise rotation about the z axis as seen from the
  positive x axis) and φ (0 to 360, tilt of the z axis). They are always in degrees whatever the
  angle setting.
* Presets (*Pré-enregistrées*) > Initialize restores the defaults.

If nothing falls inside the window, an "out of plotting range" warning offers the window settings
or the empty window.

### The Graph tab

* + and - zoom; the cursor keys rotate the solid. Left or BACK returns to the *Function* tab.
* TOOLS > Zoom: zoom in/out, view along the positive x, y or z axis, Original (unrotated, unzoomed).
* TOOLS > Rotate (*Pivoter*): pick a direction; the graph spins for two turns. AC stops it sooner.
* TOOLS > Trace (*Parcourir courbe*): a cross-hair that reads coordinates. Cursor keys move it
  along the graph; for Z= and parametric graphs you can also type x and y values and press OK.
  Up and down switch between graphs when several are shown. BACK exits.
* TOOLS > Sketch (*Constructions*): Clear screen, Point (toggle), Text (from the pointer to the
  right edge). Appearance follows the SETTINGS item *Construction*.
* SETTINGS (3D-specific): *Axes*, *Box* (framing axes) and *Label* show or hide those items.

### Graphical analysis of lines and planes

All of these work on lines and planes made with templates (not on typed functions).

| Goal | Path |
|---|---|
| Cross-section by a plane perpendicular to an axis | TOOLS > Graph solve (*Résolution graphique*) > Section by a plane > X-, Y- or Z-intersection |
| Intersection of two lines, line and plane, or two planes | TOOLS > Graph solve > Intersection |
| Relationship between two objects | TOOLS > Graph solve > Relation |

* Cross-sections: up and down slide the cutting plane along its axis (or type a coordinate).
  TOOLS > View along x, y or z shows the section from that direction; Original restores the view.
  The outline is drawn in front, in the colour opposite to the fill colour.
* Intersection output appears at lower left: a point for line-line and line-plane, a parametric
  equation for plane-plane. "NOT FOUND" means no intersection; "COINCIDENT" means identical
  objects or a line lying in a plane.
* Relation messages (line-line, line-plane or plane-plane): SECANT (intersecting), ORTHOGONAL,
  PARALLEL, NON-COPLANAR (skew lines), COINCIDENT (same line or same plane), IN THE PLANE (line in plane).
* With three lines or planes in the list, up and down change which pair is analysed.

## Part 4. Geometry (*Géométrie*)

Draw points, lines, circles, polygons and function graphs; build constructions from them; read
and fix measurements; transform figures; animate points along curves. Almost everything is under
TOOLS in the drawing screen. Geometry keeps its own *Angle*, *Grid* and *Axes* settings, separate
from every other app (angle default: degrees).

### Pointer and drawing basics

* Cursor keys move the pointer (hold to speed up). Digits 1 to 9 jump it to the matching spot of
  the screen, laid out like the keypad.
* A drawing tool shows an icon at top right and stays active so you can place many objects. BACK or
  AC releases it, which you must do before selecting objects.
* A point placed on an existing line, polygon side or circle is attached to it.
* Text: put the pointer down, TOOLS > Option > Text, type up to 31 characters.

### Drawing menus

**TOOLS > Draw (*Tracer*)**

| Item | You give |
|---|---|
| Point | A position (repeatable) |
| Segment | Two end points |
| Line | Two points on it |
| Ray | Start point and a point it passes through |
| Vector | Start and end |
| Circle | Centre, then a point on the circumference |
| Arc | Centre, start point, end point (drawn counter-clockwise) |
| Semicircle by diameter | Two diameter end points |

**TOOLS > Polygons and functions (*Polygones et fonctions*)**

| Item | You give |
|---|---|
| Triangle, Isosceles triangle, Rectangle, Square | Two points that define a bounding box |
| Polygon | Three or more vertices; click the first vertex again to close. BACK without closing leaves an open figure |
| Regular polygon | A whole number from 3 to 12 in a dialog, then two points |
| Function f(x) | y = f(x) typed in a dialog. Always plotted in radians, whatever the angle setting |

For the box-defined shapes, a second point that is too close to the first gives the largest shape
that fits the screen.

### Selecting and editing

* Move the pointer near an object: it flashes and marker dots appear. OK selects it (thick
  outline); OK again deselects. Select several objects one after another.
* ALPHA (or TOOLS > Edit > Select figure) selects a whole polygon or semicircle from one of its
  parts. For a circle, select the circumference.
* TOOLS > Edit (*Modifier*): Undo/Redo, Select all, Deselect all (AC), Delete (DEL), Clear all.
  Clear all cannot be undone (AC twice with nothing selected does the same). Undo does not cover
  selection changes, View-menu operations or setting changes.
* **Move:** select the object (a vertex, side or whole figure), press the x-theta-T key, move the
  outline with the cursor keys, press OK. With nothing selected that key pans the screen. If an
  object will not move as hoped, undo, then lock the parts that should stay put or use TOOLS >
  Option > Remove constraints.
* **Hide/show:** TOOLS > Option > Hide hides the selection; Show all brings everything back.
* **Stacking order:** later objects sit on top. TOOLS > Properties > Forward or Backward moves
  the selection; All text brings all text to the front.
* **Colour and style:** select, then TOOLS > Select colour (*Sélectionner la couleur*) offers
  Character colour (text and labels), Line type, Line colour, Area colour and Paint style (Normal
  or Light, closed figures). Select a whole polygon with ALPHA to style all its sides. BACK applies.
  Selecting exactly three points lets you fill the triangle they form.
* **Background image:** TOOLS > Properties > Background fade sets the opacity of a loaded
  backdrop with left and right (16-bit colour images only).

### View menu (*Vue*)

| Item | Effect |
|---|---|
| Graph window (*Fenêtre graphique*) | Type min x, max x and Y centre; the y span follows at a fixed 1:2 ratio to x. Presets > Initialize restores the default |
| Drag screen | Pan: press OK on a spot to grab it, move, BACK to leave |
| Scroll | Shift the view with the cursor keys; BACK to leave |
| Zoom box | Two opposite corners define the area to blow up |
| Zoom in, Zoom out | Double or halve the scale (+ and - keys) |
| Zoom to fit | Rescale to fill the screen (not for f(x) graphs) |

### Construct menu (*Construire*)

Select the inputs first, then choose the item. A point input can be a polygon vertex, a circle
centre or any other point.

| Item | Inputs |
|---|---|
| Perpendicular bisector | Segment, polygon side, or two points |
| Perpendicular line | A point plus a segment, line or polygon side |
| Midpoint | Segment, polygon side, or two points |
| Intersection point | Two of: segment, line, ray, vector, polygon side, circle, arc (two segments that do not touch intersect where their extensions cross) |
| Angle bisector | Two of: segment, line, ray, vector, polygon side |
| Parallel line | One point plus a segment, line, ray, vector or polygon side |
| Tangent | No pre-selection: pick Tangent, put the pointer on a circle, semicircle, arc or function graph, press OK |
| Angle | Two segments or polygon sides; arrows choose which angle, OK places the mark |

### Transform menu (*Transformations*)

Select the whole figure first (a partly selected figure only transforms that part).

| Item | What it needs |
|---|---|
| Reflection | An axis: a segment, line, ray, polygon side, or the x or y axis. Turn axes on in SETTINGS first if you want them |
| Translation (select vector) | An existing vector |
| Translation (enter vector) | x and y displacements typed on a screen |
| Rotation | Centre, then an angle in degrees (counter-clockwise) |
| Dilation | Centre, then a scale factor with 0.1 ≤ \|k\| ≤ 10 (negative flips through the centre) |
| Central symmetry | A centre point (a 180 degree turn; a point is drawn at the centre) |

### Measurement box

Press VARIABLE with something selected to open a box at the bottom of the screen. BACK twice closes it.
What it can show depends on the selection. The arrow button at the left of the box opens an
icon palette to switch measures.

| Measure | Available when you select |
|---|---|
| Coordinates | One point |
| Distance/length | Two points, or one segment or vector |
| Slope | One line, ray, segment or vector |
| Angle and supplementary angle | Two of: lines, segments, rays, vectors (for two vectors it shows the angle as if they were lines) |
| Radius, circumference | One circle, semicircle or arc (circumference locks only for a full circle) |
| Perimeter | One polygon |
| Area | One circle, semicircle, arc or polygon, or any three points (double asterisks warn that a self-crossing figure's area may be wrong) |
| Equation | A line, segment, ray, circle, semicircle, arc or function graph |
| Vector components | One vector |
| Tangency, Congruence, Incidence | Yes/no tests: two circles/arcs or a line and a circle/arc (tangent?); two segments (equal length?); a point and a line, arc, circle or vector (point on it?) |
| Rotation angle, Dilation scale | Two points made by the Rotation or Dilation command |
| Label/text, Expression | A point or pasted measure; an EXPR= object |

**Setting and locking measures.** Type a value into the box and press EXE: the figure is adjusted
and that measure is **locked** (shown by a closed padlock), so it holds when you drag other parts.
To lock without typing a number, highlight the padlock icon beside the measure and press OK, or use
the small arrow menu next to it (Lock, Unlock). Only measures marked lockable in the palette can be
locked; two segments of equal length can be locked via Congruence. TOOLS > Option > Remove
constraints clears every lock, including ones the app adds itself (such as the equal sides of an
isosceles triangle).

The first time you type a length, circumference or arc length in a file, the whole drawing is
rescaled to fit the screen; later measures on that object do not rescale again.

**Pasting a measure.** The right-hand arrow menu's Paste drops the shown value onto the drawing
as live text that updates when you move the figure (a SHIFT shortcut also exists; key unclear in
source). Pasteable: coordinates, distance, slope, radius, circumference, perimeter, area, angle,
supplementary angle, equation, vector components. Each gets an editable prefix (angle sign,
"Area:", "Eq:").

**Labels.** Select a point, vector or pasted measure, open the label icon in the box and press OK
on the text to edit it (14 characters at most; AC clears it).

**Number format.** Select measures, then TOOLS > Option > Number format (default Fix2; whole
numbers never show decimals).

**Calculations on measures.** TOOLS > Option > Expression places an EXPR= object and shows the
measure box with an @n tag next to each measure on screen. Type formulas with @ (CATALOG gives
the symbol), for example @1+@2. Coordinates and vector components are tagged @1X and @1Y. The
result stays live as you move the figure. TOOLS > Option > Area calculation lets you pick filled
figures (left and right, OK) and inserts their areas into the formula.

### Animations

An animation is one or more point-and-curve pairs; the curve can be a segment, circle,
semicircle, arc or function graph.

1. Select a point and one curve. TOOLS > Animate (*Animer*) > Add animation. Repeat with a
   second pair if you want several points moving together.
2. Run with Go (once) or Go (repeat). BACK or AC stops.
3. *Replace animation* discards existing animations and sets up a new one.

Other items:

* **Trace (*Parcourir courbe*):** select a point and choose it; its path is drawn while the
  animation runs, giving a locus (parabolas and sine waves can be built this way once the
  construction is locked appropriately). All selected points become trace points, and a new
  choice replaces the old one. Traces are cleared at every run and can be deleted but not moved.
* **Edit animation:** *Repeat* (0 to 20, default 10; 0 repeats until stopped), *Steps* (2 to 100,
  default 20), and per-animation start and end fractions t0 and t1 along the curve (-10 to 10;
  defaults 0 and 1; swapping them reverses direction). TOOLS > Delete removes one or all
  animations or traces.
* Auto power-off still triggers during an animation, and any power-off stops it.

**Animation table.** Records one row per step. Add a column from the measurement box (arrow
menu > Add table; you pick the measure type), or with TOOLS > Animate > Add table (takes the
first measure shown). Up to 26 columns. Types: coordinates (x and y), length, slope, radius, circumference, perimeter,
area, angle, supplementary angle, vector components and expression. View with Animate > Show
table. In the table:

* TOOLS > Save > List: store the highlighted column in a list number, to use in Stats.
* TOOLS > Save > Spreadsheet: save the whole table as a file (name up to eight characters) that
  the Spreadsheet app opens next time it starts.
* TOOLS > Delete: remove one column, or all after confirming.

The table is wiped when you edit or replace an animation, set a new trace point, delete an object
the animation uses, or leave Geometry. Angle columns keep the unit in force when added.

### File menu

| Item | Action |
|---|---|
| New | Discard the drawing and start a new file |
| Open > Main memory | Load the Geometry file kept in main memory |
| Open > Storage memory | Load an image (.g4p or .g3p) as a background, or a Geometry .g4p |
| Save as | Name and save the current drawing |
| Delete > Main memory / Storage memory | Remove such files |

* A new file resets the graph window and these settings: Angle (degrees), Angle unit (on), Grid
  (off), Length unit (off), Graduation (1), Axes (off).
* Opening an image may warn that the view window does not suit it; OK resets to the default window.
* Once a drawing over a background is saved, its objects stay editable but the background is fixed.

### Setup and key help

SETTINGS in Geometry adds: *Angle unit* and *Length unit* (show units on measures), and
*Graduation* (spacing of grid points and lines). Pressing 0, or TOOLS > Key help, lists what each key
does in the drawing screen only.

## Part 5. Conics (*Coniques*)

Plots parabolas, circles, ellipses and hyperbolas from built-in equation forms, then analyses them.

1. HOME > Conics. Choose the coordinate type: Cartesian, Polar or Parametric.
2. Pick a template, for example X=AY²+BY+C, Y=A(X−H)²+K, R=2Acos(θ), or the hyperbola
   (Y−K)²/A² − (X−H)²/B² = 1.
3. In the *Setup* tab type the coefficients.
4. Press right or OK. The graph window appears first (see Graph & Table for how it behaves); pick
   the draw command to plot in the *Graph* tab.
5. Left or BACK goes back up through the tabs.

In the *Setup* tab, TOOLS offers Graph window and Line colour. In the *Graph* tab TOOLS offers:

| Item | Use |
|---|---|
| Graph window, Zoom, Pan (*Glisser l'écran*), Background fade | As in Graph & Table |
| Trace | Cross-hair with coordinates |
| Sketch (*Constructions*) | Points, lines, text; the tangent, normal line and inverse items are missing here |
| Graph solve | Special points and lines (table below) |
| Modify | Change coefficients on the fly |

**Graph solve.** "Yes" means available for that conic.

| Item | Parabola | Circle | Ellipse | Hyperbola |
|---|---|---|---|---|
| Focus | Yes | | Yes | Yes |
| Directrix | Yes | | | |
| Vertex | Yes | | Yes | Yes |
| Axis of symmetry | Yes | | | |
| Latus rectum | Yes | | | |
| Centre | | Yes | Yes | Yes |
| Radius | | Yes | | |
| Asymptotes | | | | Yes |
| Eccentricity | Yes | | Yes | Yes |
| X-intercept, Y-intercept | Yes | Yes | Yes | Yes |

Where there are two foci or vertices, left or right switches between them; an ellipse has four
vertices and left and right step through them. BACK leaves the solver.

**Modify.** Shows the coefficients and a step value at lower left. Up and down choose a
coefficient, left and right change it by the step (or type a value), BACK ends. It is the quickest
way to see what each coefficient does.

## Part 6. Dynamic Graph (*Graph dyna*)

Plots a function with letter coefficients and redraws it while one coefficient sweeps through a
range.

1. HOME > Dynamic Graph. The *Function* tab shares its list with Graph & Table (up to 20
   functions); entries made in either app show up in both.
2. Enter a function. For a custom one: highlight a row, OK, *Type*, then y=, r= or Param, and type
   it using ALPHA letters for coefficients. For a template: TOOLS > Built-in functions: y=Ax+B,
   y=A(x−B)²+C, y=Ax²+Bx+C, y=Ax³+Bx²+Cx+D, y=Asin(Bx+C), y=Acos(Bx+C), y=Atan(Bx+C).
   The chosen type applies only to the function you are about to type.
3. TOOLS > Line colour and TOOLS > Select set colour and on/off for each row. If more than one row
   is on, the *Setup* tab shows a "several functions" notice.
4. Press right (or the draw command) to reach the *Setup* tab. Highlight *Variable*, press OK
   and pick the coefficient that will move. Give a value to every other coefficient.
5. Press right again for the graph window (the presets include a trigonometric one), then the draw
   command. The graph is redrawn as the coefficient changes. It stops after 10 up-and-down
   passes by default and returns to *Setup*; AC stops it earlier.

*Setup* tab options (TOOLS):

| Item | Effect |
|---|---|
| Range | *Start*, *End* and *Incr* (step) for the moving coefficient (defaults in the example: 1 to 5 in steps of 1) |
| Speed | Stop & Go (value changes with each left or right press, BACK returns to *Setup*), Slow (half speed), Normal, Fast (double speed) |
| Graph window | Display range |

SETTINGS adds *Loop* (finish by itself or keep going), *Locus* (show the trail of past
curves) and *Draw speed* (draw faster using smaller dots).
