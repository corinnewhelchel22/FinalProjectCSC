# Design v2 — "Spartan Lockdown": the hijacked UT campus server

Team: Taylor, Deng, Corinne. v1 2026-11-12, v2 same day after merging the team's original
brainstorm (cipher, Jeopardy music, mini-games, time added/removed, Morse code, NYT games,
Enigma). `ideas.md` is the earlier brainstorm.

## Story

Ransomware has taken over `UT-SRV-01`, the campus server with grades, housing and meal
plans, and started a wipe countdown. The attacker's lock screen taunts you: *"Prove you're a
Spartan. Four challenges. Each one you beat brings a subsystem back online."* You are the
on-call sysadmin at the maintenance terminal (the LCD). The 7-segment display is the wipe
countdown. The manual is the campus IT **Incident Response Playbook** that the second
player reads aloud.

## How a round plays (the team's structure)

```
4 challenges (mini-games on the terminal, answered on the keypad + button)
   └─ each one beaten → flip that breaker (toggle) → terminal reveals one rotor setting
        └─ 4 rotor settings → decode the Enigma-style root hash (cipher)
             └─ type the root password on the keypad
                  └─ final puzzle: reroute the uplinks (pull the right wires in order)
                       └─ SERVER RECOVERED
```

Time is the currency. Beating a challenge **adds** time, mistakes **take** time, and
flipping a breaker before its challenge is beaten takes a lot of time. Strikes still exist
for the physical steps (wrong wire) and explode the bomb at zero, as in the starter code.

## Components and their roles

| Component | Role |
|---|---|
| LCD (terminal) | Shows the active challenge, feedback, revealed rotor settings, hints, scoreboard |
| Keypad | Answers for every challenge, the root password, `*` = hint, `#` = submit |
| Pushbutton + RGB LED | Jeopardy buzzer; Morse transmitter (LED blinks the code); Simon color source |
| Toggles | Four breakers. Flip one only after beating its challenge; reveals a rotor digit |
| Wires | The uplinks. Final physical puzzle |
| 7-segment | Wipe countdown, with time added and removed live |
| Speaker | background loop, Jeopardy think music, Morse beeps, heartbeat, win/lose sounds |

## The four challenges (one per breaker)

All four are available from the start and can be played in any order. The active one is
chosen by pressing its number (1–4) on the keypad from the challenge menu. Each has a
`MiniGame` subclass, a `+time` reward, a `-time` penalty and a hint line.

### 1 — Spartan Jeopardy (breaker 1)
- The terminal shows a UT / computing trivia clue with four answers numbered 1–4. The
  Jeopardy think music plays (30 s loop, which is also the answer window).
- Player must **buzz in** by pressing the pushbutton, then press the answer digit.
  Answering without buzzing is ignored ("you didn't buzz in").
- 3 clues to win. Correct: +20 s. Wrong or timed out: −15 s and a new clue.
- Clue bank lives in `bomb_configs.py` (easy to add more).

### 2 — Morse relay (breaker 2)
- The RGB LED blinks a 2-digit number in Morse (dot = 0.2 s, dash = 0.6 s), the speaker
  beeps along. Both digits are 1–9 (0 is the "back to menu" key). Playbook has the Morse
  table for digits.
- Player types the 2 digits on the keypad and presses `#`. Pressing the button replays the
  code (costs 5 s).
- 2 numbers to win. Correct: +20 s. Wrong: −15 s, new number.
- Stretch: player taps the number *back* on the button instead of typing it.

### 3 — Wordle (breaker 3)  — the "NYT games" idea
- A hidden 5-letter UT word (SPART, MINARET→5-letter list in config). Player types the
  5 **phone-keypad digits** for a guess (playbook has the letter→digit map, same one the
  root password uses) and presses `#`.
- Terminal shows the guess with per-position feedback: `■` right digit right place,
  `□` right digit wrong place, `·` not in word. 6 guesses.
- Solve: +30 s (+10 s bonus if ≤3 guesses). Each wrong guess −5 s. Out of guesses: −30 s,
  new word.

### 4 — Simon (breaker 4)
- The RGB LED flashes a color sequence (R/G/B) that grows by one each round; player repeats
  it on the keypad: 1 = red, 2 = green, 3 = blue.
- Reach length 5 to win: +25 s. A mistake: −10 s and the sequence restarts at length 1.

### Beating a challenge → flipping its breaker
- Terminal: `CHALLENGE 3 CLEARED. Flip breaker 3.`
- Player flips the matching toggle. Terminal reveals that breaker's **rotor setting**
  (a digit 0–9) and the subsystem comes "online" (nice line of story text).
