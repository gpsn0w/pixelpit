#!/usr/bin/env python3
# pacman.py — PAC-MAN  (оригинал, в автентичен стил)
# Истинският лабиринт с къщичка на духчетата, 4 духчета с различно поведение
# (Blinky/Pinky/Inky/Clyde), плод-бонус, нива с нарастваща скорост, power режим
# с "очички" при изядено духче и рекорд.
#
#   стрелки или W A S D   движение
#   P пауза     R нова игра (след край)     Q изход
#
# Пускане:  python3 pacman.py   (нужен е терминал поне 30 реда висок)

import sys, time, select, random, os

if not sys.stdin.isatty():
    print("Pac-Man се нуждае от интерактивен терминал (tty)."); sys.exit(1)
import termios, tty, shutil

RESET = "\033[0m"
HS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".highscore")
def hide(): sys.stdout.write("\033[?25l")
def show(): sys.stdout.write("\033[?25h" + RESET + "\n")

# цветове (като оригинала)
WALL=20; DOT=223; POWER=231; PAC=226; TXT=231; FRIGHT=21; EYES=255; DOOR=211; FRUITC=196
GHOSTS=[("Blinky",196,"chase"),("Pinky",213,"ambush"),("Inky",51,"random"),("Clyde",208,"shy")]

MAZE = [
"############################",
"#............##............#",
"#.####.#####.##.#####.####.#",
"#o####.#####.##.#####.####o#",
"#.####.#####.##.#####.####.#",
"#..........................#",
"#.####.##.########.##.####.#",
"#.####.##.########.##.####.#",
"#......##....##....##......#",
"######.#####.##.#####.######",
"######.#####.##.#####.######",
"######.##..........##.######",
"######.##.###--###.##.######",
"######.##.#      #.##.######",
"..........#      #..........",
"######.##.#      #.##.######",
"######.##.########.##.######",
"######.##..........##.######",
"######.##.########.##.######",
"#............##............#",
"#.####.#####.##.#####.####.#",
"#o..##................##..o#",
"###.##.##.########.##.##.###",
"#......##....##....##......#",
"#.##########.##.##########.#",
"#..........................#",
"############################",
]

PAC_START=(25,13)
HOME=[(13,13),(13,14),(14,13),(14,14)]
HOME_C=(13,13)
FRUIT_AT=(17,13)

def load_hs():
    try: return int(open(HS_FILE).read().strip())
    except Exception: return 0
def save_hs(v):
    try: open(HS_FILE,"w").write(str(v))
    except Exception: pass

def read_keys():
    out=[]
    while select.select([sys.stdin],[],[],0)[0]:
        ch=sys.stdin.read(1)
        if ch=="\033":
            if select.select([sys.stdin],[],[],0.001)[0]:
                if sys.stdin.read(1)=="[":
                    a=sys.stdin.read(1)
                    out.append({"A":"up","B":"down","C":"right","D":"left"}.get(a,"")); continue
            out.append("esc")
        else: out.append(ch.lower())
    return out

DIRS={"up":(-1,0),"down":(1,0),"left":(0,-1),"right":(0,1)}

