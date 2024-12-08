#!/usr/bin/env bash

PKGS=(
    'fnm-bin'
    'dotter-rs-bin'
    'python-pywal16'
    'python-dmenu'
    'pyenv-virtualenv'
    'tmux-plugin-manager'
    'librewolf-bin'
    'vscodium-bin'
    'spotify'
)

for PKG in "${PKGS[@]}"; do
    echo "install: ${PKG}"
    yay -S "$PKG" --noconfirm --needed
done

echo
echo "done"
echo