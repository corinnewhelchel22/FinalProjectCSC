#################################
# CSC 102 Defuse the Bomb Project
# GUI and Phase class definitions
# Team: Taylor, Deng, Corinne
#################################
#
# Spartan Lockdown. The Lcd class is the maintenance terminal. The phase
# threads watch one component each and hand what happened to the Bomb class
# (bomb.py) through small event queues, so the game rules live in one place:
#
#   Timer    counts down; add_time() / remove_time() are the time economy
#   Keypad   a queue of key taps (get_key)
#   Toggles  the breakers: snapshot() at boot, flipped() = changed since then
#   Wires    the uplinks: events ("pull", i) / ("insert", i), pulled() set
#   Button   events ("press", t) / ("release", t); set_color() drives the LED

# import the configs
from bomb_configs import *
# other imports
from tkinter import *
import tkinter
from threading import Thread
from time import sleep, monotonic
from collections import deque
import os
import sys

# the terminal's colours
TERMINAL_BG = "black"
TERMINAL_FG = "#00ff00"
TERMINAL_ALERT = "#ff4040"
TERMINAL_FONT = ("Courier New", 18)
BODY_FONT = ("Courier New", 16)
BODY_LINES = 9

#########
# classes
#########
# the LCD display GUI: the maintenance terminal
class Lcd(Frame):
    def __init__(self, window):
        super().__init__(window, bg=TERMINAL_BG)
        # fullscreen on the kit (set after the window is mapped, which the Pi's
        # desktop needs, as in the instructor's starter); a small window on a laptop
        window.title("UT-SRV-01")
        if (RPi):
            window.after(500, window.attributes, "-fullscreen", True)
        else:
            window.geometry("800x480+40+40")
        # we need to know about the timer (7-segment display) to be able to pause/unpause it
        self._timer = None
        # we need to know about the pushbutton to turn off its LED when the program exits
        self._button = None
        self._labels = []
        # setup the initial "boot" GUI
        self.setupBoot()

    # sets up the LCD "boot" GUI
    def setupBoot(self):
        # set column weights
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        # the scrolling informative "boot" text
        self._lscroll = Label(self, bg=TERMINAL_BG, fg="white", font=("Courier New", 14), text="", justify=LEFT)
        self._lscroll.grid(row=0, column=0, columnspan=2, sticky=W)
        self.pack(fill=BOTH, expand=True)

    # a terminal label with the house style
    def _label(self, text, font=TERMINAL_FONT, **grid):
        label = Label(self, bg=TERMINAL_BG, fg=TERMINAL_FG, font=font, text=text, justify=LEFT, anchor=W)
        label.grid(**grid)
        self._labels.append(label)
        return label

    # sets up the LCD GUI (the terminal)
    def setup(self):
        self._lscroll["text"] = ""
        self._lscroll.grid_forget()
        # row 0: header
        self._lheader = self._label("UT-SRV-01  MAINTENANCE TERMINAL", row=0, column=0, sticky=W, padx=8)
        self._lmode = self._label(f"mode: {MODE_NAME}", row=0, column=1, sticky=E, padx=8)
        # row 1: countdown and strikes
        self._ltimer = self._label("WIPE IN --:--", row=1, column=0, sticky=W, padx=8)
        self._lstrikes = self._label("strikes: -", row=1, column=1, sticky=E, padx=8)
        # row 2: breakers and rotors
        self._lbreakers = self._label("", row=2, column=0, columnspan=2, sticky=W, padx=8)
        # row 3: a rule
        self._label("-" * 56, row=3, column=0, columnspan=2, sticky=W, padx=8)
        # row 4: the body (the active challenge, the password prompt, the wire puzzle)
        self._lbody = self._label("", font=BODY_FONT, row=4, column=0, columnspan=2, sticky=NW, padx=8)
        self._lbody["height"] = BODY_LINES
        self._lbody["anchor"] = NW
        self._lbody["wraplength"] = 784
        # row 5: the footer (intel, hints, warnings); long lines wrap instead of running off
        self._lfooter = self._label("", row=5, column=0, columnspan=2, sticky=W, padx=8)
        self._lfooter["wraplength"] = 784
        if (SHOW_BUTTONS):
            # the pause button (pauses the timer)
            self._bpause = tkinter.Button(self, bg="red", fg="white", font=TERMINAL_FONT, text="Pause", anchor=CENTER, command=self.pause)
            self._bpause.grid(row=6, column=0, pady=10)
            # the quit button
            self._bquit = tkinter.Button(self, bg="red", fg="white", font=TERMINAL_FONT, text="Quit", anchor=CENTER, command=self.quit)
            self._bquit.grid(row=6, column=1, pady=10)

    # ---- what the Bomb class writes each tick ----------------------------
    def set_timer(self, text):
        self._ltimer["text"] = f"WIPE IN {text}"

    def set_strikes(self, n):
        self._lstrikes["text"] = f"strikes: {n}"

    def set_breakers(self, text):
        self._lbreakers["text"] = text

    def set_body(self, lines):
        self._lbody["text"] = "\n".join(lines[:BODY_LINES])

    def set_footer(self, text):
        self._lfooter["text"] = text

    def set_mode(self, text):
        self._lmode["text"] = f"mode: {text}"

    # switches the whole terminal between the calm and the alert colour
    def set_alert(self, alert):
        fg = TERMINAL_ALERT if alert else TERMINAL_FG
        for label in self._labels:
            label["fg"] = fg

    # lets us pause/unpause the timer (7-segment display)
    def setTimer(self, timer):
        self._timer = timer

    # lets us turn off the pushbutton's RGB LED
    def setButton(self, button):
        self._button = button

    # pauses the timer
    def pause(self):
        if (self._timer):
            self._timer.pause()

    # setup the conclusion GUI (explosion/defusion)
    def conclusion(self, success=False, lines=None):
        # destroy/clear widgets that are no longer needed
        for label in self._labels:
            label.destroy()
        self._labels = []
        if (SHOW_BUTTONS):
            self._bpause.destroy()
            self._bquit.destroy()

        # the headline: the UT-coloured banner image when it exists, else text
        headline = "SERVER RECOVERED" if success else "DATA WIPED"
        image_path = IMAGE_RECOVERED if success else IMAGE_WIPED
        self._image = None
        try:
            self._image = PhotoImage(file=image_path)
        except Exception:
            self._image = None
        if (self._image):
            self._lresult = Label(self, bg=TERMINAL_BG, image=self._image)
        else:
            self._lresult = Label(self, bg=TERMINAL_BG, fg=(TERMINAL_FG if success else TERMINAL_ALERT),
                                  font=("Courier New", 36, "bold"), text=headline)
        self._lresult.grid(row=0, column=0, columnspan=2, pady=(16, 6))
        self._ldetail = Label(self, bg=TERMINAL_BG, fg="white", font=("Courier New", 14),
                              text="\n".join(lines or []), justify=LEFT)
        self._ldetail.grid(row=1, column=0, columnspan=2, pady=4)
        # the retry button
        self._bretry = tkinter.Button(self, bg="red", fg="white", font=TERMINAL_FONT, text="Retry", anchor=CENTER, command=self.retry)
        self._bretry.grid(row=2, column=0, pady=12)
        # the quit button
        self._bquit = tkinter.Button(self, bg="red", fg="white", font=TERMINAL_FONT, text="Quit", anchor=CENTER, command=self.quit)
        self._bquit.grid(row=2, column=1, pady=12)

    # re-attempts the bomb (after an explosion or a successful defusion)
    def retry(self):
        # re-launch the program (and exit this one)
        os.execv(sys.executable, ["python3"] + [sys.argv[0]])
        exit(0)

    # quits the GUI, resetting some components
    def quit(self):
        if (self._timer):
            # turn off the 7-segment display
            self._timer._running = False
            self._timer._component.blink_rate = 0
            self._timer._component.fill(0)
        if (self._button):
            # turn off the pushbutton's LED
            self._button.set_color(None)
        # exit the application
        exit(0)

