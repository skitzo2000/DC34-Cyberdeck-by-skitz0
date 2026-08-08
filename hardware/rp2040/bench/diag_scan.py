# The encoder's contacts are proven good at the body, but GP9/GP10 see nothing.
# So either the A/B wires are open, or they landed on DIFFERENT pins.
# Watch every usable GPIO at once and see which ones toggle while turning.
# GP16 is skipped (onboard NeoPixel).
import time

import board
import digitalio

CANDIDATES = [
    ("GP0", board.GP0), ("GP1", board.GP1), ("GP2", board.GP2), ("GP3", board.GP3),
    ("GP4", board.GP4), ("GP5", board.GP5), ("GP6", board.GP6), ("GP7", board.GP7),
    ("GP8", board.GP8), ("GP9", board.GP9), ("GP10", board.GP10), ("GP11", board.GP11),
    ("GP12", board.GP12), ("GP13", board.GP13), ("GP14", board.GP14), ("GP15", board.GP15),
    ("GP26", board.GP26), ("GP27", board.GP27), ("GP28", board.GP28), ("GP29", board.GP29),
]
EXPECTED = {"GP9": "ENC_A", "GP10": "ENC_B", "GP11": "ENC_SW",
            "GP2": "SW1", "GP3": "SW2", "GP4": "SW3", "GP5": "SW4",
            "GP6": "BTN5", "GP7": "BTN6", "GP8": "JOY_SW",
            "GP0": "UART TX", "GP1": "UART RX",
            "GP26": "JOY_X", "GP27": "JOY_Y",
            "GP12": "spare", "GP13": "spare", "GP14": "spare", "GP15": "spare",
            "GP28": "spare ADC", "GP29": "spare ADC"}

ios = {}
for name, p in CANDIDATES:
    try:
        io = digitalio.DigitalInOut(p)
        io.direction = digitalio.Direction.INPUT
        io.pull = digitalio.Pull.UP
        ios[name] = io
    except Exception as e:  # pin unavailable on this board
        print("skip %s (%s)" % (name, e))

print("scanning %d pins for 60 s -- TURN THE ENCODER CONTINUOUSLY, nothing else." % len(ios))
last = {n: io.value for n, io in ios.items()}
trans = dict.fromkeys(ios, 0)
t0 = time.monotonic()
while time.monotonic() - t0 < 60:
    for n, io in ios.items():
        v = io.value
        if v != last[n]:
            trans[n] += 1
            last[n] = v
    time.sleep(0.0005)

print()
active = [(n, c) for n, c in trans.items() if c]
if not active:
    print("NO PIN ON THE WHOLE BOARD TOGGLED.")
    print("=> the encoder's A/B wires reach no GPIO at all: both are open,")
    print("   or they are not landed on the RP2040.")
else:
    active.sort(key=lambda kv: -kv[1])
    print("pins that toggled:")
    for n, c in active:
        tag = EXPECTED.get(n, "?")
        flag = ""
        if n not in ("GP9", "GP10"):
            flag = "   <<< UNEXPECTED -- encoder may be landed here"
        print("  %-5s %-10s %5d transitions%s" % (n, tag, c, flag))
    got = {n for n, _ in active}
    if got & {"GP9", "GP10"}:
        print()
        print("GP9/GP10 DID move this time -- intermittent joint on the signal side.")

for io in ios.values():
    io.deinit()
print("done")
