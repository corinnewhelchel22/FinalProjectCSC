#!/bin/bash
#################################
# CSC 102 Defuse the Bomb Project
# Stops the game from starting by itself on the Pi
# Team: Taylor, Deng, Corinne
#################################
rm -f "$HOME/.config/autostart/spartan-lockdown.desktop"
echo "Removed. The Pi boots to the plain desktop again."
