#!/usr/bin/env python3
# donut.py — Въртяща се 3D поничка 🍩  (donut.c на Andy Sloane, пренаписан)
# Истински тор, осветен и проектиран в реално време, с цветен градиент.
# Пускане:  python3 donut.py        (спри с Ctrl+C)

import sys, math, time, shutil, signal

RESET = "\033[0m"
# символи по осветеност (тъмно -> ярко) — само знаци, без плътни блокчета
LUMA = ".,-~:;=!*#$@"

def hide(): sys.stdout.write("\033[?25l")
def show(): sys.stdout.write("\033[?25h" + RESET + "\n")

def main():
    A = 0.0   # ъгъл на въртене около една ос
    B = 0.0   # около друга ос
    # параметри на тора
    R1 = 1.0        # радиус на тръбата
    R2 = 2.0        # радиус на дупката
    K2 = 5.0        # разстояние до наблюдателя

    sys.stdout.write("\033[2J")
    hide()
    try:
        while True:
            cols, rows = shutil.get_terminal_size((80, 24))
            W, H = cols, rows
            # ФИКСИРАН компактен размер като ascii.live/donut — не се разтяга
            # на широк терминал; центрира се. (ограничаваме и по височина)
            ref = min(W, H * 2, 44)
            K1 = ref * K2 * 3 / (8 * (R1 + R2))

            zbuf = [0.0] * (W * H)
            out = [" "] * (W * H)

            cosA, sinA = math.cos(A), math.sin(A)
            cosB, sinB = math.cos(B), math.sin(B)

            theta = 0.0
            while theta < 2 * math.pi:
                ct, st = math.cos(theta), math.sin(theta)
                phi = 0.0
                while phi < 2 * math.pi:
                    cp, sp = math.cos(phi), math.sin(phi)
                    # точка от окръжността на тръбата
                    circlex = R2 + R1 * ct
                    circley = R1 * st
                    # 3D позиция след двете завъртания
                    x = circlex * (cosB * cp + sinA * sinB * sp) - circley * cosA * sinB
                    y = circlex * (sinB * cp - sinA * cosB * sp) + circley * cosA * cosB
                    z = K2 + cosA * circlex * sp + circley * sinA
                    ooz = 1.0 / z     # 1/z за перспектива
                    # проекция към екрана
                    xp = int(W / 2 + K1 * ooz * x)
                    yp = int(H / 2 - K1 * ooz * y / 2)  # /2 за аспект на знаците
                    # осветеност (скаларно произведение с посоката на светлината)
                    L = (cp * ct * sinB - cosA * ct * sp - sinA * st
                         + cosB * (cosA * st - ct * sinA * sp))
                    if L > 0 and 0 <= xp < W and 0 <= yp < H:
                        idx = xp + yp * W
                        if ooz > zbuf[idx]:
                            zbuf[idx] = ooz
                            # класическо мащабиране: '@' само за най-ярката точка,
                            # останалите знаци се разпределят плавно по повърхността
                            lum = int(L * 8)
                            lum = max(0, min(len(LUMA) - 1, lum))
                            out[idx] = LUMA[lum]
                    phi += 0.015
                theta += 0.05

            # рендер — без цвят, точно като ascii.live/donut (цветът е на терминала)
            buf = ["\033[H"]
            for y in range(H):
                buf.append("".join(out[y*W:(y+1)*W]))
                if y < H - 1: buf.append("\n")
            sys.stdout.write("".join(buf))
            sys.stdout.flush()

            A += 0.07
            B += 0.03
            time.sleep(0.03)
    except KeyboardInterrupt:
        pass
    finally:
        show()
        sys.stdout.flush()

if __name__ == "__main__":
    signal.signal(signal.SIGINT, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    main()
