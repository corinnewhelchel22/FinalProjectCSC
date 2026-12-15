# Spartan Lockdown: how the game runs and how to run it

The operator's guide. The playbook (manual/manual.pdf) is for the player; this is for
whoever sets the box up, starts it, watches it and fixes it. Every command here is on the
Pi, typed into a terminal on the Pi's own keyboard.

## 1. What the pieces are

| Piece | What it is | What the game uses it for |
|---|---|---|
| Raspberry Pi 400 | the white keyboard; the computer is inside it | runs everything |
| 40-pin grey ribbon | from the slot at the back-left of the keyboard into the box | carries every component |
| HDMI screen | the box's own screen, or the 10.1-inch monitor | the maintenance terminal |
| Keypad | 3 x 4, letters printed on the keys, no Q or Z | every answer, the password, initials |
| RGB pushbutton | silver button with a colour ring | Jeopardy buzzer, Morse lamp, Simon lamp |
| Four toggles | metal switches under red covers | the breakers; also the difficulty at boot |
| Five jumper wires | between two headers, labelled A to E top to bottom | the uplinks, the final puzzle |
| 7-segment display | four digits | the wipe countdown |
| Monitor speaker | on the back of the 10.1-inch monitor | all sound, over HDMI |

Nothing in the wiring was changed from the instructor's kit.

## 2. Setting up, in order

1. Ribbon from the box into the slot at the far left of the keyboard's back edge.
2. Screen: the HDMI cable into the micro-HDMI socket next to the USB-C power socket, and
   the screen's own power lead into a USB socket on the keyboard or a phone charger.
3. All five wires inserted. All four toggles down with the covers closed, unless you want
   another difficulty (section 4).
4. Mouse into a USB socket, if you want one. Not needed to play.
5. Last, the USB-C power into the keyboard. Wait about thirty seconds for the desktop.

The screen must be on before the Pi gets power, or there is no HDMI sound. Power the monitor from a wall charger rather than the Pi's USB socket if you can, so it is fully on first; if it must run off the Pi, reboot once after the desktop appears.

## 3. Starting the game

Three ways, pick one:

- **Icon.** Double-click Spartan Lockdown on the desktop. Spartan Lockdown Demo starts the
  short presentation round. If the icons are missing: `bash ~/Desktop/FinalProjectCSC/tools/install_desktop_icon.sh`
- **Autostart.** `bash ~/Desktop/FinalProjectCSC/tools/install_autostart.sh` once, and
  the game launches by itself every time the Pi boots. `tools/remove_autostart.sh` undoes it.
- **Terminal,** from `~/Desktop/FinalProjectCSC/src`:
  - `python3 bomb.py` for a normal round
  - `BOMB_DEBUG=1 python3 bomb.py` prints the answer key first (section 6)
  - `BOMB_DEMO=1 python3 bomb.py` for the presentation round (section 7)

The window goes fullscreen about half a second after it opens. **Escape** quits at any
time and switches the display and the LED off. Alt+F4 also closes it.

## 4. What happens at boot

1. The serial number, the rotor digits, the root hash, the compromised uplinks, the
   Jeopardy clues, the Morse numbers, the Wordle word and the Simon sequence are all drawn
   fresh. No two rounds are the same.
2. The four toggles are read for the difficulty, then their positions are remembered as
   "not flipped". Flipping a breaker later means moving it from where it was at boot.

| Toggles at boot | Mode | Countdown | Strikes | Other |
|---|---|---|---|---|
| 1 and 2 both down | Staff | 5:00 | 4 | the normal game |
| 1 up | Student | 6:00 | 5 | hints cost 15 s, Jeopardy window 40 s |
| 2 up | Sysadmin | 4:00 | 3 | Wordle in 4 guesses, Simon to 6, three Morse numbers |

3. The boot text scrolls (serial number, "RANSOMWARE DETECTED", the alphabet line), then
   the terminal shows the menu and the countdown starts.

## 5. How a round plays, step by step

The terminal shows: header and mode, countdown and strikes, the four breakers and the
rotor digits uncovered so far, a body (menu or challenge), and a footer for messages.

Keypad meanings: 1 to 4 open a challenge from the menu; 0 goes back to the menu; `*` is a
hint and costs time; `#` submits; digits answer.

1. **Menu.** Press 1, 2, 3 or 4.
2. **Challenge 1, Spartan Jeopardy.** A clue and four answers. Press the pushbutton to buzz
   (LED yellow), then the digit. Right +20 s, wrong or timed out −15 s and a new clue.
   Three right clears it.
3. **Challenge 2, Morse relay.** The LED blinks a two-digit number in blue, digits 1 to 9.
   Dot 0.2 s, dash 0.6 s, longer gap between the digits. Type the two digits, `#`. Pressing
   the button replays it for −5 s. Right +20 s, wrong −15 s and a new number. Two right
   clears it (three in Sysadmin).
4. **Challenge 3, Wordle.** Five-letter word as keypad digits, `#`. Marks: `#` right spot,
   `+` wrong spot, `.` not in word. Solved +30 s (+10 more in three guesses or fewer),
   wrong guess −5 s, out of guesses −30 s and a new word.
