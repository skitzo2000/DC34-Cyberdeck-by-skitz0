# Fast re-check: tri-state every button pin, plus a valid float check on the
# joystick axes (compare against GP28, the documented NC spare = known floating).
import time

import analogio
import board
import digitalio

BTN = {
    1: ("SW1", board.GP2),
    2: ("SW2", board.GP3),
    3: ("SW3", board.GP4),
    4: ("SW4", board.GP5),
    5: ("BTN5/A", board.GP6),
    6: ("BTN6/B", board.GP7),
    7: ("JOY_SW", board.GP8),
    8: ("ENC_SW", board.GP11),
}

print("=== BUTTONS (pull-up and pull-down both read WITH the pull active) ===")
for n in sorted(BTN):
    name, pin = BTN[n]
    io = digitalio.DigitalInOut(pin)
    io.direction = digitalio.Direction.INPUT
    io.pull = digitalio.Pull.UP
    time.sleep(0.02)
    up = io.value
    io.pull = digitalio.Pull.DOWN
    time.sleep(0.02)
    dn = io.value
    io.deinit()
    if up and not dn:
        v = "OPEN  -- released, wiring OK"
    elif not up and not dn:
        v = "GND   <-- STUCK LOW (reads as permanently pressed)"
    elif up and dn:
        v = "HIGH  <-- shorted to 3V3"
    else:
        v = "weird (up=0 dn=1)"
    print("  B%d %-8s %-12s pu=%d pd=%d  %s" % (n, name, str(pin), up, dn, v))

print()
print("=== JOYSTICK vs known-floating reference ===")
res = {}
for name, pin in (("JOY_X GP26", board.GP26),
                  ("JOY_Y GP27", board.GP27),
                  ("GP28 NC-ref", board.GP28)):
    a = analogio.AnalogIn(pin)
    s = [a.value >> 6 for _ in range(300)]
    a.deinit()
    res[name] = s
    print("  %-12s min %4d  max %4d  mean %6.1f  peak-to-peak %3d"
          % (name, min(s), max(s), sum(s) / len(s), max(s) - min(s)))

for name in ("JOY_X GP26", "JOY_Y GP27"):
    s = res[name]
    pk = max(s) - min(s)
    ref = res["GP28 NC-ref"]
    near_ref = abs(sum(s) / len(s) - sum(ref) / len(ref)) < 25
    if pk <= 6:
        print("  => %s: CONNECTED (flat, low-impedance source)" % name)
    elif near_ref:
        print("  => %s: still FLOATING (tracks the NC reference pin)" % name)
    else:
        print("  => %s: noisy but distinct from NC ref -- connected, check centring" % name)

print()
print("done")
