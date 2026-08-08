# Open items

What's incomplete, and what a next revision would change. None of it stops you building a
working deck — the reference deck has all of it and works.

It's written down because a builder who hits one of these should find it in a minute instead
of discovering it over an evening.

## Hardware — candidates for the next board revision

**Two pads on the Flipper header carry no net.** `SWC` and `SIO` — positions 10 and 12 — have
no copper on v2. On a real Flipper those are the STM32's SWD debug pins, and they got left
unconnected on the reasoning that a debug interface to a chip we don't have is meaningless.
That reasoning was wrong: an 18-pin Flipper header has to present 18 pins, because a module
that touches either one gets a defined level on a Flipper and an open pad here.

*Next revision:* four A7S header pins are spare and confirmed idle on a running board — PB5,
PL6, PL7 and PL5. Route two of them to positions 10 and 12; PL6/PL7 are adjacent on the header
and land on the same gpiochip. There's no fix for a built v2 board — the header is soldered and
the board is sandwiched on the A7S, so there's no wire path.

Every other Flipper pin is live and verified on hardware: the UART passes loopback both ways,
I²C enumerates, the SPI chip-select is claimed, and the GPIOs drive and release. Pin-by-pin
detail is in [`../hardware/backplane/FLIPPER-HEADER.md`](../hardware/backplane/FLIPPER-HEADER.md).

**5 V on the expansion header is permanently live.** It comes through a polyfuse, which is a
firebreak, not a switch. A real Flipper leaves that rail off by default and turns it on when
asked, so a module expecting 5 V to arrive *after* it's seated sees a different power-up
condition here. A software-controllable rail is the fix.

**Radio rails can't be power-cycled.** Same root cause: fused, not switched. A wedged radio
module can't be reset without unplugging it.

## Hardware — known incompatibility

**The NewHail / Quectel L76K GNSS module doesn't work on the expansion header**, even though it
works on a real Flipper. It powers up, holds both serial lines idle-high, and never boots — never
transmits a byte, never answers anything.

This got chased hard and the software side is clear: pin mux confirmed, both bias configurations,
all six baud rates, four vendor wake-sentence dialects, both serial channels, the full
expansion-module handshake, and the Flipper's exact idle header state. Our side transmits; the
module never sends a byte or even pulls the line low.

What's left is all hardware and none of it is testable on v2 — most likely the always-live 5 V
above, or the 3V3 rail sagging under the module's load, which has never been measured with the
module actually drawing. **That measurement is the next step**, and it's easier at the radio
sockets than at the expansion header, since they carry the same rail and aren't under the screen.

Other Flipper-ecosystem modules haven't been surveyed. If you try one, the result is worth an
issue either way.

## Software

**Ethernet is installed but not auto-loaded.** `dwmac-sun60iw2` gets built during provisioning
and blacklisted. `modprobe dwmac-sun60iw2` brings the link up. It's off by default pending an
idle-hang fix, and because the deck's normal life is wireless.

**A plugged ethernet cable blocks boot.** U-Boot won't get past it. Boot first, plug in after.
That's upstream of anything in this repo.

**The 60 °C thermal trip reverts every boot.** Every measurement in [`THERMAL.md`](THERMAL.md) is
at 85 °C, and at 60 °C max clock is unreachable no matter how good the cooling is. Persisting the
trip is the highest-value change left in that area and isn't in the image yet.

**No fan speed control.** The A7S fan header's low-side FET doesn't conduct, so a fan runs
full-blast whenever powered and `fan_pwm` is inert. Airflow varies physically or not at all.

**The DVFS stepped-voltage fix isn't in the image.** It needs a kernel rebuild rather than an
out-of-tree module, which puts it behind everything else.

**No audio.** The A733 routes audio over DisplayPort and has no analog jack. The deck disables
DP, so there's no audio path at all.

## Verification status

Most of the deck is proven on hardware. Two things aren't, and it's worth being precise about
which:

| | |
|---|---|
| Touch calibration on a fresh deck | ✅ **verified on hardware** |
| WiFi, Bluetooth, panel, touch, input, tools | ✅ verified |
| Flipper header UART / I²C / SPI-CS / GPIO | ✅ verified against the running kernel |
| NPU `/dev/vipcore` | built and loaded; end-to-end inference not re-confirmed on a deck |
| **First-boot credential flow** | ⛔ **never run on a panel** |

The credential flow has 37 tests behind it, including the full tap-to-credentials path, but tests
aren't a panel. It's a first-run branch only a deck with no prior state can take, so no amount of
re-testing a configured deck exercises it.

If it doesn't show up on a fresh card: check `/etc/cyberdeck/credentials-set` is absent and look
for the "no credentials on this deck" line in `journalctl -u fb-hmi`. If it appears but can't be
completed, the escape hatch is the serial console as root.

## Documentation

**The guide's joystick renders predate the current part.** The pictures came off the previous joy
pod; `joy.stl` here is the current one. The difference is small and doesn't affect assembly, but
the renders should be regenerated at the next guide pass.

## Contributing a fix

If you build one of these and find something wrong, open an issue — it's worth more than you'd
think. Every failure mode above cost hours to find the first time, and every one of them was
invisible until somebody built from source instead of from the deck on the bench.