- Flipping any breaker whose challenge is not cleared: **−45 s**, the terminal says
  `BREAKER 2 TRIPPED — challenge not cleared`, and the breaker must be flipped back before
  anything else responds. Flipping the right breaker before being told is the same.
- The game snapshots toggle positions at boot, so a random starting position is fine:
  "flip" means "changed from its boot position".

## Step 5 — Decode the root hash (the Enigma step)
- Once all four breakers are up, the terminal prints the **root hash**: the keyword from
  the starter's `genKeypadCombination()`, but encrypted with a 4-rotor stepping cipher
  instead of a single rotation:
  letter *i* of the keyword is shifted by `rotor[i % 4] + i` (mod 26), where `rotor` is the
  four revealed digits in breaker order.
- The playbook has the alphabet wheel and a worked example. Decoding by hand takes about a
  minute with two people.
- Decoded keyword → playbook lookup table → passphrase (both already in the starter code).
- Player types the passphrase's keypad digits as the **root password**. Wrong digit = strike
  and the entry clears (starter behaviour). Correct → `ROOT ACCESS GRANTED`.

## Step 6 — Reroute the uplinks (wires finale) — the team's "wire orientation" puzzle
- Terminal shows the uplink puzzle: the 5 wires are labelled A–E, and the serial number's
  letters (existing `wires_target`) name the three compromised uplinks.
- Cut order comes from the rotor settings: pull them in ascending order of
  `rotor[0]` parity (even = alphabetical, odd = reverse). The playbook explains it.
- Wrong wire, or right wire out of order: **strike** and −20 s; reinsert to continue.
- All three pulled in order → `UPLINKS REROUTED. SERVER RECOVERED.` Win.

## Time economy (tune during testing)
| Event | Time |
|---|---|
| Start (Staff mode) | 5:00 |
| Challenge cleared | +20 to +30 s |
| Wrong answer | −5 to −15 s |
| Breaker tripped early | −45 s |
| Hint (`*`) | −30 s |
| Wrong wire | strike, −20 s |
| Strikes exhausted or 0:00 | DATA WIPED |

Escalation: each strike shortens the countdown tick by 15 % (floor 0.55 s per second) and
speeds the heartbeat; under 60 s the terminal turns red, the 7-seg blinks and the LED
blinks red; on the last strike the header shows SUDDEN DEATH. In the menu the LED idles
through red, green, blue.

## Difficulty select (read from toggles during boot, before the snapshot)
Set the breakers before starting: both 1 and 2 down = Staff, breaker 1 up = Student,
breaker 2 up = Sysadmin (2 wins if both are up). `BOMB_MODE=` overrides on a laptop.
Student (easy): 6:00, 5 strikes, hints −15 s, Jeopardy window 40 s. Staff (normal): 5:00,
4 strikes, window 30 s. Sysadmin (hard): 4:00, 3 strikes, Wordle 4 guesses, Simon to
length 6, Jeopardy window 20 s, three Morse numbers.

## Scoreboard
On a win: enter three initials on the keypad phone-style (tap a digit to cycle its letters,
`#` keeps a letter, `*` erases), save `{initials, time_left, strikes_left, mode}` to
`scores.json`, show the top 5 and the rank on the win screen. The file is seeded with
three demo entries so the board is never empty.

## Sound and images
A background loop from boot (a 19 s A-minor bass pulse and arpeggio on its own mixer channel:
ducked under a Jeopardy clue, paused during Morse, stopped before the end stings; `BOMB_MUSIC=0`
drops it). Think loop for Jeopardy (an original arpeggio, not the TV tune), buzz-in, Morse dot and
dash beeps, click per keypad press, success chime, breaker "clunk", strike/trip buzzer,
heartbeat (paced by escalation), root access granted, server recovered, data wiped. All
generated by `src/assets/make_sounds.py` (no samples to license). Conclusion images
`recovered.png` and `wiped.png` in UT colours from `make_images.py`; the terminal falls
back to text if an image is missing. Paths in `bomb_configs.py`.

## Terminal layout
```
UT-SRV-01  MAINTENANCE TERMINAL                 mode: STAFF
WIPE IN 04:12                                    strikes: 4
BREAKERS  [1 ■] [2 ■] [3 □] [4 □]     rotors: 7 2 _ _
─────────────────────────────────────────────────────────
CHALLENGE 3 · WORDLE                       guess 2 of 6
  7 7 2 7 8   ■ · □ · ·
  _ _ _ _ _
> hint (*) costs 30 s
```

