#!/usr/bin/env python3
# fire.py — Doom fire 🔥  (оригинал)
# Истински пламъци, които горят на дъното на терминала.
# Пускане:  python3 fire.py        (спри с Ctrl+C)

import sys, random, time, shutil, signal

# палитра от 37 нюанса: черно -> тъмночервено -> оранжево -> жълто -> бяло (256-color)
PALETTE = [
    0, 233, 52, 88, 124, 160, 196, 202, 208, 214, 220, 226,
    227, 228, 229, 230, 231, 231, 231, 231, 231, 231, 231, 231,
    231, 231, 231, 231, 231, 231, 231, 231, 231, 231, 231, 231, 231,
]
MAXHEAT = len(PALETTE) - 1
RESET = "\033[0m"

def hide(): sys.stdout.write("\033[?25l")
def show(): sys.stdout.write("\033[?25h" + RESET + "\n")

def main():
    cols, rows = shutil.get_terminal_size((100, 30))
    W, H = cols, rows
    # всеки знак = 2 "пиксела" по височина (горен/долен полублок) за по-плавен огън
    PH = H * 2
    fire = [0] * (W * PH)
    # долният ред е най-горещ
    for x in range(W):
        fire[(PH - 1) * W + x] = MAXHEAT

    sys.stdout.write("\033[2J")
    hide()
    try:
        while True:
            nc, nr = shutil.get_terminal_size((W, H))
            if (nc, nr) != (W, H):
                W, H = nc, nr
                PH = H * 2
                fire = [0] * (W * PH)
                for x in range(W):
                    fire[(PH - 1) * W + x] = MAXHEAT
                sys.stdout.write("\033[2J")

            # разпространение на огъня нагоре с охлаждане
            for x in range(W):
                for y in range(1, PH):
                    src = y * W + x
                    decay = random.randint(0, 3)
                    dst = src - W - decay + 1
                    if 0 <= dst < W * PH:
                        val = fire[src] - (decay & 1)
                        fire[dst] = val if val > 0 else 0

            # рендер: два вертикални пиксела в един знак (▀), fg=горен bg=долен
            buf = ["\033[H"]
            for row in range(H):
                for x in range(W):
                    top = PALETTE[fire[(row * 2) * W + x]]
                    bot = PALETTE[fire[(row * 2 + 1) * W + x]]
                    buf.append(f"\033[38;5;{top}m\033[48;5;{bot}m▀")
                buf.append("\033[49m\n" if row < H - 1 else "\033[49m")
            sys.stdout.write("".join(buf))
            sys.stdout.write(RESET)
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
