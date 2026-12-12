import casioplot as cp

W = 384
H = 192
MAX_C_MAP = 38
MAX_C_FULL = 56

NODES = {
    "APARTMENT": ("APT", 274, 34),
    "STREET": ("STR", 274, 68),
    "CAFE": ("CAFE", 330, 68),
    "BOOTH_INSIDE": ("BOTH", 274, 102),
    "SERVER_FARM_ENTRANCE": ("SRVR", 330, 102),
    "RABBITHOLE_FORUM": ("FRUM", 274, 136),
}

EDGES = [
    ("APARTMENT", "STREET"),
    ("STREET", "CAFE"),
    ("STREET", "BOOTH_INSIDE"),
    ("STREET", "SERVER_FARM_ENTRANCE"),
    ("APARTMENT", "RABBITHOLE_FORUM"),
]


def line_width(state):
    return MAX_C_MAP if state.get("show_map", True) else MAX_C_FULL


def wrap_lines(text, max_c=MAX_C_MAP):
    words = text.split()
    if not words:
        return []
    out = []
    cur = words[0]
    for w in words[1:]:
        if len(cur) + 1 + len(w) <= max_c:
            cur += " " + w
        else:
            out.append(cur)
            cur = w
    out.append(cur)
    return out


def rewrap_state_lines(state):
    joined = " ".join(state.get("lines", []))
    state["lines"] = wrap_lines(joined, line_width(state))[-16:]


def draw_box(x, y, w, h, fill, border, label, fg):
    for px in range(x, x + w):
        for py in range(y, y + h):
            if px in (x, x + w - 1) or py in (y, y + h - 1):
                cp.set_pixel(px, py, border)
            else:
                cp.set_pixel(px, py, fill)
    cp.draw_string(x + 4, y + 4, label[:4], fg, "small")


def draw_minimap(cur_loc):
    for px in range(266, W):
        for py in range(22, H - 20):
            cp.set_pixel(px, py, (235, 240, 248))
    for a, b in EDGES:
        _, x1, y1 = NODES[a]
        _, x2, y2 = NODES[b]
        cx1, cy1 = x1 + 18, y1 + 9
        cx2, cy2 = x2 + 18, y2 + 9
        steps = max(abs(cx2 - cx1), abs(cy2 - cy1), 1)
        for s in range(steps + 1):
            px = cx1 + (cx2 - cx1) * s // steps
            py = cy1 + (cy2 - cy1) * s // steps
            cp.set_pixel(px, py, (90, 105, 130))
    for loc_id, (tag, nx, ny) in NODES.items():
        if loc_id == cur_loc:
            draw_box(nx, ny, 38, 18, (20, 95, 45), (10, 40, 15), tag, (255, 255, 255))
        else:
            draw_box(nx, ny, 38, 18, (255, 255, 255), (60, 75, 100), tag, (25, 35, 50))


def render(state, locations):
    cp.clear_screen()
    for x in range(W):
        for y in range(22):
            cp.set_pixel(x, y, (15, 30, 65))
    cur = state["current_location"]
    loc = locations[cur]
    show_map = state.get("show_map", True)
    max_c = line_width(state)
    cp.draw_string(6, 4, loc["name"][:18], (255, 255, 255), "medium")
    cp.draw_string(236, 6, "Alert level:%d/10" % state["alert_level"], (255, 215, 90), "small")
    y = 28
    for line in state["lines"][-8:]:
        if y + 16 > H - 22:
            break
        cp.draw_string(6, y, line[:max_c], (10, 55, 20), "small")
        y += 18
    if show_map:
        draw_minimap(cur)
    exits = ", ".join(loc.get("exits", {}).keys())
    cp.draw_string(6, H - 16, ("Exits: " + exits)[:52], (15, 55, 130), "small")
    cp.show_screen()


def say(state, locations, text, clear=False):
    print(text)
    wrapped = wrap_lines(text, line_width(state))
    if clear:
        state["lines"] = wrapped
    else:
        state["lines"] = (state["lines"] + wrapped)[-16:]
    render(state, locations)