# Spartan Lockdown: presentation script

Word for word, slide by slide. Read it aloud twice to make it yours, then stop reading
and say it. The timings below add up to 11 minutes 55 seconds; the brief's limit is ten,
so each speaker should treat their numbers as a ceiling and shave where they can.
Every member speaks. The deck is in this folder as a PDF and live at the link in
outline.md.

Speaker order, agreed at the team meeting on 12 December: Deng slides 1 and 2, Corinne 3
and 4, Taylor 5 and 6, Deng 7 and 8, Corinne 9 and 10, Taylor 11 and 12, Deng 13. The demo
on slide 9 is driven by all three in the order given there.

Before the talk: the box is on, the game is running in demo mode with the menu showing,
the printed answer key for this boot is taped under the lid, the playbook is open at the
quick-reference page.

---

## Slide 1, cover. Deng, 15 seconds

Good afternoon. We are Taylor, Corinne and Deng, and this is Spartan Lockdown.

Ransomware has taken over UT-SRV-01, the campus server that runs the grades database,
the housing portal, the meal plan and the wifi. It has tripped the power breakers, cut the
network uplinks, revoked root access and scheduled a wipe. You are the only Spartan in the
server room, and you have five minutes.

## Slide 2, the story. Deng, 20 seconds

This is the boot text the player actually sees on the box.

The instructor's bomb is four puzzles on four components, in any order. Ours is a story
with stakes. Every component you were given plays a part in the same plot: the toggles
are power breakers, the wires are network uplinks, the keypad is the root login, and the
7-segment display is the countdown to the wipe.

Corinne will take you up the ladder.

## Slide 3, the ladder. Corinne, 40 seconds

Here is the shape of a round. Same hardware, one ladder, and every step unlocks the next.

Step one, clear a challenge. There are four mini-games on the terminal, and winning one
adds time to the clock.

Step two, flip its breaker. Each challenge owns one toggle. Flip it only after the
challenge is cleared, and the terminal reveals one rotor digit. Flip it early and you lose
forty-five seconds and the keypad ignores you until you flip it back.

Step three, decode the root hash. With all four breakers restored, the terminal shows a
scrambled password and the four rotor digits you earned.

Step four, type the root password on the keypad.

Step five, reroute the uplinks: pull three wires, in the right order. Server recovered.

You cannot skip a step. That is the difference: the parts stop being a checklist and
become a plot.

## Slide 4, the four mini-games. Corinne, 30 seconds

The four challenges, one per breaker.

Spartan Jeopardy: a clue about UT or about computing, four answers. The pushbutton is your
buzzer. Press it, then press the answer digit. Three right clears it.

Morse relay: the button's LED blinks a two-digit number in Morse. You read it with the
table in our playbook and type it.

Wordle: a five-letter word typed as phone digits, with marks for right spot, wrong spot
and not in word.

And Simon: the LED shows a colour sequence that grows every round, and you repeat it on
the keypad.

Every clue in Jeopardy is about this university, so you will recognise the questions in
the demo.

Taylor has the rules that hold it together.

## Slide 5, time is the currency. Taylor, 25 seconds

Time is the currency. Clearing a challenge pays up to forty seconds. A wrong answer inside
one costs five to fifteen. Flipping a breaker too early costs forty-five.

Strikes are saved for the two physical steps at the end, a wrong password digit or a wrong
wire. Each strike makes the clock run faster and starts a heartbeat. Under a minute the
terminal turns red. The last strike is sudden death.

And one more thing the toggles do: at boot, their positions choose the difficulty. Both
down is Staff, five minutes and four strikes. Breaker one up is Student, six minutes and
five. Breaker two up is Sysadmin, four minutes and three.

## Slide 6, the cipher. Taylor, 25 seconds

The instructor's keypad phase uses a Caesar shift, every letter moved by the same amount.
Ours is a stepping cipher we designed after Enigma.

Each letter of the root hash is shifted by a rotor digit plus its own position in the
word, so the same letter never scrambles the same way twice. The four rotor digits are the
ones you earned from the breakers, which is what ties the whole ladder together.

The player decodes it by hand with this alphabet wheel from our playbook. Look at the
example: Y is twenty-four, minus rotor six, minus position zero, is eighteen, which is S.
I will decode one letter live in the demo.

Deng will show you the box and how we built it.

## Slide 7, the kit. Deng, 20 seconds

One slide on the box itself, because we changed no wiring at all. Every pin is the
instructor's. The computer is the Raspberry Pi 400, the keyboard. A forty-pin ribbon runs
from it into the box. The terminal is the HDMI screen. Keypad, RGB pushbutton, four
breakers, five uplinks, and the 7-segment countdown. What changed is what the components
mean, not where they are plugged in.

## Slide 8, how we worked. Deng, 60 seconds

Three people, one program. Our goal was one story in which every part of the box matters. We split it into three lanes with one owner each.

Corinne owned the hardware layer and the kit: the phase threads that watch each
component, and every run on the real Pi, with bugs logged as GitHub issues.

I owned the engine and the challenges: the game's state machine, the four mini-games,
the cipher, sound, the scoreboard, and the tests.

Taylor owned the playbook, the write-up, these slides, the clue bank, and the playtests
with people who had never seen the code.