## Code structure
```
src/
  bomb.py            entry point. Bomb class: game loop, time economy, strikes, escalation,
                     challenge menu, breaker checks, cipher step, wires step, scoreboard
  bomb_configs.py    hardware setup + serial/keyword generation (as shipped) + clue bank,
                     word list, difficulty table, hint text, asset paths
  bomb_phases.py     Lcd, PhaseThread, NumericPhase, Timer (with add/remove time),
                     Toggles (breakers), Wires, Button, Keypad (now a key queue)
  minigames.py       MiniGame base class + Jeopardy, Morse, Wordle, Simon
  cipher.py          four-rotor stepping cipher: encode/decode + a test
  sound.py           SoundManager (pygame), no-op when audio is unavailable
  scoreboard.py      ScoreBoard: load/save JSON, top-N
  mock_hardware.py   keyboard-driven fakes so bomb.py runs on a laptop with RPi = False
  assets/            sounds + images
```
`MiniGame` is the object-oriented showcase for the write-up: one base class
(`start()`, `handle_key()`, `handle_button()`, `tick()`, `is_won`, `reward`, `hint`), four
subclasses, and the Bomb class never needs to know which game is running.

## Flow
```mermaid
flowchart TD
  Boot[Boot + difficulty from toggles + snapshot toggles] --> Menu[Challenge menu]
  Menu --> J[1 Jeopardy] & M[2 Morse] & W[3 Wordle] & S[4 Simon]
  J & M & W & S -->|cleared, +time| Flip[Flip that breaker → rotor digit]
  J & M & W & S -->|mistake, −time| Menu
  Flip --> Menu
  Menu -->|breaker flipped early| Trip[−45 s, flip it back] --> Menu
  Flip -->|4 rotors known| Hash[Root hash shown]
  Hash --> Pwd[Decode + type root password]
  Pwd -->|wrong digit| Strike1[Strike] --> Pwd
  Pwd -->|correct| Wires[Reroute uplinks]
  Wires -->|wrong wire| Strike2[Strike, −20 s] --> Wires
  Wires -->|3 pulled in order| Win[SERVER RECOVERED + scoreboard]
  Strike1 & Strike2 -->|strikes = 0| Lose[DATA WIPED]
  Boot -.->|countdown 0 at any time| Lose
```

## Build order (minimum viable first)
1. `mock_hardware.py`, Timer add/remove time, Keypad as a key queue, Toggles snapshot.
2. `MiniGame` base + **Wordle** and **Simon** (no audio needed). Breaker flip + rotor reveal.
3. `cipher.py` + root password step. Wires finale. → *at this point the bomb is winnable.*
4. Jeopardy (needs music) and Morse (needs LED timing + beeps).
5. Escalation, difficulty, hints, scoreboard, images.
6. Playbook (manual) written alongside step 2 onward; write-up and slides last.

If time runs short, ship with two challenges and two rotors; the structure still works.

## Hardware check against the kit photos (17 Nov)

Everything in this spec runs on what the kit contains: four covered toggles, a 3x4 phone-style
keypad, one RGB-ring pushbutton, five jumper wires between two headers, a 4-digit 7-segment
display, a 7-inch touchscreen on the Pi, and two small speaker drivers. Three adjustments:

- **Wires are labelled by position, not colour.** The kit's jumpers are grey, white, blue and
  black, not the red/green/yellow/blue/black of the instructor's diagram. The playbook labels
  the five header slots A to E top to bottom and the player pulls a wire from its slot.
- **Wordle words must avoid Q and Z.** The keypad prints ABC DEF GHI JKL MNO PRS TUV WXY, with
  no letters on 1 and 0, which matches the starter's digit map. Q and Z cannot be typed.
- **Sound is a bonus layer, not a dependency.** The speakers are bare drivers with 2-pin leads,
  not USB, and audio has not been tested. Every mechanic works silent: Jeopardy shows its 30 s
  window as a shrinking bar on the terminal, Morse is read from the LED alone, the heartbeat
  becomes a blinking 7-segment display. `SoundManager` stays a no-op until audio is confirmed.

## Questions for the instructor
- ~~Confirm this term's demo and presentation dates.~~ Confirmed 17 Nov: first week of December.
- Is `pygame` on the Pi image, and does the USB speaker play in `bomb-test.py`?
- OK to withhold the keyword/key from the boot text (changes `boot_text` in the config)?
- Does a 4-rotor stepping cipher count as "cipher" or do they want the plain rotation kept
  as an option in Student mode?
