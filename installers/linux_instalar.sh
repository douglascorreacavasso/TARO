#!/bin/sh
# Este cabeçalho é concatenado ao tar.gz de release pelo build, não é executável isoladamente.
set -eu
base="${XDG_DATA_HOME:-$HOME/.local/share}/TARO"
mkdir -p "$base" "$HOME/.local/bin" "${XDG_DATA_HOME:-$HOME/.local/share}/applications"
line=$(awk '/^__TARO_PAYLOAD__$/{print NR+1;exit}' "$0")
tmp=$(mktemp -d);trap 'rm -rf "$tmp"' EXIT HUP INT TERM
tail -n +"$line" "$0" | tar -xz -C "$tmp"
test -x "$tmp/TARO"
install -m 755 "$tmp/TARO" "$base/TARO.novo"
mv -f "$base/TARO.novo" "$base/TARO"
ln -sfn "$base/TARO" "$HOME/.local/bin/taro"
install -m 644 "$tmp/icone.svg" "$base/icone.svg"
cat > "${XDG_DATA_HOME:-$HOME/.local/share}/applications/taro.desktop" <<DESKTOP
[Desktop Entry]
Name=TARÔ
Exec=$base/TARO
Icon=$base/icone.svg
Type=Application
Terminal=false
Categories=Education;
Actions=Celular;
[Desktop Action Celular]
Name=Conectar celular
Exec=$base/TARO --celular
DESKTOP
printf '%s\n' 'TARÔ instalado. Dados pessoais ficam separados em ~/.tarot. Use o menu de aplicativos.'
exit 0
__TARO_PAYLOAD__
