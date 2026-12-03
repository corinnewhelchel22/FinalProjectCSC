#################################
# CSC 102 Defuse the Bomb Project
# A full round on the mock kit, driven like a player would
# Team: Taylor, Deng, Corinne
#################################
# run:  python3 -m pytest tests/        or        python3 tests/test_playthrough.py
#
# Uses the real phase threads and the mock hardware; only the terminal is faked.

import os
import sys
import tempfile
from time import sleep

os.environ["BOMB_MOCK"] = "1"
os.environ["BOMB_SOUND"] = "0"
os.environ.pop("BOMB_MODE", None)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import minigames
minigames.SIMON_ON = 0.02
minigames.SIMON_OFF = 0.01
minigames.MORSE_DOT = 0.02
minigames.MORSE_DASH = 0.04
minigames.MORSE_GAP = 0.01
minigames.MORSE_DIGIT_GAP = 0.02
minigames.MORSE_LEAD_IN = 0.02

import bomb_configs as cfg
import bomb as bomb_module
from minigames import to_digits
from bomb import Bomb, NUM_STRIKES, TIME_BREAKER_TRIPPED, TIME_WRONG_WIRE, TICK_SPEEDUP

KIT = cfg.mock_kit


class FakeGui:
    def __init__(self):
        self.result = None
        self.body = []
        self.footer = ""
        self.mode = ""
        self.alert = False

    def after(self, ms, fn, *args):
        # the game loop is stepped by hand; everything else runs now
        if (fn.__name__ != "check"):
            fn(*args)

    def setTimer(self, t): pass
    def setButton(self, b): pass
    def set_timer(self, s): pass
    def set_strikes(self, n): pass
    def set_mode(self, s): self.mode = s
    def set_breakers(self, s): self.breakers = s
    def set_body(self, lines): self.body = lines
    def set_footer(self, s): self.footer = s
    def set_alert(self, a): self.alert = a

    def conclusion(self, success, lines=None):
        self.result = (success, lines)


def new_bomb():
    bomb_module.SCORES_FILE = os.path.join(tempfile.mkdtemp(), "scores.json")
    gui = FakeGui()
    b = Bomb(gui)
    b.start()
    sleep(0.2)
    b.check()
    return gui, b


def tap(b, key):
    KIT.keypad.tap(key if key in ("*", "#") else int(key))
    sleep(0.3)
    b.check()


def press_button(b):
    KIT.button_state.value = True
    sleep(0.12)
    b.check()
    KIT.button_state.value = False
    sleep(0.12)
    b.check()


def flip(b, i):
    KIT.toggles[i].value = not KIT.toggles[i].value
    sleep(0.15)
    b.check()


def wire(b, i, pulled):
    KIT.wires[i].value = not pulled
    sleep(0.15)
    b.check()


def wait_phase(b, game, phase):
    for _ in range(400):
        b.check()
        if (game.phase == phase):
            return
        sleep(0.01)
    raise AssertionError(f"never reached {phase}")


