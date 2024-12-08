#!/usr/bin/env bash

echo "Adding user to video group"

sudo usermod -a -G video lu1sd4

echo "Enabling bluetooth daemon and setting it to auto-start"

sudo sed -i 's|#AutoEnable=false|AutoEnable=true|g' /etc/bluetooth/main.conf
sudo systemctl enable --now bluetooth.service

echo "Enabling pipewire"

systemctl enable --now pipewire.service
systemctl enable --now pipewire-pulse.service

echo "Installing tmux plugins"

exec /usr/share/tmux-plugin-manager/bin/update_plugins
