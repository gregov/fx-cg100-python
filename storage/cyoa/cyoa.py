import casioplot as cp
from casioplot import draw_string, set_pixel, clear_screen, show_screen

# Key codes for fx-CG100
KEY_AC = 65
KEY_EXE = 95
KEY_BACK = 22
DIGIT_KEYS = {
    81: 1, 82: 2, 83: 3,
    71: 4, 72: 5, 73: 6,
    61: 7, 62: 8, 63: 9, 91: 0
}

# Colors
C_BG = (18, 20, 26)
C_TEXT = (232, 236, 242)
C_DIM = (130, 138, 152)
C_STAT = (110, 210, 240)
C_WARN = (240, 165, 80)
C_LOCK = (220, 95, 95)
C_NODE = (90, 220, 150)

# Layout constants (small font: 8px wide x 10px high -> 48x19 grid)
COLS = 48
ROW_H = 10
Y_STAT = 2
Y_BODY = 16
Y_CHOICES = 148

# Autosave state persisted across module re-imports
SAVED_NODE = None
SAVED_VARS = None
SAVED_HIST = None


def get_key_clean():
    # Poll until key pressed, then drain release to prevent bounce
    k = None
    while k is None:
        k = cp.getkey()
    while cp.getkey() is not None:
        pass
    return k


def clear_band(y0, y1):
    # No fill_rect on fx-CG100; overwrite rows with spaces in small font
    blank = " " * COLS
    y = y0
    while y < y1:
        draw_string(0, y, blank, C_BG, "small")
        y += ROW_H


def wrap_text(text, width):
    words = text.split(" ")
    lines = []
    cur = ""
    for w in words:
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= width:
            cur = cur + " " + w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def check_cond(cond, state):
    # cond is None or (var_name, op, val)
    if cond is None:
        return True
    k, op, v = cond
    cur = state.get(k, 0)
    if op == ">=":
        return cur >= v
    if op == "<=":
        return cur <= v
    if op == "==":
        return cur == v
    if op == "!=":
        return cur != v
    return False


def apply_effects(effects, state):
    # effects is list of (var_name, op, val)
    if not effects:
        return
    for k, op, v in effects:
        if op == "=":
            state[k] = v
        elif op == "+=":
            state[k] = state.get(k, 0) + v
        elif op == "-=":
            state[k] = state.get(k, 0) - v


def clone_dict(d):
    out = {}
    for k in d:
        out[k] = d[k]
    return out


def draw_hline(y, col):
    x = 0
    while x < 384:
        set_pixel(x, y, col)
        x += 2


def render_stats(state, stat_keys):
    clear_band(0, 14)
    parts = []
    for k in stat_keys:
        v = state.get(k, 0)
        if type(v) is bool:
            v_str = "ON" if v else "OFF"
        else:
            v_str = str(v)
        parts.append(k + ":" + v_str)
    draw_string(2, Y_STAT, "  ".join(parts)[:COLS], C_STAT, "small")
    draw_hline(13, C_DIM)


def render_passage(node_id, story, state, dirty_stats):
    if dirty_stats:
        render_stats(state, story["stats"])

    # Redraw only the text and choice panels
    clear_band(Y_BODY, 190)
    draw_hline(144, C_DIM)

    passage = story["nodes"][node_id]
    text, choices = passage[0], passage[1]
    callback = passage[2] if len(passage) > 2 else None

    y = Y_BODY
    if callback and check_cond(callback[0], state):
        draw_string(2, y, ("> " + callback[1])[:COLS], C_WARN, "small")
        y += ROW_H * 2

    lines = wrap_text(text, COLS)
    max_lines = (142 - y) // ROW_H
    i = 0
    while i < len(lines) and i < max_lines:
        draw_string(2, y, lines[i], C_TEXT, "small")
        y += ROW_H
        i += 1

    # Render choices (up to 4)
    cy = Y_CHOICES
    idx = 0
    while idx < len(choices):
        label, cond, _, _ = choices[idx]
        ok = check_cond(cond, state)
        prefix = "[" + str(idx + 1) + "] "
        if ok:
            line = (prefix + label)[:COLS]
            draw_string(2, cy, line, C_TEXT, "small")
        else:
            req = "[need " + str(cond[0]) + " " + str(cond[2]) + "]"
            avail = COLS - len(prefix) - len(req) - 1
            line = prefix + label[:avail] + " " + req
            draw_string(2, cy, line[:COLS], C_LOCK, "small")
        cy += ROW_H
        idx += 1

    draw_string(376, 178, "BACK:Undo", C_DIM, "small")
    show_screen()


