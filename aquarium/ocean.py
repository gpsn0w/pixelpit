#!/usr/bin/env python3
# ocean.py — Жив океан 🌊🐟🦈⛵🎣  (оригинал)
# По-истински риби, акула която прелита и си хапва рибка, корабчета
# на повърхността и рибари с въдици, които ловят риба.
# Пускане:  python3 ocean.py        (спри с Ctrl+C)

import sys, random, time, shutil, signal, math

RESET = "\033[0m"

# ---------- спрайтове на рибите (многоредови, "истински") ----------
# всеки вид: {"r": [редове надясно], "l": [редове наляво], "c": цвят}
FISH_SPECIES = [
    {  # дебела рибка с око
        "r": ["  ___", "><(_°_)>"],
        "l": ["  ___", "<(_°_)><"],
        "c": [208, 214, 220, 202],
    },
    {  # класическа стройна
        "r": ["><(((°>"],
        "l": ["<°)))><"],
        "c": [51, 45, 39, 123],
    },
    {  # тропическа с перки
        "r": ["  /\\", ">=('>", "  \\/"],
        "l": [" /\\", "<')=<", " \\/"],
        "c": [201, 213, 198, 207],
    },
    {  # едра риба
        "r": ["  _____", " /     \\>", "<   o   >", " \\_____/>"],
        "l": ["  _____", "</     \\", "<   o   >", "<\\_____/"],
        "c": [46, 82, 118, 154],
    },
    {  # дребосъче
        "r": ["><>"],
        "l": ["<><"],
        "c": [226, 190, 220],
    },
]

BUBBLES = "°o.∘"

def hide(): sys.stdout.write("\033[?25l")
def show(): sys.stdout.write("\033[?25h" + RESET + "\n")

def blit(grid, art, x0, y0, color, W, H):
    for dy, row in enumerate(art):
        y = y0 + dy
        if not (0 <= y < H): continue
        for dx, ch in enumerate(row):
            if ch == " ": continue
            x = x0 + dx
            if 0 <= x < W:
                grid[(x, y)] = (ch, color)

# ---------- същности ----------
class Fish:
    def __init__(self, W, surf, H, x=None):
        self.sp = random.choice(FISH_SPECIES)
        self.dir = random.choice([-1, 1])
        self.art = self.sp["r"] if self.dir == 1 else self.sp["l"]
        self.color = random.choice(self.sp["c"])
        self.w = max(len(r) for r in self.art)
        self.h = len(self.art)
        self.y = random.randint(surf + 1, max(surf + 2, H - 2 - self.h))
        if x is None:
            self.x = -self.w if self.dir == 1 else W
        else:
            self.x = x
        self.fx = float(self.x)
        self.speed = random.uniform(0.25, 0.9)
        self.hooked = False
        self.dead = False
    @property
    def cx(self): return int(self.fx) + self.w // 2
    @property
    def cy(self): return self.y + self.h // 2
    def step(self, W):
        if self.hooked or self.dead: return True
        self.fx += self.dir * self.speed
        self.x = int(self.fx)
        if self.dir == 1 and self.x > W: return False
        if self.dir == -1 and self.x < -self.w: return False
        return True
    def draw(self, grid, W, H):
        blit(grid, self.art, int(self.fx), self.y, self.color, W, H)

SHARK_R = [
    "        /\\",
    "    ___/  \\____",
    "  _/      o    \\___",
    " <    VVVVVVV       >",
    "  \\_______________/",
]
SHARK_L = [
    "         /\\",
    "     ___/  \\___",
    " ___/    o      \\_",
    "<       VVVVVVV    >",
    "  \\_______________/",
]

