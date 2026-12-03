#################################
# CSC 102 Defuse the Bomb Project
# Hardware check that needs no screen: run it over SSH or in any terminal
# Team: Taylor, Deng, Corinne
#################################
#
#     python3 kit_check.py            (on the Pi; 60 seconds by default)
#     python3 kit_check.py 120        (run for two minutes)
#
# It prints every keypad tap, toggle flip, wire pull or reinsert, and button
# press as it happens, cycles the button LED red, green, blue, and counts the
# 7-segment display down from 0:30. At the end it lists what it never saw, so
# you know which component to look at. Uses the same phase threads as the
# game, so if this passes, the game's hardware layer passes.

import sys
from time import sleep, monotonic
from bomb_configs import *
from bomb_phases import Timer, Keypad, Toggles, Wires, Button

seconds = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 60
print(f"Spartan Lockdown kit check, {seconds} s. Press keys, flip toggles, pull wires, press the button.")
print(f"Mode read from the breakers at start: {MODE_NAME}")

timer = Timer(component_7seg, 30)
keypad = Keypad(component_keypad)
toggles = Toggles(component_toggles)
wires = Wires(component_wires)
button = Button(component_button_state, component_button_RGB)
toggles.snapshot()
for t in (timer, keypad, toggles, wires, button):
    t.start()

seen = {"keypad": set(), "toggle": set(), "wire": set(), "button": False}
colors = ["R", "G", "B"]
start = monotonic()
next_led = 0.0
led_i = 0
print(f"Toggles at start: {toggles}   wires: {wires}   button: {button}")
try:
    while (monotonic() - start < seconds):
        now = monotonic()
        if (now >= next_led):
            button.set_color(colors[led_i % 3])
            led_i += 1
            next_led = now + 1.0
        key = keypad.get_key()
        while (key is not None):
            seen["keypad"].add(key)
            print(f"  keypad {key}")
            key = keypad.get_key()
        for i in sorted(toggles.flipped() - seen["toggle"]):
            seen["toggle"].add(i)
            print(f"  toggle {i + 1} flipped  (now {toggles})")
        ev = wires.get_event()
        while (ev is not None):
            kind, i = ev
            seen["wire"].add(i)
            print(f"  wire {'ABCDE'[i]} {'pulled' if kind == 'pull' else 'reinserted'}  (now {wires})")
            ev = wires.get_event()
        ev = button.get_event()
        while (ev is not None):
            seen["button"] = True
            print(f"  button {ev[0]}  (LED was {button.color})")
            ev = button.get_event()
        if (timer.expired):
            timer = Timer(component_7seg, 30)
            timer.start()
        sleep(0.05)
except KeyboardInterrupt:
    pass
finally:
    for t in (timer, keypad, toggles, wires, button):
        t._running = False
    button.set_color(None)
    component_7seg.blink_rate = 0
    component_7seg.fill(0)

print()
print("Summary")
print(f"  keypad keys seen: {' '.join(sorted(seen['keypad'])) or 'NONE'}   (expect 0-9 * #)")
print(f"  toggles flipped:  {' '.join(str(i + 1) for i in sorted(seen['toggle'])) or 'NONE'}   (expect 1 2 3 4)")
print(f"  wires touched:    {' '.join('ABCDE'[i] for i in sorted(seen['wire'])) or 'NONE'}   (expect A B C D E)")
print(f"  button pressed:   {'yes' if seen['button'] else 'NO'}")
print("  7-segment: did it count down from 0:30?   LED: did it cycle red, green, blue?")
