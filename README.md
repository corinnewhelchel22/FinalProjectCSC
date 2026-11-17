# Defuse the Bomb — CSC 102 Final Project

**Team:** Taylor, Deng, Corinne

A Raspberry Pi "bomb" that players defuse by solving four phases (keypad, jumper
wires, pushbutton, toggle switches) before the 7-segment countdown reaches zero.

## Repository layout

| Folder | What goes here |
|---|---|
| `src/` | All Python source. `bomb.py` is the entry point; `bomb_configs.py` holds constants and wiring; `bomb_phases.py` holds the GUI and phase classes. `bomb-test.py` is the instructor's component test. |
| `manual/` | The player manual: template, instructor's reference manual, font, component images. Final `manual.pdf` goes here. |
| `write-up/` | The ~1 page final write-up. Final `write-up.pdf` goes here. |
| `docs/` | Project info sheet, worksheet, `Bomb_Brainstorming.pdf` (the spec the team shares), `design.md` (same spec in markdown), `ideas.md` (brainstorm). |
| `presentation/` | Slides and speaker notes for the final presentation. |

## Running the bomb

On the Raspberry Pi kit:

```bash
cd src
python3 bomb.py
```

Useful switches at the top of `src/bomb_configs.py` while developing:

| Constant | Default | Set it to |
|---|---|---|
| `DEBUG` | `False` | `True` to print the serial number and every phase target at startup |
| `RPi` | `True` | `False` to run the GUI on a laptop without the kit |
| `ANIMATE` | `True` | `False` to skip the boot animation |
| `SHOW_BUTTONS` | `False` | `True` to get Pause and Quit buttons on the GUI |
| `COUNTDOWN` | `300` | a shorter countdown for quick tests |

## Status

- [x] Timer, Keypad and Button phases (starter code)
- [ ] Wires phase
- [ ] Toggles phase
- [x] Theme and design chosen: "Spartan Lockdown" — four mini-games unlock four breakers, Enigma-style cipher, wires finale (`docs/design.md` v2)
- [ ] Sound and conclusion images
- [ ] Manual PDF
- [ ] Write-up PDF
- [ ] Presentation

## Deliverables

Manual (PDF), write-up (PDF), this repository, and a 5–10 minute presentation with a
live demo. See `docs/project_info.pdf` for the full brief and deadlines.
