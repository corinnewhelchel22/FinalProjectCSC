#!/bin/bash
#################################
# CSC 102 Defuse the Bomb Project
# One-command sound check for the Pi: says which layer is silent and how to fix it
# Team: Taylor, Deng, Corinne
#################################
# run on the Pi:   bash ~/Desktop/FinalProjectCSC/tools/sound_check.sh
HERE="$(cd "$(dirname "$0")/.." && pwd)"
CHIME="$HERE/src/assets/chime.wav"
echo "=== 1. Audio outputs the Pi knows about (want an HDMI one, starred) ==="
wpctl status 2>/dev/null | sed -n '/Sinks:/,/Sink endpoints/p' | grep -v "Sink endpoints" || echo "wpctl not available"
echo
echo "=== 2. System sound: playing the chime with aplay (listen) ==="
if aplay -q "$CHIME" 2>/tmp/aplay.err; then echo "aplay: played (did you hear it?)"; else echo "aplay FAILED: $(cat /tmp/aplay.err)"; fi
echo
echo "=== 3. pygame, the library the game uses ==="
python3 - "$HERE/src" <<'PYEOF'
import sys, os, time
sys.path.insert(0, sys.argv[1])
os.environ["BOMB_MOCK"] = "1"
try:
    import pygame
    print("pygame:", pygame.version.ver)
except Exception as e:
    print("pygame MISSING:", e)
    print("FIX: sudo apt install -y python3-pygame")
    sys.exit(0)
from sound import SoundManager
s = SoundManager()
print("game sound manager:", s.reason)
if s.available:
    print("playing the chime through pygame (listen)...")
    s.play("chime"); time.sleep(1.2)
    print("if you heard aplay but not this: tell Deng the driver line above")
else:
    print("FIX: read the reason above")
PYEOF
echo
echo "=== 4. Volume ==="
wpctl get-volume @DEFAULT_AUDIO_SINK@ 2>/dev/null || echo "(no default sink)"
echo "If the volume shows 0.00 or MUTED:  wpctl set-volume @DEFAULT_AUDIO_SINK@ 1.0 && wpctl set-mute @DEFAULT_AUDIO_SINK@ 0"
echo "Also roll the wheel on the back of the monitor toward +."
