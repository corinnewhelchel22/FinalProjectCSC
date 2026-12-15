#################################
# CSC 102 Defuse the Bomb Project
# The four challenges (mini-games)
# Team: Taylor, Deng, Corinne
#################################
#
# Every challenge is a MiniGame. The Bomb class (bomb.py) only ever talks
# to the base-class interface, so it does not need to know the rules of
# any one game:
#
#   start()               the player opened the challenge
#   stop()                the player went back to the menu
#   handle_key(key)       a keypad tap ("0".."9", "*", "#")
#   handle_button(event)  ("press", t) or ("release", t) from the pushbutton
#   tick()                called about ten times a second; drives timers and the LED
#   render()              the lines to show in the terminal body
#   won                   True once the challenge is cleared
#
# The game talks back through the context it is given (the Bomb):
#
#   ctx.add_time(seconds, why)   ctx.remove_time(seconds, why)   ctx.set_led(color)
#   ctx.play(sound)              ctx.loop(sound)                  ctx.stop_sound(sound)
#   ctx.music_pause(paused)      ctx.music_duck(ducked)

from random import choice, randint, shuffle
from time import monotonic
from bomb_configs import *


# the phone-keypad digits for a word, using the letters printed on the kit
def to_digits(word):
    out = ""
    for ch in word.upper():
        for digit, letters in KEYPAD_LETTERS.items():
            if (ch in letters):
                out += str(digit)
                break
        else:
            raise ValueError(f"{ch!r} is not on the keypad")
    return out


# Wordle-style feedback on two digit strings of equal length
def wordle_feedback(guess, target):
    marks = [WORDLE_MISS] * len(guess)
    unused = list(target)
    # first pass: right digit in the right place
    for i, (g, t) in enumerate(zip(guess, target)):
        if (g == t):
            marks[i] = WORDLE_HIT
            unused[i] = None
    # second pass: right digit in the wrong place
    for i, g in enumerate(guess):
        if (marks[i] == WORDLE_MISS and g in unused):
            marks[i] = WORDLE_NEAR
            unused[unused.index(g)] = None
    return "".join(marks)


# the LED on/off schedule for a number in Morse: a list of (symbol, on, off)
def morse_schedule(text):
    out = []
    for digit in text:
        code = MORSE_CODE[digit]
        for i, sym in enumerate(code):
            on = MORSE_DOT if sym == "." else MORSE_DASH
            off = MORSE_GAP if i < len(code) - 1 else MORSE_DIGIT_GAP
            out.append((sym, on, off))
    return out


class MiniGame:
    number = 0
    name = "challenge"

    def __init__(self, ctx):
        self.ctx = ctx
        self.won = False
        self.status = ""

    @property
    def hint(self):
        return HINTS.get(self.number, "")

    def start(self):
        pass

    def stop(self):
        pass

    def handle_key(self, key):
        pass

    def handle_button(self, event):
        pass

    def tick(self):
        pass

    def render(self):
        return [f"CHALLENGE {self.number} - {self.name.upper()}"]


