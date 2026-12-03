#################################
# CSC 102 Defuse the Bomb Project
# Tests for the four-rotor cipher
# Team: Taylor, Deng, Corinne
#################################
# run:  python3 -m pytest tests/        or        python3 tests/test_cipher.py

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import cipher


def test_round_trip_every_keyword():
    keywords = ["BANDIT", "BUCKLE", "CANOPY", "DEBATE", "FIERCE", "GIFTED", "IMPACT", "LONELY",
                "MIGHTY", "NATURE", "REBORN", "RECALL", "SYSTEM", "TAKING", "WIDELY", "ZAGGED"]
    for rotor in ([0, 0, 0, 0], [9, 9, 9, 9], [7, 2, 5, 1], [3]):
        for word in keywords:
            assert cipher.decrypt(cipher.encrypt(word, rotor), rotor) == word


def test_shift_steps_with_position():
    # with all-zero rotors only the "+ i" step applies: A -> A, A -> B, A -> C ...
    assert cipher.encrypt("AAAA", [0, 0, 0, 0]) == "ABCD"
    # rotor digit plus position: B(1) + 7 + 0 = I ; A(0) + 2 + 1 = D
    assert cipher.encrypt("BA", [7, 2, 5, 1]) == "ID"


def test_wraps_around_the_alphabet():
    assert cipher.encrypt("Z", [1]) == "A"
    assert cipher.decrypt("A", [1]) == "Z"


def test_rejects_bad_input():
    for bad in ("hello", "AB1", "A B"):
        try:
            cipher.encrypt(bad, [1, 2, 3, 4])
            assert False, bad
        except ValueError:
            pass
    try:
        cipher.encrypt("ABC", [])
        assert False
    except ValueError:
        pass


def test_worked_example_ends_with_the_hash():
    lines = cipher.worked_example("BANDIT", [7, 2, 5, 1])
    assert lines[-1] == "hash " + cipher.encrypt("BANDIT", [7, 2, 5, 1])
    assert len(lines) == 2 + len("BANDIT")


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok ", name)
