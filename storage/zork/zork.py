# zork.py - Zork I MicroPython 1.9.4 engine for Casio fx-CG100
# Run via: import zork
# Strict ASCII, no f-strings, no time, no bytearray.

from casioplot import set_pixel, draw_string, clear_screen, show_screen, getkey
from zork_data import ROOMS, ITEMS, VIGNETTES, F_DARK

# Key codes (fx-CG100)
K_UP    = 14
K_DOWN  = 34
K_LEFT  = 23
K_RIGHT = 25
K_OK    = 24
K_EXE   = 95
K_BACK  = 22
K_AC    = 65

# Colors
C_BG    = (10, 12, 16)
C_FG    = (230, 235, 240)
C_DIM   = (120, 130, 145)
C_ACC   = (255, 210, 70)
C_GRUE  = (255, 40, 40)
C_MAP   = (80, 210, 140)

VERBS = ["Look", "Take", "Drop", "Use", "Go", "Open", "Map"]


class ZorkGame:
    def __init__(self):
        self.room = 0
        self.inv = []
        self.discovered = set([0])
        # Copy mutable room nouns so initial dict stays clean
        self.r_nouns = {}
        for rid in ROOMS:
            self.r_nouns[rid] = list(ROOMS[rid][4])

        self.lamp_on = False
        self.lamp_life = 120
        self.moves = 0
        self.score = 0

        # Puzzle flags
        self.mailbox_open = False
        self.window_open = False
        self.rug_moved = False
        self.trap_open = False
        self.leaves_moved = False
        self.troll_alive = True
        self.grue_warned = False
        self.dead = False
        self.won = False

        # Menu state
        self.mode = 0        # 0: verb select, 1: noun select, 2: map view
        self.v_idx = 0
        self.n_idx = 0
        self.nouns = []
        self.msg = ""

    # --- Low-level graphics helpers ---

    def rect_clear(self, x0, y0, w, h, col=C_BG):
        x1 = x0 + w
        y1 = y0 + h
        for y in range(y0, y1):
            for x in range(x0, x1):
                set_pixel(x, y, col)

    def draw_line(self, x0, y0, x1, y1, col=C_FG):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            if 0 <= x0 < 384 and 0 <= y0 < 192:
                set_pixel(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def draw_box(self, x, y, w, h, col=C_FG):
        self.draw_line(x, y, x + w, y, col)
        self.draw_line(x, y + h, x + w, y + h, col)
        self.draw_line(x, y, x, y + h, col)
        self.draw_line(x + w, y, x + w, y + h, col)

    def wrap_text(self, text, width=46):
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

    def is_lit(self):
        flags = ROOMS[self.room][5]
        if not (flags & F_DARK):
            return True
        if "lantern" in self.inv and self.lamp_on and self.lamp_life > 0:
            return True
        return False

    # --- Panel Renderers (Differential) ---

    def render_top_vignette(self):
        self.rect_clear(0, 0, 384, 64)
        self.draw_box(0, 0, 383, 63, C_DIM)
        if not self.is_lit():
            # Pitch black with glowing grue eyes
            for dx in range(4):
                for dy in range(3):
                    set_pixel(174 + dx, 30 + dy, C_ACC)
                    set_pixel(204 + dx, 30 + dy, C_ACC)
            return
        vig_id = ROOMS[self.room][7]
        for seg in VIGNETTES[vig_id]:
            self.draw_line(seg[0], seg[1], seg[2], seg[3], C_FG)

    def render_room_text(self):
        self.rect_clear(0, 64, 384, 84)
        if not self.is_lit():
            draw_string(8, 68, "DARKNESS", C_GRUE, "small")
            draw_string(8, 84, "It is pitch black. You are likely to", C_FG, "small")
            draw_string(8, 96, "be eaten by a grue.", C_FG, "small")
            if self.msg:
                lines = self.wrap_text(self.msg, 46)
                for i in range(min(2, len(lines))):
                    draw_string(8, 114 + i * 12, lines[i], C_ACC, "small")
            return

        r = ROOMS[self.room]
        draw_string(8, 67, r[1].upper(), C_ACC, "small")
        body = self.msg if self.msg else r[2]
        lines = self.wrap_text(body, 46)
        for i in range(min(5, len(lines))):
            col = C_ACC if self.msg else C_FG
            draw_string(8, 81 + i * 12, lines[i], col, "small")

    def render_automap(self):
        self.rect_clear(0, 0, 384, 148)
        self.draw_box(0, 0, 383, 147, C_MAP)
        draw_string(8, 5, "AUTO-MAP (* = YOU, BACK/EXE = EXIT)", C_MAP, "small")

        # Draw edges between discovered rooms
        for rid in self.discovered:
            exits = ROOMS[rid][3]
            x1, y1 = ROOMS[rid][6]
            cx1, cy1 = x1 + 14, y1 + 22
            for d in exits:
                tid = exits[d]
                if tid in self.discovered and tid != rid:
                    x2, y2 = ROOMS[tid][6]
                    cx2, cy2 = x2 + 14, y2 + 22
                    self.draw_line(cx1, cy1, cx2, cy2, C_DIM)

        # Draw room nodes
        for rid in self.discovered:
            code = ROOMS[rid][0]
            x, y = ROOMS[rid][6]
            bx, by = x + 4, y + 16
            self.rect_clear(bx, by, 22, 13, C_BG)
            col = C_ACC if rid == self.room else C_FG
            self.draw_box(bx, by, 22, 13, col)
            if rid == self.room:
                self.draw_box(bx - 2, by - 2, 26, 17, C_ACC)
            draw_string(bx + 3, by + 2, code, col, "small")

    def render_bottom_panel(self):
        self.rect_clear(0, 148, 384, 44)
        self.draw_line(0, 148, 383, 148, C_DIM)

        # Inventory & Lamp status strip
        inv_str = ",".join(self.inv) if self.inv else "empty"
        if len(inv_str) > 22:
            inv_str = inv_str[:21] + "+"
        l_state = "ON" if (self.lamp_on and self.lamp_life > 0) else "OFF"
        if self.lamp_life <= 0:
            l_state = "DEAD"
        status = "INV:" + inv_str + " | L:" + l_state + "(" + str(self.lamp_life) + ") M:" + str(self.moves)
        draw_string(4, 152, status[:47], C_DIM, "small")

        if self.dead or self.won:
            end_txt = "*** YOU HAVE DIED (AC to quit) ***" if self.dead else "*** YOU WON! SCORE: " + str(self.score) + " ***"
            draw_string(8, 172, end_txt, C_ACC, "small")
            return

        if self.mode == 0:
            # Verb bar
            x = 6
            for i in range(len(VERBS)):
                v = VERBS[i]
                if i == self.v_idx:
                    draw_string(x, 172, "[" + v + "]", C_ACC, "small")
                    x += (len(v) + 3) * 8
                else:
                    draw_string(x, 172, v, C_FG, "small")
                    x += (len(v) + 2) * 8
        elif self.mode == 1:
            # Noun selector
            if not self.nouns:
                draw_string(8, 172, "(Nothing valid - press BACK)", C_DIM, "small")
                return
            x = 6
            for i in range(len(self.nouns)):
                n = self.nouns[i]
                prefix = ">" if i == self.n_idx else " "
                col = C_ACC if i == self.n_idx else C_FG
                label = prefix + n
                if x + len(label) * 8 < 380:
                    draw_string(x, 172, label, col, "small")
                    x += (len(label) + 2) * 8

    def render_full_room(self):
        self.render_top_vignette()
        self.render_room_text()
        self.render_bottom_panel()
        show_screen()

    # --- Game Logic ---

    def build_nouns_for_verb(self, verb):
        here = self.r_nouns[self.room]
        if verb == "Look":
            return ["room"] + here + self.inv
        elif verb == "Take":
            return list(here)
        elif verb == "Drop":
            return list(self.inv)
        elif verb == "Use":
            return self.inv + here
        elif verb == "Go":
            return list(ROOMS[self.room][3].keys())
        elif verb == "Open":
            return here + self.inv
        return []

    def advance_turn(self):
        self.moves += 1
        if self.lamp_on and self.lamp_life > 0:
            self.lamp_life -= 1
            if self.lamp_life == 15:
                self.msg += " Your lantern is getting dim."
            elif self.lamp_life == 0:
                self.lamp_on = False
                self.msg += " Your lantern has run out of power!"

        if not self.is_lit():
            if self.grue_warned:
                self.dead = True
                self.msg = "Oh no! You walked into the slavering fangs of a lurking grue!"
            else:
                self.grue_warned = True
        else:
            self.grue_warned = False

    def execute_action(self, verb, noun):
        self.msg = ""
        here = self.r_nouns[self.room]

        if verb == "Look":
            if noun == "room":
                self.msg = ""
            elif noun in ITEMS:
                self.msg = ITEMS[noun][2]
                if noun == "rug" and not self.rug_moved:
                    self.rug_moved = True
                    if "trapdoor" not in here:
                        here.append("trapdoor")
                    self.msg = "You pull back the rug, revealing a closed wooden trap door!"
            self.advance_turn()

        elif verb == "Take":
            if noun in here:
                if ITEMS[noun][0]:
                    here.remove(noun)
                    self.inv.append(noun)
                    self.msg = "Taken: " + noun + "."
                else:
                    self.msg = "You cannot take the " + noun + "."
            self.advance_turn()

        elif verb == "Drop":
            if noun in self.inv:
                self.inv.remove(noun)
                here.append(noun)
                self.msg = "Dropped: " + noun + "."
                if self.room == 8 and ITEMS[noun][1]:
                    self.score += 10
                    self.msg = "You place the " + noun + " in the trophy case! (+10 pts)"
                    if self.score >= 30:
                        self.won = True
            self.advance_turn()

        elif verb == "Open":
            if noun == "mailbox":
                if not self.mailbox_open:
                    self.mailbox_open = True
                    here.append("leaflet")
                    self.msg = "Opening the small mailbox reveals a leaflet."
                else:
                    self.msg = "It is already open."
            elif noun == "window":
                self.window_open = True
                self.msg = "With great effort, you open the window enough to allow entry."
            elif noun == "trapdoor":
                self.trap_open = True
                self.msg = "The trap door swings open, revealing a rickety staircase into darkness."
            elif noun == "leaves" and not self.leaves_moved:
                self.leaves_moved = True
                here.append("key")
                self.msg = "Disturbing the pile of leaves reveals a tarnished brass key!"
            else:
                self.msg = "You can't open that."
            self.advance_turn()

        elif verb == "Use":
            if noun == "lantern":
                if "lantern" not in self.inv:
                    self.msg = "You aren't carrying the lantern."
                elif self.lamp_life <= 0:
                    self.msg = "The lantern is dead."
                else:
                    self.lamp_on = not self.lamp_on
                    self.msg = "The brass lantern is now " + ("ON." if self.lamp_on else "OFF.")
            elif noun == "sword" and self.room == 11:
                if self.troll_alive:
                    self.troll_alive = False
                    if "troll" in here:
                        here.remove("troll")
                    self.msg = "Your elvish sword flashes! The troll is defeated and vanishes in a cloud of black smoke."
                else:
                    self.msg = "There is nothing left to fight here."
            elif noun == "rug" and not self.rug_moved:
                self.rug_moved = True
                here.append("trapdoor")
                self.msg = "You roll aside the heavy rug, uncovering a trap door!"
            else:
                self.msg = "Nothing happens."
            self.advance_turn()

        elif verb == "Go":
            exits = ROOMS[self.room][3]
            if noun not in exits:
                self.msg = "You can't go that way."
                return
            # Gate checks
            if self.room == 3 and noun == "W" and not self.window_open:
                self.msg = "The kitchen window is closed."
                return
            if self.room == 8 and noun == "D" and not self.trap_open:
                self.msg = "The way down is blocked by a heavy rug." if not self.rug_moved else "The trap door is closed."
                return
            if self.room == 11 and noun == "E" and self.troll_alive:
                self.msg = "The troll fends you off with a menacing swing of his axe!"
                self.advance_turn()
                return

            self.room = exits[noun]
            self.discovered.add(self.room)
            self.advance_turn()

    # --- Input & Main Loop ---

    def wait_key(self):
        while getkey() is not None:
            pass
        while True:
            k = getkey()
            if k is not None:
                # Software debounce loop (no time module)
                for _ in range(1800):
                    pass
                return k

    def run(self):
        clear_screen()
        self.render_full_room()

        while True:
            k = self.wait_key()
            if k == K_AC:
                raise KeyboardInterrupt

            if self.dead or self.won:
                continue

            if self.mode == 2:
                # Exit Auto-Map on BACK, EXE, or OK
                if k in (K_BACK, K_EXE, K_OK):
                    self.mode = 0
                    self.render_top_vignette()
                    self.render_room_text()
                    self.render_bottom_panel()
                    show_screen()
                continue

            if self.mode == 0:
                if k == K_LEFT:
                    self.v_idx = (self.v_idx - 1) % len(VERBS)
                    self.render_bottom_panel()
                    show_screen()
                elif k == K_RIGHT:
                    self.v_idx = (self.v_idx + 1) % len(VERBS)
                    self.render_bottom_panel()
                    show_screen()
                elif k in (K_OK, K_EXE):
                    verb = VERBS[self.v_idx]
                    if verb == "Map":
                        self.mode = 2
                        self.render_automap()
                        self.render_bottom_panel()
                        show_screen()
                    else:
                        self.nouns = self.build_nouns_for_verb(verb)
                        self.n_idx = 0
                        self.mode = 1
                        self.render_bottom_panel()
                        show_screen()

            elif self.mode == 1:
                if k == K_BACK:
                    self.mode = 0
                    self.render_bottom_panel()
                    show_screen()
                elif k in (K_LEFT, K_UP) and self.nouns:
                    self.n_idx = (self.n_idx - 1) % len(self.nouns)
                    self.render_bottom_panel()
                    show_screen()
                elif k in (K_RIGHT, K_DOWN) and self.nouns:
                    self.n_idx = (self.n_idx + 1) % len(self.nouns)
                    self.render_bottom_panel()
                    show_screen()
                elif k in (K_OK, K_EXE) and self.nouns:
                    verb = VERBS[self.v_idx]
                    noun = self.nouns[self.n_idx]
                    self.mode = 0
                    self.execute_action(verb, noun)
                    self.render_full_room()


def main():
    try:
        game = ZorkGame()
        game.run()
    except KeyboardInterrupt:
        clear_screen()
        draw_string(8, 88, "Zork session ended.", C_FG, "small")
        show_screen()


main()
