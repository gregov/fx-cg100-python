# Matrix: a 1999 hacker adventure. Decode the message, follow the white
# rabbit, get through the steel door without being caught.
# For the GRAPH MATH+ Python app. Start this file; it needs gfw.py,
# gfwviews.py, mdata.py, mgame.py, mamount.py, mmap.py, mroom.py, mact.py
# and mflow.py next to it.
#
# This file only loads the modules, largest first. A module needs the most
# memory while it is being compiled, so the big ones go in while the heap is
# still empty. Keep that order when you add or resize a module.
import mgame      # also loads mdata
import gfw
import mact       # also loads mamount
import mroom
import mmap
import gfwviews
import mflow

mflow.Flow().app.run()
