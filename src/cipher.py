#################################
# CSC 102 Defuse the Bomb Project
# Four-rotor stepping cipher
# Team: Taylor, Deng, Corinne
#################################
#
# The root hash shown on the terminal is the keyword encrypted with this
# cipher. Letter i (counting from 0) is shifted forward by
#
#     rotor[i % len(rotor)] + i      (mod 26)
#
# where rotor is the list of digits the player uncovered by restoring the
# breakers, in breaker order. The "+ i" is what makes it Enigma-like: the
# shift steps forward with every letter, so a repeated letter in the keyword
# does not repeat in the hash. The playbook holds the alphabet wheel and a
# worked example for decoding by hand.

from string import ascii_uppercase

ALPHABET = ascii_uppercase


def _shift(i, rotor):
    return rotor[i % len(rotor)] + i


def encrypt(plain, rotor):
    """Encrypt an upper-case word with the rotor digits."""
    _check(plain, rotor)
    out = []
    for i, ch in enumerate(plain):
        out.append(ALPHABET[(ALPHABET.index(ch) + _shift(i, rotor)) % 26])
    return "".join(out)


def decrypt(cipher, rotor):
    """Reverse encrypt(): the hand decoding the player does with the wheel."""
    _check(cipher, rotor)
    out = []
    for i, ch in enumerate(cipher):
        out.append(ALPHABET[(ALPHABET.index(ch) - _shift(i, rotor)) % 26])
    return "".join(out)


def worked_example(plain, rotor):
    """Lines for the playbook: how each letter of plain becomes the hash."""
    lines = [f"rotors {' '.join(str(r) for r in rotor)}   word {plain}"]
    for i, ch in enumerate(plain):
        s = _shift(i, rotor)
        lines.append(f"  {ch} + rotor {rotor[i % len(rotor)]} + step {i} = +{s:<3} -> "
                     f"{ALPHABET[(ALPHABET.index(ch) + s) % 26]}")
    lines.append(f"hash {encrypt(plain, rotor)}")
    return lines


def _check(word, rotor):
    if not rotor:
        raise ValueError("rotor must hold at least one digit")
    if any(ch not in ALPHABET for ch in word):
        raise ValueError("word must be upper-case letters A-Z only")


if __name__ == "__main__":
    print("\n".join(worked_example("BANDIT", [7, 2, 5, 1])))
