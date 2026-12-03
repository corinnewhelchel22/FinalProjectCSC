#################################
# CSC 102 Defuse the Bomb Project
# Mock hardware for laptop development
# Team: Taylor, Deng, Corinne
#################################
#
# When bomb_configs.RPi is False, these fakes stand in for the Adafruit
# objects so that bomb.py runs on a laptop. Each fake exposes exactly the
# attributes the phase threads read or write on the real parts:
#
#   MockSeg7x4      .print(text) .brightness .blink_rate .fill(0)
#   MockKeypad      .pressed_keys            (list of keys currently held)
#   MockPin         .value                   (True/False, like DigitalInOut)
#
# The MockKit owns one of each and a small Tk window (the "KIT" panel) that
# draws their state and turns keyboard presses into hardware events:
#
#   0-9 * #    keypad taps            SPACE (hold)   the pushbutton
#   Z X C V    breakers 1-4 (toggles) A S D F G      pull / reinsert wire A-E
#
# Nothing in here is imported when RPi is True.

from collections import deque
from time import monotonic

# how long a keyboard tap "holds" a keypad key, in seconds
TAP_SECONDS = 0.15
# how often the panel redraws, in milliseconds
PANEL_REFRESH_MS = 100


class MockPin:
    """A GPIO pin. Inputs read .value; outputs are set through .value."""

    def __init__(self, value=False):
        self.value = value
        self.direction = None
        self.pull = None


class MockSeg7x4:
    """The 4-digit 7-segment display."""

    def __init__(self):
        self.text = ""
        self.brightness = 0.5
        self.blink_rate = 0

    def print(self, text):
        self.text = str(text)

    def fill(self, _value):
        self.text = ""


class MockKeypad:
    """The 3x4 matrix keypad. A keyboard tap holds the key for TAP_SECONDS."""

    def __init__(self):
        self._key = None
        self._held_until = 0.0

    def tap(self, key):
        self._key = key
        self._held_until = monotonic() + TAP_SECONDS

    @property
    def pressed_keys(self):
        if self._key is not None and monotonic() < self._held_until:
            return [self._key]
        return []


class MockKit:
    """All fake components plus the keyboard-driven panel."""

    # the keypad keys in the order the starter code declares them
    KEYPAD_KEYS = {"1": 1, "2": 2, "3": 3, "4": 4, "5": 5, "6": 6,
                   "7": 7, "8": 8, "9": 9, "0": 0, "*": "*", "#": "#"}
    TOGGLE_KEYS = {"z": 0, "x": 1, "c": 2, "v": 3}
    WIRE_KEYS = {"a": 0, "s": 1, "d": 2, "f": 3, "g": 4}

    def __init__(self):
        self.seg = MockSeg7x4()
        self.keypad = MockKeypad()
        # jumper wires: a connected wire reads True (3V3), a pulled one False
        self.wires = [MockPin(True) for _ in range(5)]
        # the pushbutton state pin: True while pressed
        self.button_state = MockPin(False)
        # the RGB pins are active-low: False means that colour is lit
        self.button_rgb = [MockPin(True) for _ in range(3)]
        # toggles start down: Staff mode (see read_mode in bomb_configs)
        self.toggles = [MockPin(False) for _ in range(4)]
        self._panel = None
        self._log = deque(maxlen=6)

    # ---- keyboard -> hardware -------------------------------------------------
    def attach(self, window):
        """Bind the keyboard to the fakes and open the KIT panel."""
        import tkinter as tk
        window.bind_all("<KeyPress>", self._on_press)
        window.bind_all("<KeyRelease>", self._on_release)
        self._panel = _Panel(tk, window, self)

    def _on_press(self, event):
        ch = event.char.lower() if event.char else ""
        if ch in self.KEYPAD_KEYS:
            self.keypad.tap(self.KEYPAD_KEYS[ch])
            self._log.append(f"keypad {ch}")
        elif ch == " ":
            if not self.button_state.value:
                self._log.append("button pressed")
            self.button_state.value = True
        elif ch in self.TOGGLE_KEYS:
            i = self.TOGGLE_KEYS[ch]
            self.toggles[i].value = not self.toggles[i].value
            self._log.append(f"breaker {i + 1} -> {'up' if self.toggles[i].value else 'down'}")
        elif ch in self.WIRE_KEYS:
            i = self.WIRE_KEYS[ch]
            self.wires[i].value = not self.wires[i].value
            self._log.append(f"wire {'ABCDE'[i]} {'inserted' if self.wires[i].value else 'pulled'}")

    def _on_release(self, event):
        if event.char == " ":
            self.button_state.value = False
            self._log.append("button released")

    # ---- state the panel draws -----------------------------------------------
    def led_color(self):
        r, g, b = (not p.value for p in self.button_rgb)
        name = {(1, 0, 0): "red", (0, 1, 0): "green", (0, 0, 1): "blue",
                (1, 1, 0): "yellow", (1, 0, 1): "magenta", (0, 1, 1): "cyan",
                (1, 1, 1): "white"}.get((int(r), int(g), int(b)), "")
        return name


class _Panel:
    """The KIT window: a live picture of the fake hardware."""

    def __init__(self, tk, window, kit):
        self._tk = tk
        self._kit = kit
        self._win = tk.Toplevel(window)
        self._win.title("KIT (mock hardware)")
        self._win.geometry("+40+560")
        self._win.resizable(False, False)
        mono = ("Courier New", 14)
        self._lines = tk.Label(self._win, font=mono, justify="left", anchor="w",
                               width=62, height=12, bg="#202020", fg="#e0e0e0")
        self._lines.pack(padx=8, pady=8)
        self._refresh()

    def _refresh(self):
        k = self._kit
        seg = k.seg.text or "    "
        blink = "  (blinking)" if k.seg.blink_rate else ""
        led = k.led_color() or "off"
        btn = "PRESSED " if k.button_state.value else "released"
        tog = "  ".join(f"[{i + 1} {'up ' if p.value else 'down'}]" for i, p in enumerate(k.toggles))
        wires = "  ".join(f"[{'ABCDE'[i]} {'in ' if p.value else 'OUT'}]" for i, p in enumerate(k.wires))
        log = "\n".join(k._log) or "-"
        text = (f"7-SEG   {seg}{blink}\n"
                f"LED     {led:8}   BUTTON {btn}\n"
                f"TOGGLES {tog}\n"
                f"WIRES   {wires}\n"
                f"\n"
                f"keys: 0-9 * #  keypad | SPACE hold = button\n"
                f"      Z X C V  breakers 1-4 | A S D F G wires A-E\n"
                f"\n{log}")
        self._lines["text"] = text
        self._win.after(PANEL_REFRESH_MS, self._refresh)
