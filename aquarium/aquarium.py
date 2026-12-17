#!/usr/bin/env python3
# aquarium.py — Аквариум 🐠  (оригинал)
# Рибки плуват в двете посоки, мехурчета се издигат, водорасли се поклащат.
# Пускане:  python3 aquarium.py        (спри с Ctrl+C)

import sys, random, time, shutil, signal, math

RESET = "\033[0m"

# рибки: (вид наляво, вид надясно, цвят 256)
FISH = [
    ("<><",      "><>",      51),
    ("<°)))<",   ">(((°>",   208),
    ("<=-<",     ">-=>",     220),
    ("<·)))<",   ">(((·>",   201),
    ("<))<",     ">((>",     46),
    ("<≈<",      ">≈>",      45),
]

BUBBLES = "°o.∘"
SURFACE = "~"

def hide(): sys.stdout.write("\033[?25l")
def show(): sys.stdout.write("\033[?25h" + RESET + "\n")

class Fish:
    def __init__(self, W, H):
        self.dir = random.choice([-1, 1])
        self.left, self.right, self.color = random.choice(FISH)
        self.art = self.right if self.dir == 1 else self.left
        self.y = random.randint(2, max(3, H - 4))
        self.x = -len(self.art) if self.dir == 1 else W
        self.speed = random.uniform(0.3, 1.0)
        self.fx = float(self.x)
    def step(self, W, H):
        self.fx += self.dir * self.speed
        self.x = int(self.fx)
        if self.dir == 1 and self.x > W: return False
        if self.dir == -1 and self.x < -len(self.art): return False
        return True

class Bubble:
    def __init__(self, W, H):
        self.x = random.randint(0, max(0, W - 1))
        self.y = H - 1
        self.fy = float(self.y)
        self.spd = random.uniform(0.2, 0.5)
    def step(self):
        self.fy -= self.spd
        self.y = int(self.fy)
        return self.y > 0

def main():
    cols, rows = shutil.get_terminal_size((100, 30))
    W, H = cols, rows
    fish = [Fish(W, H) for _ in range(max(4, W // 12))]
    for f in fish:                       # разпръсни ги да не стартират вкупом
        f.fx = random.uniform(0, W); f.x = int(f.fx)
    bubbles = []
    # водорасли на дъното
    weeds = [(random.randint(1, W-2), random.randint(3, 6)) for _ in range(max(3, W // 14))]
    t = 0

    sys.stdout.write("\033[2J")
    hide()
    try:
        while True:
            nc, nr = shutil.get_terminal_size((W, H))
            if (nc, nr) != (W, H):
                W, H = nc, nr
                fish = [Fish(W, H) for _ in range(max(4, W // 12))]
                for f in fish:
                    f.fx = random.uniform(0, W); f.x = int(f.fx)
                bubbles = []
                weeds = [(random.randint(1, W-2), random.randint(3, 6)) for _ in range(max(3, W // 14))]

            t += 1
            grid = {}

            # повърхност на водата (ред 0) — леко вълни
            for x in range(W):
                if (x + t // 2) % 6 < 3:
                    grid[(x, 0)] = (39, SURFACE)

            # водорасли, поклащащи се
            for i, (wx, wh) in enumerate(weeds):
                for j in range(wh):
                    y = H - 1 - j
                    off = int(math.sin(t * 0.1 + j * 0.6 + i) * 1.2)
                    x = wx + off
                    if 0 <= x < W and 0 <= y < H:
                        grid[(x, y)] = (28 if j % 2 else 34, ")" if (j+t//3) % 2 else "(")

            # пясък на дъното
            for x in range(W):
                grid[(x, H-1)] = (94, random.choice(":.") if random.random()<0.15 else grid.get((x,H-1),(94,"_"))[1] if (x,H-1) in grid else "_")

            # нови мехурчета
            if random.random() < 0.3:
                bubbles.append(Bubble(W, H))
            for b in bubbles[:]:
                if not b.step(): bubbles.remove(b); continue
                if 0 <= b.x < W and 0 < b.y < H-1:
                    grid[(b.x, b.y)] = (123, random.choice(BUBBLES))

            # рибки
            for f in fish[:]:
                if not f.step(W, H):
                    fish.remove(f); fish.append(Fish(W, H)); continue
                for i, ch in enumerate(f.art):
                    x = f.x + i
                    if 0 <= x < W and 0 <= f.y < H-1 and ch != " ":
                        grid[(x, f.y)] = (f.color, ch)

            # рендер (фон = тъмносиня вода)
            buf = ["\033[H"]
            for y in range(H):
                line = []
                for x in range(W):
                    if (x, y) in grid:
                        c, ch = grid[(x, y)]
                        line.append(f"\033[48;5;17m\033[38;5;{c}m{ch}")
                    else:
                        line.append("\033[48;5;17m ")
                buf.append("".join(line) + "\033[0m")
                if y < H - 1: buf.append("\n")
            sys.stdout.write("".join(buf))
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
