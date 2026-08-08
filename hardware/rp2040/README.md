# RP2040 input firmware

**You have to flash this yourself.** It's the one piece of software on the deck that the SD
card image can't deliver — it runs on the RP2040-Zero on the backplane, not on the A7S.
Skip it and the deck boots normally with every button, the joystick and the encoder dead.

## Flashing it

The RP2040-Zero runs **CircuitPython**, which presents the board as a USB drive called
`CIRCUITPY`. Flashing is a file copy.

1. **Unmate the backplane from the A7S**, or power the A7S down completely. See the warning
   below — this isn't optional.
2. Install CircuitPython on the Zero if it's new: hold BOOTSEL, plug in USB, drop the
   [CircuitPython UF2 for the RP2040-Zero](https://circuitpython.org/board/waveshare_rp2040_zero/)
   onto the `RPI-RP2` drive it presents. It reboots as `CIRCUITPY`.
3. Copy [`code_deck.py`](code_deck.py) to `CIRCUITPY/code.py`.
4. The onboard LED blinks green. That's the heartbeat — the firmware is running.

`bench/deck_flash.sh` does steps 3 and 4 with a backup of the old `code.py` and a byte-level
verify, if you'd rather not do it by hand.

> ### Never plug the RP2040's USB while the backplane is mated to a powered A7S
>
> The Zero's 5 V pin ties straight to USB VBUS with no diode, so it back-drives the A7S's
> 5 V rail. Reprogram it unpowered and unmated, every time.

## What the firmware does

It's a **dumb reporter**. It emits raw physical events over UART2 at 115200 and assigns no
meaning to any of them — which button does what, and whether the joystick navigates or moves
a pointer, is decided host-side by the input daemon and the HMI. That split is deliberate:
remapping a button shouldn't require a laptop and an unmated deck.

The protocol, on GP0 (TX) → A7S PB1, GP1 (RX) ← A7S PB0:

| Line | Meaning |
|---|---|
| `Bn:D` / `Bn:U` | button *n* (1–8) pressed / released |
| `E:+` / `E:-` | encoder, one detent clockwise / counter-clockwise |
| `J:x,y` | joystick raw, 0–1023 per axis, centre ≈ 512. Sent while off-centre, rate-limited, plus one sample on return to centre. |
| `HB` | heartbeat every 5 s — the link-alive marker |

Every event also mirrors to USB serial when connected, which is what makes the bench tools
work with no A7S involved.

Pin assignments follow [`../backplane/SCHEMATIC.md`](../backplane/SCHEMATIC.md) §6:

| | |
|---|---|
| B1–B4 | SW1–SW4 on GP2–GP5 — the context buttons under the screen |
| B5, B6 | off-board buttons on GP6, GP7 |
| B7 | joystick click, GP8 |
| B8 | encoder click, GP11 |
| encoder | GP12 / GP13 |
| joystick | GP26 / GP27 (ADC) |

## The other firmware files

| | |
|---|---|
| [`code_deck.py`](code_deck.py) | **The one you want.** The full control set, for a finished deck. |
| [`code_phase2_screen_buttons.py`](code_phase2_screen_buttons.py) | Bring-up firmware for testing the backplane **before the A7S is ever involved** — LED heartbeat, button events on the USB console, and an optional standalone TFT test that draws colour bars. Referenced from [`../backplane/BRINGUP-V2.md`](../backplane/BRINGUP-V2.md) phase 2. |
| [`code_button_test.py`](code_button_test.py) | Minimal button-only test. |

The Zero's USB-C powers the whole 5 V rail on its own, which makes the unmated backplane a
free standalone test rig. Testing the button path this way, before the A7S is anywhere near
it, is a good use of ten minutes.

## Bench tools

[`bench/`](bench/) holds diagnostics that run from a laptop against a live board — a joystick
and button monitor, a raw-REPL runner, and a set of probes for when a control isn't
responding. `bench/README.md` covers them, and its measurement notes are worth reading before
you conclude a part is dead.

The one to start with is `diag_scan.py`, which scans every usable GPIO while you exercise a
control and reports which pins actually toggle. A signal landing on a pin the firmware isn't
reading is indistinguishable from a dead peripheral, and that scan tells the two apart in one
pass.

## Reflashing needs a laptop

The A7S can't program the RP2040 over UART — the link is events-only, in one direction, by
design. Changing this firmware means unmating the backplane and plugging in USB. That's why
the host side owns all the mapping: it's the half you can change without a screwdriver.
