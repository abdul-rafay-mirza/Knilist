#!/usr/bin/env bash
# Installs or updates Knilist on Arch Linux
set -euo pipefail

sudo pacman -S --needed base-devel git

dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
cd "$dir"

base=https://raw.githubusercontent.com/abdul-rafay-mirza/Knilist/HEAD
curl -fsSLO "$base/PKGBUILD"
curl -fsSLO "$base/knilist.install"

makepkg -si

echo
echo "==> Knilist installed successfully!"
echo "    It should now appear in your application launcher."