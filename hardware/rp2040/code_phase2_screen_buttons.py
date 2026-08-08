# Phase-2 combined test — RP2040 alive + SW1-SW4 + standalone TFT check.
# Copy to CIRCUITPY/code.py. Shield must NOT be mated to a powered A7S.
#
# What it proves, with the shield powered ONLY from the RP2040-Zero's USB-C:
#   1. RP2040 powered/running  -> onboard WS2812 blinks green forever (visible
#      with no USB console — also how you'll see it's alive later on A7S power).
#   2. Buttons                 -> SW1..SW4 (GP2..GP5, active-low) print DOWN/UP.
#   3. Screen (OPTIONAL)       -> TFT module wired to the unpopulated solder-field
#      holes shows red/green/blue bars. Harmless no-op if nothing is wired.
#
# Optional TFT jumper map (TFT module OUT of the J3 socket, dupont/tack wires):
#   TFT 1 VCC   -> J12 hole 1  (+5V)
#   TFT 2 GND   -> J12 hole 8  (or J10.4 / J11.3)
#   TFT 3 CS    -> J10 hole 1  (ENC_A,  GP9)
#   TFT 4 RESET -> J10 hole 2  (ENC_B,  GP10)
#   TFT 5 DC    -> J10 hole 3  (ENC_SW, GP11)
#   TFT 6 SDI   -> J11 hole 2  (BTN6,   GP7 = SPI0 MOSI)
#   TFT 7 SCK   -> J11 hole 1  (BTN5,   GP6 = SPI0 SCK)
#   TFT 8 LED   -> J8  hole 5  (JOY_SW, GP8)
#   TFT 9 SDO   -> leave unconnected
# Touch pins 10-14: not tested here (touch is A7S-side, Phase 4).

import time
import board
import busio
import digitalio
import neopixel_write

# --- 1. heartbeat (RP2040-Zero onboard WS2812 on GP16) -----------------------
px = digitalio.DigitalInOut(board.GP16)
px.direction = digitalio.Direction.OUTPUT
def heartbeat(on):
    # GRB order; dim green when on
    neopixel_write.neopixel_write(px, bytearray([25, 0, 0] if on else [0, 0, 0]))

# --- 2. buttons --------------------------------------------------------------
PINS = {"SW1": board.GP2, "SW2": board.GP3, "SW3": board.GP4, "SW4": board.GP5}
buttons = {}
for name, pin in PINS.items():
    io = digitalio.DigitalInOut(pin)
    io.direction = digitalio.Direction.INPUT
    io.pull = digitalio.Pull.UP
    buttons[name] = io
state = {n: True for n in buttons}
counts = {n: 0 for n in buttons}

# --- 3. TFT color bars (raw ILI9341, no libraries) ---------------------------
def tft_test():
    cs = digitalio.DigitalInOut(board.GP9)
    rst = digitalio.DigitalInOut(board.GP10)
    dc = digitalio.DigitalInOut(board.GP11)
    bl = digitalio.DigitalInOut(board.GP8)
    for io in (cs, rst, dc, bl):
        io.direction = digitalio.Direction.OUTPUT
    bl.value = True   # backlight on — first visible sign the module has power
    cs.value = True

    spi = busio.SPI(clock=board.GP6, MOSI=board.GP7)
    while not spi.try_lock():
        pass
    spi.configure(baudrate=24_000_000)

    def cmd(c, data=b""):
        cs.value = False
        dc.value = False
        spi.write(bytes([c]))
        if data:
            dc.value = True
            spi.write(data)
        cs.value = True

    # hard reset
    rst.value = False; time.sleep(0.02)
    rst.value = True;  time.sleep(0.12)

    cmd(0x01); time.sleep(0.15)          # SWRESET
    cmd(0x11); time.sleep(0.12)          # SLPOUT
    cmd(0x3A, b"\x55")                   # COLMOD 16bpp
    cmd(0x36, b"\x28")                   # MADCTL landscape BGR
    cmd(0x29); time.sleep(0.02)          # DISPON

    # full-window address (landscape 320x240)
    cmd(0x2A, b"\x00\x00\x01\x3f")       # CASET 0..319
    cmd(0x2B, b"\x00\x00\x00\xef")       # PASET 0..239
    cmd(0x2C)                            # RAMWR
    dc.value = True
    cs.value = False
    # 3 vertical bars: red, green, blue (RGB565 big-endian)
    bars = (b"\xf8\x00", b"\x07\xe0", b"\x00\x1f")
    line = b"".join(bars[(x * 3) // 320] * 1 for x in range(320))
    for _ in range(240):
        spi.write(line)
    cs.value = True
    spi.unlock()
    print("TFT: init + color bars sent (red|green|blue). Backlight ON (GP8).")

try:
    tft_test()
except Exception as e:  # not wired / partial wiring — carry on with buttons
    print("TFT test skipped/failed:", repr(e))

# --- main loop ---------------------------------------------------------------
print("phase-2 test running — heartbeat blinking, press SW1..SW4")
last_beat = time.monotonic()
beat = False
while True:
    now_t = time.monotonic()
    if now_t - last_beat >= 0.5:
        beat = not beat
        heartbeat(beat)
        last_beat = now_t
    for name, io in buttons.items():
        now = io.value
        if now != state[name]:
            state[name] = now
            if not now:
                counts[name] += 1
                print("%s DOWN  (count=%d)" % (name, counts[name]))
            else:
                print("%s UP" % name)
            time.sleep(0.005)
    time.sleep(0.001)
