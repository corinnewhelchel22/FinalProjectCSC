# Spartan Lockdown: learn the game

*A walkthrough for the team. Read it in order; each section is one idea. The questions at the
end are for checking each other. Everything here matches the code and the playbook as of
12 December 2026.*

## 1. The story in one sentence

![The whole kit: Pi 400 keyboard, ribbon, box, HDMI monitor](../presentation/slides-source/photos/setup.jpg){width=80%}

Ransomware has taken over **UT-SRV-01**, the campus server behind the grades database, the
housing portal, the meal plan and the wifi. It has done four things: **tripped the power
breakers, cut the network uplinks, revoked root access, and scheduled a wipe.** You are the only
Spartan in the server room, and you have five minutes.

The whole game is one sentence: **four challenges unlock four breakers, the breakers unlock the
root password, the password unlocks the wires.** If you can say that, you have the spine.

What those four words mean on a real server:

| The malware… | Meaning | On our box |
|---|---|---|
| tripped the breakers | cut the electricity to parts of the server, like a fuse box | the four toggles |
| cut the uplinks | unplugged the cables that join the server to the network | the five wires |
| revoked root access | changed the administrator password, locking the owners out | the keypad |
| scheduled a wipe | set a timer that erases the disk at zero | the 7-segment display |

## 2. The box: what each part is

![The box: keypad, pushbutton, four breakers, 7-segment display, wire headers](../presentation/slides-source/photos/box_closeup.jpg){width=70%}

| Part | What it is in the story | What the player does with it |
|---|---|---|
| Four toggles, under red covers | the power breakers | flip one after clearing its challenge; also set the difficulty at boot |
| Five jumper wires, A to E | the network uplinks | pull three, in order, at the very end |
| 3 x 4 keypad | the root login | every answer, the password, the initials |
| Pushbutton with a colour ring | buzzer and signal lamp | buzz in Jeopardy; read Morse and Simon from its light |
| 7-segment display | the countdown to the wipe | watch it |
| Screen | the server's maintenance terminal | read everything |

Nothing in the instructor's wiring was changed. The parts mean something different; they are
plugged in exactly as given. The Pi 400 is the white keyboard; the computer is inside it, and the
grey ribbon carries every component into it.

**One trap:** the toggles are the metal switches *under* the red covers. Lifting a cover does
nothing. The switch has to move.

## 3. The ladder: a round in five steps

1. **Clear a challenge.** Four mini-games on the terminal. Winning one adds time.
2. **Flip its breaker.** Each challenge owns the toggle with its number. Flip it after clearing
   and the terminal reveals one **rotor digit**. Flip it early and you lose 45 seconds and the
   keypad is dead until you flip it back.
3. **Decode the root hash.** With all four breakers restored, the terminal shows a scrambled
   six-letter word and the four rotor digits. Decode it by hand with the wheel in the playbook.
4. **Type the root password.** Look the decoded keyword up in the passphrase table and type the
   passphrase as keypad digits. Every wrong digit is a strike.
5. **Reroute the uplinks.** Pull three wires in the right order. A wrong wire is a strike.
   Third correct wire: **SERVER RECOVERED**.

You cannot skip a step. That is what makes it a story instead of four separate puzzles.

## 4. The terminal and the keypad

The terminal shows, top to bottom: the header with the mode; the countdown and strikes left;
the four breakers with the rotor digits uncovered so far; the body (the menu or the active
challenge); and a footer with messages and hints.

| Key | Meaning |
|---|---|
| 1 to 4 | in the menu: open that challenge; inside a challenge: an answer |
| 0 | back to the menu, your progress in the challenge is kept |
| `*` | a hint for where you are; costs 30 s (15 s in Student mode) |
| `#` | submit: a Wordle guess, a Morse number, a password, a scoreboard letter |
| 5 to 9 | digits for Wordle, Morse and the password |

Words are typed as phone digits using the letters printed on the keys, one press per letter.
There is no Q and no Z on the keypad and no word in the game needs them.

| Key | Letters | Key | Letters | Key | Letters |
|---|---|---|---|---|---|
| 2 | ABC | 5 | JKL | 8 | TUV |
| 3 | DEF | 6 | MNO | 9 | WXY |
| 4 | GHI | 7 | PRS | | |

Example: LEAVE is 5 3 2 8 3.

## 5. Time is the currency

Challenges pay time. Mistakes inside them cost time. Strikes are kept for the two physical steps
at the end.

| Event | Effect |
|---|---|
| Challenge cleared | +20 to +40 s |
| Wrong answer inside a challenge | −5 to −15 s |
| Hint | −30 s (−15 s in Student) |
| Breaker flipped before its challenge is cleared | −45 s and the keypad is dead until it is flipped back |
| Wrong root password digit | 1 strike, the entry is cleared |
| Wrong wire | 1 strike and −20 s |
| Each strike | the countdown ticks faster and a heartbeat starts |
| Under 60 s | the terminal turns red and the display blinks |
| Last strike | SUDDEN DEATH in the header |

Countdown at 0:00, or the last strike spent: **DATA WIPED**.

