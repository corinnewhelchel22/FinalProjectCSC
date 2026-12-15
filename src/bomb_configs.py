#################################
# CSC 102 Defuse the Bomb Project
# Configuration file
# Team: Taylor, Deng, Corinne
#################################
#
# Spartan Lockdown: the hardware setup and the random targets are the
# instructor's starter code, kept as shipped. Everything under
# "GAME SETTINGS" is ours: the time economy, the challenge content, the
# rotor digits for the cipher and the terminal wording.

# constants
DEBUG = False        # debug mode?
RPi = True           # is this running on the RPi?
ANIMATE = True       # animate the LCD text?
SHOW_BUTTONS = False # show the Pause and Quit buttons on the main LCD GUI?
COUNTDOWN = 300      # the initial bomb countdown value (seconds)
NUM_STRIKES = 4      # the total strikes allowed before the bomb "explodes"
NUM_PHASES = 4       # the total number of initial active bomb phases

# imports
import os
from random import randint, shuffle, choice
from string import ascii_uppercase
# BOMB_MOCK=1 in the environment forces laptop mode without editing this file
if (os.environ.get("BOMB_MOCK") == "1"):
    RPi = False
if (os.environ.get("BOMB_DEBUG") == "1"):
    DEBUG = True
if (os.environ.get("BOMB_ANIMATE") == "0"):
    ANIMATE = False
if (RPi):
    import board
    from adafruit_ht16k33.segments import Seg7x4
    from digitalio import DigitalInOut, Direction, Pull
    from adafruit_matrixkeypad import Matrix_Keypad
else:
    from mock_hardware import MockKit

#################################
# setup the electronic components
#################################
# 7-segment display
# 4 pins: 5V(+), GND(-), SDA, SCL
#         ----------7SEG---------
if (RPi):
    i2c = board.I2C()
    component_7seg = Seg7x4(i2c)
    # set the 7-segment display brightness (0 -> dimmest; 1 -> brightest)
    component_7seg.brightness = 0.5

# keypad
# 8 pins: 10, 9, 11, 5, 6, 13, 19, NA
#         -----------KEYPAD----------
if (RPi):
    # the pins
    keypad_cols = [DigitalInOut(i) for i in (board.D10, board.D9, board.D11)]
    keypad_rows = [DigitalInOut(i) for i in (board.D5, board.D6, board.D13, board.D19)]
    # the keys
    keypad_keys = ((1, 2, 3), (4, 5, 6), (7, 8, 9), ("*", 0, "#"))

    component_keypad = Matrix_Keypad(keypad_rows, keypad_cols, keypad_keys)

# jumper wires
# 10 pins: 14, 15, 18, 23, 24, 3V3, 3V3, 3V3, 3V3, 3V3
#          -------JUMP1------  ---------JUMP2---------
# the jumper wire pins
if (RPi):
    # the pins
    component_wires = [DigitalInOut(i) for i in (board.D14, board.D15, board.D18, board.D23, board.D24)]
    for pin in component_wires:
        # pins are input and pulled down
        pin.direction = Direction.INPUT
        pin.pull = Pull.DOWN

# pushbutton
# 6 pins: 4, 17, 27, 22, 3V3, 3V3
#         -BUT1- -BUT2-  --BUT3--
if (RPi):
    # the state pin (state pin is input and pulled down)
    component_button_state = DigitalInOut(board.D4)
    component_button_state.direction = Direction.INPUT
    component_button_state.pull = Pull.DOWN
    # the RGB pins
    component_button_RGB = [DigitalInOut(i) for i in (board.D17, board.D27, board.D22)]
    for pin in component_button_RGB:
        # RGB pins are output
        pin.direction = Direction.OUTPUT
        pin.value = True

# toggle switches
# 3x3 pins: 12, 16, 20, 21, 3V3, 3V3, 3V3, 3V3, GND, GND, GND, GND
#           -TOG1-  -TOG2-  --TOG3--  --TOG4--  --TOG5--  --TOG6--
if (RPi):
    # the pins
    component_toggles = [DigitalInOut(i) for i in (board.D12, board.D16, board.D20, board.D21)]
    for pin in component_toggles:
        # pins are input and pulled down
        pin.direction = Direction.INPUT
        pin.pull = Pull.DOWN

# laptop development: the mock kit provides the same component objects
if (not RPi):
    mock_kit = MockKit()
    component_7seg = mock_kit.seg
    component_keypad = mock_kit.keypad
    component_wires = mock_kit.wires
    component_button_state = mock_kit.button_state
    component_button_RGB = mock_kit.button_rgb
    component_toggles = mock_kit.toggles

