#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ -x ./TARO ]; then exec ./TARO "$@"; fi
if [ -x "$HOME/.local/share/TARO/TARO" ]; then exec "$HOME/.local/share/TARO/TARO" "$@"; fi
if [ -x /Applications/TARO.app/Contents/MacOS/TARO ]; then exec /Applications/TARO.app/Contents/MacOS/TARO "$@"; fi
command -v python3 >/dev/null || { echo 'Use o instalador nativo da release ou instale Python 3.10+ pelo gerenciador do seu sistema.' >&2; exit 1; }
VENV="${XDG_DATA_HOME:-$HOME/.local/share}/TARO/venv"
[ -x "$VENV/bin/python" ] || python3 -m venv "$VENV"
"$VENV/bin/python" -m pip install -r app/requirements-opcionais.txt
exec "$VENV/bin/python" app/main.py "$@"