class Jeopardy(MiniGame):
    number = 1
    name = "Spartan Jeopardy"

    def __init__(self, ctx):
        super().__init__(ctx)
        self.deck = []
        self.clue = None
        self.correct = 0
        self.buzzed = False
        self.deadline = 0.0
        self.phase = "idle"       # idle | clue

    def start(self):
        if (self.won):
            return
        self.ctx.music_duck(True)
        self._next_clue()

    def stop(self):
        self.phase = "idle"
        self.ctx.stop_sound("think")
        self.ctx.music_duck(False)
        self.ctx.set_led(None)

    def _next_clue(self):
        if (not self.deck):
            self.deck = list(JEOPARDY_CLUES)
            shuffle(self.deck)
        self.clue = self.deck.pop()
        self.buzzed = False
        self.phase = "clue"
        self.deadline = monotonic() + JEOPARDY_WINDOW
        self.ctx.set_led(None)
        self.ctx.loop("think")

    @property
    def seconds_left(self):
        return max(0, int(self.deadline - monotonic() + 0.999))

    def tick(self):
        if (self.phase == "clue" and monotonic() >= self.deadline):
            self.ctx.remove_time(JEOPARDY_WRONG, "Jeopardy clue timed out")
            self.status = f"Time's up. -{JEOPARDY_WRONG} s. Next clue."
            self._next_clue()

    def handle_button(self, event):
        if (event[0] == "press" and self.phase == "clue" and not self.buzzed):
            self.buzzed = True
            self.ctx.stop_sound("think")
            self.ctx.play("buzz_in")
            self.ctx.set_led("RG")   # yellow: you have the floor
            self.status = "Buzzed in! Press the answer digit."

    def handle_key(self, key):
        if (self.phase != "clue" or key not in "1234" or not key):
            return
        if (not self.buzzed):
            self.status = "You didn't buzz in! Press the button first."
            return
        text, answers, right = self.clue
        if (int(key) == right):
            self.correct += 1
            self.ctx.add_time(JEOPARDY_REWARD, "Jeopardy correct")
            if (self.correct >= JEOPARDY_TO_WIN):
                self.won = True
                self.phase = "idle"
                self.ctx.stop_sound("think")
                self.ctx.set_led(None)
                self.status = f"{JEOPARDY_TO_WIN} correct! +{JEOPARDY_REWARD} s"
                return
            self.status = f"Correct! +{JEOPARDY_REWARD} s. Next clue."
        else:
            self.ctx.remove_time(JEOPARDY_WRONG, "Jeopardy wrong")
            self.status = f"Wrong. It was {right} {answers[right - 1]}. -{JEOPARDY_WRONG} s"
        self._next_clue()

    def render(self):
        lines = [f"CHALLENGE 1 - SPARTAN JEOPARDY   {self.correct} of {JEOPARDY_TO_WIN}   {self.seconds_left:>2} s"]
        if (self.clue and not self.won):
            text, answers, _ = self.clue
            lines.append(f"  {text}")
            for i, a in enumerate(answers):
                lines.append(f"    {i + 1}  {a}")
            lines.append("  " + ("ANSWER NOW: press 1-4" if self.buzzed else "press the BUTTON to buzz in"))
        if (self.status):
            lines.append(self.status)
        return lines


