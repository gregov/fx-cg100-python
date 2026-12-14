# rmap.py - Map generator, FOV, and differential renderer for fx-CG100
import random
import casioplot

W = 48
H = 17
HUD_Y = 18

C_BG = (0, 0, 0)
C_WALL = (110, 110, 125)
C_FLOOR = (160, 160, 175)
C_DIM = (55, 55, 70)
C_PLAYER = (255, 255, 255)
C_MON = (240, 70, 70)
C_ITEM = (245, 210, 60)
C_MSG = (200, 220, 255)
C_HUD = (120, 230, 180)
C_WARN = (245, 150, 50)

class DungeonMap:
    def __init__(self):
        self.tiles = [" "] * (W * H)
        self.vis = [0] * (W * H)  # 0=unseen, 1=remembered, 2=visible
        self.rooms = []
        self.stairs = (1, 1)
        self.prev = [("", C_BG)] * (W * 19)

    def reset_screen(self):
        casioplot.clear_screen()
        for y in range(19):
            for x in range(W):
                self._wipe_cell(x, y)
        self.prev = [(" ", C_BG)] * (W * 19)

    def _wipe_cell(self, x, y):
        px = x * 8
        py = y * 10
        for dy in range(10):
            for dx in range(8):
                casioplot.set_pixel(px + dx, py + dy, C_BG)

    def draw_cell(self, x, y, ch, col):
        idx = y * W + x
        if self.prev[idx] == (ch, col):
            return
        self._wipe_cell(x, y)
        if ch != " ":
            casioplot.draw_string(x * 8, y * 10, ch, col, "small")
        self.prev[idx] = (ch, col)

    def draw_line_text(self, y, text, col):
        s = (text + " " * W)[:W]
        for x in range(W):
            self.draw_cell(x, y, s[x], col)

    def generate(self):
        self.tiles = [" "] * (W * H)
        self.vis = [0] * (W * H)
        self.rooms = []
        for _ in range(18):
            rw = random.randint(5, 10)
            rh = random.randint(4, 6)
            rx = random.randint(1, W - rw - 2)
            ry = random.randint(1, H - rh - 2)
            ok = True
            for ox, oy, ow, oh in self.rooms:
                if rx <= ox + ow + 1 and rx + rw + 1 >= ox and ry <= oy + oh + 1 and ry + rh + 1 >= oy:
                    ok = False
                    break
            if not ok:
                continue
            self.rooms.append((rx, ry, rw, rh))
            for y in range(ry, ry + rh):
                for x in range(rx, rx + rw):
                    if y == ry or y == ry + rh - 1:
                        ch = "-"
                    elif x == rx or x == rx + rw - 1:
                        ch = "|"
                    else:
                        ch = "."
                    self.tiles[y * W + x] = ch
            if len(self.rooms) > 1:
                px, py, pw, ph = self.rooms[-2]
                cx1, cy1 = px + pw // 2, py + ph // 2
                cx2, cy2 = rx + rw // 2, ry + rh // 2
                self._carve_corridor(cx1, cy1, cx2, cy2)
        if not self.rooms:
            self.rooms.append((2, 2, 8, 6))
        sx, sy, sw, sh = self.rooms[-1]
        self.stairs = (sx + sw // 2, sy + sh // 2)
        self.tiles[self.stairs[1] * W + self.stairs[0]] = ">"
        px, py, pw, ph = self.rooms[0]
        return (px + pw // 2, py + ph // 2)

    def _carve_corridor(self, x1, y1, x2, y2):
        x, y = x1, y1
        while x != x2:
            self._set_corr(x, y)
            x += 1 if x2 > x else -1
        while y != y2:
            self._set_corr(x, y)
            y += 1 if y2 > y else -1
        self._set_corr(x, y)

    def _set_corr(self, x, y):
        t = self.tiles[y * W + x]
        if t == " ":
            self.tiles[y * W + x] = "#"
        elif t in ("-", "|"):
            self.tiles[y * W + x] = "+"

    def is_walkable(self, x, y):
        if x < 0 or x >= W or y < 0 or y >= H:
            return False
        return self.tiles[y * W + x] in (".", "#", "+", ">")

    def compute_fov(self, px, py):
        for i in range(W * H):
            if self.vis[i] == 2:
                self.vis[i] = 1
        # Light entire room if player is inside one
        for rx, ry, rw, rh in self.rooms:
            if rx <= px < rx + rw and ry <= py < ry + rh:
                for y in range(ry, ry + rh):
                    for x in range(rx, rx + rw):
                        self.vis[y * W + x] = 2
        # Torch radius 3 around player
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= 10:
                    nx, ny = px + dx, py + dy
                    if 0 <= nx < W and 0 <= ny < H:
                        if self.tiles[ny * W + nx] != " ":
                            self.vis[ny * W + nx] = 2

    def render(self, player, monsters, items, msg):
        self.draw_line_text(0, msg, C_MSG)
        mon_map = {}
        for m in monsters:
            mon_map[(m[1], m[2])] = m[0]
        item_map = {}
        for it in items:
            item_map[(it[1], it[2])] = it[0]
        for y in range(H):
            for x in range(W):
                idx = y * W + x
                v = self.vis[idx]
                if v == 0:
                    self.draw_cell(x, y + 1, " ", C_BG)
                elif x == player["x"] and y == player["y"]:
                    self.draw_cell(x, y + 1, "@", C_PLAYER)
                elif v == 2 and (x, y) in mon_map:
                    self.draw_cell(x, y + 1, mon_map[(x, y)], C_MON)
                elif v == 2 and (x, y) in item_map:
                    self.draw_cell(x, y + 1, item_map[(x, y)], C_ITEM)
                else:
                    ch = self.tiles[idx]
                    if v == 1:
                        col = C_DIM
                    elif ch in ("-", "|"):
                        col = C_WALL
                    else:
                        col = C_FLOOR
                    self.draw_cell(x, y + 1, ch, col)
        hud = "Lv:%d HP:%d/%d Str:%d Gold:%d Food:%d Arm:%d" % (
            player["lv"], player["hp"], player["mhp"],
            player["str"], player["gold"], player["food"], player["arm"]
        )
        hcol = C_WARN if player["food"] < 30 else C_HUD
        self.draw_line_text(HUD_Y, hud, hcol)
        casioplot.show_screen()