class Shark:
    def __init__(self, W, surf, H):
        self.dir = random.choice([-1, 1])
        self.art = SHARK_R if self.dir == 1 else SHARK_L
        self.w = max(len(r) for r in self.art)
        self.h = len(self.art)
        self.y = random.randint(surf + 2, max(surf + 3, H - 2 - self.h))
        self.x = -self.w if self.dir == 1 else W
        self.fx = float(self.x)
        self.speed = 0.9
        self.chomp = 0
    def step(self, W):
        self.fx += self.dir * self.speed
        self.x = int(self.fx)
        if self.chomp > 0: self.chomp -= 1
        if self.dir == 1 and self.x > W: return False
        if self.dir == -1 and self.x < -self.w: return False
        return True
    def mouth(self):
        # устата е в предния край (накъдето плува)
        mx = int(self.fx) + (self.w - 2 if self.dir == 1 else 1)
        my = self.y + 3
        return mx, my
    def draw(self, grid, W, H):
        blit(grid, self.art, int(self.fx), self.y, 245, W, H)
        if self.chomp > 0:
            mx, my = self.mouth()
            for (dx, dy) in [(0,0),(1,-1),(-1,1),(1,1),(0,-1)]:
                x, y = mx+dx, my+dy
                if 0 <= x < W and 0 <= y < H:
                    grid[(x, y)] = (random.choice("*✳x·"), 196)

# лодки
SAILBOAT = ["   |", "  /|", " /_|_", " \\__/"]
FISHER_HULL = [" o ", "/|\\", "_|___", "\\___/"]

class Boat:
    def __init__(self, W, surf, kind):
        self.kind = kind
        self.dir = random.choice([-1, 1])
        self.art = SAILBOAT if kind == "sail" else FISHER_HULL
        self.w = max(len(r) for r in self.art)
        self.h = len(self.art)
        self.surf = surf
        # корпусът стъпва на водната линия
        self.y = surf - (self.h - 1)
        self.fx = float(random.randint(0, max(1, W - self.w)))
        self.speed = random.uniform(0.04, 0.12) * (1 if kind == "sail" else 0.4)
        # въдица
        self.hook_x = 0
        self.cast_depth = 0
        self.state = "idle"     # idle -> casting(waiting) -> reeling
        self.tip_y = surf + 1
        self.caught = None
        self.recast_timer = 0
    def step(self, W, surf, H):
        self.fx += self.dir * self.speed
        if self.fx < 1: self.dir = 1
        if self.fx > W - self.w - 1: self.dir = -1
        if self.kind != "fisher": return
        self.hook_x = int(self.fx) + self.w + 1
        if self.hook_x >= W: self.hook_x = int(self.fx) - 1
        if self.state == "idle":
            self.recast_timer -= 1
            if self.recast_timer <= 0:
                self.cast_depth = random.randint(surf + 4, max(surf + 5, H - 3))
                self.tip_y = surf + 1
                self.state = "casting"
        elif self.state == "casting":
            if self.tip_y < self.cast_depth:
                self.tip_y += 1
            # чака да клъвне (логиката за улов е навън)
        elif self.state == "reeling":
            self.tip_y -= 1
            if self.caught:
                self.caught.y = self.tip_y
                self.caught.fx = float(self.hook_x)
            if self.tip_y <= surf:
                if self.caught: self.caught.dead = True
                self.caught = None
                self.state = "idle"
                self.recast_timer = random.randint(20, 60)
                return "CATCH"
        return None
    def draw(self, grid, W, H):
        color = 130 if self.kind == "sail" else 136
        blit(grid, self.art, int(self.fx), self.y, color, W, H)
        if self.kind == "fisher" and self.state in ("casting", "reeling"):
            # въдица (диагонал) + влакно надолу
            rod_x = int(self.fx) + self.w
            if 0 <= rod_x < W and self.y >= 0:
                grid[(rod_x, self.y)] = ("/", 223)
            for y in range(self.surf, self.tip_y):
                if 0 <= self.hook_x < W and 0 <= y < H:
                    grid[(self.hook_x, y)] = ("|", 250)
            if 0 <= self.hook_x < W and 0 <= self.tip_y < H:
                grid[(self.hook_x, self.tip_y)] = ("J", 250)