## 6. Difficulty is set by the breakers at boot

Set the toggles before power. Their positions at boot become "not flipped" for the whole round.

| Toggles at boot | Mode | Countdown | Strikes | What else changes |
|---|---|---|---|---|
| 1 and 2 both down | Staff | 5:00 | 4 | the normal game |
| 1 up | Student | 6:00 | 5 | hints 15 s, Jeopardy window 40 s |
| 2 up | Sysadmin | 4:00 | 3 | Wordle in 4 guesses, Simon to 6, Jeopardy window 20 s, three Morse numbers |

Every boot is a different bomb: serial number, rotor digits, hash, uplinks, clues, Morse
numbers, Wordle word and Simon sequence are all drawn fresh.

## 7. The breakers

![One breaker: the metal switch sits under the red cover](../manual/images/toggle.png){width=30%}

Numbered 1 to 4, left to right. Breaker 1 belongs to Jeopardy, 2 to Morse, 3 to Wordle, 4 to
Simon. The terminal tells you which to flip: after a win the footer says **CHALLENGE N CLEARED.
Flip breaker N.** Flip it and the footer says **RESTORED** and the rotor digit appears on the
breakers line for the rest of the round. Flip one early and it says **TRIPPED**, 45 seconds go,
and nothing on the keypad works until you flip it back.

## 8. The four challenges

Each uses a different part of the box and a different skill. All four pay time and cost time;
none of them gives strikes.

### Challenge 1: Spartan Jeopardy (breaker 1)

A clue, mostly about UT, with four numbered answers and a timer. The pushbutton is the buzzer.

1. Press the pushbutton. The ring turns yellow and the think music stops.
2. Press the answer digit, 1 to 4. A digit without a buzz does nothing.
3. Three right answers clear it.

Right +20 s. Wrong or timed out −15 s and a new clue. The window is 30 s in Staff mode.

### Challenge 2: Morse relay (breaker 2)

![The Morse table for digits](../manual/images/morse.png){width=60%}

The ring blinks **blue** in Morse: a 0.2 s flash is a dot, a 0.6 s flash is a dash, and there is
a longer dark gap between the two digits. It sends a **two-digit number, digits 1 to 9**. Type
the two digits and press `#`. The pushbutton replays it for −5 s.

The reading trick: **every digit is exactly five flashes.** Count five, the digit is done. Then
notice where it switches: shorts first, the digit is the number of shorts (short short short long
long is 3); longs first, the digit is five plus the number of longs (long long short short short
is 7).

Right +20 s. Wrong −15 s, the terminal shows the number it meant, a new number. Two right clear
it (three in Sysadmin). There is never a 0, because 0 on the keypad means back to the menu.

### Challenge 3: Wordle (breaker 3)

Guess a five-letter word, typed as phone digits, then `#`. The terminal marks each letter:
`#` right letter in the right spot, `+` right letter in the wrong spot, `.` not in the word.
Six guesses (four in Sysadmin).

Solved +30 s, and +10 more if solved in three guesses or fewer. Each wrong guess −5 s. Out of
guesses −30 s and a new word.

### Challenge 4: Simon (breaker 4)

The ring flashes a sequence of colours, then you repeat it on the keypad: **1 red, 2 green, 3
blue.** Each round adds one colour. Reach five (six in Sysadmin) and it clears, +25 s. A wrong
colour −10 s and the sequence restarts from one colour.

## 9. The root hash: decoding the password

![The alphabet wheel from the playbook: letters on the outer ring, numbers on the inner](../manual/images/wheel.png){width=55%}

With all four breakers restored the menu is replaced by the **ROOT HASH**, six letters, and the
four rotor digits. The hash is a keyword where each letter was shifted forward by **a rotor digit
plus the letter's position**. Because the position is added, the same letter scrambles
differently each time; that is what makes it a stepping cipher rather than a Caesar shift.

To decode one letter:

1. Number the hash letters from 0 to 5.
2. Pick the rotor for that position: positions 0 and 4 use rotor 1, positions 1 and 5 use rotor
   2, position 2 uses rotor 3, position 3 uses rotor 4. (Rotors by position: 1 2 3 4 1 2.)
3. Shift = rotor digit + position.
4. On the wheel, read the hash letter's number, subtract the shift, add 26 if negative, read the
   letter at that number.

Worked example from the playbook. Hash **YZXYOR**, rotors **6 0 3 2**:

| Pos | Hash | Number | Rotor | Shift | Number − shift | Letter |
|---|---|---|---|---|---|---|
| 0 | Y | 24 | 1 = 6 | 6 | 18 | S |
| 1 | Z | 25 | 2 = 0 | 1 | 24 | Y |
| 2 | X | 23 | 3 = 3 | 5 | 18 | S |
| 3 | Y | 24 | 4 = 2 | 5 | 19 | T |
| 4 | O | 14 | 1 = 6 | 10 | 4 | E |
| 5 | R | 17 | 2 = 0 | 5 | 12 | M |

The keyword is **SYSTEM**. Look it up in the table: its passphrase is **LEAVE**. Type 5 3 2 8 3.
**ROOT ACCESS GRANTED.** Each wrong digit is a strike and clears what you typed.