###########
# functions
###########
# generates the bomb's serial number
#  it should be made up of alphaneumeric characters, and include at least 3 digits and 3 letters
#  the sum of the digits should be in the range 1..15 to set the toggles target
#  the first three letters should be distinct and in the range 0..4 such that A=0, B=1, etc, to match the jumper wires
#  the last letter should be outside of the range
def genSerial():
    # set the digits (used in the toggle switches phase)
    serial_digits = []
    toggle_value = randint(1, 15)
    # the sum of the digits is the toggle value
    while (len(serial_digits) < 3 or toggle_value - sum(serial_digits) > 0):
        d = randint(0, min(9, toggle_value - sum(serial_digits)))
        serial_digits.append(d)

    # set the letters (used in the jumper wires phase)
    jumper_indexes = [ 0 ] * 5
    while (sum(jumper_indexes) < 3):
        jumper_indexes[randint(0, len(jumper_indexes) - 1)] = 1
    jumper_value = int("".join([ str(n) for n in jumper_indexes ]), 2)
    # the letters indicate which jumper wires must be "cut"
    jumper_letters = [ chr(i + 65) for i, n in enumerate(jumper_indexes) if n == 1 ]

    # form the serial number
    serial = [ str(d) for d in serial_digits ] + jumper_letters
    # and shuffle it
    shuffle(serial)
    # finally, add a final letter (F..Z)
    serial += [ choice([ chr(n) for n in range(70, 91) ]) ]
    # and make the serial number a string
    serial = "".join(serial)

    return serial, toggle_value, jumper_value

# generates the keypad combination from a keyword and rotation key
def genKeypadCombination():
    # encrypts a keyword using a rotation cipher
    def encrypt(keyword, rot):
        cipher = ""

        # encrypt each letter of the keyword using rot
        for c in keyword:
            cipher += chr((ord(c) - 65 + rot) % 26 + 65)

        return cipher

    # returns the keypad digits that correspond to the passphrase
    def digits(passphrase):
        combination = ""
        keys = [ None, None, "ABC", "DEF", "GHI", "JKL", "MNO", "PRS", "TUV", "WXY" ]

        # process each character of the keyword
        for c in passphrase:
            for i, k in enumerate(keys):
                if (k and c in k):
                    # map each character to its digit equivalent
                    combination += str(i)

        return combination

    # the list of keywords and matching passphrases
    keywords = { "BANDIT": "RIVER",\
                 "BUCKLE": "FADED",\
                 "CANOPY": "FOXES",\
                 "DEBATE": "THROW",\
                 "FIERCE": "TRICK",\
                 "GIFTED": "CYCLE",\
                 "IMPACT": "STOLE",\
                 "LONELY": "TOADY",\
                 "MIGHTY": "ALOOF",\
                 "NATURE": "CARVE",\
                 "REBORN": "CLIMB",\
                 "RECALL": "FEIGN",\
                 "SYSTEM": "LEAVE",\
                 "TAKING": "SPINY",\
                 "WIDELY": "BOUND",\
                 "ZAGGED": "YACHT" }
    # the rotation cipher key
    rot = randint(1, 25)

    # pick a keyword and matching passphrase
    keyword, passphrase = choice(list(keywords.items()))
    # encrypt the passphrase and get its combination
    cipher_keyword = encrypt(keyword, rot)
    combination = digits(passphrase)

    return keyword, cipher_keyword, rot, combination, passphrase

###############################
# generate the bomb's specifics
###############################
# generate the bomb's serial number (which also gets us the toggle and jumper target values)
#  serial: the bomb's serial number
#  toggles_target: the toggles phase defuse value
#  wires_target: the wires phase defuse value
serial, toggles_target, wires_target = genSerial()

# generate the combination for the keypad phase
#  keyword: the plaintext keyword for the lookup table
#  cipher_keyword: the encrypted keyword for the lookup table
#  rot: the key to decrypt the keyword
#  keypad_target: the keypad phase defuse value (combination)
#  passphrase: the target plaintext passphrase
keyword, cipher_keyword, rot, keypad_target, passphrase = genKeypadCombination()

# generate the color of the pushbutton (which determines how to defuse the phase)
button_color = choice(["R", "G", "B"])
# appropriately set the target (R is None)
button_target = None
# G is the first numeric digit in the serial number
if (button_color == "G"):
    button_target = [ n for n in serial if n.isdigit() ][0]
# B is the last numeric digit in the serial number
elif (button_color == "B"):
    button_target = [ n for n in serial if n.isdigit() ][-1]

