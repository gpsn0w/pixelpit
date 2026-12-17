#!/usr/bin/env python3
# seasons.py — СЕЗОНИ / SEASONS  (оригинал)
# Додо-птица с две реалистични кучета в сменящ се сезон. Сезоните се избират
# с клавиши:  1 Зима   2 Пролет   3 Лято   4 Есен   (←/→ смяна, Q изход).
# Напасва се към размера на терминала (кучета/снежен човек се скриват, ако
# няма място). Само прости ASCII знаци (за да няма проблем с шрифта).
# Пускане:  python3 seasons.py

import sys, random, time, shutil, signal, select

RESET = "\033[0m"
def hide(): sys.stdout.write("\033[?25l")
def show(): sys.stdout.write("\033[?25h" + RESET + "\n")

PARTY = [196,202,208,226,190,118,46,48,51,45,33,93,201,198,213]

INTERACTIVE = sys.stdin.isatty()
if INTERACTIVE:
    import termios, tty

def read_keys():
    keys = []
    while select.select([sys.stdin], [], [], 0)[0]:
        ch = sys.stdin.read(1)
        if ch == "\033":
            if select.select([sys.stdin], [], [], 0.001)[0]:
                if sys.stdin.read(1) == "[":
                    a = sys.stdin.read(1)
                    keys.append({"C":"right","D":"left"}.get(a,"")); continue
            keys.append("esc")
        else:
            keys.append(ch.lower())
    return keys

# ---------- додо (4 кадъра: намигане + опашка + крачета) ----------
DODO = [
r"""          __
        .'  '.
       / (o)  \
      |      \ \___
      |       '.   '.
       \        '.   >
        |         '.'
        |          |
       /            \
      |          )))|
       \            /
       /|          |\
      (_|_)      (_|_)""",
r"""          __
        .'  '.
       / (o)  \
      |      \ \___
      |       '.   '.
       \        '.   >
        |         '.'
        |          |
       /            \
      |           ))|
       \            /
      /|            |\
     (_|_)        (_|_)""",
r"""          __
        .'  '.
       / (-)  \
      |      \ \___
      |       '.   '.
       \        '.   >
        |         '.'
        |          |
       /            \
      |         ))))|
       \            /
       /|          |\
      (_|_)      (_|_)""",
r"""          __
        .'  '.
       / (o)  \
      |      \ \___
      |       '.   '.
       \        '.   >
        |         '.'
        |          |
       /            \
      |          )))|
       \            /
        /|        |\
       (_|_)    (_|_)""",
]

# ---------- реалистично куче (2 кадъра — маха с опашка), гледа надясно ----------
DOG_R = [
r"""                          __
       __________________/  \
      /                   o  |
     |                       _/
   \_ \__   _________   ___/
      | |             | |
      |_|             |_|""",
r"""   /                      __
    \_ ________________/  \
      /                   o  |
     |                       _/
      \__   _________   ___/
      | |             | |
      |_|             |_|""",
]

def mirror(art):
    sw = str.maketrans("()/\\<>", ")(\\/><")
    rows = art.split("\n")
    w = max(len(r) for r in rows)
    return "\n".join(r.ljust(w)[::-1].translate(sw) for r in rows)

DOG_L = [mirror(a) for a in DOG_R]   # гледа наляво (за дясното куче)

SNOWMAN = [
    "  _===_",
    " ( o o )",
    "<(  >  )>",
    " ( --- )",
    " (_____)",
]
SUN = [" \\ | / ", "- (O) -", " / | \\ "]

def lines(s): return s.split("\n") if isinstance(s, str) else s

def blit(scr, art, x0, y0, color, W, H):
    for dy, row in enumerate(lines(art)):
        y = y0 + dy
        if not (0 <= y < H): continue
        for dx, ch in enumerate(row):
            if ch == " ": continue
            x = x0 + dx
            if 0 <= x < W:
                scr[y][x] = (ch, color, None)