# template (superclass) for various bomb components/phases
class PhaseThread(Thread):
    def __init__(self, name, component=None, target=None):
        super().__init__(name=name, daemon=True)
        # phases have an electronic component (which usually represents the GPIO pins)
        self._component = component
        # phases have a target value (e.g., a specific combination on the keypad, the proper jumper wires to "cut", etc)
        self._target = target
        # phases can be successfully defused
        self._defused = False
        # phases can be failed (which result in a strike)
        self._failed = False
        # phases have a value (e.g., a pushbutton can be True/Pressed or False/Released, several jumper wires can be "cut"/False, etc)
        self._value = None
        # phase threads are either running or not
        self._running = False

# the timer phase: the wipe countdown
class Timer(PhaseThread):
    def __init__(self, component, initial_value, name="Timer"):
        super().__init__(name, component)
        # the default value is the specified initial value
        self._value = initial_value
        # is the timer paused?
        self._paused = False
        # initialize the timer's minutes/seconds representation
        self._min = ""
        self._sec = ""
        # by default, each tick is 1 second (escalation shortens it)
        self._interval = 1
        # set when the countdown reaches zero
        self._expired = False

    # runs the thread
    def run(self):
        self._running = True
        while (self._running):
            if (not self._paused):
                # update the timer and display its value on the 7-segment display
                self._update()
                self._component.print(str(self))
                # wait one tick and continue
                sleep(self._interval)
                # the timer has expired -> phase failed (explode)
                if (self._value <= 0):
                    self._expired = True
                    self._running = False
                    break
                self._value -= 1
            else:
                sleep(0.1)

    # updates the timer (only internally called)
    def _update(self):
        self._min = f"{self._value // 60}".zfill(2)
        self._sec = f"{self._value % 60}".zfill(2)

    # the time economy
    def add_time(self, seconds):
        self._value += seconds

    # escalation: real seconds per countdown second (1 = normal, less = faster)
    def set_speed(self, interval):
        self._interval = max(0.1, float(interval))

    @property
    def interval(self):
        return self._interval

    def remove_time(self, seconds):
        self._value = max(0, self._value - seconds)

    @property
    def seconds(self):
        return self._value

    @property
    def expired(self):
        return self._expired

    # pauses and unpauses the timer
    def pause(self):
        # toggle the paused state
        self._paused = not self._paused
        # blink the 7-segment display when paused
        self._component.blink_rate = (2 if self._paused else 0)

    # returns the timer as a string (mm:ss)
    def __str__(self):
        return f"{self._min}:{self._sec}"

