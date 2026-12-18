#!/usr/bin/env bash
# play.sh — пусни ЦЯЛОТО PIXELPIT с една команда, без да инсталираш нищо:
#
#   curl -sL https://raw.githubusercontent.com/gpsn0w/pixelpit/main/play.sh | bash
#
# Работи от временна папка и я трие на изход — нищо не остава на диска.
set -euo pipefail

REPO="gpsn0w/pixelpit"
BRANCH="main"
TARBALL="https://codeload.github.com/${REPO}/tar.gz/refs/heads/${BRANCH}"

for c in curl tar bash; do
  command -v "$c" >/dev/null 2>&1 || { echo "PIXELPIT: липсва '$c' — инсталирай го и опитай пак." >&2; exit 1; }
done
command -v python3 >/dev/null 2>&1 || \
  echo "PIXELPIT: внимание — няма python3, част от toys-овете няма да тръгнат." >&2

# временна папка, трие се като затвориш менюто
DIR="$(mktemp -d "${TMPDIR:-/tmp}/pixelpit.XXXXXX")"
cleanup() { rm -rf "$DIR"; }
trap cleanup EXIT INT TERM

curl -fsSL "$TARBALL" | tar xz -C "$DIR" --strip-components=1
chmod +x "$DIR"/*.sh "$DIR"/*/*.sh 2>/dev/null || true

# менюто е интерактивно: четем клавишите от терминала, не от пайпа на curl
if [ -t 0 ]; then
  bash "$DIR/pixelpit.sh"
elif [ -e /dev/tty ]; then
  bash "$DIR/pixelpit.sh" </dev/tty
else
  echo "PIXELPIT: няма терминал за менюто (пусни го в истински терминал)." >&2
  exit 1
fi