# ---------- сезони (отделни) ----------
SEASONS = [
    {"bg":"ЗИМА",  "en":"WINTER", "chars":["*",".","+"],     "cols":[15,159,153,117],
     "ground":"_","gcol":15,"rate":0.9,"accent":"snow"},
    {"bg":"ПРОЛЕТ","en":"SPRING", "chars":["*",".","o","'"], "cols":[218,211,219,210,120],
     "ground":"'","gcol":34,"rate":0.5,"accent":"flowers"},
    {"bg":"ЛЯТО",  "en":"SUMMER", "chars":[".","`"],         "cols":[229,228,227],
     "ground":"_","gcol":34,"rate":0.15,"accent":"sun"},
    {"bg":"ЕСЕН",  "en":"AUTUMN", "chars":["*",",","'","`"], "cols":[208,166,130,214,88],
     "ground":"_","gcol":94,"rate":0.7,"accent":"leaves"},
]

class Flake:
    def __init__(self, W, H, sp):
        self.x = random.uniform(0, W-1); self.y = random.uniform(-H, 0)
        self.ch = random.choice(sp["chars"]); self.col = random.choice(sp["cols"])
        self.vy = random.uniform(0.25, 0.8); self.drift = random.uniform(-0.3, 0.3)
    def step(self): self.y += self.vy; self.x += self.drift

