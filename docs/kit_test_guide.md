# Running Spartan Lockdown on the real kit

Written 1 Dec 2026 for the first hardware test. Nothing here needs GitHub: the Pi only
needs a copy of the `FinalProjectCSC` folder.

## 1. Get the code onto the Pi

Pick one:

- **USB stick.** Copy the whole `FinalProjectCSC` folder from `~/git` on the Mac onto the
  stick, then onto the Pi's desktop. Eject the stick properly on the Mac first.
- **Same wifi.** On the Pi open a terminal and run `hostname -I` to see its address, then on
  the Mac:

  ```bash
  scp -r ~/git/FinalProjectCSC pi@<pi-address>:~/
  ```

  (The user name is whatever the Pi logs in as; `pi` is the default.)

## 2. Check the Pi has what it needs

In a terminal on the Pi:

```bash
python3 -c "import board, digitalio, adafruit_ht16k33, adafruit_matrixkeypad, tkinter; print('hardware libs ok')"
python3 -c "import pygame; print('pygame ok')"
```

The first line must say ok (the instructor's `bomb-test.py` uses the same libraries, so it
should). If the second one fails, sound is simply off; install it with
`sudo apt install python3-pygame` if you want it.

## 3. Wire and set the kit

- Plug everything in exactly as for the instructor's `bomb-test.py` (same pins; we did not
  change the wiring).
- All five jumper wires inserted.
- Breakers 1 and 2 both down for Staff mode (5:00, 4 strikes). Breaker 1 up = Student
  (6:00, 5 strikes). Breaker 2 up = Sysadmin (4:00, 3 strikes).
- Speakers connected if you want sound.

## 3b. No screen? Check the kit over SSH

If the box screen stays blank, the hardware can still be proven without it. Put the Pi
and the Mac on the same wifi (a phone hotspot is simplest), turn SSH on in the Pi's
Preferences > Raspberry Pi Configuration > Interfaces, then from the Mac:

```bash
ssh pi@<pi-address>
cd ~/FinalProjectCSC/src && python3 kit_check.py 90
```

It prints every keypad tap, toggle flip, wire pull and button press as you do them,
cycles the LED red, green, blue, and counts the 7-segment display down. The summary at
the end names anything it never saw. If this passes, only the screen is left to fix.

## 4. First run: the instructor's component test

```bash
cd ~/FinalProjectCSC/src
python3 bomb-test.py
```

Press keys, flip toggles, pull wires, press the button, and watch the screen. This proves
the wiring before our code is involved. Quit it when done.

The toggles are the small metal switches **under** the red covers. Lifting a cover alone
switches nothing; flip the switch beneath it and the cover's LED lights.

First run, 3 Dec 2026: every component passed. The game opened in a window instead of
fullscreen, fixed the same day. The box's own screen was dead that day; the 10.1-inch
HDMI monitor from the kit works as the terminal with no code change.

## 5. Run the game with the answers printed

```bash
cd ~/FinalProjectCSC/src
BOMB_DEBUG=1 python3 bomb.py
```

The terminal you launched from prints the answer key for this round before the window
opens, for example:

```
Mode: STAFF (300 s, 4 strikes)
Serial number: 3BC016E3U
Wires target: 01101/13 -> pull ['B', 'C', 'E']
Keypad target: 53283/LEAVE/SYSTEM/UAUVGO(rot=2)
Rotors: [6, 0, 3, 2] -> root hash YZXYOR
```

Keep that terminal visible on a second screen or phone photo. The game window goes
fullscreen. To quit a round early, press Ctrl+C in the launching terminal, or set
`SHOW_BUTTONS = True` in `bomb_configs.py` for Pause and Quit buttons.

For the presentation there is a short round: `BOMB_DEMO=1 python3 bomb.py` starts with
Jeopardy and Morse already cleared and a 4:00 clock, so one challenge, the cipher and the
wires fit in five minutes. `bash tools/install_autostart.sh` makes the game start by itself
when the Pi boots; `bash tools/remove_autostart.sh` undoes it.

## 6. Defuse it, step by step

The menu shows the four challenges. Press a number on the keypad to open one, `0` to go
back, `*` for a hint (costs time), `#` to submit.

1. **Challenge 1, Spartan Jeopardy.** Press `1`. A clue and four answers appear and the
   think loop plays. Press the **pushbutton** to buzz in (LED goes yellow), then press the
   answer digit `1`-`4`. Three correct answers clear it. Back in the menu, **flip breaker
   1**. The footer shows rotor 1.
2. **Challenge 2, Morse relay.** Press `2`. The button LED blinks blue: short = dot, long =
   dash, pause between the two digits. Read the digits off the Morse table in the playbook
   (both are 1-9), type them, press `#`. Press the button to replay (costs 5 s). Two correct
   numbers clear it. **Flip breaker 2.**
3. **Challenge 3, Wordle.** Press `3`. Type a five-letter word as keypad digits
   (TAMPA = 82672) and press `#`. `#` right spot, `+` wrong spot, `.` not in the word. Six
   guesses. **Flip breaker 3.** (With BOMB_DEBUG the word is not printed; guess normally.)
4. **Challenge 4, Simon.** Press `4`. Watch the LED colours, repeat them with `1` red,
   `2` green, `3` blue. Five rounds. **Flip breaker 4.**
5. **Root hash.** With all four breakers restored the terminal shows the hash and the four
   rotor digits. Decode it with the alphabet wheel in the playbook (position i shifts back
   by rotor + i), find the keyword in the passphrase table, type the passphrase as digits.
   With BOMB_DEBUG you already know it: the `Keypad target` line (53283 above). A wrong digit
   is a strike.
6. **Uplinks.** ROOT ACCESS GRANTED. The serial letters A-E name the three wires. Rotor 1
   even = alphabetical order, odd = reverse. Pull them one at a time. Wrong wire = strike and
   -20 s, reinsert it and continue. With BOMB_DEBUG the `pull [...]` line gives the order.
7. **SERVER RECOVERED.** Enter three initials on the keypad: tap a digit to cycle its
   letters, `#` keeps a letter, `*` erases. The scoreboard shows your rank. Retry starts a
   new, different bomb.

Things to try on purpose: flip a breaker before clearing its challenge (-45 s and the
keypad ignores you until you flip it back), type a wrong password digit (strike, clock
speeds up, heartbeat), let the clock go under 60 s (red terminal, blinking display), press
`*` for hints.

## 7. What to write down

For every problem, note what you did, what the screen said and what the kit did. Likely
first-run issues and where the fix lives:

| Symptom | Where to look |
|---|---|
| LED colours wrong or inverted | `Button.set_color` in `bomb_phases.py` (the three `not in` lines) |
| A wire reads pulled when inserted | wire order in `component_wires` in `bomb_configs.py` |
| Breakers numbered in the wrong order | pin order in `component_toggles` in `bomb_configs.py` |
| Morse too fast to read | `MORSE_DOT`, `MORSE_DASH`, `MORSE_GAP` in `bomb_configs.py` |
| No sound | pygame missing or speakers; the game runs silently |
| Keypad letters do not match the printed keys | `KEYPAD_LETTERS` in `bomb_configs.py` |
| A clue or answer runs off the screen | shorten it in `JEOPARDY_CLUES` |

Then on the Mac run `python3 -m pytest tests/` after any fix, and commit.