###############################
# GAME SETTINGS (Spartan Lockdown)
###############################
from cipher import encrypt as rotor_encrypt

# ---- difficulty, read from the breakers (toggles) at boot ------------------
# Set the breakers BEFORE the program starts: breaker 1 up = Student (easy),
# breaker 2 up = Sysadmin (hard), both down = Staff (normal). The positions
# are then snapshotted, so "flipping" a breaker means moving it from here.
# BOMB_MODE=student|staff|sysadmin in the environment overrides the switches.
DIFFICULTY = {
    "STUDENT":  dict(countdown=360, strikes=5, hint=15, wordle_guesses=6, simon_length=5, jeopardy_window=40, morse_numbers=2),
    "STAFF":    dict(countdown=300, strikes=4, hint=30, wordle_guesses=6, simon_length=5, jeopardy_window=30, morse_numbers=2),
    "SYSADMIN": dict(countdown=240, strikes=3, hint=30, wordle_guesses=4, simon_length=6, jeopardy_window=20, morse_numbers=3),
}

def read_mode():
    forced = os.environ.get("BOMB_MODE", "").upper()
    if (forced in DIFFICULTY):
        return forced
    up = [bool(pin.value) for pin in component_toggles]
    if (up[1]):
        return "SYSADMIN"
    if (up[0]):
        return "STUDENT"
    return "STAFF"

MODE_NAME = read_mode()
_mode = DIFFICULTY[MODE_NAME]
COUNTDOWN = _mode["countdown"]
NUM_STRIKES = _mode["strikes"]

# ---- demo mode: a short round for the presentation --------------------------
# BOMB_DEMO=1 starts with some challenges already cleared and their breakers
# restored, on a 4:00 countdown, so a whole round fits a five-minute demo.
# BOMB_DEMO_SKIP="1,2" (the default) names the challenges that start cleared.
DEMO = os.environ.get("BOMB_DEMO") == "1"
DEMO_SKIP = []
if (DEMO):
    DEMO_SKIP = [int(n) for n in os.environ.get("BOMB_DEMO_SKIP", "1,2").split(",") if n.strip().isdigit()]
    COUNTDOWN = 240
    MODE_NAME = MODE_NAME + " DEMO"

# ---- the cipher step and the wires finale ---------------------------------
# one rotor digit per breaker, revealed when that breaker is restored
rotor_digits = [randint(0, 9) for _ in range(4)]
# the root hash: the keyword encrypted with the rotor digits (see cipher.py)
root_hash = rotor_encrypt(keyword, rotor_digits)

# the three compromised uplinks as wire indexes 0..4 (A..E), from the serial letters
wires_to_pull = [i for i in range(5) if (wires_target >> (4 - i)) & 1]
# pull order: an even first rotor digit means alphabetical, odd means reverse
wire_order = sorted(wires_to_pull, reverse=(rotor_digits[0] % 2 == 1))

# ---- time economy (seconds) -------------------------------------------------
TIME_HINT = _mode["hint"]  # pressing * on the keypad
TIME_BREAKER_TRIPPED = 45  # flipping a breaker whose challenge is not cleared
TIME_WRONG_WIRE = 20       # a wrong wire also costs a strike

# ---- escalation ---------------------------------------------------------------
ALERT_SECONDS = 60         # under this the terminal turns red and the 7-seg blinks
TICK_SPEEDUP = 0.15        # each strike shortens the countdown tick by this much
TICK_MIN = 0.55            # but never below this many real seconds per game second

# the keypad letters, as printed on the kit's keys (no Q, no Z)
KEYPAD_LETTERS = { 2: "ABC", 3: "DEF", 4: "GHI", 5: "JKL", 6: "MNO", 7: "PRS", 8: "TUV", 9: "WXY" }

