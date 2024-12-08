#!/usr/bin/env bash

PKGS=(
    # system

    'ntp'

    # graphical env

    'i3-wm'
    'dmenu'
    'polybar'
    'feh'
    'dunst'
    'unclutter'

    # terminal

    'alacritty'
    'curl'
    'zip'
    'tar'
    'fzf'
    'htop'
    'jq'
    'neofetch'
    'openssh'
    'rsync'
    'unzip'
    'unrar'
    'wget'
    'zsh-completions'
    'zsh-autosuggestions'
    'pulsemixer'
    'ranger'
    'autorandr'
    'starship'
    'eza'
    'bat'
    'tealdeer'
    'tmux'

    # fonts
    'terminus-font'
    'ttf-terminus-nerd'

    # disk

    'udiskie'
    'exfat-utils'
    'filelight'

    # web

    'firefox'
    'thunderbird'

    # dev

    'pyenv'
    'cmake'
    'gcc'
    'glibc'
    'pyenv'
    'mkcert'
    'myrepos'

    # media

    'vlc'
    'scrot'
    'imagemagick'
    'peek'
    'zathura'
    'libreoffice-fresh'

    # social

    'discord'
    'element-desktop'
)

for PKG in "${PKGS[@]}"; do
    echo "install: ${PKG}"
    sudo pacman -S "$PKG" --noconfirm --needed
done

echo
echo "done"
echo