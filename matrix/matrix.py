#!/usr/bin/env python3
# matrix.py — Matrix цифров дъжд 🟢  (оригинал)
# Зелен код, който се лее надолу: ярко бяло начало, избледняваща следа.
# Пускане:  python3 matrix.py       (спри с Ctrl+C)

import os, sys, random, time, shutil, signal

# символи за дъжда: катакана + цифри + знаци (истинският Matrix вид)
CHARS = "ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎ0123456789:.=*+-<>¦|ｦﾘﾝ"

# само тъмнозелено (256-color): челото е най-светлото тъмнозелено,
# опашката затихва към най-тъмното зелено
HEAD   = "\033[38;5;35m"   # челото на капката (най-светлото тъмнозелено)
BRIGHT = "\033[38;5;29m"   # точно под челото
TRAIL  = [29, 28, 22, 22, 23, 22, 22, 22, 22, 22]  # затихваща тъмнозелена опашка
RESET  = "\033[0m"

def hide():  sys.stdout.write("\033[?25l")
def show():  sys.stdout.write("\033[?25h" + RESET + "\n")

def main():
    cols, rows = shutil.get_terminal_size((100, 30))
    # всяка колона има "капка": позиция на челото + дължина на опашката
    drops  = [random.randint(-rows, 0) for _ in range(cols)]
    speeds = [random.choice([1, 1, 1, 2]) for _ in range(cols)]
    length = [random.randint(6, max(8, rows - 4)) for _ in range(cols)]
    tick   = [0] * cols

    sys.stdout.write("\033[2J")  # изчисти веднъж
    hide()
    try:
        while True:
            # ресайз на терминала в движение
            nc, nr = shutil.get_terminal_size((cols, rows))
            if (nc, nr) != (cols, rows):
                cols, rows = nc, nr
                drops  = [random.randint(-rows, 0) for _ in range(cols)]
                speeds = [random.choice([1, 1, 1, 2]) for _ in range(cols)]
                length = [random.randint(6, max(8, rows - 4)) for _ in range(cols)]
                tick   = [0] * cols
                sys.stdout.write("\033[2J")

            buf = []
            for x in range(cols):
                tick[x] += 1
                if tick[x] < speeds[x]:
                    continue
                tick[x] = 0
                head = drops[x]

                # нарисувай челото (ярко)
                if 0 <= head < rows:
                    buf.append(f"\033[{head+1};{x+1}H{HEAD}{random.choice(CHARS)}")
                    if head-1 >= 0:
                        buf.append(f"\033[{head};{x+1}H{BRIGHT}{random.choice(CHARS)}")

                # опашката затихва
                for t, cidx in enumerate(TRAIL):
                    y = head - 2 - t
                    if 0 <= y < rows and random.random() > 0.08:
                        buf.append(f"\033[{y+1};{x+1}H\033[38;5;{cidx}m{random.choice(CHARS)}")

                # изтрий символа точно над опашката (за да "пада")
                tailend = head - 2 - len(TRAIL)
                if 0 <= tailend < rows:
                    buf.append(f"\033[{tailend+1};{x+1}H ")

                drops[x] += 1
                # рестарт на капката, щом мине долу
                if head - len(TRAIL) > rows:
                    drops[x]  = random.randint(-rows // 2, 0)
                    speeds[x] = random.choice([1, 1, 1, 2])
                    length[x] = random.randint(6, max(8, rows - 4))

            sys.stdout.write("".join(buf))
            sys.stdout.flush()
            time.sleep(0.045)
    except KeyboardInterrupt:
        pass
    finally:
        show()
        sys.stdout.flush()

if __name__ == "__main__":
    signal.signal(signal.SIGINT, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    main()
