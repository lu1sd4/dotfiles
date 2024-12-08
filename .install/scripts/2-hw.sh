#!/usr/bin/env bash

PKGS=(
    # graphics
    'mesa'
    # bluetooth
    'bluez'
    'bluez-utils'
    # audio
    'pipewire'
    'pipewire-audio'
    'pipewire-jack'
    'pipewire-alsa'
    'pipewire-pulse'
)

for PKG in "${PKGS[@]}"; do
    echo "install: ${PKG}"
    sudo pacman -S "$PKG" --noconfirm --needed
done