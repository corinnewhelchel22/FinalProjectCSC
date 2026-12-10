#################################
# CSC 102 Defuse the Bomb Project
# Generates the game's sound effects as small .wav files (no samples needed)
# Team: Taylor, Deng, Corinne
#################################
# run:  python3 make_sounds.py      (from src/assets)

import math
import struct
import wave
import os

RATE = 22050
HERE = os.path.dirname(os.path.abspath(__file__))


def tone(freq, seconds, volume=0.5, shape="sine", attack=0.01, release=0.05):
    n = int(RATE * seconds)
    out = []
    for i in range(n):
        t = i / RATE
        if (shape == "square"):
            v = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
        elif (shape == "noise"):
            v = (hash((i * 7919) % 104729) % 2000) / 1000 - 1
        else:
            v = math.sin(2 * math.pi * freq * t)
        env = min(1.0, t / attack if attack else 1.0, (seconds - t) / release if release else 1.0)
        out.append(v * volume * max(0.0, env))
    return out


def silence(seconds):
    return [0.0] * int(RATE * seconds)


def mix(*parts):
    return [s for part in parts for s in part]


def save(name, samples):
    path = os.path.join(HERE, name)
    with wave.open(path, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 32767)) for s in samples))
    print(f"wrote {name} ({len(samples) / RATE:.1f} s)")


def main():
    # a keypad click
    save("click.wav", tone(1800, 0.03, 0.4, attack=0.002, release=0.02))
    # a challenge cleared: three rising notes
    save("chime.wav", mix(tone(660, 0.12), tone(880, 0.12), tone(1320, 0.25)))
    # a breaker coming back: a low thud
    save("clunk.wav", mix(tone(110, 0.08, 0.8, "square"), tone(70, 0.15, 0.6)))
    # a breaker tripped: a harsh buzzer
    save("buzzer.wav", tone(140, 0.5, 0.6, "square"))
    # Morse dot and dash
    save("dot.wav", tone(900, 0.2, 0.5, attack=0.005, release=0.02))
    save("dash.wav", tone(900, 0.6, 0.5, attack=0.005, release=0.02))
    # the Jeopardy buzz-in
    save("buzz_in.wav", mix(tone(520, 0.08, 0.6, "square"), tone(780, 0.15, 0.6, "square")))
    # a heartbeat: two soft thumps
    save("heartbeat.wav", mix(tone(60, 0.1, 0.9), silence(0.12), tone(55, 0.12, 0.7)))
    # root access granted
    save("granted.wav", mix(tone(523, 0.1), tone(659, 0.1), tone(784, 0.1), tone(1047, 0.3)))
    # server recovered: a short fanfare
    save("recovered.wav", mix(tone(523, 0.15), tone(659, 0.15), tone(784, 0.15), silence(0.05),
                              tone(784, 0.15), tone(1047, 0.5)))
    # data wiped: a falling tone
    wiped = []
    for i in range(int(RATE * 1.2)):
        t = i / RATE
        f = 400 - 250 * (t / 1.2)
        wiped.append(0.5 * math.sin(2 * math.pi * f * t) * (1 - t / 1.2))
    save("wiped.wav", wiped)
    # the "think" loop for Jeopardy: an 8 second arpeggio, original (not the TV tune)
    notes = [392, 494, 587, 494, 392, 494, 587, 494, 440, 523, 659, 523, 440, 523, 659, 523]
    think = []
    for _ in range(4):
        for f in notes:
            think += tone(f, 0.125, 0.25, release=0.03)
    save("think.wav", think)
    # the background music: a 19 s loop, original, built to join itself seamlessly
    save("music.wav", music())


# A tension loop in A minor at 100 bpm: a bass drone under the chord progression
# Am F C G (two bars each), a soft chord pad, and a pulsing eighth-note arpeggio
# that climbs through the chord. Every voice ends exactly at the loop boundary
# with no tail, so pygame can repeat it without a click.
def music():
    bpm = 100
    beat = 60 / bpm
    bar = 4 * beat
    bars = 8
    total = int(RATE * bar * bars)
    out = [0.0] * total
    # (root, chord tones) by bar pair; frequencies in Hz
    A, C, E, F, G, B, D = 110.0, 130.81, 164.81, 174.61, 196.0, 123.47, 146.83
    progression = [(A / 2, [A, C, E]), (F / 2, [F, A, C]), (C / 2, [C, E, G]), (G / 2, [G, B, D])]

    def add(start_s, length_s, freq, volume, shape="sine", attack=0.01, release=0.05, detune=0.0):
        start = int(start_s * RATE)
        n = int(length_s * RATE)
        for i in range(n):
            if (start + i >= total):
                break
            t = i / RATE
            if (shape == "saw"):
                ph = (freq * t) % 1.0
                v = 2 * ph - 1
            elif (shape == "tri"):
                ph = (freq * t) % 1.0
                v = 4 * abs(ph - 0.5) - 1
            else:
                v = math.sin(2 * math.pi * freq * t)
                if (detune):
                    v = 0.5 * (v + math.sin(2 * math.pi * freq * (1 + detune) * t))
            env = min(1.0, t / attack if attack else 1.0, (length_s - t) / release if release else 1.0)
            out[start + i] += v * volume * max(0.0, env)

    for pair, (root, chord) in enumerate(progression):
        t0 = pair * 2 * bar
        # bass drone: root and its octave, slow attack, held for two bars
        add(t0, 2 * bar, root, 0.16, "sine", attack=0.3, release=0.3)
        add(t0, 2 * bar, root * 2, 0.05, "tri", attack=0.3, release=0.3)
        # chord pad: three detuned sines, quiet
        for f in chord:
            add(t0, 2 * bar, f, 0.035, "sine", attack=0.8, release=0.6, detune=0.004)
        # arpeggio: eighth notes climbing the chord across two octaves
        steps = chord + [f * 2 for f in chord] + [chord[2] * 2, chord[1] * 2]
        for k in range(16):
            f = steps[k % len(steps)]
            add(t0 + k * beat / 2, beat / 2, f, 0.07, "tri", attack=0.004, release=0.09)
        # a low pulse on beats 1 and 3, the "heartbeat" of the server room
        for b in (0, 2, 4, 6):
            add(t0 + b * beat, 0.12, root / 2, 0.22, "sine", attack=0.003, release=0.08)
    # soft clip and normalise
    peak = max(abs(v) for v in out) or 1.0
    return [max(-1.0, min(1.0, v / peak * 0.8)) for v in out]


if (__name__ == "__main__"):
    main()
