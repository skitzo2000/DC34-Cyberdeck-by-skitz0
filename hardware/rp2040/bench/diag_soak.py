# Soak test: is JOY_Y reliably connected, or intermittently making contact?
# One snapshot cannot tell those apart. Sample Y in 1 s windows for ~75 s,
# alongside GP28 (NC spare) as a LIVE floating baseline measured in the same
# window, so a dropout is judged against real-time conditions, not a memory.
import time

import analogio
import board

WINDOWS = 75

x = analogio.AnalogIn(board.GP26)
y = analogio.AnalogIn(board.GP27)
ref = analogio.AnalogIn(board.GP28)


def win(a, dur):
    # accumulate incrementally — a list at ~70 kHz exhausts the RP2040's RAM
    lo, hi, total, n = 1023, 0, 0, 0
    end = time.monotonic() + dur
    while time.monotonic() < end:
        v = a.value >> 6
        if v < lo:
            lo = v
        if v > hi:
            hi = v
        total += v
        n += 1
        time.sleep(0.001)
    return lo, hi, total // max(n, 1)


print("win  X_avg | Y min  max  avg  p2p | NCref avg p2p | verdict")
drops = 0
last = None
for w in range(WINDOWS):
    _, _, xa = win(x, 0.15)
    ylo, yhi, ya = win(y, 0.5)
    rlo, rhi, ra = win(ref, 0.15)
    ypk = yhi - ylo
    rpk = rhi - rlo

    if ypk <= 8 and 440 <= ya <= 600:
        verdict = "OK connected"
    elif abs(ya - ra) < 30 and ypk > 15:
        verdict = "*** FLOATING (matches NC ref) ***"
        drops += 1
    elif ypk > 15:
        verdict = "!! noisy (pk %d)" % ypk
        drops += 1
    else:
        verdict = "?? avg %d" % ya

    flag = ""
    if last is not None and (verdict[:2] != last[:2]):
        flag = "   <<< STATE CHANGE"
    last = verdict
    print(
        "%3d  %5d | %4d %4d %4d %4d | %5d %3d | %s%s"
        % (w, xa, ylo, yhi, ya, ypk, ra, rpk, verdict, flag)
    )

x.deinit()
y.deinit()
ref.deinit()
print()
print("windows: %d   bad windows: %d" % (WINDOWS, drops))
print("VERDICT: %s" % ("INTERMITTENT / still faulty" if drops else
                       "stable across the whole soak"))
print("done")
