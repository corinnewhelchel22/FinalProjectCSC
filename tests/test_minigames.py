#################################
# CSC 102 Defuse the Bomb Project
# Tests for the mini-games (no hardware, no GUI)
# Team: Taylor, Deng, Corinne
#################################
# run:  python3 -m pytest tests/        or        python3 tests/test_minigames.py

import os
import sys
from time import sleep, monotonic

os.environ["BOMB_MOCK"] = "1"
os.environ["BOMB_SOUND"] = "0"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import minigames
from minigames import to_digits, wordle_feedback, morse_schedule, Jeopardy, Morse, Wordle, Simon
from bomb_configs import WORDLE_WORDS, WORDLE_REWARD, WORDLE_BONUS, WORDLE_WRONG, WORDLE_FAIL, \
    WORDLE_GUESSES, SIMON_REWARD, SIMON_WRONG, SIMON_LENGTH, WORDLE_HIT, WORDLE_NEAR, WORDLE_MISS, \
    JEOPARDY_CLUES, JEOPARDY_REWARD, JEOPARDY_WRONG, JEOPARDY_TO_WIN, MORSE_CODE, MORSE_REWARD, \
    MORSE_WRONG, MORSE_TO_WIN, MORSE_REPLAY, MORSE_COLOR

# fast timings for the LED games
minigames.SIMON_ON = 0.01
minigames.SIMON_OFF = 0.005
minigames.MORSE_DOT = 0.01
minigames.MORSE_DASH = 0.03
minigames.MORSE_GAP = 0.005
minigames.MORSE_DIGIT_GAP = 0.01
minigames.MORSE_LEAD_IN = 0.01


class FakeCtx:
    """Records what a game asks the bomb to do."""

    def __init__(self):
        self.time = 0
        self.led = []
        self.sounds = []
        self.loops = set()

    def add_time(self, s, why=""):
        self.time += s

    def remove_time(self, s, why=""):
        self.time -= s

    def set_led(self, color):
        self.led.append(color)

    def play(self, name):
        self.sounds.append(name)

    def loop(self, name):
        self.loops.add(name)

    def stop_sound(self, name):
        self.loops.discard(name)

    def music_pause(self, paused):
        self.music = "paused" if paused else "playing"

    def music_duck(self, ducked):
        self.music = "ducked" if ducked else "playing"


def _run_until(game, phase, limit=2000):
    for _ in range(limit):
        game.tick()
        if (game.phase == phase):
            return
        sleep(0.002)
    raise AssertionError(f"game never reached phase {phase!r}")


# ---- helpers --------------------------------------------------------------------

def test_to_digits_matches_the_keypad_print():
    assert to_digits("RIVER") == "74837"
    assert to_digits("tampa") == "82672"
    for word in WORDLE_WORDS:
        assert len(word) == 5
        assert "Q" not in word and "Z" not in word
        to_digits(word)


def test_wordle_feedback_handles_repeats():
    H, N, M = WORDLE_HIT, WORDLE_NEAR, WORDLE_MISS
    assert wordle_feedback("12345", "12345") == H * 5
    assert wordle_feedback("54321", "12345") == N + N + H + N + N
    assert wordle_feedback("11111", "12345") == H + M + M + M + M
    assert wordle_feedback("22222", "12345") == M + H + M + M + M
    assert wordle_feedback("00000", "12345") == M * 5


def test_clue_bank_is_well_formed():
    assert len(JEOPARDY_CLUES) >= 20
    for text, answers, right in JEOPARDY_CLUES:
        assert len(text) <= 56, text
        assert len(answers) == 4 and right in (1, 2, 3, 4)
        assert all(len(a) <= 24 for a in answers), answers


def test_morse_schedule_spells_the_digits():
    sched = morse_schedule("17")
    symbols = "".join(s for s, _, _ in sched)
    assert symbols == MORSE_CODE["1"] + MORSE_CODE["7"]
    # a dash is lit longer than a dot; the last gap of a digit is the long one
    ons = {s: on for s, on, _ in sched}
    assert ons["-"] > ons["."]
    assert sched[4][2] == minigames.MORSE_DIGIT_GAP and sched[0][2] == minigames.MORSE_GAP


# ---- Jeopardy -----------------------------------------------------------------------

def test_jeopardy_needs_a_buzz_then_scores():
    ctx = FakeCtx()
    game = Jeopardy(ctx)
    game.start()
    assert game.phase == "clue" and "think" in ctx.loops
    right = str(game.clue[2])
    # answering without buzzing is ignored
    game.handle_key(right)
    assert ctx.time == 0 and game.correct == 0 and "buzz" in game.status.lower()
    # buzz, then answer
    game.handle_button(("press", monotonic()))
    assert game.buzzed and "think" not in ctx.loops and ctx.led[-1] == "RG"
    game.handle_key(right)
    assert game.correct == 1 and ctx.time == JEOPARDY_REWARD
    # a new clue is up and the buzz is reset
    assert not game.buzzed and game.phase == "clue"
    # a wrong answer costs time
    game.handle_button(("press", monotonic()))
    wrong = str((game.clue[2] % 4) + 1)
    game.handle_key(wrong)
    assert ctx.time == JEOPARDY_REWARD - JEOPARDY_WRONG and game.correct == 1
    # play through to the win
    while (not game.won):
        game.handle_button(("press", monotonic()))
        game.handle_key(str(game.clue[2]))
    assert game.correct == JEOPARDY_TO_WIN and game.phase == "idle" and ctx.led[-1] is None