# ---- challenge 1: Spartan Jeopardy ----------------------------------------------
# (clue, four answers, the number of the right one). Clues under 56 characters so
# they fit the terminal; answers under 14. Add more freely.
JEOPARDY_CLUES = [
    ("UT's Spartan mascot has a name. What is it?", ["Leonidas", "Spartacus", "Achilles", "Maximus"], 2),
    ("Plant Hall opened in 1891 as what?", ["A courthouse", "A train depot", "A hotel", "A hospital"], 3),
    ("How many minarets top Plant Hall?", ["Four", "Five", "Six", "Eight"], 3),
    ("Which river runs beside the UT campus?", ["Hillsborough", "Alafia", "Manatee", "Peace"], 1),
    ("In what year was the University of Tampa founded?", ["1891", "1911", "1931", "1951"], 3),
    ("Who built the Tampa Bay Hotel, now Plant Hall?", ["Henry Flagler", "Henry Plant", "Vicente Ybor", "John Sykes"], 2),
    ("UT athletics compete in which NCAA division?", ["Division I", "Division II", "Division III", "NAIA"], 2),
    ("UT's colours are black, gold and what?", ["Blue", "Green", "Red", "Purple"], 3),
    ("What does the Python keyword def do?", ["Deletes", "Defines a function", "Defaults", "Debugs"], 2),
    ("How many bits are in one byte?", ["4", "8", "16", "32"], 2),
    ("The first index of a Python list is which number?", ["-1", "0", "1", "None"], 2),
    ("The Raspberry Pi was created in which country?", ["USA", "Japan", "United Kingdom", "Germany"], 3),
    ("GPIO stands for general purpose what?", ["Input/Output", "Internet Order", "Integer Op", "Index Offset"], 1),
    ("Who is called the first computer programmer?", ["Alan Turing", "Ada Lovelace", "Grace Hopper", "Bill Gates"], 2),
    ("The Enigma machine was used in WWII by which country?", ["Britain", "Germany", "Japan", "Italy"], 2),
    ("Morse code is named after which inventor?", ["Samuel Morse", "Thomas Edison", "Nikola Tesla", "Marconi"], 1),
    ("In Python, what does the % operator return?", ["A percent", "The remainder", "The power", "The average"], 2),
    ("Binary 1010 equals which decimal number?", ["5", "8", "10", "12"], 3),
    ("Who created the Python language?", ["Linus Torvalds", "Guido van Rossum", "Dennis Ritchie", "James Gosling"], 2),
    ("HTTP status 404 means what?", ["OK", "Forbidden", "Not Found", "Server Error"], 3),
    ("Boolean logic is named after whom?", ["George Boole", "Blaise Pascal", "Isaac Newton", "Charles Babbage"], 1),
    ("What does RAM stand for?", ["Read All Memory", "Random Access Memory", "Rapid Array Mode", "Run And Make"], 2),
    ("Which symbol starts a comment in Python?", ["//", "#", "--", "/*"], 2),
    ("A 7-segment display draws a digit with how many bars?", ["5", "6", "7", "8"], 3),
    ("What does CPU stand for?", ["Core Power Unit", "Central Processing Unit", "Code Parse Unit", "Chip Program Unit"], 2),
    ("Which Python keyword loops over a list?", ["loop", "each", "for", "repeat"], 3),
    ("What does len() return?", ["The last item", "The number of items", "The length in bytes", "A list"], 2),
    ("Which Python type holds True or False?", ["int", "str", "bool", "bit"], 3),
]
JEOPARDY_TO_WIN = 3
JEOPARDY_REWARD = 20
JEOPARDY_WRONG = 15        # a wrong answer or a timed-out clue
JEOPARDY_WINDOW = _mode["jeopardy_window"]  # seconds to buzz in and answer

# ---- challenge 2: Morse relay ------------------------------------------------------
MORSE_CODE = { "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-",
               "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----." }
MORSE_DOT = 0.2            # seconds the LED is on for a dot
MORSE_DASH = 0.6           # and for a dash
MORSE_GAP = 0.2            # off time between the symbols of one digit
MORSE_DIGIT_GAP = 0.8      # off time between two digits
MORSE_LEAD_IN = 1.0        # pause before the first blink
MORSE_COLOR = "B"          # the LED colour used for the blinks
MORSE_TO_WIN = _mode["morse_numbers"]
MORSE_REWARD = 20
MORSE_WRONG = 15
MORSE_REPLAY = 5           # pressing the button replays the code

# ---- challenge 3: Wordle ----------------------------------------------------------
# five-letter words with no Q or Z (they are not on the keypad)
WORDLE_WORDS = [ "TAMPA", "PLANT", "SWORD", "ARMOR", "CODES", "BYTES", "LOGIC",
                 "INPUT", "ARRAY", "STACK", "DEBUG", "LOOPS", "FLOAT", "CACHE",
                 "CLASS", "PIXEL", "ROBOT", "MOUSE", "MACRO", "VIRUS", "PATCH",
                 "PROXY", "TOKEN", "LOGIN", "ADMIN", "ROUTE", "PORTS", "SHELL",
                 "BASIC", "DELTA", "SIGMA", "BRAVE", "CHESS", "CRANE", "EARTH",
                 "FLAME", "GHOST", "HONEY", "JUMBO", "KNIFE", "LEMON", "MANGO",
                 "NIGHT", "OCEAN", "PIANO", "RADIO", "SNAKE", "TIGER", "ULTRA",
                 "VIVID", "WHALE", "YOUTH", "BOARD", "CABLE", "CLOCK", "DRIVE",
                 "EMAIL", "FIELD", "GRAPH", "HOUSE", "INDEX", "LASER", "MODEM",
                 "NOTES", "ORBIT", "PRINT", "RESET", "SOUND", "TABLE", "UNTIL",
                 "VALUE", "WATCH", "SPEAR", "ARENA", "TORCH", "MEDAL", "BADGE",
                 "VAULT" ]
