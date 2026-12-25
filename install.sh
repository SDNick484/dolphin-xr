#!/bin/sh
# Installs dolphin-xr into ~/.local/bin (no root, nothing else touched):
#
#   curl -fsSL https://raw.githubusercontent.com/SDNick484/dolphin-xr/main/install.sh | sh
#
# Run it again to update. DOLPHIN_XR_DEST changes the directory, DOLPHIN_XR_URL the source.
set -eu

dest="${DOLPHIN_XR_DEST:-$HOME/.local/bin}"
url="${DOLPHIN_XR_URL:-https://raw.githubusercontent.com/SDNick484/dolphin-xr/main/dolphin-xr}"

command -v python3 >/dev/null 2>&1 || { echo "dolphin-xr needs python3, which was not found" >&2; exit 1; }
command -v curl >/dev/null 2>&1 || { echo "this installer needs curl, which was not found" >&2; exit 1; }

mkdir -p "$dest"
tmp=$(mktemp "$dest/.dolphin-xr.XXXXXX")
trap 'rm -f "$tmp"' EXIT

curl -fsSL "$url" -o "$tmp"
# Refuse a truncated or wrong download before it replaces a working copy.
python3 -c 'import ast, sys; ast.parse(open(sys.argv[1], encoding="utf-8").read())' "$tmp" \
    || { echo "the download is not the dolphin-xr script; nothing was installed" >&2; exit 1; }
chmod 755 "$tmp"
mv -f "$tmp" "$dest/dolphin-xr"
trap - EXIT

echo "installed $dest/dolphin-xr"
case ":$PATH:" in
    *":$dest:"*) ;;
    *) echo "note: $dest is not on your PATH; run it as $dest/dolphin-xr" ;;
esac
echo "start a game:            dolphin-xr path/to/game.rvz"
echo "add it to Steam instead: dolphin-xr --steam-shortcut path/to/game.rvz"
