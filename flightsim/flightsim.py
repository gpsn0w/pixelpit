#!/usr/bin/env python3
# flightsim.py — ASCII Flight Simulator ✈  (в стил Microsoft Flight Simulator)
# Гледаш навън през предното стъкло; долу е Garmin G1000 glass cockpit с живи данни.
# Положението (pitch/roll) се ЗАДЪРЖА, както при истински самолет — командите
# местят хоризонта и той остава, докато не изравниш със SPACE.
#
#   W / ↑   нос нагоре (изкачване)      A / ←   крен наляво
#   S / ↓   нос надолу (спускане)       D / →   крен надясно
#   + / -   газ (скорост)               SPACE   изравняване (level)
#   Q       изход
#
# Пускане:  python3 flightsim.py

import sys, math, time, select

if not sys.stdin.isatty():
    print("Flight sim се нуждае от интерактивен терминал (tty)."); sys.exit(1)

import termios, tty, shutil

RESET = "\033[0m"
def hide(): sys.stdout.write("\033[?25l")
def show(): sys.stdout.write("\033[?25h" + RESET + "\n")

def read_keys():
    keys = []
    while select.select([sys.stdin], [], [], 0)[0]:
        ch = sys.stdin.read(1)
        if ch == "\033":
            if select.select([sys.stdin], [], [], 0.001)[0]:
                if sys.stdin.read(1) == "[":
                    a = sys.stdin.read(1)
                    keys.append({"A":"up","B":"down","C":"right","D":"left"}.get(a,"")); continue
            keys.append("esc")
        else:
            keys.append(ch.lower())
    return keys

class Screen:
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.ch = [[" "]*W for _ in range(H)]
        self.fg = [[None]*W for _ in range(H)]
        self.bg = [[None]*W for _ in range(H)]
    def put(self, x, y, s, fg=None, bg=None):
        if not (0 <= y < self.H): return
        for i, c in enumerate(s):
            xx = x+i
            if 0 <= xx < self.W:
                self.ch[y][xx]=c
                if fg is not None: self.fg[y][xx]=fg
                if bg is not None: self.bg[y][xx]=bg
    def fill(self, x0,y0,w,h,bg,fg=None):
        for y in range(y0,y0+h):
            if 0<=y<self.H:
                for x in range(x0,x0+w):
                    if 0<=x<self.W:
                        self.bg[y][x]=bg
                        if fg is not None: self.fg[y][x]=fg
    def box(self,x0,y0,w,h,fg,bg=None,title=None):
        self.put(x0,y0,"┌"+"─"*(w-2)+"┐",fg,bg)
        for y in range(y0+1,y0+h-1):
            self.put(x0,y,"│",fg,bg); self.put(x0+w-1,y,"│",fg,bg)
        self.put(x0,y0+h-1,"└"+"─"*(w-2)+"┘",fg,bg)
        if title: self.put(x0+2,y0," "+title+" ",fg,bg)
    def render(self):
        out=["\033[H"]
        for y in range(self.H):
            line=[]; pf=pb=None
            for x in range(self.W):
                f,b,c=self.fg[y][x],self.bg[y][x],self.ch[y][x]
                sgr=""
                if f!=pf: sgr+=(f"\033[38;5;{f}m" if f is not None else "\033[39m"); pf=f
                if b!=pb: sgr+=(f"\033[48;5;{b}m" if b is not None else "\033[49m"); pb=b
                line.append(sgr+c)
            out.append("".join(line)+RESET)
            if y<self.H-1: out.append("\n")
        return "".join(out)

SKY=26; GND=94; HORIZ=231; YEL=226; GRN=46; MAG=201; CYAN=51; WHT=231; GREY=240

def draw_attitude(scr, x0, y0, w, h, pitch, roll, clouds=None, t=0):
    """Изкуствен хоризонт: синьо небе горе, кафява земя долу, бяла линия.
       Правилна посока: нос нагоре -> повече небе (хоризонтът слиза)."""
    cx = x0 + w/2.0; cy = y0 + h/2.0
    scale = h/50.0                      # пиксели на градус
    slope = math.tan(math.radians(roll))
    hc = cy + pitch*scale               # нос нагоре (pitch>0) -> хоризонтът надолу
    for x in range(x0, x0+w):
        hrow = int(round(hc + (x-cx)*slope))   # точно един ред хоризонт в колоната
        for y in range(y0, y0+h):
            if y < hrow:
                scr.ch[y][x]=" "; scr.bg[y][x]=SKY; scr.fg[y][x]=None
            elif y > hrow:
                scr.ch[y][x]=" "; scr.bg[y][x]=GND; scr.fg[y][x]=None
            else:
                scr.ch[y][x]="━"; scr.bg[y][x]=GND; scr.fg[y][x]=HORIZ
    # облаци в небето (чисти, бавно се носят)
    if clouds:
        for (cxp, cyp) in clouds:
            xx = x0 + int((cxp - t*0.3) % w)
            yy = y0 + cyp
            hy = hc + (xx-cx)*slope
            if y0<=yy<y0+h and yy < hy-1:
                scr.put(xx, yy, "☁", 255, SKY)

