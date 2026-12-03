#!/bin/bash
#################################
# CSC 102 Defuse the Bomb Project
# Starts Spartan Lockdown on the Pi (used by the desktop autostart entry)
# Team: Taylor, Deng, Corinne
#################################
# Set BOMB_DEMO=1 in the environment, or pass "demo" as the first argument,
# for the short presentation round.
cd "$(dirname "$0")"
if [ "$1" = "demo" ]; then
    export BOMB_DEMO=1
fi
# give the desktop a moment to finish starting before the fullscreen window opens
sleep 3
exec python3 bomb.py
