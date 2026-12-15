#################################
# CSC 102 Defuse the Bomb Project
# Main program
# Team: Taylor, Deng, Corinne
#################################
#
# Spartan Lockdown. Ransomware has taken over UT-SRV-01 and started a wipe
# countdown. The player beats four challenges on the terminal, restores the
# four breakers (toggles) to uncover the rotor digits, decodes the root hash,
# types the root password, then reroutes the uplinks (wires) in order.
#
# The Bomb class owns the game: its state machine, the time economy, strikes,
# escalation, sound cues and what the terminal shows. The phase threads
# (bomb_phases.py) only report what the hardware did; the mini-games
# (minigames.py) only know their own rules. Run on the kit with RPi = True in
# bomb_configs.py, or on a laptop:
#
#     BOMB_MOCK=1 python3 bomb.py

# import the configs
import sys
from bomb_configs import *
# import the phases
from bomb_phases import *
# import the challenges
from minigames import GAMES, NAMES
from sound import SoundManager
from scoreboard import ScoreBoard

# how often the game loop runs, in milliseconds
TICK_MS = 100
# the story line shown when a breaker comes back
SUBSYSTEMS = ["grades database", "housing portal", "meal plan service", "campus wifi"]
# the idle LED: a slow colour cycle in the menu, a red blink under alert
LED_CYCLE = ["R", "G", "B"]
LED_CYCLE_SECONDS = 0.6
LED_ALERT_SECONDS = 0.3


