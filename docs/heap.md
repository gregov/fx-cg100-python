# Python heap of the GRAPH MATH+

No heap size is published for the Python app. This page first worked out a lower bound
from programs that are known to run on the calculator, and that bound has since been
replaced by a direct measurement on real hardware.

**Result: the calculator gives a Python program roughly 955 KB of heap.** The HWPROBE
program ([../storage/probe/probe.py](../storage/probe/probe.py)), run on a physical
fx-CG100, allocated a largest contiguous `bytes()` block of **978,944 bytes (~955 KB)**;
the device has no `gc` module, so `gc.mem_free()` cannot be read, but a block that size
means the usable heap is about 1 MB. The emulator uses 955 KB by default (`--heap 955k`,
`CALC_HEAP_KB` in `emulator/graphmath.py`), scaled by 1.5× for its 64-bit build.

The earlier lower bound (**at least 62 KB**, from the consumption study below) still holds
and remains the reason small heaps were ever a concern; it is simply far below the real
figure. The consumption table measures how much heap each program *needs*, which is
unaffected by how much the device *has*.

## Method

Every program in `storage/games/` and `storage/demos/` (when `storage/` still had those
folders; only `metrodash` is left in it) was run with
[../emulator/testgames.py](../emulator/README.md#testing-programs-and-measuring-the-heap)
(1,500 scripted key presses, seed 1). `--min-heap` then searched, to 1 KB, for the
smallest `-X heapsize` at which the program ends the same way as with a large heap.

* **32-bit ARM**: MicroPython 1.9.4 built for ARMv7 and run in Docker. The calculator's
  CPU is 32-bit, so object sizes match. These are the figures that matter.
* **64-bit macOS**: the build the emulator runs. It needs **1.5 times** the 32-bit figure
  (within ±2 KB for every program above 20 KB; 1.4–1.8 times for small ones).
* Both builds are MicroPython 1.9.4 with the emulator's settings
  (`emulator/build_micropython.sh`). Programs are imported, as on the calculator.
* Figures exclude the 4.7 KB (32-bit) or 7 KB (64-bit) held by the emulator's own
  `casioplot` and `random`, which the calculator has built in.
* "Startup only" is the heap needed to compile the program and reach its first
  `getkey()`. It was measured later, with a slightly larger emulator runtime, so it can
  read up to 1 KB high.

## Results

| Program | 32-bit ARM | Startup only | 64-bit macOS | Scripted run ended |
|---|---:|---:|---:|---|
| games/etiord | 61.4 KB | 62.1 KB | 90.2 KB | finished |
| games/metrodash | 61.3 KB | 61.0 KB | 93.1 KB | finished |
| games/drugwars | 49.3 KB | 50.0 KB | 74.1 KB | survived |
| games/minesweeper | 29.3 KB | 30.0 KB | 44.2 KB | finished |
| games/pacman2 | 27.3 KB | – | 40.1 KB | timeout |
| games/space2 | 25.4 KB | 25.1 KB | 37.2 KB | finished |
| games/tetris | 24.4 KB | 25.1 KB | 36.2 KB | survived |
| games/dino2 | 22.4 KB | – | 34.2 KB | finished |
| games/gravity_guy | 18.0 KB | – | 28.1 KB | AC exit |
| games/connect4 | 17.3 KB | – | 25.1 KB | survived |
| games/space | 16.4 KB | – | 23.2 KB | survived |
| games/pacman | 16.4 KB | – | 23.2 KB | survived |
| games/mines | 16.4 KB | – | 25.2 KB | survived |
| games/tictactoe | 16.3 KB | – | 25.1 KB | survived |
| games/tetris2 | 16.3 KB | – | 25.1 KB | survived |
| games/football | 16.3 KB | – | 23.1 KB | survived |
| games/flappybird_lines | 15.3 KB | – | 23.2 KB | finished |
| games/snake | 14.4 KB | – | 21.2 KB | finished |
| games/flappybird_opt | 14.3 KB | – | 21.2 KB | finished |
| games/game2048 | 14.3 KB | – | 22.1 KB | survived |
| games/breakout | 14.3 KB | – | 21.1 KB | survived |
| games/runner | 12.4 KB | – | 19.2 KB | finished |
| games/halloween | 11.3 KB | – | 17.1 KB | survived |
| games/snake2 | 9.4 KB | – | 13.2 KB | survived |
| games/flap2048 | 9.3 KB | – | 14.1 KB | survived |
| demos/cellular_automaton | 9.3 KB | – | 15.1 KB | finished |
| games/flappybird | 8.3 KB | – | 15.1 KB | survived |
| demos/mandelbrot | 6.3 KB | – | 11.1 KB | finished |

Measured on 12 December 2026. Program names are as they were in `storage/` then, so
`games/metrodash` is now `storage/metrodash` and the others are no longer in this folder.
`games/Noughts` uses `turtle`, which the emulator now provides (as a Python module on the
heap, along with `matplotlib.pyplot`; the two add about 23 KB to the runtime baseline that
`bootstrap.py` reports and the measuring tools subtract, so program figures are unaffected).
Measure the programs in `storage/` now with `python3 emulator/testgames.py --min-heap storage`.

"finished" means the game ended by itself (usually game over), "survived" that it was
still running after 1,500 key reads, "timeout" that the 400 s limit came first (pacman2
is slow under emulation), and "AC exit" that a scripted AC press ended it.

## What follows

* **Lower bound: 62 KB.** `etiord` needs 61–62 KB and `metrodash` 61 KB on the 32-bit
  build, and both run on the calculator. Their need is all at startup (compiling the file),
  which certainly happens on the device, so the bound does not depend on how the games are
  played. The calculator may hold some heap for itself on top of that.
* **No upper bound.** [ayush-jha-ai/Casio-CG100-Games](https://github.com/ayush-jha-ai/Casio-CG100-Games)
  reports that earlier versions of its Tic-Tac-Toe and Connect Four "would not start" for
  lack of memory (commit fd305b2). Both versions wait for a key with
  `while k==0: k=getkey()` and then compare `k>=81`. On the calculator `getkey()` returns
  `None` when no key is down, so that comparison fails at the first menu (fixed later, in
  commit 9c0e2f9). The emulator reproduces this: both versions stop with
  `TypeError: unsupported types for __ge__: 'NoneType', 'int'`, even with a 256 KB heap.
  So those failures say nothing about memory.
* **Most programs need far less.** 25 of the 28 programs measured fit in 30 KB.

## Caveats

* The calculator's MicroPython is "adapted" by the manufacturer. Its build options, and so its memory
  use, may differ from the unix port measured here.
* The figures are minimums for one scripted play-through. Other paths through a game can
  need more.
* To pin the number down, run this in the calculator's Shell, if it has `gc`:

  ```python
  import gc
  gc.collect()
  print(gc.mem_free())
  ```