class Morse(MiniGame):
    number = 2
    name = "Morse relay"

    def __init__(self, ctx):
        super().__init__(ctx)
        self.number_text = None
        self.solved = 0
        self.entry = ""
        self.schedule = []
        self._idx = 0
        self._next_at = 0.0
        self._lit = False
        self.phase = "idle"       # idle | blink | input

    def start(self):
        if (self.won):
            return
        self.ctx.music_pause(True)
        if (self.number_text is None):
            self._new_number()
        self._begin_blink()

    def stop(self):
        self.phase = "idle"
        self.ctx.music_pause(False)
        self.ctx.set_led(None)

    def _new_number(self):
        # digits 1-9 only: on the keypad 0 means "back to the menu"
        self.number_text = f"{randint(1, 9)}{randint(1, 9)}"
        self.entry = ""

    def _begin_blink(self):
        self.schedule = morse_schedule(self.number_text)
        self.phase = "blink"
        self._idx = 0
        self._lit = False
        self._next_at = monotonic() + MORSE_LEAD_IN
        self.ctx.set_led(None)

    def tick(self):
        if (self.phase != "blink" or monotonic() < self._next_at):
            return
        now = monotonic()
        if (self._lit):
            self.ctx.set_led(None)
            self._lit = False
            self._next_at = now + self.schedule[self._idx][2]
            self._idx += 1
        elif (self._idx >= len(self.schedule)):
            self.phase = "input"
            self.status = "Code received. Type the two digits, then #."
        else:
            sym, on, _ = self.schedule[self._idx]
            self.ctx.set_led(MORSE_COLOR)
            self.ctx.play("dot" if sym == "." else "dash")
            self._lit = True
            self._next_at = now + on

    def handle_button(self, event):
        if (event[0] == "press" and self.phase in ("blink", "input") and not self.won):
            self.ctx.remove_time(MORSE_REPLAY, "Morse replay")
            self.status = f"Replaying the code. -{MORSE_REPLAY} s"
            self.entry = ""
            self._begin_blink()

    def handle_key(self, key):
        if (self.phase == "idle" or self.won):
            return
        if (key.isdigit() and len(self.entry) < 2):
            self.entry += key
        elif (key == "#" and len(self.entry) == 2):
            self._submit()

    def _submit(self):
        guess, self.entry = self.entry, ""
        if (guess == self.number_text):
            self.solved += 1
            self.ctx.add_time(MORSE_REWARD, f"Morse number {self.number_text}")
            if (self.solved >= MORSE_TO_WIN):
                self.won = True
                self.phase = "idle"
                self.ctx.set_led(None)
                self.status = f"{MORSE_TO_WIN} numbers relayed! +{MORSE_REWARD} s"
                return
            self.status = f"Correct! +{MORSE_REWARD} s. Next number..."
        else:
            self.ctx.remove_time(MORSE_WRONG, f"Morse wrong (was {self.number_text})")
            self.status = f"Wrong. It was {self.number_text}. -{MORSE_WRONG} s. New number..."
        self._new_number()
        self._begin_blink()

    def render(self):
        lines = [f"CHALLENGE 2 - MORSE RELAY         number {min(self.solved + 1, MORSE_TO_WIN)} of {MORSE_TO_WIN}"]
        if (self.phase == "blink"):
            lines.append("  Watch the blue LED on the button...")
        elif (self.phase == "input"):
            lines.append("  Code received.")
        if (not self.won):
            entry = (self.entry + "__")[:2]
            lines.append(f"  number: {' '.join(entry)}    # submit")
            lines.append(f"  dot {MORSE_DOT} s   dash {MORSE_DASH} s   button = replay (-{MORSE_REPLAY} s)")
        if (self.status):
            lines.append(self.status)
        return lines


class Wordle(MiniGame):
    number = 3
    name = "Wordle"

    def __init__(self, ctx):
        super().__init__(ctx)
        self.guesses = []
        self.entry = ""
        self._new_word(first=True)

    def _new_word(self, first=False):
        # the first word is fixed at boot (and printed by BOMB_DEBUG=1); later ones are random
        self.word = WORDLE_FIRST if first else choice(WORDLE_WORDS)
        self.target = to_digits(self.word)
        self.guesses = []
        self.entry = ""

    def handle_key(self, key):
        if (self.won):
            return
        if (key.isdigit() and len(self.entry) < 5):
            self.entry += key
        elif (key == "#" and len(self.entry) == 5):
            self._submit()

    def _submit(self):
        marks = wordle_feedback(self.entry, self.target)
        self.guesses.append((self.entry, marks))
        guess = self.entry
        self.entry = ""
        if (guess == self.target):
            self.won = True
            bonus = WORDLE_BONUS if len(self.guesses) <= 3 else 0
            self.ctx.add_time(WORDLE_REWARD + bonus, f"Wordle solved: {self.word}")
            self.status = f"{self.word}! +{WORDLE_REWARD + bonus} s"
        elif (len(self.guesses) >= WORDLE_GUESSES):
            self.ctx.remove_time(WORDLE_FAIL, f"Wordle lost: it was {self.word}")
            self.status = f"Out of guesses. It was {self.word}. New word. -{WORDLE_FAIL} s"
            self._new_word()
        else:
            self.ctx.remove_time(WORDLE_WRONG, "wrong Wordle guess")
            self.status = f"-{WORDLE_WRONG} s"

    def render(self):
        lines = [f"CHALLENGE 3 - WORDLE          guess {min(len(self.guesses) + 1, WORDLE_GUESSES)} of {WORDLE_GUESSES}"]
        for guess, marks in self.guesses:
            lines.append(f"  {' '.join(guess)}   {' '.join(marks)}")
        if (not self.won):
            entry = (self.entry + "_" * 5)[:5]
            lines.append(f"  {' '.join(entry)}   # submit")
        lines.append(f"  {WORDLE_HIT} right spot  {WORDLE_NEAR} wrong spot  {WORDLE_MISS} not in word")
        if (self.status):
            lines.append(self.status)
        return lines