def main():
    cols, rows = shutil.get_terminal_size((100, 30))
    W, H = cols, rows
    surf = max(4, H // 6)            # водна линия

    fish = [Fish(W, surf, H, x=random.randint(0, W)) for _ in range(max(6, W // 10))]
    shark = None
    boats = []
    nb = max(2, W // 35)
    for i in range(nb):
        boats.append(Boat(W, surf, "fisher" if i % 2 == 0 else "sail"))

    caught_count = 0
    eaten_count = 0
    t = 0

    sys.stdout.write("\033[2J")
    hide()
    try:
        while True:
            nc, nr = shutil.get_terminal_size((W, H))
            if (nc, nr) != (W, H):
                W, H = nc, nr
                surf = max(4, H // 6)
                fish = [Fish(W, surf, H, x=random.randint(0, W)) for _ in range(max(6, W // 10))]
                shark = None
                boats = []
                nb = max(2, W // 35)
                for i in range(nb):
                    boats.append(Boat(W, surf, "fisher" if i % 2 == 0 else "sail"))
                sys.stdout.write("\033[2J")

            t += 1
            grid = {}

            # --- вода: повърхност (вълни) ---
            for x in range(W):
                if (x + t // 2) % 7 < 4:
                    grid[(x, surf)] = ("~", 39)
            # пясък долу
            for x in range(W):
                grid[(x, H-1)] = ("_", 94)
            # случайни водорасли
            # (прости, статични колони)
            # мехурчета
            if random.random() < 0.4:
                bx = random.randint(0, W-1)
                grid[(bx, H-2)] = (random.choice(BUBBLES), 123)

            # --- акула (поява от време на време) ---
            if shark is None and random.random() < 0.006:
                shark = Shark(W, surf, H)
            if shark is not None:
                if not shark.step(W):
                    shark = None
                else:
                    # яде риба близо до устата
                    mx, my = shark.mouth()
                    for f in fish:
                        if f.dead or f.hooked: continue
                        if abs(f.cx - mx) <= 2 and abs(f.cy - my) <= 1:
                            f.dead = True
                            shark.chomp = 4
                            eaten_count += 1
                            break

            # --- риби ---
            alive = []
            for f in fish:
                if f.dead: continue
                if not f.step(W):
                    continue
                alive.append(f)
            fish = alive
            # допълвай популацията
            while len(fish) < max(6, W // 10):
                fish.append(Fish(W, surf, H))

            # --- лодки / рибари ---
            for b in boats:
                res = b.step(W, surf, H)
                if res == "CATCH":
                    caught_count += 1
                # клъвване: ако риба е до кукичката
                if b.kind == "fisher" and b.state == "casting" and b.tip_y >= b.cast_depth:
                    for f in fish:
                        if f.dead or f.hooked: continue
                        if abs(f.cx - b.hook_x) <= 1 and abs(f.cy - b.tip_y) <= 1:
                            if random.random() < 0.5:
                                f.hooked = True
                                b.caught = f
                                b.state = "reeling"
                            break

            # --- рисуване (ред: риби, акула, лодки най-отгоре) ---
            for f in fish: f.draw(grid, W, H)
            if shark is not None: shark.draw(grid, W, H)
            for b in boats: b.draw(grid, W, H)

            # --- рендер ---
            hud = f" 🎣 уловени: {caught_count}   🦈 изядени: {eaten_count} "
            buf = ["\033[H"]
            for y in range(H):
                line = []
                for x in range(W):
                    cell = grid.get((x, y))
                    if y < surf:
                        bg = ""                       # небе (фон на терминала)
                    elif y == H - 1:
                        bg = "\033[48;5;94m"          # пясък
                    else:
                        bg = "\033[48;5;17m"          # вода
                    if cell:
                        ch, col = cell
                        line.append(f"{bg}\033[38;5;{col}m{ch}")
                    else:
                        line.append(f"{bg} ")
                buf.append("".join(line) + "\033[0m")
                if y < H - 1: buf.append("\n")
            sys.stdout.write("".join(buf))
            # HUD върху горния ляв ъгъл
            sys.stdout.write(f"\033[H\033[38;5;15m{hud}\033[0m")
            sys.stdout.flush()
            time.sleep(0.08)
    except KeyboardInterrupt:
        pass
    finally:
        show()
        sys.stdout.flush()

if __name__ == "__main__":
    signal.signal(signal.SIGINT, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    main()
