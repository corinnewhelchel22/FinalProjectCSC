#################################
# CSC 102 Defuse the Bomb Project
# Tests for the scoreboard and the difficulty select
# Team: Taylor, Deng, Corinne
#################################

import json
import os
import subprocess
import sys
import tempfile

SRC = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, SRC)

from scoreboard import ScoreBoard, SEED


def test_scoreboard_seeds_ranks_and_persists():
    path = os.path.join(tempfile.mkdtemp(), "scores.json")
    board = ScoreBoard(path)
    assert len(board.top()) == len(SEED) and os.path.exists(path)
    assert board.add("dab", 142, 3, "STAFF") == 1
    assert board.add("x", 61, 3, "STAFF") == 3        # ties on time break on strikes
    assert board.top(1)[0]["initials"] == "DAB"
    assert board.top()[2]["initials"] == "X--"
    # it comes back from disk the same
    again = ScoreBoard(path)
    assert [s["initials"] for s in again.top()] == [s["initials"] for s in board.top()]
    assert again.lines(2)[1].startswith("  1  DAB  02:22")


def test_scoreboard_survives_a_broken_file():
    path = os.path.join(tempfile.mkdtemp(), "scores.json")
    with open(path, "w") as f:
        f.write("not json")
    board = ScoreBoard(path)
    assert len(board.top()) == len(SEED)
    with open(path) as f:
        assert len(json.load(f)) == len(SEED)


def _mode(env_mode=None, toggles=None):
    code = ("import bomb_configs as c; "
            "print(c.MODE_NAME, c.COUNTDOWN, c.NUM_STRIKES, c.TIME_HINT, c.WORDLE_GUESSES, c.SIMON_LENGTH)")
    if (toggles):
        code = ("import mock_hardware as m; "
                "orig = m.MockKit.__init__\n"
                "def patched(self):\n"
                "    orig(self)\n"
                f"    for p, v in zip(self.toggles, {toggles!r}): p.value = v\n"
                "m.MockKit.__init__ = patched\n") + code
    env = dict(os.environ, BOMB_MOCK="1", BOMB_SOUND="0")
    env.pop("BOMB_MODE", None)
    if (env_mode):
        env["BOMB_MODE"] = env_mode
    out = subprocess.run([sys.executable, "-c", code], cwd=SRC, env=env, capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    return out.stdout.split()


def test_difficulty_from_environment_and_toggles():
    assert _mode()[0] == "STAFF"
    assert _mode("student") == ["STUDENT", "360", "5", "15", "6", "5"]
    assert _mode("sysadmin") == ["SYSADMIN", "240", "3", "30", "4", "6"]
    # breaker 1 up = Student, breaker 2 up = Sysadmin, both down = Staff
    assert _mode(toggles=[True, False, False, False])[0] == "STUDENT"
    assert _mode(toggles=[False, True, False, False])[0] == "SYSADMIN"
    assert _mode(toggles=[True, True, False, False])[0] == "SYSADMIN"
    assert _mode(toggles=[False, False, True, True])[0] == "STAFF"


def test_demo_mode_starts_with_breakers_restored():
    code = ("import bomb_configs as c, bomb as b\n"
            "class G:\n"
            "    def after(self, ms, fn, *a):\n"
            "        if fn.__name__ != 'check': fn(*a)\n"
            "    def __getattr__(self, name): return lambda *a, **k: None\n"
            "x = b.Bomb(G()); x.start()\n"
            "print(c.DEMO, c.COUNTDOWN, c.MODE_NAME.endswith('DEMO'), sorted(x.restored), sorted(x.games))\n"
            "x.turn_off()")
    env = dict(os.environ, BOMB_MOCK="1", BOMB_SOUND="0", BOMB_DEMO="1")
    env.pop("BOMB_MODE", None)
    out = subprocess.run([sys.executable, "-c", code], cwd=SRC, env=env, capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    assert out.stdout.strip() == "True 240 True [0, 1] [3, 4]"
    # without the flag nothing is skipped
    env["BOMB_DEMO"] = "0"
    out = subprocess.run([sys.executable, "-c", code], cwd=SRC, env=env, capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    assert out.stdout.strip() == "False 300 False [] [1, 2, 3, 4]"