def main():
    fd=sys.stdin.fileno(); old=termios.tcgetattr(fd); tty.setraw(fd); hide()
    pitch=0.0; roll=0.0; hdg=90.0; alt=3000.0; spd=250.0; vsi=0.0
    clouds=[(10,2),(40,1),(70,3),(95,2),(25,4)]
    t=0
    try:
        sys.stdout.write("\033[2J")
        while True:
            W,H=shutil.get_terminal_size((96,32))
            scr=Screen(W,H)
            for k in read_keys():
                if k in ("q","esc"): raise KeyboardInterrupt
                elif k in ("w","up"):    pitch += 2
                elif k in ("s","down"):  pitch -= 2
                elif k in ("a","left"):  roll  -= 3
                elif k in ("d","right"): roll  += 3
                elif k in ("+","="):     spd   += 10
                elif k in ("-","_"):     spd   -= 10
                elif k == " ":           pitch = 0.0; roll = 0.0
            # положението СЕ ЗАДЪРЖА (само малко авто-стабилизиране на крена)
            pitch=max(-25,min(25,pitch))
            roll =max(-45,min(45,roll)); roll*=0.995
            spd  =max(80,min(520,spd))
            hdg  =(hdg+roll*0.08)%360
            vsi  =pitch*spd*0.9
            alt  =max(0,alt+vsi/600.0)
            t+=1

            # ===== НАВЪН ПРЕЗ СТЪКЛОТО =====
            ov=max(7,int(H*0.44))
            draw_attitude(scr,0,0,W,ov,pitch,roll,clouds,t)
            # рамка на кокпита
            for y in range(ov):
                scr.put(0,y,"║",250,234); scr.put(W-1,y,"║",250,234)
            scr.put(0,0,"╔"+"═"*(W-2)+"╗",250,234)
            # гларешийлд (долен ръб на стъклото)
            scr.put(0,ov-1,"╚"+"═"*(W-2)+"╝",250,234)

            # ===== ТАБЛОТО =====
            scr.fill(0,ov,W,H-ov,234,245)

            # ---- Garmin G1000 PFD ----
            gw=min(W-2,86); gh=(H-ov)-1; gx=(W-gw)//2; gy=ov
            scr.fill(gx,gy,gw,gh,16,GRN)
            scr.box(gx,gy,gw,gh,70,16,title="GARMIN G1000  PFD")

            # разположение вътре
            tape_w=8
            ax=gx+2+tape_w+1
            aw=gw-2*(tape_w+3)
            ay=gy+2
            ah=gh-5
            midy=ay+ah//2

            # малък изкуствен хоризонт в центъра
            draw_attitude(scr,ax,ay,aw,ah,pitch,roll)
            acx=ax+aw//2; acy=ay+ah//2
            # жълт символ на самолета (неподвижен в центъра)
            scr.put(acx-5,acy,"⊢──",YEL); scr.put(acx-1,acy,"◆",YEL); scr.put(acx+1,acy,"──⊣",YEL)
            # скала за крен горе: тикове + подвижен показалец
            for a in (-30,-20,-10,0,10,20,30):
                xx=acx+int((a/30.0)*(aw/2-2))
                scr.put(xx,ay,"│" if a else "▽",254,None)
            rp=acx+int((roll/30.0)*(aw/2-2)); rp=max(ax+1,min(ax+aw-2,rp))
            scr.put(rp,ay+1,"▲",MAG)

            # ---- лента IAS (ляво) ----
            tlx=gx+2
            scr.box(tlx,ay,tape_w,ah,244,16,title="IAS")
            for i in range(-(ah//2)+1,(ah//2)):
                v=int(round(spd/10)*10 - i*10); yy=midy+i
                if ay<yy<ay+ah-1 and v>=0 and i!=0:
                    scr.put(tlx+2,yy,f"{v:3d}",248,16)
            scr.fill(tlx+1,midy,tape_w-2,1,250,16)
            scr.put(tlx+1,midy,f"{spd:3.0f}",16,250)
            scr.put(tlx+1,ay+ah,"KT",GRN,16)

            # ---- лента ALT (дясно) ----
            trx=gx+gw-2-tape_w
            scr.box(trx,ay,tape_w,ah,244,16,title="ALT")
            for i in range(-(ah//2)+1,(ah//2)):
                v=int(round(alt/20)*20 - i*20); yy=midy+i
                if ay<yy<ay+ah-1 and i!=0:
                    scr.put(trx+1,yy,f"{v:5d}",248,16)
            scr.fill(trx+1,midy,tape_w-2,1,250,16)
            scr.put(trx+1,midy,f"{alt:5.0f}",16,250)
            scr.put(trx+1,ay+ah,"FT",GRN,16)

            # ---- VSI (вариометър) ----
            scr.put(trx-1,gy+1,f"VSI{vsi:+5.0f}",CYAN,16)

            # ---- курс (HDG) долу ----
            hy=gy+gh-2
            labels={0:"N",90:"E",180:"S",270:"W"}
            parts=[]
            for d in range(-30,31,10):
                hh=int((hdg+d)%360)
                parts.append(labels.get(hh,f"{hh//10:02d}").center(5))
            scr.put(acx-int(len("".join(parts))/2),hy,"".join(parts),248,16)
            scr.put(acx,hy-1,"▼",MAG)
            scr.put(acx-3,hy+1 if hy+1<gy+gh else hy,f"{hdg:03.0f}°",16,MAG)

            # долна подсказка
            scr.put(2,H-1,"W/S нос  A/D крен  +/- газ  SPACE level  Q изход",245,234)

            sys.stdout.write(scr.render()); sys.stdout.flush()
            time.sleep(0.05)
    except KeyboardInterrupt:
        pass
    finally:
        termios.tcsetattr(fd,termios.TCSADRAIN,old); show(); sys.stdout.flush()

if __name__=="__main__":
    main()