def draw_box(x, y, col, filled):
    dx = 0
    while dx < 7:
        dy = 0
        while dy < 7:
            if filled or dx == 0 or dx == 6 or dy == 0 or dy == 6:
                set_pixel(x + dx, y + dy, col)
            dy += 1
        dx += 1


def render_ending(node_id, story, state, history, undos):
    clear_screen()
    passage = story["nodes"][node_id]
    text = passage[0]
    meta = passage[2] if len(passage) > 2 else ("THE END", "B")
    title, grade = meta[0], meta[1]

    header = ("ENDING: " + title)[:38] + "  RANK:" + grade
    draw_string(2, Y_STAT, header[:COLS], C_WARN, "small")
    draw_hline(13, C_DIM)

    y = Y_BODY
    for line in wrap_text(text, COLS)[:5]:
        draw_string(2, y, line, C_TEXT, "small")
        y += ROW_H

    # Pixel path summary diagram (nodes visited + dead-end branches)
    px = 16
    py = 82
    i = 0
    while i < len(history) and px < 350:
        draw_box(px, py, C_NODE, i == len(history) - 1)
        if i + 1 < len(history):
            lx = px + 8
            while lx < px + 22:
                set_pixel(lx, py + 3, C_DIM)
                lx += 1
        px += 24
        i += 1

    summary = "Path steps:" + str(len(history)) + "  Undos:" + str(undos)
    draw_string(2, 110, summary, C_STAT, "small")
    draw_hline(144, C_DIM)
    draw_string(2, 152, "[EXE] Play again", C_TEXT, "small")
    draw_string(2, 166, "[AC]  Quit to OS", C_DIM, "small")
    show_screen()


def run(story):
    global SAVED_NODE, SAVED_VARS, SAVED_HIST

    try:
        while True:
            if SAVED_NODE is not None:
                node_id = SAVED_NODE
                state = clone_dict(SAVED_VARS)
                history = list(SAVED_HIST)
            else:
                node_id = story["start"]
                state = clone_dict(story["init"])
                history = []

            undos = 0
            dirty_stats = True
            clear_screen()

            while True:
                SAVED_NODE = node_id
                SAVED_VARS = clone_dict(state)
                SAVED_HIST = list(history)

                passage = story["nodes"][node_id]
                choices = passage[1]

                if not choices:
                    hist_path = [h[0] for h in history] + [node_id]
                    render_ending(node_id, story, state, hist_path, undos)
                    while True:
                        k = get_key_clean()
                        if k == KEY_EXE:
                            SAVED_NODE = None
                            break
                        if k == KEY_AC:
                            raise KeyboardInterrupt
                    break

                render_passage(node_id, story, state, dirty_stats)
                dirty_stats = False

                k = get_key_clean()
                if k == KEY_AC:
                    raise KeyboardInterrupt
                elif k == KEY_BACK and history:
                    prev_id, prev_state = history.pop()
                    node_id = prev_id
                    state = prev_state
                    undos += 1
                    dirty_stats = True
                elif k in DIGIT_KEYS:
                    idx = DIGIT_KEYS[k] - 1
                    if 0 <= idx < len(choices):
                        label, cond, effects, target = choices[idx]
                        if check_cond(cond, state):
                            history.append((node_id, clone_dict(state)))
                            apply_effects(effects, state)
                            node_id = target
                            dirty_stats = True
    except KeyboardInterrupt:
        clear_screen()
        show_screen()


# Entry point: open this file on the calculator to start the game.
from story_archive import STORY

run(STORY)
