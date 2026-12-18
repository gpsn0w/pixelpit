#!/usr/bin/env bash
# install.sh — пусни ЦЯЛОТО PIXELPIT с една команда (менюто + всички toys):
#
#   curl -sL https://raw.githubusercontent.com/gpsn0w/pixelpit/main/install.sh | bash
#
# Сваля repo-то в ~/.pixelpit и отваря менюто (чете клавишите от терминала).
set -euo pipefail

REPO="gpsn0w/pixelpit"
BRANCH="main"
TARBALL="https://codeload.github.com/${REPO}/tar.gz/refs/heads/${BRANCH}"

# нужни инструменти
for c in curl tar bash; do
  command -v "$c" >/dev/null 2>&1 || { echo "PIXELPIT: липсва '$c' — инсталирай го и опитай пак." >&2; exit 1; }
done
command -v python3 >/dev/null 2>&1 || \
  echo "PIXELPIT: внимание — няма python3, част от toys-овете няма да тръгнат." >&2

DEST="${PIXELPIT_DIR:-$HOME/.pixelpit}"
mkdir -p "$DEST"
echo "PIXELPIT: сваляне в $DEST ..." >&2
curl -fsSL "$TARBALL" | tar xz -C "$DEST" --strip-components=1
chmod +x "$DEST"/*.sh "$DEST"/*/*.sh 2>/dev/null || true

# менюто е интерактивно: четем клавишите от терминала, не от пайпа на curl
if [ -t 0 ]; then
  exec bash "$DEST/pixelpit.sh"
elif [ -e /dev/tty ]; then
  exec bash "$DEST/pixelpit.sh" </dev/tty
else
  echo "PIXELPIT: няма терминал за менюто. Пуснато е в $DEST — стартирай: bash $DEST/pixelpit.sh" >&2
  exit 1
fi
