# A7S cyberdeck input firmware v2 — full control set -> UART2 event link
# Copy to CIRCUITPY/code.py.  (Reflash needs a laptop: the A7S can't program the
# RP2040 over UART — see backplane/BRINGUP-V2.md. Unmate the shield first.)
#
# The RP2040 is a DUMB REPORTER: it emits raw physical events; all meaning
# (which button = which action, joystick nav vs pointer) is assigned host-side
# by deck-input-daemon.py + the fb HMI. See cyberdeck-tui/docs/fb-input.md.
#
# Protocol (115200 8N1, GP0=TX -> A7S PB1/UART2-RX, GP1=RX <- A7S PB0/UART2-TX):
#   "Bn:D\n" / "Bn:U\n"  button n (1..8) pressed / released
#   "E:+\n" / "E:-\n"    encoder one detent CW / CCW
#   "J:x,y\n"            joystick raw (0..1023 each, centre ~512); sent while
#                        off-centre (rate-limited) + one centred sample on return
#   "HB\n"               heartbeat every 5 s (link-alive marker)
# Events also mirror to USB serial when connected (bench debug).
#
# Pins (backplane SCHEMATIC.md §6):
#   B1..B4 = SW1..SW4  GP2..GP5   (context buttons under the screen)
#   B5,B6  = BTN5,BTN6 GP6,GP7    (off-board — default A/B = Select/Back)
#   B7     = JOY_SW    GP8        (joystick click)
#   B8     = ENC_SW    GP11       (encoder click)
#   encoder ENC_A/ENC_B           GP12/GP13
#   joystick JOY_X/JOY_Y (ADC)    GP26/GP27

import time

import analogio
import board
import busio
import digitalio
import neopixel_write
import rotaryio

uart = busio.UART(tx=board.GP0, rx=board.GP1, baudrate=115200, timeout=0)

px = digitalio.DigitalInOut(board.GP16)
px.direction = digitalio.Direction.OUTPUT


def led(g, r, b):
    neopixel_write.neopixel_write(px, bytearray([g, r, b]))


# --- buttons (active-low, internal pull-ups) ---------------------------------
BTN_PINS = {
    1: board.GP2,
    2: board.GP3,
    3: board.GP4,
    4: board.GP5,
    5: board.GP6,
    6: board.GP7,
    7: board.GP8,
    8: board.GP11,
}
buttons = {}
for n, pin in BTN_PINS.items():
    io = digitalio.DigitalInOut(pin)
    io.direction = digitalio.Direction.INPUT
    io.pull = digitalio.Pull.UP
    buttons[n] = io
state = {n: True for n in buttons}  # True = released (pulled up)

# --- encoder (rotaryio gives 1 count/detent by default) ----------------------
encoder = rotaryio.IncrementalEncoder(board.GP12, board.GP13)
enc_last = encoder.position

# --- analog joystick ---------------------------------------------------------
joy_x = analogio.AnalogIn(board.GP26)
joy_y = analogio.AnalogIn(board.GP27)
JOY_DEADZONE = 40  # +/- around centre (in 0..1023 units) treated as centred
JOY_INTERVAL = 0.04  # min seconds between joystick reports while off-centre
CENTRE = 512
joy_offcentre = False
joy_last = 0.0


def scale_adc(v):
    # analogio is 16-bit (0..65535); report 0..1023 to keep messages small
    return v >> 6


def emit(s):
    uart.write(s.encode())
    print(s, end="")  # USB debug mirror


emit("HB\n")
last_hb = time.monotonic()
last_beat = time.monotonic()
beat = False
flash_until = 0.0

while True:
    now = time.monotonic()

    if now - last_hb >= 5.0:
        emit("HB\n")
        last_hb = now

    # gentle green heartbeat; blue flash on any event
    if now >= flash_until and now - last_beat >= 0.5:
        beat = not beat
        led(25 if beat else 0, 0, 0)
        last_beat = now

    active = False

    # buttons
    for n, io in buttons.items():
        v = io.value
        if v != state[n]:
            state[n] = v
            emit("B%d:%s\n" % (n, "U" if v else "D"))
            active = True

    # encoder — one line per detent of travel
    pos = encoder.position
    while pos != enc_last:
        step = 1 if pos > enc_last else -1
        emit("E:+\n" if step > 0 else "E:-\n")
        enc_last += step
        active = True

    # joystick — report while off-centre (rate-limited), once on return to centre
    x = scale_adc(joy_x.value)
    y = scale_adc(joy_y.value)
    off = abs(x - CENTRE) > JOY_DEADZONE or abs(y - CENTRE) > JOY_DEADZONE
    if off:
        if now - joy_last >= JOY_INTERVAL:
            emit("J:%d,%d\n" % (x, y))
            joy_last = now
            joy_offcentre = True
            active = True
    elif joy_offcentre:  # just returned to centre — tell the host to stop
        emit("J:%d,%d\n" % (CENTRE, CENTRE))
        joy_offcentre = False
        active = True

    if active:
        led(0, 0, 40)
        flash_until = now + 0.08

    time.sleep(0.002)