class Game:
    def __init__(self):
        self.hs=load_hs(); self.score=0; self.lives=3; self.level=1
        self.new_level(); self.state="play"
    def new_level(self):
        self.grid=[list(r) for r in MAZE]
        self.H=len(self.grid); self.W=len(self.grid[0])
        self.dots=0
        for y in range(self.H):
            for x in range(self.W):
                if self.grid[y][x] in ".o": self.dots+=1
        # изчисти старта на пакмен и местата в къщичката
        for (y,x) in [PAC_START]+HOME:
            if self.grid[y][x] in ".o": self.dots-=1; self.grid[y][x]=" "
        self.corners=[(1,1),(1,self.W-2),(self.H-2,1),(self.H-2,self.W-2)]
        self.dots_total=self.dots; self.fruit=None; self.fruit_timer=0
        self.reset_positions()
    def reset_positions(self):
        self.py,self.px=PAC_START; self.dir="left"; self.want="left"; self.mouth=True
        self.ghosts=[]
        for i,(name,col,pers) in enumerate(GHOSTS):
            y,x=HOME[i%len(HOME)]
            self.ghosts.append({"name":name,"col":col,"pers":pers,"y":y,"x":x,
                                "dir":"up","state":"normal"})
        self.fright=0; self.combo=1; self.ready=16; self.popups=[]
    def wall(self,y,x):   return self.grid[y][x]=="#"
    def pwall(self,y,x):  return self.grid[y][x] in "#-"   # за пакмен вратата е стена
    def wrap(self,y,x):   return y%self.H, x%self.W
    def ahead(self,n):
        dy,dx=DIRS[self.dir]; return self.wrap(self.py+dy*n,self.px+dx*n)
    def step_pac(self):
        dy,dx=DIRS[self.want]; ny,nx=self.wrap(self.py+dy,self.px+dx)
        if not self.pwall(ny,nx): self.dir=self.want
        dy,dx=DIRS[self.dir]; ny,nx=self.wrap(self.py+dy,self.px+dx)
        if not self.pwall(ny,nx): self.py,self.px=ny,nx
        c=self.grid[self.py][self.px]
        if c==".": self.grid[self.py][self.px]=" "; self.score+=10; self.dots-=1
        elif c=="o": self.grid[self.py][self.px]=" "; self.score+=50; self.dots-=1; self.fright=60; self.combo=1
        if self.fruit and (self.py,self.px)==self.fruit:
            self.score+=100; self.popups.append([self.py,self.px,"100",12]); self.fruit=None
        if self.fruit is None and self.fruit_timer==0 and self.dots<=self.dots_total*0.5:
            self.fruit=FRUIT_AT; self.fruit_timer=130
        if self.dots<=0: self.state="win"
        self.mouth=not self.mouth
        if self.score>self.hs: self.hs=self.score
    def target(self,g):
        if g["state"]=="eaten": return HOME_C
        if self.fright>0: return None
        p=g["pers"]
        if p=="chase":  return (self.py,self.px)
        if p=="ambush": return self.ahead(4)
        if p=="random": return (self.py,self.px) if random.random()<0.6 else random.choice(self.corners)
        if p=="shy":
            d=abs(g["y"]-self.py)+abs(g["x"]-self.px)
            return (self.py,self.px) if d>6 else self.corners[2]
        return (self.py,self.px)
    def step_ghost(self,g):
        opts=[]
        for d,(dy,dx) in DIRS.items():
            ny,nx=self.wrap(g["y"]+dy,g["x"]+dx)
            if self.wall(ny,nx): continue
            if (dy,dx)==(-DIRS[g["dir"]][0],-DIRS[g["dir"]][1]): continue
            opts.append((d,ny,nx))
        if not opts:
            d=g["dir"]; dy,dx=DIRS[d]; ny,nx=self.wrap(g["y"]+dy,g["x"]+dx); opts=[(d,ny,nx)]
        tgt=self.target(g)
        if tgt is None:
            best=max(opts,key=lambda o:abs(o[1]-self.py)+abs(o[2]-self.px)+random.random())
        else:
            best=min(opts,key=lambda o:abs(o[1]-tgt[0])+abs(o[2]-tgt[1]))
        g["dir"],g["y"],g["x"]=best
        if g["state"]=="eaten" and (g["y"],g["x"])==HOME_C: g["state"]="normal"
    def collide(self):
        for g in self.ghosts:
            if g["y"]==self.py and g["x"]==self.px:
                if g["state"]=="eaten": continue
                if self.fright>0:
                    pts=200*self.combo; self.score+=pts; self.combo=min(self.combo*2,8)
                    self.popups.append([g["y"],g["x"],str(pts),12]); g["state"]="eaten"
                else:
                    self.lives-=1
                    if self.lives<=0: self.state="lose"; save_hs(self.hs)
                    else: self.reset_positions()
                    return

def pac_char(G):
    # посока на устата (ASCII, за да е сигурно с шрифта)
    if not G.mouth: return "O"
    return {"right":"C","left":"{","up":"V","down":"^"}.get(G.dir,"C")

