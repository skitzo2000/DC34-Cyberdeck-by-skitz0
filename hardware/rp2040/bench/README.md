# RP2040-Zero bench tooling

Program and validate the deck's input controller from a laptop, with **no A7S
involved** — `code_deck.py` mirrors every event to USB serial as well as UART2.
No third-party Python deps (raw `termios`).

> **⚠ Never plug the RP2040's USB while the shield is mated to a powered A7S.**
> The Zero's 5V pin ties straight to USB VBUS with no diode and back-drives the
> +5V rail. Reprogram only unpowered/unmated. See `backplane/BRINGUP-V2.md`.

| script | what it does |
|---|---|
| `deck_flash.sh` | mounts/locates CIRCUITPY, backs up the old `code.py`, copies `../code_deck.py`, byte-verifies. `--status` just reports what's plugged in. |
| `deck_bench.py` | live monitor — joystick crosshair + range, encoder position/CW/CCW, all 8 buttons with press counters. `--raw` dumps protocol lines. |
| `deck_repl.py` | runs a diagnostic file on the live board via the CircuitPython **raw REPL**, then soft-reboots back into `code.py`. `DECK_TIMEOUT=<s>` for long probes. |
| `diag_scan.py` | **scans every usable GPIO** while a control is exercised, and reports which pins actually toggle. |
| `diag_buttons.py` | tri-states all 8 button pins: tells `OPEN` (released) from `GND` (stuck low) from `HIGH`. |
| `diag_soak.py` | long joystick soak; classifies each window against GP28 (an unconnected pin) as a live floating baseline. |
| `diag_encoder3.py` | watches ENC_A/ENC_B as raw lines rather than through `rotaryio`. |

## Start with diag_scan.py

A signal landed on a pin the firmware isn't reading is **indistinguishable from a
dead peripheral**: the pin follows whatever internal pull is applied and never
transitions. Scanning every GPIO while exercising the control identifies which
pins the signal actually reaches, in one pass — before suspecting the part, the
wiring or the solder.

Two adjacent pins with near-equal transition counts are a quadrature pair.

## Measurement notes

- A **float test must read with the pull still active**. Applying a pull, then
  deinit-ing, then measuring proves nothing.
- A **detented encoder at rest is indistinguishable from a disconnected pin** —
  both contacts are open at a detent. Only rotation separates them.
- Sampling the ADC into a list at ~70 kHz **exhausts the RP2040's RAM**;
  accumulate min/max/sum incrementally.
- Entering the raw REPL needs the port drained and **Ctrl-C sent ~5×** with
  ~0.15 s gaps — a single one lands mid-`print()` and is missed.
- Only one reader at a time on `/dev/ttyACM0`; two split the bytes between them.
- `pkill -f deck_bench.py` matches its own shell and self-kills. Use
  `pkill -f 'deck_benc[h].py'`.