def test_full_round():
    gui, b = new_bomb()
    assert b.state == Bomb.MENU
    # all four challenges are built, so no breaker starts restored
    assert b.restored == set() and len(b.games) == 4
    assert gui.mode == cfg.MODE_NAME

    # ---- 1 Jeopardy: a key before buzzing is ignored, then three right answers
    tap(b, "1")
    game = b.games[1]
    assert b.state == Bomb.CHALLENGE and b.active is game
    tap(b, str(game.clue[2]))
    assert game.correct == 0
    while (not game.won):
        press_button(b)
        assert game.buzzed
        tap(b, str(game.clue[2]))
    assert 1 in b.cleared and b.state == Bomb.MENU
    flip(b, 0)
    assert 0 in b.restored and "RESTORED" in gui.footer

    # ---- 2 Morse: read the number off the game, type it, twice (or more)
    tap(b, "2")
    game = b.games[2]
    while (not game.won):
        wait_phase(b, game, "input")
        for ch in game.number_text:
            tap(b, ch)
        tap(b, "#")
    assert 2 in b.cleared and b.state == Bomb.MENU
    flip(b, 1)
    assert 1 in b.restored

    # ---- 3 Wordle, solved first try
    tap(b, "3")
    assert b.active.number == 3
    for ch in to_digits(b.games[3].word):
        tap(b, ch)
    tap(b, "#")
    assert b.games[3].won and b.state == Bomb.MENU and 3 in b.cleared
    assert "Flip breaker 3" in gui.footer

    # ---- flipping breaker 4 early trips it, keys are ignored until it is flipped back
    before = b.timer.seconds
    flip(b, 3)
    assert 3 in b.tripped and b.timer.seconds <= before - TIME_BREAKER_TRIPPED + 1
    tap(b, "4")
    assert b.state == Bomb.MENU
    flip(b, 3)
    assert not b.tripped

    # ---- breaker 3 restores and reveals its rotor
    flip(b, 2)
    assert 2 in b.restored and "RESTORED" in gui.footer and 3 not in b.cleared

    # ---- 4 Simon
    tap(b, "4")
    game = b.games[4]
    keys = {"R": "1", "G": "2", "B": "3"}
    while (not game.won):
        wait_phase(b, game, "input")
        for color in list(game.sequence):
            tap(b, keys[color])
    assert 4 in b.cleared and b.state == Bomb.MENU

    # ---- last breaker -> the root hash
    flip(b, 3)
    assert b.restored == {0, 1, 2, 3} and b.state == Bomb.ROOT
    assert cfg.root_hash in gui.body[0]

    # ---- a wrong digit is a strike, clears the entry and speeds the clock up
    wrong = "0" if cfg.keypad_target[0] != "0" else "1"
    tap(b, wrong)
    assert b.strikes_left == NUM_STRIKES - 1 and b.password == ""
    assert abs(b.timer.interval - (1 - TICK_SPEEDUP)) < 1e-6
    for ch in cfg.keypad_target:
        tap(b, ch)
    assert b.state == Bomb.WIRES

    # ---- the uplinks: right, wrong (strike), ignored while wrong is out, reinsert, finish
    b.check()
    order = cfg.wire_order
    others = [i for i in range(5) if i not in order]
    before = b.timer.seconds
    wire(b, order[0], True)
    assert b.wire_progress == 1
    wire(b, others[0], True)
    assert b.strikes_left == NUM_STRIKES - 2 and b.wire_bad == others[0]
    assert b.timer.seconds <= before - TIME_WRONG_WIRE + 1
    wire(b, order[1], True)
    assert b.wire_progress == 1  # ignored until the wrong wire is back
    wire(b, others[0], False)
    assert b.wire_bad is None
    wire(b, order[1], False)     # put it back so the pull registers as an event
    wire(b, order[1], True)
    wire(b, order[2], True)

    # ---- the server is recovered: sign the log with initials (multi-tap)
    assert b.state == Bomb.INITIALS and gui.result is None
    assert KIT.led_color() == ""   # LED off
    tap(b, "3")                    # D
    tap(b, "#")
    tap(b, "2"); tap(b, "2"); tap(b, "2")   # A -> B -> C
    tap(b, "#")
    tap(b, "2")                    # A
    tap(b, "*")                    # erase the pending A
    tap(b, "4")                    # G
    tap(b, "#")
    assert b.initials == "DCG" and b.state == Bomb.WON
    assert gui.result is not None and gui.result[0] is True
    assert b.board.top(1)[0]["initials"] == "DCG" and b.rank == 1
    assert any("DCG" in line for line in gui.result[1])
    assert b.timer.seconds > 0


def test_strikes_run_out():
    gui, b = new_bomb()
    b.state = Bomb.ROOT
    wrong = "0" if cfg.keypad_target[0] != "0" else "1"
    for n in range(NUM_STRIKES):
        if (n == NUM_STRIKES - 1):
            assert b.sudden_death and "SUDDEN DEATH" in gui.mode
        tap(b, wrong)
    assert b.state == Bomb.LOST
    assert gui.result is not None and gui.result[0] is False
    assert any("Time left" in line for line in gui.result[1])


def test_countdown_alert_turns_the_terminal_red():
    gui, b = new_bomb()
    b.timer.remove_time(b.timer.seconds - 10)
    b.check()
    assert gui.alert and KIT.seg.blink_rate == 1
    b.timer.add_time(600)
    b.check()
    assert not gui.alert and KIT.seg.blink_rate == 0
    b.turn_off()


if __name__ == "__main__":
    test_full_round()
    print("ok  test_full_round")
