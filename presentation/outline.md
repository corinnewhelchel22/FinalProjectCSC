# Spartan Lockdown: presentation outline

The slide deck itself lives at https://claude.ai/artifact/2canzJgrTVTuJRSAEqNXa1 (thirteen slides
with speaker notes, dark tech look, kit photos; Share > Export gives PDF or PowerPoint). The exported deck is `Spartan_Lockdown_Presentation.pdf` here, and its source files are in
`slides-source/`. The outline below is the running order.

Team: Taylor, Deng, Corinne. Final exam slot, 5 to 10 minutes, every member speaks.
The brief's parts and their time: unique + team dynamics (2 min), future development (1 min),
lessons learned (1 min), redesign for future students (1 min), demonstration (5 min).

Slides are a prop, not the point. Thirteen slides, big type, one idea each, photos of the real kit. The demo is live on
the kit in demo mode (`bash src/start_on_pi.sh demo`), with the playbook open beside it.

## Running order (speaker order agreed 12 December)

The script's timings add up to 11:55; the brief's limit is 10 minutes. Treat each time as a
ceiling and shave, especially on slides 2 to 7.

| # | Slide | Who | Time |
|---|---|---|---|
| 1 | Cover: Spartan Lockdown, the hijacked UT campus server | Deng | 0:15 |
| 2 | The story: UT-SRV-01 is down | Deng | 0:20 |
| 3 | The ladder: four phases became one | Corinne | 0:40 |
| 4 | Four mini-games, one per breaker | Corinne | 0:30 |
| 5 | Time is the currency | Taylor | 0:25 |
| 6 | A cipher designed after Enigma | Taylor | 0:25 |
| 7 | What is in the box | Deng | 0:20 |
| 8 | How we worked: three lanes, one repo, tests before the kit | Deng | 1:00 |
| 9 | Live demo | Corinne opens; Corinne, Deng, Taylor drive in play order | 5:00 |
| 10 | Future development | Corinne | 1:00 |
| 11 | Lessons learned | Taylor | 1:00 |
| 12 | How we would redesign the project | Taylor | 0:45 |
| 13 | Thank you, questions | Deng | 0:15 |

## Slide content

### 1. Title
Spartan Lockdown. Defuse the Bomb, CSC 102. Team names. One photo of the box with the
terminal lit. Deng: "Ransomware has taken UT-SRV-01. You have five minutes."

### 2. What is different
- The instructor's bomb: four separate phases. Ours: one story, one ladder.
- Four mini-games on the terminal: Spartan Jeopardy (the button is a buzzer), Morse relay
  (the LED blinks a number), Wordle (typed as phone digits), Simon (repeat the LED colours).
- Each cleared game unlocks a breaker; each breaker reveals a rotor digit.
- Four rotor digits drive a stepping cipher we designed after Enigma; the player decodes the
  root hash by hand with the alphabet wheel in our playbook.
- Time is the currency: challenges pay seconds, mistakes cost them, strikes only on the
  physical steps. Escalation: faster clock, red terminal, heartbeat, sudden death.
- Three difficulty modes chosen by the breaker positions at boot. Scoreboard with initials.
Show the README flowchart, nothing else on the slide.

### 3. How we worked
- Three lanes: hardware layer and the kit (Corinne), engine and challenges (Deng),
  playbook, write-up, slides and content (Taylor). One owner per file.
- A mock kit: keyboard keys stand in for the hardware, so all three worked on laptops
  while the one kit stayed in class.
- 24 automated tests, including a scripted full round, run before anything went near the Pi.
- Branches and pull requests into main; GitHub issues for kit bugs.
- One honest sentence about what went wrong and how it was fixed (fill in after the kit run).

### 4. Live demo (5 minutes, in play order)
Start in demo mode before the talk begins so the terminal is on the menu: Jeopardy and
Morse already cleared, 4:00 on the clock. Keep the playbook open at the quick reference.

1. Corinne (1:00): the box. Point at the breakers, the button, the wires, the 7-segment. Flip
   breaker 1 to show a rotor digit appear. Flip breaker 4 early to show the trip and the
   45-second penalty, then flip it back.
2. Deng (2:00): press 3, Wordle. Guess once with a wrong word to show the marks, then the
   right word (the BOMB_DEBUG printout, taped under the lid, lists the first Wordle word and its digits). Flip breaker 3.
   Press 4, Simon: two rounds, then let the audience call the colours for one round. Flip
   breaker 4: the root hash appears.
3. Taylor (1:30): the cipher. Hold up the alphabet wheel page. Decode the first letter out loud
   with the rotor digits on screen, then "the rest is the same" and type the passphrase from
   the table. ROOT ACCESS GRANTED. Pull the three uplinks in order; pull one wrong on
   purpose first to show the strike and the red terminal if the clock is low.
4. All (0:30): SERVER RECOVERED. Enter initials on the keypad, show the scoreboard.
If anything fails: Retry restarts a fresh round in ten seconds. Keep talking while it boots.

### 5. Future development (Corinne)
- A fifth challenge is one new file: the MiniGame base class does the rest.
- A clue editor so an instructor can load trivia from a spreadsheet.
- Scoreboard on a web page over the Pi's wifi; two kits head to head on one clock.
- A printed enclosure, an amplifier for the speaker, recorded narration.
- UT orientation week and open house: an escape-room activity with campus trivia, and the
  same design for other schools with their own clue banks.

### 6. Lessons learned (Taylor)
- Inheritance and polymorphism became real when four games had to share one interface.
- Threads and queues keep the hardware apart from the rules; a state machine keeps the
  rules in one place.
- We met a real race condition (the timer thread checked before it started) and found it by
  reading, not by luck.
- Tests that play the whole round without a kit changed how fast we could work.
- The cipher is modular arithmetic, the serial encodes the wires in binary, the challenges
  are queues, dictionaries and lists in use: the course, applied.

### 7. How we would redesign the project (Taylor)
- Give every team a mock-kit layer from day one so work is not blocked on one box.
- Put the manual template and the rubric in the repo on the first day.
- Let the toggles do more than binary: ours became breakers and a difficulty switch.
- A class leaderboard across all teams' bombs on demo day.
- Replace the bare speaker drivers with a screen that has speakers, since HDMI audio works.

### 8. Thank you
Repo link, the playbook on the table, "come and defuse it".

## Prep checklist for demo day
- [ ] Kit charged, wired, ribbon seated, screen on HDMI 0 (Corinne, that morning)
- [ ] Autostart installed, or start_on_pi.sh demo launched before the talk
- [ ] BOMB_DEBUG printout for that boot taped under the lid (serial, rotors, hash, password, wire order)
- [ ] Playbook printed, quick-reference page on top
- [ ] Slides exported to PDF in presentation/ as a backup
- [ ] Two timed rehearsals done, under 10 minutes both times