# the keypad phase: a queue of key taps for the Bomb class to consume
class Keypad(PhaseThread):
    def __init__(self, component, name="Keypad"):
        super().__init__(name, component)
        self._queue = deque()
        self._value = ""

    # runs the thread
    def run(self):
        self._running = True
        while (self._running):
            # process keys when keypad key(s) are pressed
            if (self._component.pressed_keys):
                key = ""
                # debounce: wait for the release, keeping the first key seen
                while (self._component.pressed_keys):
                    try:
                        # just grab the first key pressed if more than one were pressed
                        key = key or str(self._component.pressed_keys[0])
                    except (IndexError, TypeError):
                        pass
                    sleep(0.05)
                if (key):
                    self._queue.append(key)
                    self._value = key
            sleep(0.05)

    # the next tapped key, or None
    def get_key(self):
        return self._queue.popleft() if self._queue else None

    # drops any taps not yet consumed
    def clear(self):
        self._queue.clear()

    # returns the last key as a string
    def __str__(self):
        return self._value

# a phase whose component is a row of input pins read as a binary number
class NumericPhase(PhaseThread):
    def __init__(self, name, component, target=None):
        super().__init__(name, component, target)
        self._value = self.read()
        self._prev_value = self._value

    # the pins as a tuple of booleans, pin 0 first
    def read(self):
        return tuple(bool(pin.value) for pin in self._component)

    # the pins as a binary string (pin 0 is the most significant bit)
    def bits(self):
        return "".join("1" if v else "0" for v in self._value)

    # the pins as an integer
    def number(self):
        return int(self.bits(), 2)

    # subclasses say what to do when the pins change
    def changed(self, prev, now):
        pass

    # runs the thread
    def run(self):
        self._running = True
        while (self._running):
            now = self.read()
            if (now != self._value):
                prev = self._value
                self._value = now
                self.changed(prev, now)
            sleep(0.05)

    def __str__(self):
        return self.bits()

# the toggle switches phase: the four breakers
class Toggles(NumericPhase):
    def __init__(self, component, name="Toggles"):
        super().__init__(name, component)
        self._snapshot = self._value

    # remembers the switches' positions so "flipped" means "moved since boot"
    def snapshot(self):
        self._snapshot = self.read()
        self._value = self._snapshot

    # the breaker indexes (0..3) that differ from the snapshot
    def flipped(self):
        return {i for i, (a, b) in enumerate(zip(self._snapshot, self._value)) if a != b}

# the jumper wires phase: the five uplinks
class Wires(NumericPhase):
    def __init__(self, component, name="Wires"):
        super().__init__(name, component)
        self.events = deque()

    # a wire that goes False was pulled, one that goes True was reinserted
    def changed(self, prev, now):
        for i, (a, b) in enumerate(zip(prev, now)):
            if (a and not b):
                self.events.append(("pull", i))
            elif (b and not a):
                self.events.append(("insert", i))

    # the wire indexes (0..4) currently pulled
    def pulled(self):
        return {i for i, v in enumerate(self._value) if not v}

    # the next wire event, or None
    def get_event(self):
        return self.events.popleft() if self.events else None

    def __str__(self):
        return " ".join(f"{'ABCDE'[i]}{'-' if not v else '+'}" for i, v in enumerate(self._value))

# the pushbutton phase: buzzer, Morse transmitter and Simon lamp
class Button(PhaseThread):
    def __init__(self, component_state, component_rgb, name="Button"):
        super().__init__(name, component_state)
        # the default value is False/Released
        self._value = False
        # we need the pushbutton's RGB pins to set its color
        self._rgb = component_rgb
        self._color = None
        self.events = deque()

    # lights the LED: "R", "G", "B", a combination like "RG", or None for off
    def set_color(self, color):
        self._color = color
        color = color or ""
        self._rgb[0].value = "R" not in color
        self._rgb[1].value = "G" not in color
        self._rgb[2].value = "B" not in color

    @property
    def color(self):
        return self._color

    @property
    def pressed(self):
        return self._value

    # runs the thread
    def run(self):
        self._running = True
        while (self._running):
            # get the pushbutton's state
            now = bool(self._component.value)
            if (now != self._value):
                self._value = now
                self.events.append(("press" if now else "release", monotonic()))
            sleep(0.05)

    # the next button event, or None
    def get_event(self):
        return self.events.popleft() if self.events else None

    # returns the pushbutton's state as a string
    def __str__(self):
        return "Pressed" if self._value else "Released"