def main():
    if INTERACTIVE:
        fd = sys.stdin.fileno(); old = termios.tcgetattr(fd); tty.setraw(fd)
    cols, rows = shutil.get_terminal_size((90, 30))
    W, H = cols, rows; ground_y = H - 2
    flakes = []; season_i = 0; season_frames = 0; t = 0
    AUTO_LEN = 150

    sys.stdout.write("\033[2J"); hide()
    try:
        while True:
            nc, nr = shutil.get_terminal_size((W, H))
            if (nc, nr) != (W, H):
                W, H = nc, nr; ground_y = H-2; flakes = []; sys.stdout.write("\033[2J")

            # --- вход / избор на сезон ---
            if INTERACTIVE:
                for k in read_keys():
                    if k in ("q","esc"): raise KeyboardInterrupt
                    elif k == "1": season_i = 0; flakes = []
                    elif k == "2": season_i = 1; flakes = []
                    elif k == "3": season_i = 2; flakes = []
                    elif k == "4": season_i = 3; flakes = []
                    elif k == "right": season_i = (season_i+1) % 4; flakes = []
                    elif k == "left":  season_i = (season_i-1) % 4; flakes = []
            else:
                season_frames += 1
                if season_frames >= AUTO_LEN:
                    season_frames = 0; season_i = (season_i+1) % 4; flakes = []

            sp = SEASONS[season_i]; t += 1

            # защита за малък прозорец — да не се чупи
            if W < 40 or H < 18:
                sys.stdout.write("\033[H\033[2J")
                msg = "Уголеми терминала (мин. 40x18)"
                sys.stdout.write(f"\033[{max(1,H//2)};{max(1,(W-len(msg))//2)}H{msg}")
                sys.stdout.flush(); time.sleep(0.2); continue

            scr = [[(" ", None, None) for _ in range(W)] for _ in range(H)]

            # --- частици ---
            if random.random() < sp["rate"]:
                flakes.append(Flake(W, H, sp))
            alive = []
            for f in flakes:
                f.step()
                if f.y < ground_y and 0 <= f.x < W:
                    alive.append(f)
                    xi, yi = int(f.x), int(f.y)
                    if 0 <= yi < H and 0 <= xi < W: scr[yi][xi] = (f.ch, f.col, None)
            flakes = alive

            # --- слънце (в небето, лято) ---
            if sp["accent"] == "sun":
                blit(scr, SUN, W-10, 1, 226, W, H)

            # --- земя ---
            for x in range(W): scr[ground_y][x] = (sp["ground"], sp["gcol"], None)
            if ground_y+1 < H:
                base_bg = 22 if sp["accent"] in ("flowers","sun") else (94 if sp["accent"]=="leaves" else 17)
                for x in range(W): scr[ground_y+1][x] = (" ", None, base_bg)
            if sp["accent"] == "flowers":
                for x in range(2, W-2, 7):
                    scr[ground_y][x] = ("*", random.choice([211,218,219,226]), None)

            # --- додо (танцува), винаги центрирано ---
            cx = W // 2
            dodo_art = DODO[t // 6 % len(DODO)]
            dw = max(len(r) for r in lines(dodo_art))
            dh = len(lines(dodo_art))
            bob = -1 if (t // 6) % 2 == 0 else 0
            dodo_x = cx - dw//2
            blit(scr, dodo_art, dodo_x, ground_y - dh + bob, PARTY[t//6 % len(PARTY)], W, H)

            # --- кучета + снежен човек: само ако има място (оптимизация за размера) ---
            DOG_W = 30; SNOW_W = 9; GAP = 2
            left_edge = dodo_x
            right_edge = dodo_x + dw
            dgh = len(lines(DOG_R[0]))
            # дясно куче (гледа наляво)
            if W - right_edge >= DOG_W + GAP:
                dog_l = DOG_L[t // 8 % len(DOG_L)]
                blit(scr, dog_l, right_edge + GAP, ground_y - dgh, 137, W, H)
            # ляво куче (гледа надясно) — ако остане място и за снежен човек през зимата
            snow_reserve = (SNOW_W + 1) if sp["accent"] == "snow" else 0
            if left_edge >= DOG_W + GAP + snow_reserve:
                dog_r = DOG_R[t // 8 % len(DOG_R)]
                ldx = max(snow_reserve, left_edge - GAP - DOG_W)
                blit(scr, dog_r, ldx, ground_y - dgh, 180, W, H)
            # снежен човек (зима) — отпред, ако има място вляво
            if sp["accent"] == "snow" and left_edge >= SNOW_W + 1:
                smh = len(SNOWMAN); smx = 1; smy = ground_y - smh
                blit(scr, SNOWMAN, smx, smy, 15, W, H)
                ny = smy + 2
                if 0 <= ny < H and 0 <= smx+4 < W: scr[ny][smx+4] = (">", 208, None)

            # --- заглавие + сезон ---
            title = "~ * ~   С Е З О Н И   /   S E A S O N S   ~ * ~"
            tx = max(0, cx - len(title)//2)
            for i, ch in enumerate(title):
                if 0 <= tx+i < W: scr[0][tx+i] = (ch, PARTY[(t//4) % len(PARTY)], None)
            season_txt = f"<  {sp['bg']}  /  {sp['en']}  >"
            sx = max(0, cx - len(season_txt)//2)
            if H > 2:
                for i, ch in enumerate(season_txt):
                    if 0 <= sx+i < W: scr[1][sx+i] = (ch, PARTY[(t//4+6) % len(PARTY)], None)

            # --- рендер ---
            out = ["\033[H"]
            for y in range(H):
                line=[]; pf=pb=None
                for x in range(W):
                    ch, f, b = scr[y][x]; sgr=""
                    if f!=pf: sgr+=(f"\033[38;5;{f}m" if f is not None else "\033[39m"); pf=f
                    if b!=pb: sgr+=(f"\033[48;5;{b}m" if b is not None else "\033[49m"); pb=b
                    line.append(sgr+ch)
                out.append("".join(line)+RESET)
                if y < H-1: out.append("\n")
            sys.stdout.write("".join(out))
            # подсказка долу
            hint = " 1 Зима   2 Пролет   3 Лято   4 Есен    </>  смяна    Q изход "
            sys.stdout.write(f"\033[{H};1H\033[38;5;245m{hint}\033[0m")
            sys.stdout.flush()
            time.sleep(0.07)
    except KeyboardInterrupt:
        pass
    finally:
        if INTERACTIVE:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)
        show(); sys.stdout.flush()

if __name__ == "__main__":
    if not INTERACTIVE:
        signal.signal(signal.SIGINT, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    main()
