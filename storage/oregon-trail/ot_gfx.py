import casioplot

W = 384
H = 192

BG = (248, 248, 240)
FG = (15, 20, 25)
DIM = (110, 118, 128)
ACC = (170, 45, 30)
OKC = (25, 115, 55)
BAR_BG = (210, 215, 222)


def getkey():
    try:
        from casioplot import getkey as _gk
        return _gk()
    except ImportError:
        try:
            import kandinsky
            return kandinsky.getkey()
        except ImportError:
            return None


def drain_keys():
    loops = 0
    while getkey() is not None and loops < 20000:
        loops = loops + 1


def wait_key():
    drain_keys()
    while True:
        k = getkey()
        if k == 65:
            raise KeyboardInterrupt
        if k is not None:
            drain_keys()
            return k
        for _ in range(120):
            pass


def pause_steps(steps):
    for _ in range(steps):
        for _ in range(250):
            pass


def clear_rect(x0, y0, w, h, col=BG):
    x1 = x0 + w
    y1 = y0 + h
    if x0 < 0:
        x0 = 0
    if y0 < 0:
        y0 = 0
    if x1 > W:
        x1 = W
    if y1 > H:
        y1 = H
    for y in range(y0, y1):
        for x in range(x0, x1):
            casioplot.set_pixel(x, y, col)


def draw_hline(x0, y, length, col=FG):
    if y < 0 or y >= H:
        return
    x1 = x0 + length
    if x0 < 0:
        x0 = 0
    if x1 > W:
        x1 = W
    for x in range(x0, x1):
        casioplot.set_pixel(x, y, col)


def draw_box(x, y, w, h, col=FG):
    draw_hline(x, y, w, col)
    draw_hline(x, y + h - 1, w, col)
    for py in range(y, y + h):
        if 0 <= py < H:
            if 0 <= x < W:
                casioplot.set_pixel(x, py, col)
            if 0 <= x + w - 1 < W:
                casioplot.set_pixel(x + w - 1, py, col)


def draw_wagon(x, y, col=FG):
    # Tiny 20x10 pixel-art wagon + wheels
    clear_rect(x - 1, y - 1, 22, 12, BG)
    # Canopy top & body
    for px in range(x + 2, x + 15):
        casioplot.set_pixel(px, y, col)
        casioplot.set_pixel(px, y + 1, col)
    for px in range(x + 1, x + 17):
        casioplot.set_pixel(px, y + 2, col)
        casioplot.set_pixel(px, y + 3, col)
        casioplot.set_pixel(px, y + 4, col)
        casioplot.set_pixel(px, y + 5, ACC)
    # Tongue / hitch
    for px in range(x + 17, x + 20):
        casioplot.set_pixel(px, y + 5, col)
    # Two wheels at y+6..y+9
    for wx in (x + 3, x + 13):
        for wy in range(y + 6, y + 10):
            casioplot.set_pixel(wx, wy, col)
            casioplot.set_pixel(wx + 2, wy, col)
        casioplot.set_pixel(wx + 1, y + 6, col)
        casioplot.set_pixel(wx + 1, y + 9, col)


def draw_bar(x, y, w, h, ratio, fill_col=OKC):
    if ratio < 0.0:
        ratio = 0.0
    if ratio > 1.0:
        ratio = 1.0
    clear_rect(x, y, w, h, BAR_BG)
    fw = int(w * ratio)
    for py in range(y, y + h):
        for px in range(x, x + fw):
            casioplot.set_pixel(px, py, fill_col)
    draw_box(x, y, w, h, FG)