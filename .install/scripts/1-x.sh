#!/usr/bin/env bash

PKGS=(
    'xorg-server'
    'xorg-xinit'
)

for PKG in "${PKGS[@]}"; do
    echo "install: ${PKG}"
    sudo pacman -S "$PKG" --noconfirm --needed
done
