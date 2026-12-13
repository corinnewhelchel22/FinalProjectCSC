# Defuse the Bomb — CSC 102 Final Project

**Team:** Taylor, Deng, Corinne

**Spartan Lockdown.** Ransomware has hijacked the campus server UT-SRV-01 and started a
wipe countdown. Players beat four challenges on the terminal, restore the four breakers
(toggles) to reveal four rotor digits, decode the root hash with the four-rotor cipher,
type the root password on the keypad, then reroute the uplinks (wires) in the right order
before the 7-segment countdown reaches zero. Full rules: `docs/design.md` and
`docs/Bomb_Brainstorming.pdf`.

## Repository layout

| Folder | What goes here |
|---|---|
| `src/` | All Python source (see the table below). `bomb-test.py` is the instructor's component test. |
| `src/assets/` | Sound effects, the background music loop and the two conclusion images, plus the scripts that generate them. |
| `tests/` | pytest suite: cipher, every mini-game, scoreboard, difficulty, and a full round on the mock kit. |
| `manual/` | The player's playbook `manual.pdf` (and its `.docx`), the instructor's template (`.odt` and PDF) and reference manual, the Special Elite font, component images, the alphabet wheel and Morse figures. |
| `write-up/` | The one-page final write-up `write-up.pdf` (and its `.docx`) plus the instructor's template (`.odt` and PDF). |
| `docs/` | `learn_the_game.md` + `.pdf` (the team walkthrough: story, parts, every rule, worked examples, quiz), `game_runbook.md` (how the game runs and how to run it), `PI_COMMANDS.md` (every command for the Pi, copy and paste), project info sheet, the worksheet, the team spec (`Bomb_Brainstorming.pdf`, `Spartan_Lockdown_Design_v2.pdf`, `design.md`), the project map, the kit test guide. Every Word file has a PDF twin so it opens on GitHub. |
| `presentation/` | The slide deck as PDF, its source files, the word-for-word `presentation_script.md`, and the outline with the demo running order. |
| `tools/` | Scripts for the Pi: install or remove the desktop autostart entry. |

### Source files

| File | What it does |
|---|---|
| `bomb.py` | Entry point. The `Bomb` class: game loop, states (menu, challenge, root, wires, initials), time economy, strikes, escalation, sound cues, scoreboard. |
| `bomb_configs.py` | The instructor's hardware setup and serial/keyword generation, then our game settings: difficulty table, time economy, Jeopardy clue bank, Morse table, Wordle words, Simon, hints, asset paths. |
| `bomb_phases.py` | The terminal GUI (`Lcd`) and the phase threads: `Timer` (add/remove time, speed), `Keypad` (key queue), `Toggles` (breakers), `Wires` (uplinks), `Button` (LED + presses). |
| `minigames.py` | `MiniGame` base class and the four challenges: `Jeopardy`, `Morse`, `Wordle`, `Simon`. |
| `cipher.py` | The four-rotor stepping cipher: encrypt, decrypt, worked example for the playbook. |
| `sound.py` | `SoundManager` on pygame; silent if pygame, the speaker or a file is missing. |
| `scoreboard.py` | `ScoreBoard`: `scores.json` next to the code, seeded with three demo entries, top 5. |
| `mock_hardware.py` | Fakes for every component so the game runs on a laptop with the keyboard. |
| `kit_check.py` | Screen-free hardware check for the Pi: prints every keypad, toggle, wire and button event, drives the LED and the 7-segment. Run it over SSH. |

## How a round works

```mermaid
flowchart TD
  Boot["Boot: serial number, rotor digits, breakers read for difficulty, then snapshotted"] --> Menu["Challenge menu (keypad 1-4)"]
  Menu --> J["1 Spartan Jeopardy<br/>buzz with the button, answer 1-4"]
  Menu --> M["2 Morse relay<br/>read the LED, type two digits"]
  Menu --> W["3 Wordle<br/>five letters as keypad digits"]
  Menu --> S["4 Simon<br/>repeat the LED colours"]
  J & M & W & S -->|"cleared: +time"| Flip["Flip that breaker: rotor digit revealed"]
  J & M & W & S -->|"mistake: -time"| Menu
  Flip --> Menu
  Menu -->|"breaker flipped early"| Trip["-45 s, flip it back"] --> Menu
  Flip -->|"all four restored"| Hash["Root hash shown"]
  Hash --> Pwd["Decode with the alphabet wheel, type the passphrase"]
  Pwd -->|"wrong digit"| Strike["strike: clock speeds up"] --> Pwd
  Pwd -->|"correct"| Wires["Reroute the uplinks in order"]
  Wires -->|"wrong wire"| Strike2["strike, -20 s"] --> Wires
  Wires -->|"three isolated"| Win["SERVER RECOVERED: initials, scoreboard"]
  Strike & Strike2 -->|"no strikes left"| Lose["DATA WIPED"]
  Boot -.->|"countdown reaches 0:00"| Lose
```