The thing that made this possible was the mock kit. The class had one box, and we had
three laptops. So we wrote a small file that pretends to be the hardware: keyboard keys
stand in for the keypad, the toggles, the wires and the button, and the game cannot tell
the difference. Everyone could work at home.

Then the tests. Twenty-five automated tests, including one that plays a whole round from
boot to "server recovered" on the mock kit. Every rule change was checked in seconds, not
in class.

And the honest part. The first time we ran on the real kit, every component passed the
instructor's test first time, but our game opened in a small window instead of
fullscreen, because the Pi's desktop needs that flag set after the window exists. One line
fixed it, and only the real kit could have shown it. We also spent a minute lifting the
red covers before realising the toggles are the metal switches underneath.

Now the demo. Corinne, over to you.

## Slide 9, live demo. Corinne's slide, all three drive, 5 minutes

This slide stays up. The running order is on it; the box is the show. Corinne opens and
narrates the hand-offs; each person drives their own part.

**Corinne, one minute.** Point at the box: the breakers, the button, the five uplinks,
the countdown. The game is in demo mode, so Jeopardy and Morse are already cleared and
their breakers are up. Flip breaker 1 to show the rotor digit appear on the terminal. Then
flip breaker 4 early: "Watch what happens if I get greedy." The terminal says TRIPPED,
forty-five seconds vanish, and the keypad is dead until you flip it back. Flip it back.

**Deng, two minutes.** Press 3 for Wordle. Type one wrong five-letter word on purpose
and press #, and read the marks aloud: "hash means right spot, plus means right digit
wrong spot." Then type the word from the answer key and press #. Cleared, plus thirty.
Flip breaker 3, rotor digit appears. Press 4 for Simon. Play two rounds, then ask the
room to call the colours for the third: "one is red, two is green, three is blue." Clear
it, flip breaker 4. All four breakers are up: the root hash appears.

**Taylor, one and a half minutes.** Hold up the alphabet wheel page. Read the hash and
the four rotors off the screen. Decode the first letter out loud: "first letter, rotor
one, shift back by rotor plus zero." Then "the rest is the same arithmetic," and type the
passphrase from the table, from the answer key. ROOT ACCESS GRANTED. Pull one wrong wire
on purpose: strike, minus twenty, reinsert it. Then the three in the right order.

**All, thirty seconds.** SERVER RECOVERED. Enter three initials on the keypad, phone
style. The scoreboard shows the rank. If anything breaks at any point, press Retry and
keep talking; a new bomb boots in about ten seconds.

Corinne stays on for the next slide.

## Slide 10, future development. Corinne, 60 seconds

If we had another term.

The structure already does most of the work: every challenge is a subclass of one
MiniGame class, so a fifth challenge is one new file. A binary puzzle on the toggles, a
wiring puzzle on the LED, whatever we like, and the engine never changes.

Two features would make it a product rather than a project. A clue editor, so an
instructor or a club loads their own trivia from a spreadsheet. And a scoreboard on the
Pi's wifi, so phones in the room can watch, and two kits can play head to head on one
clock.

And the broader opportunity is this university. With campus trivia, a short countdown and
a shared leaderboard, this is an escape-room activity for orientation week or an open
house. The same design works for any school with its own clue bank.

Taylor has the lessons.

## Slide 11, lessons learned. Taylor, 60 seconds

Three things we learned, one from each column.

About building. Inheritance and polymorphism stopped being textbook words when four games
had to share one interface. Threads and queues keep the hardware apart from the rules, and
a state machine keeps the rules in one place. We also met our first real race condition:
the timer thread could be checked before it had started, which would have ended the game
at boot, and a careful reading of the code found it before the kit did.

About this course. The cipher is modular arithmetic on an alphabet. The serial number
encodes the wires in binary. The challenges are queues, dictionaries and lists in daily
use. The whole project is decomposition: one problem cut into pieces three people could
own.

For the next course. Read the starter code before changing it. Keep hardware and logic
apart so each can be tested alone. Commit every day, in branches, so three people never
break each other's work. And write the manual while you build, not after.

## Slide 12, redesign. Taylor, 45 seconds

If we could redesign the project for next year's class, four things.

Give every team a mock kit on day one, a keyboard-driven stand-in for the hardware, so
nobody waits for the one box in the room. It changed our project more than anything else.

Put the manual template, the write-up template and the rubric in the starter repository
on the first day.

Let the toggles do more than represent a four-bit number. Ours became breakers and a
difficulty switch.

And a class leaderboard on demo day, so the competitive part of the grade is something
the room can see.

Deng closes.

## Slide 13, close. Deng, 15 seconds

The box and the playbook are on the table. Five minutes, four challenges, one server.
Come and defuse it. Thank you, and we are happy to take questions.

---

## If they ask

What was hardest: getting a full round working on the real kit when the box's own screen
died on us; we moved to the HDMI monitor and the code did not care.

What you are proudest of: the mock kit and the tests, because they let three people
build one program without the hardware in the room.

Why the four-rotor cipher and not a Caesar shift: a Caesar shift breaks on one letter;
the stepping shift means the same letter never scrambles the same way, and the four digits
are earned, which ties the breakers to the password.

How long a round takes: five minutes on Staff mode if you know the playbook; most first
players lose on time, which is the point.