def test_jeopardy_clue_times_out():
    minigames.JEOPARDY_WINDOW = 0.02
    try:
        ctx = FakeCtx()
        game = Jeopardy(ctx)
        game.start()
        first = game.clue
        sleep(0.05)
        game.tick()
        assert ctx.time == -JEOPARDY_WRONG and game.clue is not first or game.clue != first
    finally:
        minigames.JEOPARDY_WINDOW = 30


# ---- Morse --------------------------------------------------------------------------

def test_morse_blinks_the_number_then_accepts_it():
    ctx = FakeCtx()
    game = Morse(ctx)
    game.start()
    assert game.phase == "blink"
    _run_until(game, "input")
    # the LED was lit once per symbol, in the Morse colour, and ended off
    lit = [c for c in ctx.led if c]
    expected = sum(len(MORSE_CODE[d]) for d in game.number_text)
    assert len(lit) == expected and set(lit) == {MORSE_COLOR} and ctx.led[-1] is None
    assert set(ctx.sounds) <= {"dash", "dot"} and len(ctx.sounds) == expected
    assert "0" not in game.number_text
    # type it
    for ch in game.number_text:
        game.handle_key(ch)
    game.handle_key("#")
    assert game.solved == 1 and ctx.time == MORSE_REWARD
    if (MORSE_TO_WIN > 1):
        assert game.phase == "blink" and not game.won


def test_morse_wrong_answer_and_replay():
    ctx = FakeCtx()
    game = Morse(ctx)
    game.start()
    _run_until(game, "input")
    number = game.number_text
    wrong = "00" if number != "00" else "11"
    for ch in wrong:
        game.handle_key(ch)
    game.handle_key("#")
    assert ctx.time == -MORSE_WRONG and game.solved == 0 and game.phase == "blink"
    # the button replays the code for a small cost
    _run_until(game, "input")
    game.handle_button(("press", monotonic()))
    assert ctx.time == -MORSE_WRONG - MORSE_REPLAY and game.phase == "blink"


# ---- Wordle -------------------------------------------------------------------------

def test_wordle_rewards_and_penalties():
    ctx = FakeCtx()
    game = Wordle(ctx)
    target = game.target
    wrong = "00000" if target != "00000" else "11111"
    for ch in wrong:
        game.handle_key(ch)
    game.handle_key("#")
    assert ctx.time == -WORDLE_WRONG and not game.won and len(game.guesses) == 1
    for ch in target:
        game.handle_key(ch)
    game.handle_key("#")
    assert game.won
    assert ctx.time == -WORDLE_WRONG + WORDLE_REWARD + WORDLE_BONUS


def test_wordle_out_of_guesses_draws_a_new_word():
    ctx = FakeCtx()
    game = Wordle(ctx)
    for _ in range(WORDLE_GUESSES):
        for ch in "00000":
            game.handle_key(ch)
        game.handle_key("#")
    assert not game.won and game.guesses == []
    assert ctx.time == -(WORDLE_WRONG * (WORDLE_GUESSES - 1)) - WORDLE_FAIL
    assert game.target != "00000"


# ---- Simon --------------------------------------------------------------------------

def test_simon_plays_to_the_target_length():
    ctx = FakeCtx()
    game = Simon(ctx)
    game.start()
    keys = {"R": "1", "G": "2", "B": "3"}
    rounds = 0
    while (not game.won):
        _run_until(game, "input")
        for color in list(game.sequence):
            game.handle_key(keys[color])
        rounds += 1
        assert rounds <= SIMON_LENGTH
    assert rounds == SIMON_LENGTH
    assert ctx.time == SIMON_REWARD
    assert any(c in ("R", "G", "B") for c in ctx.led) and ctx.led[-1] is None


def test_simon_mistake_restarts_at_one():
    ctx = FakeCtx()
    game = Simon(ctx)
    game.start()
    _run_until(game, "input")
    keys = {"R": "1", "G": "2", "B": "3"}
    game.handle_key(keys[game.sequence[0]])
    _run_until(game, "input")
    assert len(game.sequence) == 2
    wrong = "1" if keys[game.sequence[0]] != "1" else "2"
    game.handle_key(wrong)
    assert ctx.time == -SIMON_WRONG and len(game.sequence) == 1 and game.phase == "show"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok ", name)


def test_music_steps_aside_for_morse_and_jeopardy():
    ctx = FakeCtx()
    m = Morse(ctx)
    m.start()
    assert ctx.music == "paused"
    m.stop()
    assert ctx.music == "playing"
    j = Jeopardy(ctx)
    j.start()
    assert ctx.music == "ducked"
    j.stop()
    assert ctx.music == "playing"
