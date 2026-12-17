#!/usr/bin/env python3
# warp.py — Космически warp 🚀  (оригинал)
# Звезди летят от центъра навън с 3D перспектива и светлинни следи (хиперскок).
# Пускане:  python3 warp.py        (спри с Ctrl+C)

import sys, random, time, shutil, signal

RESET = "\033[0m"
# нюанси по близост: далече (тъмно) -> близо (ярко бяло)
SHADES = [237, 239, 242, 245, 248, 250, 252, 255, 231]
# символи според скоростта/близостта (следа при warp)
GLYPHS = ".･∙*oO0@"

def hide(): sys.stdout.write("\033[?25l")
def show(): sys.stdout.write("\033[?25h" + RESET + "\n")

class Star:
    def __init__(self, W, H):
        self.reset(W, H, first=True)
    def reset(self, W, H, first=False):
        # 3D позиция спрямо центъра
        self.x = random.uniform(-W, W)
        self.y = random.uniform(-H, H)
        self.z = random.uniform(1, W) if first else float(W)
        self.pz = self.z

def main():
    cols, rows = shutil.get_terminal_size((100, 30))
    W, H = cols, rows
    cx, cy = W / 2, H / 2
    aspect = 2.1                       # знаците са по-високи отколкото широки
    n = max(60, W * H // 12)
    stars = [Star(W, H) for _ in range(n)]
    speed = 0.6
    warp = 1.0                         # нараства -> по-дълги следи

    sys.stdout.write("\033[2J")
    hide()
    try:
        t = 0
        while True:
            nc, nr = shutil.get_terminal_size((W, H))
            if (nc, nr) != (W, H):
                W, H = nc, nr
                cx, cy = W / 2, H / 2
                n = max(60, W * H // 12)
                stars = [Star(W, H) for _ in range(n)]

            # пулсиращ warp: ту ускорява, ту се успокоява
            t += 1
            warp = 1.0 + 2.2 * (0.5 + 0.5 * __import__("math").sin(t * 0.03))

            grid = {}
            for s in stars:
                s.pz = s.z
                s.z -= speed * warp
                if s.z <= 0.1:
                    s.reset(W, H)
                    continue

                # перспективна проекция (сега и преди -> следа)
                k = W / s.z
                sx = cx + s.x * k / aspect
                sy = cy + s.y * k
                pk = W / s.pz
                px = cx + s.x * pk / aspect
                py = cy + s.y * pk

                depth = max(0.0, min(1.0, 1.0 - s.z / W))
                col = SHADES[int(depth * (len(SHADES) - 1))]
                g = GLYPHS[int(depth * (len(GLYPHS) - 1))]

                # начертай следа от (px,py) до (sx,sy)
                steps = max(1, int(abs(sx - px) + abs(sy - py)))
                steps = min(steps, 14)
                for i in range(steps + 1):
                    f = i / (steps + 1)
                    x = int(px + (sx - px) * f)
                    y = int(py + (sy - py) * f)
                    if 0 <= x < W and 0 <= y < H:
                        # челото е най-ярко, следата по-тъмна
                        c = col if i == steps else SHADES[max(0, int(depth*(len(SHADES)-1)) - 2)]
                        ch = g if i == steps else "."
                        grid[(x, y)] = (c, ch)

            buf = ["\033[H"]
            for y in range(H):
                line = []
                for x in range(W):
                    if (x, y) in grid:
                        c, ch = grid[(x, y)]
                        line.append(f"\033[38;5;{c}m{ch}")
                    else:
                        line.append(" ")
                buf.append("".join(line) + "\033[0m")
                if y < H - 1: buf.append("\n")
            sys.stdout.write("".join(buf))
            sys.stdout.flush()
            time.sleep(0.03)
    except KeyboardInterrupt:
        pass
    finally:
        show()
        sys.stdout.flush()

if __name__ == "__main__":
    signal.signal(signal.SIGINT, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    main()
