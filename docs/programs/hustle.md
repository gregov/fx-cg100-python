# hustle

Street Hustle: a 30-day buy-low/sell-high trading game for the GRAPH MATH+
Python app (MicroPython 1.9.4, 384 x 192 `casioplot` screen). It is the graphical
version of the earlier text-only Street Hustle (`drugwars`, no longer in this folder), built on the
`gfw` view framework (`gfw.py`, `gfwviews.py`, included here).

Not yet run on a calculator. See [What to check on the calculator](#what-to-check-on-the-calculator).

## Run it

```sh
python3 emulator/graphmath.py storage/hustle
```

On the calculator, copy all ten `.py` files to the storage memory and run `hustle.py`.

## Controls

Every screen keeps the status rows at the top (day, district, cash, debt, bag, health)
and shows its own keys at the bottom. **BACK** works like **DEL** everywhere.

| Screen | Keys |
|---|---|
| Market | **Up/Down** pick a row. **Right** buys, **Left** sells, **OK** trades (buys if you can, else sells). **EXE** opens the map. **DEL** opens the menu. On the Bank row, Right deposits and Left withdraws; on the Lender row, Right repays and Left borrows. |
| Amount | Starts at the most you can buy, sell or move. **Up/Down** change it by 1, **Left/Right** by 10 (money: by a step that fits the amount). **Digit keys** type a number. **OK** or **EXE** confirms, **DEL** cancels. |
| Map | **Arrows** move to the nearest district in that direction. **OK** travels there. It does nothing on the district you are in, so a double press cannot spend a day. **DEL** goes back. |
| Cards | **Up/Down** choose, **OK** selects. **Left/Right** page a text too long for the card. |

A held arrow repeats. A key still held when the screen changes does not repeat into
the new screen.

## Rules

* You start in Old Town with $2,000, a $4,000 debt and a bag for 100 units. The game
  ends when day 30 is over: press **EXE** on the last day to cash out. Goods you still
  carry then are worth nothing.
* The debt grows 8% a day, savings 2% a day. The Bank and the Lender are in Old Town.
* Each trip takes one day and costs a fare that grows with the distance on the map.
  With too little cash for the fare you walk: free, but one risk level higher.
* Each district has a police risk (low, medium, high) and two tendencies: one good that
  runs cheap there and one that runs pricey. The map panel shows all of it before you go.
* The arrow next to a price compares it with that good's usual range: green down is
  cheap, grey dash is usual, red up is pricey. Two arrows mean street news: a spike or
  a crash.
* On arrival: street news, police (run, fight if you have a gun, or give up), the
  Lender's crew if you owe more than $15,000, pickpockets, lucky finds, and offers for a
  bigger bag, a gun or a medic.

## Files

| File | Lines | What it holds |
|---|---|---|
| `hustle.py` | 16 | Entry point. It only loads the other modules, largest first, to keep the memory peak low. |
| `hdata.py` | 75 | Every table and tunable number: goods, icons, districts, rates, texts. **Change the game here.** |
| `hgame.py` | 266 | The rules and the state of one game. Draws nothing, so it can be tested without a screen. |
| `hmarket.py` | 117 | The market list and its status panel. |
| `hamount.py` | 58 | The amount selector. |
| `hmap.py` | 107 | The district map and the destination panel. |
| `hflow.py` | 86 | The flow of the game: start, travel, arrival events, end, menu. It joins the rules to the views. |
| `htrade.py` | 91 | What OK, Left and Right do on a market row: buying, selling, bank and lender. Mixed into the flow. |
| `gfw.py`, `gfwviews.py` | 269, 106 | Copies of the `gfw` framework, which is not kept in this repository. |

The modules are small and import names one by one (no `import *`) on purpose: both keep
the memory peak down. See Memory below.

### Changing the data

* A good is one line in `ITEMS`: name, usual low and high price, colour, 8 x 8 icon.
  The market list scrolls, so more than six goods are fine.
* A district is one line in `PLACES`: name (9 characters at most), map position, risk,
  and the indexes of its cheap and pricey goods. `HOME` is the district with the bank
  and the lender.
* Fares, interest, the bag size and the police odds are the constants at the top.

## What to check on the calculator

The emulator cannot tell these:

* **BACK.** No working game here uses key code 22, and the manual says BACK leaves the
  drawing screen. DEL is the cancel key that is sure to reach the program.
* **Key repeat.** There is no clock, so repeat counts passes of the main loop. Tune
  `REPEAT_DELAY`, `REPEAT_EVERY` and `IDLE_SPIN` at the top of `gfw.py`.
* **Speed.** A screen costs between 900 and 2,300 `set_pixel` calls and up to 40
  `draw_string` calls. If redraws feel slow, the full-width rules in `App.frame`
  (384 pixels each) and the selection box in `MarketView.draw_row` are the first things
  to thin out.
* **Memory.** The heap of the calculator is not published. On a 32-bit ARM build of
  MicroPython 1.9.4 (`emulator/testgames.py --docker32 --min-heap`) this game needs
  48 KB. By the same measure `metrodash.py`, which runs on the calculator, needs 61 KB
  and `drugwars.py` 50 KB, so this game should load with about 13 KB to spare. It has
  still not been run on the device.
  A module needs the most memory while it is compiled, on top of everything already
  loaded. That is why the code is in many small modules, loaded largest first by
  `hustle.py`: as one flow module in the entry file it needed 64 KB. `import *` costs
  about 1 KB per module for the table of names, hence the explicit imports.

## Tested

* `emulator/testgames.py storage/hustle`: survives random play under MicroPython 1.9.4.
* 3,000 random games through `hgame.py` alone, checking cash, bank, debt, health and bag
  after every action and that every event text fits its card.
* Random play with every frame checked: no text outside the screen and no two texts
  overlapping.
