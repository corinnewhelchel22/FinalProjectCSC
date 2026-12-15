# Spartan Lockdown: commands for the Pi

Open a terminal on the Pi (the icon in the top bar), then copy one block at a time.
The first block is always the first thing to run in a new terminal.

## Go to the code

```bash
cd ~/Desktop/FinalProjectCSC/src
```

## Get the latest code from GitHub (needs internet)

```bash
cd ~/Desktop/FinalProjectCSC && git pull && cd src
```

## Run the game

Full round, difficulty from the breakers (all down = Staff):

```bash
cd ~/Desktop/FinalProjectCSC/src && python3 bomb.py
```

Full round with the answer key printed first (serial, rotors, root hash, password, wire order):

```bash
cd ~/Desktop/FinalProjectCSC/src && BOMB_DEBUG=1 python3 bomb.py
```

Short presentation round: Jeopardy and Morse start cleared, 4:00 on the clock:

```bash
cd ~/Desktop/FinalProjectCSC/src && BOMB_DEMO=1 BOMB_DEBUG=1 python3 bomb.py
```

Easy practice round, 6:00 and 5 strikes, whatever the breakers say:

```bash
cd ~/Desktop/FinalProjectCSC/src && BOMB_MODE=student BOMB_DEBUG=1 python3 bomb.py
```

To stop a round early: press Escape (display and LED switch off), or Alt+F4, or Ctrl+C in the terminal.

## Test the hardware

The instructor's component test (keys, toggles, wires, button on screen):

```bash
cd ~/Desktop/FinalProjectCSC/src && python3 bomb-test.py
```

Our screen-free check, prints every event for 90 seconds, then a summary:

```bash
cd ~/Desktop/FinalProjectCSC/src && python3 kit_check.py 90
```

Remember: the toggles are the metal switches under the red covers.

## Sound

Sound goes over HDMI to the monitor's own speaker. The monitor must be fully ON before the
Pi boots, or the HDMI audio output does not exist (the check shows only Dummy Output). Power
the monitor from a wall charger if you can; otherwise `sudo reboot` once the desktop is up. Roll the wheel on the back of the monitor
toward + for volume (press it once if rolling only changes brightness). Then play one of
the game's sounds:

```bash
aplay ~/Desktop/FinalProjectCSC/src/assets/chime.wav
```

Silent? Run the one-command check and send a photo of its output:

```bash
bash ~/Desktop/FinalProjectCSC/tools/sound_check.sh
```

It tests the Pi's outputs, system sound, pygame and the volume, and names the fix. Or check the outputs by hand; the HDMI one should be the starred sink. If it only shows
"Dummy Output", reboot with the monitor connected.

```bash
wpctl status
```

## Start the game by itself at boot (demo day)

Turn it on, once:

```bash
bash ~/Desktop/FinalProjectCSC/tools/install_autostart.sh
```

Turn it off again:

```bash
bash ~/Desktop/FinalProjectCSC/tools/remove_autostart.sh
```

## Icons on the desktop (double-click to start)

```bash
bash ~/Desktop/FinalProjectCSC/tools/install_desktop_icon.sh
```

## If something is wrong

The screen is blank: move the small HDMI plug to the Pi's other HDMI socket and power-cycle.
The game opens in a small window: pull the latest code (second block above).
The keypad does nothing: a breaker was flipped before its challenge was cleared; flip it back.
Reboot the Pi properly:

```bash
sudo reboot
```
