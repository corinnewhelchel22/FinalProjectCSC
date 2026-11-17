# Design ideas — Defuse the Bomb

Team: Taylor, Deng, Corinne. Draft 2026-11-12. **Decision (same day): hijacked UT campus server theme — see `design.md` for the build spec.** This file is the brainstorm it came from.

The grade has a competitive component and the instructor's main instruction is that our
bomb must be "sufficiently different" from Gourd's version. Everything below is built on the
hardware we already have (7-seg timer, keypad, 5 jumper wires, RGB pushbutton, 4 toggles,
LCD GUI, USB speaker). Nothing needs new parts.

## Recommended concept: a story-driven chain with escalation

Pick a theme the three of us like (examples: a hijacked UT campus server, a reactor meltdown,
a heist vault, a spaceship airlock). The theme drives the boot text, GUI wording, manual,
sounds and the explode/defuse screens.

Mechanics, in play order:

1. **Toggles — "power routing."** Target is the serial-number digit sum in 4-bit binary
   (already generated in `bomb_configs.py`). Twist: the manual gives a flip *order* keyed on
   the serial's last letter. A flip out of order is a strike. Needs tracking which toggle
   changed, which the part 2 slides already hint at.
2. **Wires — "cut the lines."** The serial letters A–E say which three wires to cut, but the
   manual says the cut *order* depends on the button's LED color. Wrong wire: strike **and**
   the timer speeds up (see escalation).
3. **Button — "color roulette."** The LED cycles R→G→B every 8 s. The manual says which color
   to hold, and the release rule (release when the timer seconds contain digit X) comes from
   the toggles value. Defusing this phase prints the last clue on the LCD.
4. **Keypad — finale.** The code is assembled from clues the player earned: e.g. toggles value
   + index of the first wire cut + the second the button was released on, then run through the
   rotation cipher already in the config. Entering it defuses the bomb.

Each defused phase prints an "intel" line on the LCD, so the player always knows what they
unlocked and the GUI tells a story instead of listing four statuses.

### Escalation (makes the demo tense)
- Timer tick shrinks after each strike: 1.0 s → 0.8 s → 0.6 s. A heartbeat sound follows it.
- Under 60 s the GUI text turns red and the 7-seg blinks.
- Last strike left = "sudden death": timer jumps to min(current, 60 s).

### Difficulty select at boot
During the boot animation, read the toggles once: 0000 = Easy (more strikes, slower timer),
1111 = Hard (fewer strikes, phase order enforced). Nobody else will have this and it is ~15
lines in `bootup()`.

### Hint system
Pressing `*` on the keypad costs 30 s and prints a hint for the current phase. Cheap to build,
makes the event demo friendlier for people who have never seen the manual.

### Scoreboard for the event
A `ScoreBoard` class saves name, time remaining and strikes to a JSON file and shows the top 5
on the conclusion screen. Visitors at the demo event compete for the top spot. Also a clean
example of persistence and a class the write-up can point to.

### Sound and images
`pygame` sounds for: key press, strike, phase defused, bomb defused, explosion, and the
heartbeat. Themed images on the conclusion screen. Triggers live in `bomb.py` where strikes
and defuses are already detected; assets are listed in `bomb_configs.py`.

## Code-quality moves that earn points on their own
- `NumericPhase(PhaseThread)` base for Toggles and Wires (instructor suggested it).
- `Bomb`/`GameState` class replacing the globals in `bomb.py` (strikes, active phases,
  escalation level).
- `SoundManager` class so audio is one line at each trigger.
- `mock_hardware.py`: fake keypad, wires, toggles, button and 7-seg driven from the keyboard
  so we can develop on laptops. The prototype stays in the classroom, so this is the biggest
  time saver we have.
- Header comment, docstrings, constants in CAPS, no magic numbers. The brief lists these
  explicitly.

## Alternatives if the chain feels like too much
- **Quiz toggles.** Multiple-choice questions on the LCD, answered in binary on the toggles.
  (Previous students did this, so it is less unique on its own.)
- **Morse button.** Hold short/long to tap a letter from the serial number.
- **Decoy wire.** One wire does nothing when cut; the manual explains how to spot it.
- **Two-bomb co-op.** Not recommended: needs a second kit.

## Suggested split (3 people, everyone writes Python, everyone demos one feature)
| Person | Owns | Demos |
|---|---|---|
| A | `bomb_phases.py`: NumericPhase, Toggles, Wires, button roulette, mock hardware | the phase chain |
| B | `bomb.py`: GameState, escalation, difficulty select, hint, SoundManager, scoreboard | escalation + scoreboard |
| C | Manual, write-up, presentation, flowcharts, Pi testing sessions, repo hygiene | the manual walk-through |

Draw the phase flowchart together first and keep it in `docs/` so the manual and the code
never drift apart.

## Open questions
- Rubric: not in the repo yet. Add it to `docs/` so we can map features to points.
- This term's real demo and presentation dates (the info sheet is a 2023 revision).
- Is `pygame` installed on the Pi image, and does the USB speaker work in `bomb-test.py`?