| Keyword | Passphrase | Keyword | Passphrase |
|---|---|---|---|
| BANDIT | RIVER | MIGHTY | ALOOF |
| BUCKLE | FADED | NATURE | CARVE |
| CANOPY | FOXES | REBORN | CLIMB |
| DEBATE | THROW | RECALL | FEIGN |
| FIERCE | TRICK | SYSTEM | LEAVE |
| GIFTED | CYCLE | TAKING | SPINY |
| IMPACT | STOLE | WIDELY | BOUND |
| LONELY | TOADY | ZAGGED | YACHT |

In the demo, Taylor decodes the first letter out loud and reads the rest from the answer key.

## 10. The uplinks: the finale

![The five wires, labelled A to E](../manual/images/wires.png){width=50%}

1. All five wires must be inserted before the reroute begins.
2. The **serial number** (on the boot text and the terminal) contains exactly three letters from
   A to E. Those are the compromised uplinks.
3. **Rotor 1 decides the order.** Even: pull them A-to-E order. Odd: reverse. The terminal
   repeats rotor 1 and says even or odd.
4. Pull one wire at a time. Right: "Uplink X isolated". Wrong: a strike and −20 s, and nothing
   counts until you reinsert it.

Example: serial 3BC016E3U names B, C and E. Rotor 1 is 6, even, so pull B, then C, then E.
With rotor 1 = 7 it would be E, C, B. Third correct wire: **UPLINKS REROUTED. SERVER
RECOVERED.**

## 11. The end of the round

**Won:** the countdown stops. Enter three initials on the keypad, phone-style: tap a digit to
cycle its letters, `#` keeps a letter, `*` erases. The scoreboard ranks runs by time left, then by
strikes left, and shows the top five with your rank.

**Lost:** DATA WIPED, the round's summary, the scoreboard. **Retry** boots a new, different bomb.
Escape quits at any time.

## 12. Running it on the day

- Monitor plugged in **before** the Pi gets power, or there is no HDMI sound.
- Double-click **Spartan Lockdown** on the Pi's desktop. **Spartan Lockdown Demo** starts the
  short presentation round: Jeopardy and Morse already cleared, breakers 1 and 2 restored,
  4:00 on the clock, so one challenge, the cipher and the wires fit in five minutes.
- The answer key for a boot comes from starting in a terminal with `BOMB_DEBUG=1`; it prints
  the password, the hash, the rotors and the wire order before the window opens. Tape it under
  the lid for the demo.
- Sound and music are a bonus layer. The game is identical without them.

## 13. What is different from the standard bomb (for questions)

- One story with stakes instead of four unrelated puzzles; every part plays a role.
- The parts depend on each other: challenges unlock breakers, breakers unlock the password, the
  password unlocks the wires.
- A stepping cipher designed after Enigma instead of a Caesar shift, keyed by digits the player
  earns.
- Difficulty chosen by the hardware at boot.
- Time as the currency, strikes only at the end, escalation that speeds the clock.
- A scoreboard with initials, a demo mode, 25 automated tests, and a mock kit so the game runs
  on a laptop with keyboard keys standing in for the hardware.

## 14. Check each other

1. Say the game in one sentence.
2. What are the toggles, the wires, the keypad and the display in the story?
3. Which breaker does Wordle own, and what happens if you flip it before clearing Wordle?
4. In Morse, you see short short long long long. What digit is that?
5. Why is there never a 0 in a Morse number?
6. Where do strikes come from, and what does each strike do to the clock?
7. Toggle 2 is up when the Pi boots. What mode is that, and how long is the countdown?
8. Hash letter at position 4, rotors 6 0 3 2: which rotor applies and what is the shift?
9. The serial is 3BC016E3U and rotor 1 is 7. Which wires, in what order?
10. How do you type LEAVE on the keypad?
11. What must be plugged in before the Pi gets power, and why?
12. Name three things that make this bomb different from the standard one.

Answers: (1) four challenges unlock four breakers, the breakers unlock the password, the
password unlocks the wires. (2) breakers, uplinks, root login, wipe countdown. (3) breaker 3;
TRIPPED, −45 s, keypad dead until flipped back. (4) 2. (5) 0 on the keypad means back to the
menu. (6) a wrong password digit or a wrong wire; the countdown ticks faster and a heartbeat
starts. (7) Sysadmin, 4:00. (8) rotor 1 = 6, shift 6 + 4 = 10. (9) B, C, E; odd means reverse,
so E, C, B. (10) 5 3 2 8 3. (11) the monitor, or the HDMI audio output does not exist.
(12) any three from section 13.

## 15. Where things live

- GitHub, public, all three of us on it: github.com/corinnewhelchel22/FinalProjectCSC
- The team Drive folder: thirteen PDFs numbered in reading order. The playbook is 05, the
  operator's runbook is 06, the spoken presentation script is 10.
- The code: `src/bomb.py` is the engine, `src/minigames.py` the four challenges,
  `src/cipher.py` the cipher, `src/bomb_configs.py` every number, clue and word.