class Bomb:
    # the game states
    MENU, CHALLENGE, ROOT, WIRES, INITIALS, WON, LOST = "MENU", "CHALLENGE", "ROOT", "WIRES", "INITIALS", "WON", "LOST"

    def __init__(self, gui):
        self.gui = gui
        self.state = self.MENU
        self.strikes_left = NUM_STRIKES
        # challenges won whose breaker has not been flipped yet
        self.cleared = set()
        # breaker indexes (0..3) that are up, with their rotor digit known
        self.restored = set()
        # breakers flipped before their challenge was cleared
        self.tripped = set()
        self.games = {}
        self.active = None
        self.footer = ""
        self.password = ""
        self.wire_progress = 0
        self.wire_bad = None
        self.wires_ready = False
        self.log = []
        # escalation and the senses
        self.escalation = 0
        self._alert = False
        self._led_i = 0
        self._led_next = 0.0
        self._led_on = False
        self.sound = SoundManager()
        # one line on the terminal says whether audio is working and, if not, why
        print(f"sound: {self.sound.reason}", file=sys.stderr)
        # the scoreboard and the initials entry at the end
        self.board = ScoreBoard(SCORES_FILE)
        self.initials = ""
        self._cur_key = None
        self._cur_i = 0
        self.final_time = 0
        self.rank = None
        self.entry = None

    # ---- setup ---------------------------------------------------------------
    # sets up the phase threads and starts the game loop
    def start(self):
        self.timer = Timer(component_7seg, COUNTDOWN)
        self.gui.setTimer(self.timer)
        self.keypad = Keypad(component_keypad)
        self.toggles = Toggles(component_toggles)
        self.wires = Wires(component_wires)
        self.button = Button(component_button_state, component_button_RGB)
        self.gui.setButton(self.button)
        # "flipped" means moved from where the switches are right now
        self.toggles.snapshot()
        # challenges that are not built, or skipped in demo mode, start with
        # their breaker restored (and their rotor digit shown)
        for n in range(1, 5):
            if (n in GAMES and n not in DEMO_SKIP):
                self.games[n] = GAMES[n](self)
            else:
                self.restored.add(n - 1)
        self.footer = "Pick a challenge. * = hint (costs time)"
        for thread in (self.timer, self.keypad, self.toggles, self.wires, self.button):
            thread.start()
        self.sound.music(True)
        self.gui.after(TICK_MS, self.check)

    # ---- the context the mini-games use -----------------------------------
    def add_time(self, seconds, why=""):
        self.timer.add_time(seconds)
        self.log.append(f"+{seconds}s {why}")

    def remove_time(self, seconds, why=""):
        self.timer.remove_time(seconds)
        self.log.append(f"-{seconds}s {why}")

    def set_led(self, color):
        self.button.set_color(color)

    def play(self, name):
        self.sound.play(name)

    def loop(self, name):
        self.sound.loop(name)

    def stop_sound(self, name):
        self.sound.stop(name)

    # the music steps aside for a challenge that needs the speaker to itself
    def music_pause(self, paused):
        self.sound.music_pause(paused)

    def music_duck(self, ducked):
        self.sound.music_duck(ducked)

    # ---- the game loop -------------------------------------------------------
    def check(self):
        if (self.state in (self.WON, self.LOST)):
            return
        if (self.state == self.INITIALS):
            self.check_initials()
            self.render()
            self.gui.after(TICK_MS, self.check)
            return
        # the countdown ran out
        if (self.timer.expired):
            self.finish(False, "The wipe completed.")
            return
        self.check_breakers()
        self.check_keys()
        self.check_button()
        self.check_wires()
        if (self.active):
            self.active.tick()
            self.check_won()
        self.escalate()
        self.idle_led()
        self.sound.tick(monotonic())
        self.render()
        if (self.state not in (self.WON, self.LOST)):
            self.gui.after(TICK_MS, self.check)

    # the breakers: restore, trip, reset
    def check_breakers(self):
        flipped = self.toggles.flipped()
        for i in sorted(flipped):
            if (i in self.restored or i in self.tripped):
                continue
            if ((i + 1) in self.cleared):
                self.cleared.discard(i + 1)
                self.restored.add(i)
                self.play("clunk")
                self.footer = (f"BREAKER {i + 1} RESTORED. Rotor {i + 1} = {rotor_digits[i]}. "
                               f"{SUBSYSTEMS[i]} online.")
            else:
                self.tripped.add(i)
                self.remove_time(TIME_BREAKER_TRIPPED, f"breaker {i + 1} tripped")
                self.play("buzzer")
                self.footer = f"BREAKER {i + 1} TRIPPED - challenge not cleared. Flip it back! -{TIME_BREAKER_TRIPPED} s"
        for i in sorted(self.tripped - flipped):
            self.tripped.discard(i)
            self.footer = f"Breaker {i + 1} reset."
        # all four up -> the root hash appears
        if (len(self.restored) == 4 and self.state in (self.MENU, self.CHALLENGE)):
            self.leave_challenge()
            self.state = self.ROOT
            self.password = ""
            self.play("chime")
            self.footer = "ALL BREAKERS RESTORED. Decode the root hash."

    # the keypad: menu choices, hints, game input, the password
    def check_keys(self):
        while (True):
            key = self.keypad.get_key()
            if (key is None):
                return
            self.play("click")
            # nothing responds while a tripped breaker is up
            if (self.tripped):
                self.footer = f"Flip breaker {min(self.tripped) + 1} back first."
                continue
            if (key == "*"):
                self.hint()
            elif (self.state == self.MENU):
                self.choose(key)
            elif (self.state == self.CHALLENGE):
                if (key == "0"):
                    self.leave_challenge()
                else:
                    self.active.handle_key(key)
            elif (self.state == self.ROOT):
                self.type_password(key)

    def choose(self, key):
        if (not key.isdigit() or int(key) not in NAMES):
            return
        n = int(key)
        if (n not in self.games):
            self.footer = f"Challenge {n} is offline. Breaker {n} already restored."
        elif (self.games[n].won):
            self.footer = (f"Challenge {n} already cleared." +
                           (f" Flip breaker {n}." if n in self.cleared else ""))
        else:
            self.active = self.games[n]
            self.state = self.CHALLENGE
            self.active.start()
            self.footer = f"{NAMES[n]}. 0 = back to menu, * = hint"

    # a cleared challenge sends the player to its breaker
    def check_won(self):
        if (self.active and self.active.won):
            n = self.active.number
            self.cleared.add(n)
            self.leave_challenge()
            self.play("chime")
            self.footer = f"CHALLENGE {n} CLEARED. Flip breaker {n}."

    def leave_challenge(self):
        if (self.active):
            self.active.stop()
            self.active = None
        if (self.state == self.CHALLENGE):
            self.state = self.MENU
            self.footer = "Pick a challenge."

    def hint(self):
        if (self.state == self.CHALLENGE):
            text = self.active.hint
        elif (self.state == self.ROOT):
            text = "Shift each letter BACK by rotor + position. Wheel is in the playbook."
        elif (self.state == self.WIRES):
            text = "Serial letters A-E name the uplinks. Rotor 1 even = A to E, odd = E to A."
        else:
            text = "Clear a challenge, then flip its breaker."
        self.remove_time(TIME_HINT, "hint")
        self.footer = f"HINT (-{TIME_HINT} s): {text}"

    def type_password(self, key):
        if (not key.isdigit()):
            return
        self.password += key
        if (self.password == keypad_target):
            self.state = self.WIRES
            self.wires_ready = False
            self.play("granted")
            self.footer = "ROOT ACCESS GRANTED. Reroute the uplinks."
        elif (self.password != keypad_target[:len(self.password)]):
            self.strike("wrong root password digit")
            self.password = ""

    # the pushbutton goes to the active challenge
    def check_button(self):
        while (True):
            event = self.button.get_event()
            if (event is None):
                return
            if (self.active):
                self.active.handle_button(event)

    # the uplinks: only in the final state
    def check_wires(self):
        if (self.state != self.WIRES):
            self.wires.events.clear()
            return
        if (not self.wires_ready):
            self.wires.events.clear()
            if (self.wires.pulled()):
                self.footer = "Reinsert every uplink to begin the reroute."
                return
            self.wires_ready = True
            self.wire_progress = 0
            self.wire_bad = None
        while (True):
            event = self.wires.get_event()
            if (event is None):
                return
            kind, i = event
            letter = "ABCDE"[i]
            if (kind == "insert"):
                if (i == self.wire_bad):
                    self.wire_bad = None
                    self.footer = f"Uplink {letter} reinserted. Continue."
                continue
            if (self.wire_bad is not None):
                self.footer = f"Reinsert uplink {'ABCDE'[self.wire_bad]} first."
                continue
            if (i == wire_order[self.wire_progress]):
                self.wire_progress += 1
                self.play("clunk")
                self.footer = f"Uplink {letter} isolated."
                if (self.wire_progress == len(wire_order)):
                    self.finish(True, "UPLINKS REROUTED. SERVER RECOVERED.")
                    return
            else:
                self.wire_bad = i
                self.remove_time(TIME_WRONG_WIRE, f"wrong wire {letter}")
                self.strike(f"wrong uplink {letter}")
                if (self.state != self.LOST):
                    self.footer = f"WRONG UPLINK {letter}. Strike, -{TIME_WRONG_WIRE} s. Reinsert it."

    # ---- escalation ------------------------------------------------------------
    # each strike makes the clock run faster and the heartbeat quicker; under
    # ALERT_SECONDS the terminal turns red and the 7-segment display blinks;
    # the last strike is sudden death
    def escalate(self):
        alert = self.timer.seconds < ALERT_SECONDS
        if (alert != self._alert):
            self._alert = alert
            component_7seg.blink_rate = 1 if alert else 0
            self.sound.heartbeat(max(self.escalation, 1) if alert else self.escalation)

    @property
    def sudden_death(self):
        return self.strikes_left == 1

    # the LED when no challenge owns it
    def idle_led(self):
        if (self.active or self.state not in (self.MENU, self.ROOT, self.WIRES)):
            return
        now = monotonic()
        if (now < self._led_next):
            return
        if (self._alert):
            self._led_on = not self._led_on
            self.set_led("R" if self._led_on else None)
            self._led_next = now + LED_ALERT_SECONDS
        else:
            self.set_led(LED_CYCLE[self._led_i])
            self._led_i = (self._led_i + 1) % len(LED_CYCLE)
            self._led_next = now + LED_CYCLE_SECONDS

    # ---- strikes and the end ---------------------------------------------
    def strike(self, why=""):
        self.strikes_left -= 1
        self.log.append(f"strike: {why}")
        self.play("buzzer")
        if (self.strikes_left <= 0):
            self.finish(False, "Too many strikes. The wipe completed.")
            return
        self.escalation += 1
        self.timer.set_speed(max(TICK_MIN, 1 - TICK_SPEEDUP * self.escalation))
        self.sound.heartbeat(self.escalation)

    def finish(self, success, headline):
        self.leave_challenge()
        self.footer = headline
        self.final_time = self.timer.seconds
        self.sound.music(False)
        self.sound.stop_all()
        if (success):
            # the keypad stays alive for the initials
            self.turn_off(keep_keypad=True)
            self.play("recovered")
            self.state = self.INITIALS
            self.initials = ""
            self._cur_key = None
            self.footer = "Enter your initials: tap a key to cycle its letters, # = next, * = erase"
            return
        self.state = self.LOST
        self.turn_off()
        self.play("wiped")
        self.gui.after(100, self.gui.conclusion, False, self.summary_lines(False))

    # the summary under the banner on the conclusion screen
    def summary_lines(self, success):
        m, s = divmod(max(0, self.final_time), 60)
        lines = [f"Time left {m:02d}:{s:02d}   Strikes left {self.strikes_left}   Mode {MODE_NAME}",
                 f"Serial {serial}   Rotors {' '.join(str(d) for d in rotor_digits)}   Root {passphrase}",
                 ""]
        if (success and self.rank):
            lines.append(f"Scoreboard rank {self.rank}" + ("  NEW TOP SCORE!" if self.rank == 1 else ""))
        lines += self.board.lines(SCORES_SHOWN, highlight=self.entry)
        return lines

    # ---- the initials entry (phone-style multi-tap on the keypad) ---------
    def check_initials(self):
        while (True):
            key = self.keypad.get_key()
            if (key is None):
                return
            self.play("click")
            self.type_initials(key)

    @property
    def current_letter(self):
        if (self._cur_key is None):
            return ""
        letters = KEYPAD_LETTERS[int(self._cur_key)]
        return letters[self._cur_i % len(letters)]

    def type_initials(self, key):
        if (key == "*"):
            if (self._cur_key is not None):
                self._cur_key = None
            else:
                self.initials = self.initials[:-1]
        elif (key == "#"):
            if (self._cur_key is not None):
                self.initials += self.current_letter
                self._cur_key = None
            if (len(self.initials) == 3):
                self.save_score()
        elif (key.isdigit() and int(key) in KEYPAD_LETTERS):
            if (key == self._cur_key):
                self._cur_i += 1
            else:
                if (self._cur_key is not None):
                    self.initials += self.current_letter
                if (len(self.initials) >= 3):
                    self._cur_key = None
                    return
                self._cur_key = key
                self._cur_i = 0

    def save_score(self):
        self.rank = self.board.add(self.initials, self.final_time, self.strikes_left, MODE_NAME)
        self.entry = self.board.scores[self.rank - 1]
        self.state = self.WON
        self.keypad._running = False
        self.gui.after(100, self.gui.conclusion, True, self.summary_lines(True))

    # turns off the bomb
    def turn_off(self, keep_keypad=False):
        for thread in (self.timer, self.toggles, self.wires, self.button):
            thread._running = False
        if (not keep_keypad):
            self.keypad._running = False
        # turn off the 7-segment display
        component_7seg.blink_rate = 0
        component_7seg.fill(0)
        # turn off the pushbutton's LED
        self.button.set_color(None)

    # ---- the terminal ----------------------------------------------------------
    def breakers_line(self):
        cells = []
        rotors = []
        for i in range(4):
            cells.append(f"[{i + 1} {'on ' if i in self.restored else 'off'}]")
            rotors.append(str(rotor_digits[i]) if i in self.restored else "_")
        return f"BREAKERS {' '.join(cells)}   rotors {' '.join(rotors)}"

    def body(self):
        if (self.state == self.CHALLENGE):
            return self.active.render()
        if (self.state == self.ROOT):
            return [f"ROOT HASH: {root_hash}      rotors {' '.join(str(d) for d in rotor_digits)}",
                    "",
                    "Decode the hash with the playbook wheel, look up",
                    "the passphrase, type its keypad digits.",
                    "",
                    f"root password: {self.password}_"]
        if (self.state == self.WIRES):
            done = [ "ABCDE"[i] for i in wire_order[:self.wire_progress] ]
            slots = done + ["_"] * (len(wire_order) - len(done))
            return ["REROUTE THE UPLINKS",
                    f"Serial {serial}      rotor 1 = {rotor_digits[0]} "
                    f"({'even' if rotor_digits[0] % 2 == 0 else 'odd'})",
                    "",
                    "Pull the compromised uplinks, one at a time,",
                    "in the order the playbook gives.",
                    "",
                    f"isolated: {' '.join(slots)}"]
        if (self.state == self.INITIALS):
            shown = self.initials + self.current_letter
            shown = (shown + "___")[:3]
            m, s = divmod(max(0, self.final_time), 60)
            return ["SERVER RECOVERED. Sign the maintenance log.",
                    f"Time left {m:02d}:{s:02d}   strikes left {self.strikes_left}",
                    "",
                    f"  initials: {' '.join(shown)}",
                    "",
                    "  tap a digit to cycle its letters (2 = A B C ...)",
                    "  # = keep the letter   * = erase"]
        # the menu
        lines = ["CHALLENGES                    press 1-4 to start"]
        for n in range(1, 5):
            if (n not in self.games):
                status = "demo: cleared, breaker on" if n in DEMO_SKIP else "offline (breaker restored)"
            elif (n in self.cleared):
                status = f"cleared -> flip breaker {n}"
            elif (self.games[n].won):
                status = "cleared, breaker on"
            else:
                status = "open"
            lines.append(f"  {n} {NAMES[n]:<18} {status}")
        return lines

    def render(self):
        self.gui.set_timer(str(self.timer))
        self.gui.set_strikes(self.strikes_left)
        self.gui.set_mode(MODE_NAME + ("  !! SUDDEN DEATH !!" if self.sudden_death and self.state != self.INITIALS else ""))
        self.gui.set_breakers(self.breakers_line())
        self.gui.set_body(self.body())
        self.gui.set_footer(self.footer)
        self.gui.set_alert(self._alert and self.state != self.INITIALS)