## Running the bomb

On the Raspberry Pi kit:

```bash
cd src
python3 bomb.py
```

Set the difficulty with the breakers **before** starting: both down = Staff (5:00, 4
strikes), breaker 1 up = Student (6:00, 5 strikes, cheaper hints), breaker 2 up =
Sysadmin (4:00, 3 strikes, Wordle in 4, Simon to 6). The positions are snapshotted at
boot, so "flip a breaker" always means "move it from where it was".

On a laptop, with the mock kit (a "KIT" window turns keyboard presses into hardware events:
digits, `*` and `#` are the keypad, SPACE is the pushbutton, Z X C V are breakers 1-4,
A S D F G pull and reinsert wires A-E):

```bash
cd src
BOMB_MOCK=1 python3 bomb.py
```

Environment switches (all optional):

| Variable | Effect |
|---|---|
| `BOMB_MOCK=1` | laptop mode: mock hardware instead of the Pi pins |
| `BOMB_ANIMATE=0` | skip the boot text |
| `BOMB_DEBUG=1` | print the mode, serial number, rotor digits, root hash, password and wire order at startup |
| `BOMB_MODE=student|staff|sysadmin` | force a difficulty instead of reading the breakers |
| `BOMB_SOUND=0` | no audio (the tests set this) |
| `BOMB_MUSIC=0` | sound effects but no background music |
| `BOMB_DEMO=1` | demo mode for the presentation: challenges 1 and 2 start cleared with their breakers restored, 4:00 countdown; `BOMB_DEMO_SKIP=1,2,3` changes which ones |

Playing: in the menu press 1-4 to open a challenge, `*` for a hint (costs time), `0` to go
back. Escape on the keyboard quits the game at any point. Jeopardy: press the button to buzz in, then the answer digit. Morse: watch the blue
LED, type the two digits (1-9), then `#`; the button replays the code. Wordle: five digits
then `#`. Simon: 1 red, 2 green, 3 blue. After winning, sign the scoreboard with three
initials: tap a digit to cycle its letters, `#` keeps a letter, `*` erases.

### Start by itself on the Pi

For the event the box should be ready as soon as it is powered. On the Pi, once:

```bash
bash tools/install_autostart.sh
```

From the next boot the desktop launches `src/start_on_pi.sh`, which runs the game fullscreen.
`bash tools/remove_autostart.sh` undoes it. For a desktop you double-click instead, `bash tools/install_desktop_icon.sh`
puts two icons on the Pi's desktop, the full game and the demo round. To start the short presentation round by hand:

```bash
bash src/start_on_pi.sh demo
```

Tests (no hardware or GUI needed; the playthrough test plays a whole round on the mock kit):

```bash
python3 -m pytest tests/
```

Regenerating the assets (only needed if you change them):

```bash
cd src/assets && python3 make_sounds.py && python3 make_images.py
```

## Status

- [x] Theme and design: "Spartan Lockdown" (`docs/design.md` v2)
- [x] Mock kit for laptop development
- [x] Phases: timer with add/remove time and speed, keypad queue, breakers, wires, button LED
- [x] Four-rotor cipher with tests
- [x] All four challenges: Spartan Jeopardy, Morse relay, Wordle, Simon
- [x] Breakers and rotor reveal, root password, wires finale
- [x] Escalation (faster clock per strike, red terminal and blinking 7-seg under 60 s, sudden death on the last strike)
- [x] Difficulty select from the breakers at boot
- [x] Sound effects (generated), background music loop, heartbeat, scoreboard with initials entry, conclusion images
- [x] 23 automated tests
- [x] First run on the real kit (3 Dec 2026: every component passes, one fullscreen fix made)
- [x] Playbook PDF (`manual/manual.pdf`, 13 pages, built from `manual/manual.docx`)
- [x] Write-up PDF (`write-up/write-up.pdf`, one page)
- [x] Demo mode and Pi autostart
- [x] Presentation slides (`presentation/Spartan_Lockdown_Presentation.pdf`, 13 slides, source in `presentation/slides-source/`)

## Deliverables

Manual (PDF), write-up (PDF), this repository, and a 5–10 minute presentation with a
live demo. See `docs/project_info.pdf` for the full brief and deadlines.