def main():
    fd=sys.stdin.fileno(); old=termios.tcgetattr(fd); tty.setraw(fd); hide()
    G=Game(); frame=0
    sys.stdout.write("\033[2J")
    try:
        while True:
            W,H=shutil.get_terminal_size((80,34))
            for k in read_keys():
                if k in ("q","esc"): raise KeyboardInterrupt
                elif k in ("up","w"): G.want="up"
                elif k in ("down","s"): G.want="down"
                elif k in ("left","a"): G.want="left"
                elif k in ("right","d"): G.want="right"
                elif k=="p" and G.state in("play","pause"):
                    G.state="pause" if G.state=="play" else "play"
                elif k=="r" and G.state in("win","lose"):
                    keep=G.hs; G.__init__(); G.hs=keep

            frame+=1
            if G.state=="win":
                if G.ready<=0:
                    G.level+=1; G.score+=300; G.new_level(); G.state="play"
                else: G.ready-=1
            if G.state=="play":
                if G.ready>0: G.ready-=1
                else:
                    gp=max(2,4-G.level//2)+(1 if G.fright>0 else 0)
                    if frame%2==0: G.step_pac(); G.collide()
                    if frame%gp==0:
                        for g in G.ghosts: G.step_ghost(g)
                        G.collide()
                    for g in G.ghosts:   # очичките се прибират бързо
                        if g["state"]=="eaten" and frame%2==0: G.step_ghost(g)
                    if G.fright>0: G.fright-=1
                    if G.fruit_timer>0:
                        G.fruit_timer-=1
                        if G.fruit_timer==0: G.fruit=None
                    for p in G.popups: p[3]-=1
                    G.popups=[p for p in G.popups if p[3]>0]

            # ---- защита за малък терминал ----
            if H < G.H+4 or W < G.W+2:
                sys.stdout.write("\033[H\033[2J")
                m=f"Уголеми терминала: нужни {G.W+2}x{G.H+4} (сега {W}x{H})"
                sys.stdout.write(f"\033[{max(1,H//2)};{max(1,(W-len(m))//2)}H{m}")
                sys.stdout.flush(); time.sleep(0.15); continue

            # ---- рендер ----
            ox=max(0,(W-G.W)//2); oy=2
            buf=["\033[H\033[2J"]
            buf.append(f"\033[1;{oy};{ox+1}H\033[1;38;5;{PAC}mPAC-MAN\033[0m  "
                       f"\033[38;5;{TXT}mLVL {G.level}  SCORE {G.score:5d}  HI {G.hs:5d}  "
                       f"\033[38;5;{PAC}m{'C '*G.lives}\033[0m")
            for y in range(G.H):
                row=[]
                for x in range(G.W):
                    c=G.grid[y][x]
                    if c=="#": row.append(f"\033[38;5;{WALL}m#")
                    elif c=="-": row.append(f"\033[38;5;{DOOR}m-")
                    elif c==".": row.append(f"\033[38;5;{DOT}m.")
                    elif c=="o": row.append(f"\033[38;5;{POWER if (frame//4)%2==0 else 240}mo")
                    else: row.append(" ")
                buf.append(f"\033[{oy+1+y};{ox+1}H"+"".join(row)+"\033[0m")
            if G.fruit:
                fy,fx=G.fruit
                buf.append(f"\033[{oy+1+fy};{ox+1+fx}H\033[1;38;5;{FRUITC}m%\033[0m")
            for g in G.ghosts:
                if g["state"]=="eaten": col,ch=EYES,'"'
                elif G.fright>0:
                    col=FRIGHT if (G.fright>18 or (frame//3)%2==0) else 231; ch="M"
                else: col,ch=g["col"],"M"
                buf.append(f"\033[{oy+1+g['y']};{ox+1+g['x']}H\033[1;38;5;{col}m{ch}\033[0m")
            buf.append(f"\033[{oy+1+G.py};{ox+1+G.px}H\033[1;38;5;{PAC}m{pac_char(G)}\033[0m")
            for py,px,txt,_ in G.popups:
                buf.append(f"\033[{oy+1+py};{ox+1+px}H\033[1;38;5;231m{txt}\033[0m")
            msg=None
            if G.ready>0 and G.state in("play","win"): msg=("READY!",226)
            elif G.state=="pause": msg=("PAUSE",51)
            elif G.state=="win": msg=("LEVEL UP!",46)
            elif G.state=="lose": msg=("GAME OVER",196)
            if msg:
                m,c=msg; mx=ox+(G.W-len(m))//2
                buf.append(f"\033[{oy+1+17};{mx+1}H\033[1;38;5;{c}m{m}\033[0m")
            buf.append(f"\033[{oy+2+G.H};{ox+1}H\033[38;5;245m"
                       f"↑↓←→/WASD  P пауза  R нова  Q изход\033[0m")
            sys.stdout.write("".join(buf)); sys.stdout.flush()
            time.sleep(0.06)
    except KeyboardInterrupt:
        pass
    finally:
        save_hs(G.hs); termios.tcsetattr(fd,termios.TCSADRAIN,old); show(); sys.stdout.flush()

if __name__=="__main__":
    main()
