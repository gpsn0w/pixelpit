#!/usr/bin/env python3
# fireworks.py — Фойерверки 🎆  (оригинал)
# Ракети излитат нагоре и избухват в цветни искри с гравитация.
# Пускане:  python3 fireworks.py        (спри с Ctrl+C)

import sys, random, time, shutil, signal, math

RESET = "\033[0m"
# ярки цветове за експлозиите (256-color)
BURST_COLORS = [196, 202, 208, 220, 226, 46, 51, 45, 33, 93, 201, 198, 213, 118, 190]
STARS = "·.*+"            # фонови звезди
SPARK = "*+.o:"           # искри
ROCKET = "|"

def hide(): sys.stdout.write("\033[?25l")
def show(): sys.stdout.write("\033[?25h" + RESET + "\n")

class Rocket:
    def __init__(self, W, H):
        self.x = random.uniform(W * 0.15, W * 0.85)
        self.y = H - 1
        self.vy = -random.uniform(0.9, 1.3)
        self.target = random.uniform(H * 0.12, H * 0.45)
        self.color = random.choice(BURST_COLORS)
        self.alive = True
    def step(self):
        self.y += self.vy
        self.vy += 0.012          # лека гравитация при изкачване
        if self.y <= self.target or self.vy >= -0.15:
            self.alive = False
    def cells(self):
        return [(int(self.x), int(self.y), self.color, ROCKET)]

class Spark:
    def __init__(self, x, y, color):
        ang = random.uniform(0, 2 * math.pi)
        spd = random.uniform(0.3, 1.5)
        self.x = x; self.y = y
        self.vx = math.cos(ang) * spd
        self.vy = math.sin(ang) * spd * 0.55
        self.life = random.uniform(0.8, 1.0)
        self.color = color
    def step(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.045          # гравитация
        self.vx *= 0.96
        self.life -= 0.035
    @property
    def alive(self): return self.life > 0

def main():
    cols, rows = shutil.get_terminal_size((100, 30))
    W, H = cols, rows
    # неподвижни фонови звезди
    stars = [(random.randint(0, W-1), random.randint(0, int(H*0.6)),
              random.choice(STARS)) for _ in range(max(10, W*H//120))]
    rockets, sparks = [], []
    frame = 0

    sys.stdout.write("\033[2J")
    hide()
    try:
        while True:
            nc, nr = shutil.get_terminal_size((W, H))
            if (nc, nr) != (W, H):
                W, H = nc, nr
                stars = [(random.randint(0, W-1), random.randint(0, int(H*0.6)),
                          random.choice(STARS)) for _ in range(max(10, W*H//120))]
                rockets, sparks = [], []

            # нова ракета от време на време
            if random.random() < 0.10 and len(rockets) < 4:
                rockets.append(Rocket(W, H))

            grid = {}
            # звезди (тъмни)
            for sx, sy, ch in stars:
                grid[(sx, sy)] = (238, ch)

            # ракети
            for r in rockets[:]:
                r.step()
                for cx, cy, col, ch in r.cells():
                    if 0 <= cx < W and 0 <= cy < H:
                        grid[(cx, cy)] = (col, ch)
                if not r.alive:
                    # ВЗРИВ! пръсни искри
                    n = random.randint(40, 70)
                    col = r.color
                    for _ in range(n):
                        sparks.append(Spark(r.x, r.y, col))
                    rockets.remove(r)

            # искри
            for s in sparks[:]:
                s.step()
                if not s.alive:
                    sparks.remove(s); continue
                cx, cy = int(s.x), int(s.y)
                if 0 <= cx < W and 0 <= cy < H:
                    ch = SPARK[min(len(SPARK)-1, int((1-s.life)*len(SPARK)))]
                    grid[(cx, cy)] = (s.color, ch)

            # рендер
            buf = ["\033[H"]
            for y in range(H):
                line = []
                for x in range(W):
                    if (x, y) in grid:
                        col, ch = grid[(x, y)]
                        line.append(f"\033[38;5;{col}m{ch}")
                    else:
                        line.append(" ")
                buf.append("".join(line))
                buf.append("\033[0m")
                if y < H - 1: buf.append("\n")
            sys.stdout.write("".join(buf))
            sys.stdout.flush()
            frame += 1
            time.sleep(0.05)
    except KeyboardInterrupt:
        pass
    finally:
        show()
        sys.stdout.flush()

if __name__ == "__main__":
    signal.signal(signal.SIGINT, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    main()
