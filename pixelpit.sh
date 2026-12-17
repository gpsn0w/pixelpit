#!/usr/bin/env bash
# pixelpit.sh — PIXELPIT  меню-стартер за всички терминални играчки
# Пускане:  ~/Desktop/terminal-toys/pixelpit.sh
#   Първо избираш език, после играчка с цифра. Ctrl+C -> обратно в менюто.

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Ctrl+C да НЕ убива менюто (само текущата играчка)
trap ' ' INT

# цветове
C=$'\e[38;5;'; R=$'\e[0m'; B=$'\e[1m'
G="${C}46m"; CY="${C}51m"; YE="${C}226m"; MG="${C}201m"; GY="${C}244m"

cls() { printf "\033[2J\033[3J\033[H"; }

# пътищата към играчките
PATHS=(
  "pacman/pacman.sh"
  "flightsim/flightsim.sh"
  "parrot/parrot.sh"
  "dodo/dodo.sh"
  "dodo/seasons.sh"
  "matrix/matrix.sh"
  "fire/fire.sh"
  "fireworks/fireworks.sh"
  "warp/warp.sh"
  "aquarium/ocean.sh"
  "aquarium/aquarium.sh"
  "donut/donut.sh"
)

# етикети на български
LBL_BG=(
  "Pac-Man  (игра — стрелки/WASD)"
  "Flight Simulator  (BETA — кокпит + Garmin G1000)"
  "Папагал  (като curl parrot.live)"
  "Dodo Party  (BETA — танцуващо додо)"
  "Сезони  (BETA — додо + кучета, клавиши 1-4)"
  "Matrix  (цифров дъжд, тъмнозелено)"
  "Огън  (Doom fire)"
  "Фойерверки"
  "Космически warp  (хиперскок)"
  "Океан  (риби, акула, корабчета, рибари)"
  "Аквариум  (простичкият)"
  "3D поничка  (като curl ascii.live/donut)"
)

# етикети на английски
LBL_EN=(
  "Pac-Man  (game — arrows/WASD)"
  "Flight Simulator  (BETA — cockpit + Garmin G1000)"
  "Parrot  (like curl parrot.live)"
  "Dodo Party  (BETA — dancing dodo)"
  "Seasons  (BETA — dodo + dogs, keys 1-4)"
  "Matrix  (digital rain, dark green)"
  "Fire  (Doom fire)"
  "Fireworks"
  "Space warp  (hyperspace)"
  "Ocean  (fish, shark, boats, anglers)"
  "Aquarium  (the simple one)"
  "3D donut  (like curl ascii.live/donut)"
)

# --- избор на език ---
choose_lang() {
  while true; do
    cls
    echo
    echo "   ${B}${G}╔══════════════════════════════════════════════╗${R}"
    echo "   ${B}${G}║${R}               ${B}${CY}P I X E L P I T${R}                ${B}${G}║${R}"
    echo "   ${B}${G}╚══════════════════════════════════════════════╝${R}"
    echo "                   ${GY}by  Gabo  &  Claude${R}"
    echo
    echo "     ${B}${CY}Избери език  /  Choose language${R}"
    echo
    echo "     ${B}${YE}1${R}  Български"
    echo "     ${B}${YE}2${R}  English"
    echo
    printf "   ${GY}> ${R}"
    read -r l
    case "$l" in
      1) LANG_SEL=bg; return ;;
      2) LANG_SEL=en; return ;;
      q|Q) cls; exit 0 ;;
    esac
  done
}

menu() {
  cls
  echo
  echo "   ${B}${G}╔══════════════════════════════════════════════╗${R}"
  echo "   ${B}${G}║${R}               ${B}${CY}P I X E L P I T${R}                ${B}${G}║${R}"
  echo "   ${B}${G}╚══════════════════════════════════════════════╝${R}"
  echo "                   ${GY}by  Gabo  &  Claude${R}"
  echo
  local i=1 label
  for i in "${!PATHS[@]}"; do
    if [[ "$LANG_SEL" == "en" ]]; then label="${LBL_EN[$i]}"; else label="${LBL_BG[$i]}"; fi
    printf "     ${B}${YE}%d${R}  %s\n" "$((i+1))" "$label"
  done
  echo
  if [[ "$LANG_SEL" == "en" ]]; then
    echo "     ${B}${MG}l${R}  Language       ${B}${MG}q${R}  Quit"
    echo
    printf "   ${GY}Choose (1-%d, l, q): ${R}" "${#PATHS[@]}"
  else
    echo "     ${B}${MG}l${R}  Език           ${B}${MG}q${R}  Изход"
    echo
    printf "   ${GY}Избери (1-%d, l, q): ${R}" "${#PATHS[@]}"
  fi
}

choose_lang
while true; do
  menu
  read -r choice
  [[ -z "$choice" ]] && continue
  case "$choice" in
    q|Q|exit|quit) cls; [[ "$LANG_SEL" == "en" ]] && echo "Bye!" || echo "Чао!"; exit 0 ;;
    l|L) choose_lang; continue ;;
    *[!0-9]*) continue ;;
  esac
  idx=$((choice-1))
  if (( idx < 0 || idx >= ${#PATHS[@]} )); then
    continue
  fi
  cls
  bash "$DIR/${PATHS[$idx]}"
  if [[ "$LANG_SEL" == "en" ]]; then
    printf "\n   ${GY}↩  Press Enter for the menu...${R}"
  else
    printf "\n   ${GY}↩  Натисни Enter за менюто...${R}"
  fi
  read -r _
done