WORDLE_GUESSES = _mode["wordle_guesses"]
WORDLE_FIRST = choice(WORDLE_WORDS)   # the first word of the round, chosen at boot so the debug key can print it
WORDLE_REWARD = 30
WORDLE_BONUS = 10          # extra when solved in 3 guesses or fewer
WORDLE_WRONG = 5           # per wrong guess
WORDLE_FAIL = 30           # out of guesses (a new word is drawn)
WORDLE_HIT, WORDLE_NEAR, WORDLE_MISS = "#", "+", "."

# ---- challenge 4: Simon ---------------------------------------------------------------
# repeat the LED colour sequence on keys 1 (red) 2 (green) 3 (blue)
SIMON_LENGTH = _mode["simon_length"]
SIMON_REWARD = 25
SIMON_WRONG = 10
SIMON_ON = 0.5             # seconds each colour is lit
SIMON_OFF = 0.25           # gap between colours

# ---- hints, one line per challenge number ----------------------------------------
HINTS = { 1: "Press the button to buzz in, then press the answer digit 1-4.",
          2: "Two digits 1-9. Dot 0.2 s, dash 0.6 s. The playbook has the table.",
          3: "Type a 5-letter word as keypad digits, then #.",
          4: "1 = red, 2 = green, 3 = blue. Repeat the whole sequence each round." }

# ---- scoreboard, sound and images -----------------------------------------------------
_here = os.path.dirname(os.path.abspath(__file__))
SCORES_FILE = os.path.join(_here, "scores.json")
SCORES_SHOWN = 5
ASSETS_DIR = os.path.join(_here, "assets")
SOUNDS = { "click": "click.wav", "chime": "chime.wav", "clunk": "clunk.wav",
           "buzzer": "buzzer.wav", "dot": "dot.wav", "dash": "dash.wav",
           "heartbeat": "heartbeat.wav", "think": "think.wav", "buzz_in": "buzz_in.wav",
           "granted": "granted.wav", "recovered": "recovered.wav", "wiped": "wiped.wav",
           "music": "music.wav" }
IMAGE_RECOVERED = os.path.join(ASSETS_DIR, "recovered.png")
IMAGE_WIPED = os.path.join(ASSETS_DIR, "wiped.png")

if (DEBUG):
    print(f"Mode: {MODE_NAME} ({COUNTDOWN} s, {NUM_STRIKES} strikes)" + (f", demo skips {DEMO_SKIP}" if DEMO else ""))
    print(f"Serial number: {serial}")
    print(f"Toggles target: {bin(toggles_target)[2:].zfill(4)}/{toggles_target}")
    print(f"Wires target: {bin(wires_target)[2:].zfill(5)}/{wires_target} -> pull {['ABCDE'[i] for i in wire_order]}")
    print(f"Keypad target: {keypad_target}/{passphrase}/{keyword}/{cipher_keyword}(rot={rot})")
    print(f"Rotors: {rotor_digits} -> root hash {root_hash}")
    print(f"Button target: {button_target}")
    print(f"Wordle first word: {WORDLE_FIRST}/{''.join(str('22233344455566677778889999'[ord(c)-65]) for c in WORDLE_FIRST)}")

# set the bomb's LCD bootup text (the keyword is withheld until the breakers are restored)
boot_text = f"Booting UT-SRV-01...\n\x00\x00"\
            f"*Kernel v3.1.4-159 loaded.\n"\
            f"Initializing subsystems...\n\x00"\
            f"*System model: 102BOMBv4.2\n"\
            f"*Serial number: {serial}\n"\
            f"*Access level: {MODE_NAME}\n"\
            f"!! RANSOMWARE DETECTED !!\n\x00"\
            f"*Breakers 1-4 tripped. Uplinks compromised.\n"\
            f"*Root access revoked. Wipe scheduled.\n"\
            f"*{' '.join(ascii_uppercase)}\n"\
            f"*{' '.join([str(n % 10) for n in range(26)])}\n"\
            f"Prove you are a Spartan. Four challenges.\x00"
