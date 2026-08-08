# Ground is repaired. Watch ENC_A/ENC_B as RAW lines (not through rotaryio) so
# we see contact activity even if the quadrature can't be decoded. GP7/B6 is
# watched too, to confirm that repair end-to-end with a real press.
import time

import board
import digitalio

WATCH = 100

a = digitalio.DigitalInOut(board.GP9)
a.direction = digitalio.Direction.INPUT
a.pull = digitalio.Pull.UP
b = digitalio.DigitalInOut(board.GP10)
b.direction = digitalio.Direction.INPUT
b.pull = digitalio.Pull.UP
b6 = digitalio.DigitalInOut(board.GP7)
b6.direction = digitalio.Direction.INPUT
b6.pull = digitalio.Pull.UP

print("%d s: TURN THE ENCODER, and PRESS B6/BTN6 a few times." % WATCH)
la, lb, l6 = a.value, b.value, b6.value
ta = tb = t6 = 0
states = {}
end = time.monotonic() + WATCH
while time.monotonic() < end:
    va, vb, v6 = a.value, b.value, b6.value
    if va != la:
        ta += 1
        la = va
    if vb != lb:
        tb += 1
        lb = vb
    if v6 != l6:
        if not v6:
            t6 += 1
        l6 = v6
    k = "%d%d" % (va, vb)
    states[k] = states.get(k, 0) + 1
    time.sleep(0.0005)

print()
print("  ENC_A (GP9)  transitions: %d" % ta)
print("  ENC_B (GP10) transitions: %d" % tb)
print("  quadrature states seen: %s" % states)
print("  B6 (GP7) presses: %d" % t6)
print()
if ta == 0 and tb == 0:
    print("  => ENC_A/ENC_B NEVER MOVED.")
    print("     If you were turning it: contacts open or common still not at GND.")
elif len(states) >= 3:
    print("  => LINES TOGGLE through %d states -- encoder is ALIVE." % len(states))
    print("     rotaryio reporting 0 then means decode/pin-order, not a dead encoder.")
else:
    print("  => only %d state(s) seen: one line moving, the other dead" % len(states))

a.deinit()
b.deinit()
b6.deinit()
print("done")