class Simon(MiniGame):
    number = 4
    name = "Simon"
    COLORS = {"1": "R", "2": "G", "3": "B"}
    NAMES = {"R": "red", "G": "green", "B": "blue"}

    def __init__(self, ctx):
        super().__init__(ctx)
        self.sequence = []
        self.position = 0
        self.phase = "idle"       # idle | show | input
        self._show_index = 0
        self._next_at = 0.0
        self._lit = False

    def start(self):
        if (self.won):
            return
        if (not self.sequence):
            self.sequence = [choice("RGB")]
        self._begin_show()

    def stop(self):
        self.phase = "idle"
        self.ctx.set_led(None)

    def _begin_show(self):
        self.phase = "show"
        self.position = 0
        self._show_index = 0
        self._lit = False
        self._next_at = monotonic() + SIMON_OFF * 2

    def tick(self):
        if (self.phase != "show" or monotonic() < self._next_at):
            return
        if (self._lit):
            # turn the colour off, move to the next one
            self.ctx.set_led(None)
            self._lit = False
            self._show_index += 1
            if (self._show_index >= len(self.sequence)):
                self.phase = "input"
                self.status = "Your turn"
                return
            self._next_at = monotonic() + SIMON_OFF
        else:
            self.ctx.set_led(self.sequence[self._show_index])
            self.ctx.play("click")
            self._lit = True
            self._next_at = monotonic() + SIMON_ON

    def handle_key(self, key):
        if (self.phase != "input" or key not in self.COLORS):
            return
        color = self.COLORS[key]
        if (color == self.sequence[self.position]):
            self.position += 1
            if (self.position == len(self.sequence)):
                if (len(self.sequence) >= SIMON_LENGTH):
                    self.won = True
                    self.phase = "idle"
                    self.ctx.set_led(None)
                    self.ctx.add_time(SIMON_REWARD, "Simon cleared")
                    self.status = f"Sequence of {SIMON_LENGTH} matched! +{SIMON_REWARD} s"
                else:
                    self.sequence.append(choice("RGB"))
                    self.status = f"Round {len(self.sequence) - 1} done. Watch..."
                    self._begin_show()
        else:
            self.ctx.remove_time(SIMON_WRONG, "wrong Simon colour")
            self.status = f"Wrong ({self.NAMES[color]}). -{SIMON_WRONG} s. Back to round 1..."
            self.sequence = [choice("RGB")]
            self._begin_show()

    def render(self):
        lines = [f"CHALLENGE 4 - SIMON           round {max(1, len(self.sequence))} of {SIMON_LENGTH}"]
        if (self.phase == "show"):
            lines.append("  Watch the button LED...")
        elif (self.phase == "input"):
            typed = " ".join("*" * self.position + "_" * (len(self.sequence) - self.position))
            lines.append(f"  Repeat it:  {typed}")
        lines.append("  1 = red   2 = green   3 = blue")
        if (self.status):
            lines.append(self.status)
        return lines


# the challenges by number
GAMES = {1: Jeopardy, 2: Morse, 3: Wordle, 4: Simon}
NAMES = {1: "Spartan Jeopardy", 2: "Morse relay", 3: "Wordle", 4: "Simon"}
