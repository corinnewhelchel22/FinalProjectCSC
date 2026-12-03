#!/bin/bash
#################################
# CSC 102 Defuse the Bomb Project
# Makes the game start by itself when the Pi's desktop comes up
# Team: Taylor, Deng, Corinne
#################################
# run on the Pi, from anywhere:   bash tools/install_autostart.sh
# remove again with:              bash tools/remove_autostart.sh
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$HOME/.config/autostart"
cat > "$HOME/.config/autostart/spartan-lockdown.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Spartan Lockdown
Comment=Defuse the Bomb, CSC 102
Exec=/bin/bash "$HERE/src/start_on_pi.sh"
Terminal=false
X-GNOME-Autostart-enabled=true
DESKTOP
chmod +x "$HERE/src/start_on_pi.sh"
echo "Installed: the game will start on the next login or reboot."
echo "Entry: $HOME/.config/autostart/spartan-lockdown.desktop"
