# Street Hustle: buy low, sell high, get out of debt in 30 days.
# For the GRAPH MATH+ Python app. Start this file; it needs gfw.py,
# gfwviews.py, hdata.py, hgame.py, hmarket.py, hamount.py, hmap.py, htrade.py
# and hflow.py next to it.
#
# This file only loads the modules, largest first. A module needs the most
# memory while it is being compiled, so the big ones go in while the heap is
# still empty. Keep that order when you add or resize a module.
import hgame      # also loads hdata
import gfw
import hmarket
import hmap
import gfwviews
import hflow      # also loads htrade and hamount

hflow.Flow().app.run()
