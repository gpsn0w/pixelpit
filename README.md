# PIXELPIT 🎆

ASCII играчки за терминала — като `curl parrot.live`, но цял куп от тях.
Пускаш ги през менюто локално, или ги стриймваш през `curl`.

```
curl pixelpit.example.com          # папагал (по подразбиране)
curl pixelpit.example.com/matrix   # Matrix дъжд
curl pixelpit.example.com/fire     # Doom огън
```

> Замени `pixelpit.example.com` с адреса, където си деплойнал сървъра
> (или `localhost:3000`, ако го пускаш локално).

---

## Цялото PIXELPIT с една команда 🚀

Менюто с **всички** toys (вкл. Pac-Man), без да инсталираш нищо — работи направо от GitHub:

```bash
curl -sL https://raw.githubusercontent.com/gpsn0w/pixelpit/main/play.sh | bash
```

Пуска се от временна папка и я трие на изход — нищо не остава на диска.
Трябват `bash`, `curl`, `tar` и `python3`.

## Менюто (локално)

```bash
./pixelpit.sh
```

Избираш език (БГ/EN) и пускаш която искаш. В менюто има и
интерактивните toys — **Pac-Man** и **Flight Simulator (BETA)** — които
искат клавиатура и не вървят през `curl`.

## Стрийминг през curl

Пусни сървъра:

```bash
node server.js
```

и от друг терминал:

```bash
curl localhost:3000
curl localhost:3000/donut
curl localhost:3000/fire?w=120&h=40      # по избор: размер
```

Сървърът е чист Node (без npm зависимости) и просто пуска реалния toy
като подпроцес, стриймвайки изхода му. На хоста трябват **node, python3, bash**.

### Налични маршрути

| път | какво |
|-----|-------|
| `/` или `/parrot` | Party parrot |
| `/matrix` | Matrix цифров дъжд |
| `/fire` | Doom огън |
| `/fireworks` | Фойерверки |
| `/warp` | Космически warp |
| `/donut` | Въртяща се 3D поничка |
| `/ocean` | Океан с акула, лодки и рибари |
| `/aquarium` | Прост аквариум |
| `/dodo` | Party dodo |
| `/seasons` | Сезони (зима/пролет/лято/есен) |

## Деплой (за да стане `curl твой-домейн`)

За да работи `curl <домейн>`, качи сървъра на хост с публичен адрес.
Най-лесно с Docker:

```bash
docker build -t pixelpit .
docker run -p 3000:3000 pixelpit
```

После насочи домейн/reverse-proxy към порт 3000. Работи на всяка
платформа, която върти Docker (Fly.io, Render, Railway, твой VPS и т.н.).

---

## Toys

| toy | как | curl |
|-----|-----|------|
| Pac-Man | `pacman/pacman.sh` | ✗ (интерактивен) |
| Flight Simulator (BETA) | `flightsim/flightsim.sh` | ✗ (интерактивен) |
| Party parrot | `parrot/parrot.sh` | ✓ |
| Party dodo (BETA) | `dodo/dodo.sh` | ✓ |
| Сезони (BETA) | `dodo/seasons.sh` | ✓ |
| Matrix | `matrix/matrix.sh` | ✓ |
| Doom огън | `fire/fire.sh` | ✓ |
| Фойерверки | `fireworks/fireworks.sh` | ✓ |
| Warp | `warp/warp.sh` | ✓ |
| Океан | `aquarium/ocean.sh` | ✓ |
| Аквариум | `aquarium/aquarium.sh` | ✓ |
| 3D поничка | `donut/donut.sh` | ✓ |

Папагалските кадри са от [hugomd/parrot.live](https://github.com/hugomd/parrot.live).

---

by **[gpsn0w](https://github.com/gpsn0w)** · MIT

Направено с помощта на [Claude Code](https://claude.com/claude-code). 🤖
