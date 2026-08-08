# Phase-2 button test — soldered SW1-SW4 on the v2 shield (BRINGUP-V2.md)
# Copy to CIRCUITPY/code.py. Shield must NOT be mated to a powered A7S
# (RP2040 USB back-drives the +5V rail — dual-power rule).
#
# SW1..SW4 -> GP2..GP5, active-low, internal pull-ups.
# Watch output on the USB serial console (e.g. `screen /dev/ttyACM0 115200`;
# don't pipe through tr/grep — line buffering hides events).

import time
import board
import digitalio

PINS = {
    "SW1": board.GP2,
    "SW2": board.GP3,
    "SW3": board.GP4,
    "SW4": board.GP5,
}

buttons = {}
for name, pin in PINS.items():
    io = digitalio.DigitalInOut(pin)
    io.direction = digitalio.Direction.INPUT
    io.pull = digitalio.Pull.UP
    buttons[name] = io

state = {name: True for name in buttons}  # True = released (pulled up)
counts = {name: 0 for name in buttons}

print("button test running — press SW1..SW4 (Ctrl-C to stop)")
while True:
    for name, io in buttons.items():
        now = io.value
        if now != state[name]:
            state[name] = now
            if not now:  # fell -> pressed
                counts[name] += 1
                print("%s DOWN  (count=%d)" % (name, counts[name]))
            else:
                print("%s UP" % name)
            time.sleep(0.005)  # debounce
    time.sleep(0.001)
