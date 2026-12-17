#!/usr/bin/env bash
# dodo.sh — PARTY DODO  (оригинал)
# По-реалистично додо: закръглена глава с око, кукест клюн, пухкаво тяло,
# опашни пера и дебели крачета. Подскача, намига и тропа. Дискотечни цветове.
# Пускане:  ./dodo.sh         (спри с Ctrl+C)

set -euo pipefail

cleanup() { printf '\e[?25h\e[0m\n'; }
trap cleanup EXIT INT TERM
printf '\e[?25l'

# ярки дискотечни цветове (256-color), които се въртят
COLORS=(196 202 208 226 190 118 46 48 51 45 33 93 171 201 198)

# --- 4 кадъра: намигане + мърдащи опашни пера + тропащи крачета ---
read -r -d '' D0 <<'EOF' || true
          __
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
      (_|_)      (_|_)
EOF
read -r -d '' D1 <<'EOF' || true
          __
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
     (_|_)        (_|_)
EOF
read -r -d '' D2 <<'EOF' || true
          __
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
      (_|_)      (_|_)
EOF
read -r -d '' D3 <<'EOF' || true
          __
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
       (_|_)    (_|_)
EOF

FRAMES=("$D0" "$D1" "$D2" "$D3")

# дискотечни искрици около додото
SPARKLES=('*' '.' '+' 'o' "'" ' ')
rand_sparkle() { echo "${SPARKLES[$RANDOM % ${#SPARKLES[@]}]}"; }

BANNER="~ * ~  P A R T Y   D O D O  ~ * ~"
SUB="flap flap!"

i=0
while :; do
  idx=$(( i % ${#FRAMES[@]} ))
  color=${COLORS[$(( i % ${#COLORS[@]} ))]}
  banner_color=${COLORS[$(( (i+5) % ${#COLORS[@]} ))]}
  sub_color=${COLORS[$(( (i+9) % ${#COLORS[@]} ))]}

  printf '\e[H\e[2J'

  # подскок: на всеки 2-ри кадър слагаме празен ред отгоре
  [ $(( i % 2 )) -eq 0 ] && printf '\n'

  # искрици ред отгоре
  printf '       \e[38;5;%sm%s    %s       %s \e[0m\n' \
    "$banner_color" "$(rand_sparkle)" "$(rand_sparkle)" "$(rand_sparkle)"

  # самото додо
  printf '\e[1;38;5;%sm%s\e[0m\n' "$color" "${FRAMES[$idx]}"

  # мигащ банер с имената + подзаглавие
  printf '  \e[1;38;5;%sm%s\e[0m\n' "$banner_color" "$BANNER"
  printf '           \e[38;5;%sm%s\e[0m\n' "$sub_color" "$SUB"

  i=$(( i + 1 ))
  sleep 0.14
done
