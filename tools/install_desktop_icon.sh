#!/bin/bash
#################################
# CSC 102 Defuse the Bomb Project
# Puts two icons on the Pi's desktop: Spartan Lockdown (full game) and Demo (short round)
# Team: Taylor, Deng, Corinne
#################################
# run on the Pi, from anywhere:   bash tools/install_desktop_icon.sh
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"
chmod +x "$HERE/src/start_on_pi.sh"
DESK="$HOME/Desktop"
cat > "$DESK/Spartan Lockdown.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Spartan Lockdown
Comment=Defuse the Bomb, full round
Exec=/bin/bash "$HERE/src/start_on_pi.sh"
Icon=applications-games
Terminal=false
DESKTOP
cat > "$DESK/Spartan Lockdown Demo.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Spartan Lockdown Demo
Comment=Defuse the Bomb, short presentation round
Exec=/bin/bash "$HERE/src/start_on_pi.sh" demo
Icon=applications-games
Terminal=false
DESKTOP
chmod +x "$DESK/Spartan Lockdown.desktop" "$DESK/Spartan Lockdown Demo.desktop"
echo "Two icons added to the desktop. Double-click one to start; the first time the Pi may ask whether to execute it: choose Execute."