###########
# functions
###########
# generates the bootup sequence on the LCD
def bootup(n=0):
    # if we're not animating (or we're at the end of the bootup text)
    if (not ANIMATE or n == len(boot_text)):
        # if we're not animating, render the entire text at once (and don't process \x00)
        if (not ANIMATE):
            gui._lscroll["text"] = boot_text.replace("\x00", "")
        # configure the remaining GUI widgets and start the game
        gui.setup()
        bomb.start()
    # if we're animating
    else:
        # add the next character (but don't render \x00 since it specifies a longer pause)
        if (boot_text[n] != "\x00"):
            gui._lscroll["text"] += boot_text[n]

        # scroll the next character after a slight delay (\x00 is a longer delay)
        gui.after(25 if boot_text[n] != "\x00" else 750, bootup, n + 1)


######
# MAIN
######
if (__name__ == "__main__"):
    # initialize the LCD GUI
    window = Tk()
    gui = Lcd(window)
    # on a laptop, the mock kit turns keyboard presses into hardware events
    if (not RPi):
        mock_kit.attach(window)

    bomb = Bomb(gui)
    # Escape quits cleanly from anywhere: display and LED off, window closed
    window.bind("<Escape>", lambda event: gui.quit())

    # "boot" the bomb
    gui.after(1000, bootup)

    # display the LCD GUI
    window.mainloop()
