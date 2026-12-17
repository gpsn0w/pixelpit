#!/usr/bin/env bash
# parrot.sh — истинският party parrot (като curl parrot.live), локално.
# Пускане:  ./parrot.sh        (спри с Ctrl+C)

set -euo pipefail

# Папка с кадрите (до самия скрипт)
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FRAMES_DIR="$DIR/parrotframes"

# скрий курсора, върни го + изчисти при изход
cleanup() { printf '\e[?25h\e[0m\n'; }
trap cleanup EXIT INT TERM
printf '\e[?25l'

# ярки цветове (256-color), които се въртят като оригинала
COLORS=(196 202 208 190 118 46 48 51 45 33 171 201)

i=0
while :; do
  frame=$(( i % 10 ))
  color=${COLORS[$(( i % ${#COLORS[@]} ))]}
  printf '\e[H\e[2J'                       # горе-вляво + изчисти
  printf '\e[38;5;%sm' "$color"            # задай цвят
  cat "$FRAMES_DIR/$frame.txt"
  printf '\e[0m'
  i=$(( i + 1 ))
  sleep 0.07
done