5. **Challenge 4, Simon.** The LED shows a colour sequence that grows by one each round.
   Repeat it with 1 red, 2 green, 3 blue. Round 5 clears it (+25 s). A wrong colour −10 s
   and back to one colour.
6. **Breakers.** After a challenge is cleared the footer says "Flip breaker N". Flip that
   toggle: "RESTORED", the rotor digit appears on the breakers line. Flipping a breaker
   before its challenge is cleared: "TRIPPED", −45 s, keypad dead until it is flipped back.
7. **Root hash.** With all four breakers restored the menu is replaced by the hash and the
   four rotors. The player decodes it with the playbook's wheel (letter i shifts back by
   rotor + i; rotors by position 1 2 3 4 1 2), finds the keyword in the passphrase table,
   and types the passphrase as keypad digits. Each wrong digit is a strike and clears the
   entry.
8. **Uplinks.** ROOT ACCESS GRANTED. All five wires must be inserted to begin. The serial
   number's three letters A to E name the wires. Rotor 1 even: pull them in alphabetical
   order; odd: reverse. A wrong wire is a strike and −20 s, and nothing counts until it is
   reinserted. Third correct wire: SERVER RECOVERED.
9. **Initials.** Tap a digit to cycle its letters, `#` keeps a letter, `*` erases. Three
   letters save the run to the scoreboard (time left, strikes, mode) and the end screen
   shows the top five and the rank.
10. **Losing.** Countdown at 0:00 or the last strike: DATA WIPED, the summary, the
    scoreboard, Retry and Quit. Retry boots a new, different bomb.

Escalation along the way: every strike shortens the countdown tick and quickens the
heartbeat; under 60 s the terminal turns red and the display blinks; on the last strike
the header shows SUDDEN DEATH. In the menu the button LED idles red, green, blue.

## 6. The answer key (for testing and the demo)

Start with `BOMB_DEBUG=1` and the terminal prints, before the window opens:

```
Mode: STAFF (300 s, 4 strikes)
Serial number: DA133EJ
Wires target: 10011/19 -> pull ['A', 'D', 'E']
Keypad target: 53283/LEAVE/SYSTEM/...
Rotors: [2, 3, 0, 9] -> root hash UCUFKU
```

- `Keypad target` first number = the root password to type.
- `pull [...]` = the three wires; rotor 1 even means that order, odd means reversed.
- `Wordle first word` = the first Wordle word and its keypad digits (later words are random).
- Simon colours are not printed; play them normally.

For the demo, photograph or copy these lines and tape them under the lid.

## 7. The presentation round (demo mode)

`BOMB_DEMO=1`, or the Demo icon. Jeopardy and Morse start cleared with breakers 1 and 2
restored, and the clock is 4:00. One challenge, the cipher and the wires fit in five
minutes. `BOMB_DEMO_SKIP=1,2,3` would skip Wordle too.

Demo running order: Corinne shows the box, flips breaker 1 (rotor digit) and trips
breaker 4 on purpose; Deng plays Wordle and Simon and flips 3 and 4; Taylor decodes a
letter, types the passphrase, pulls one wrong wire on purpose then the three right ones;
all enter initials. The full spoken script is presentation/presentation_script.md.

## 8. Sound

Goes over HDMI to the monitor's speaker. Plug the monitor in before powering the Pi.
Volume is the wheel on the back of the monitor (toward +). Test:
`aplay ~/Desktop/FinalProjectCSC/src/assets/chime.wav`. If `wpctl status` shows only
"Dummy Output" under Sinks, reboot with the monitor connected. Without sound the game runs
exactly the same, silently.

A background loop plays from boot: a slow bass pulse and arpeggio in A minor, 19 seconds,
generated by us. It drops to a murmur under a Jeopardy clue, goes silent during Morse so
the dot and dash tones stand alone, and stops at the end so the win or wipe sting plays on
its own. `BOMB_MUSIC=0` before the start command keeps the effects and drops the music.

## 9. When something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| Screen blank blue | no HDMI signal | HDMI plug into the socket next to USB-C; power-cycle |
| Keypad does nothing | a breaker is tripped | flip the tripped breaker back |
| Toggle flips do nothing | only the red cover moved | flip the metal switch under the cover |
| Game in a small window | old code | `cd ~/Desktop/FinalProjectCSC && git pull` |
| Mode says SYSADMIN or STUDENT unexpectedly | a toggle was up at boot | all toggles down, restart |
| No sound (check shows only Dummy Output) | the Pi booted before the monitor was fully on, so it never saw the speaker | power the monitor from a wall charger, not the Pi's USB; monitor on first, then the Pi; or `sudo reboot` once the screen is up |
| Need to stop a round | | Escape |
| Game crashed | | Retry on the end screen, or restart from the icon |

## 10. Files worth knowing

- `src/bomb.py` the engine; `src/minigames.py` the four challenges; `src/bomb_configs.py`
  every number, clue and word; `src/cipher.py` the cipher.
- `manual/manual.pdf` the playbook; `docs/PI_COMMANDS.md` the copy-and-paste command sheet;
  `docs/kit_test_guide.md` the hardware test; `presentation/` the deck and the script.
- `src/scores.json` the scoreboard; delete it to reset to the three seeded entries.
