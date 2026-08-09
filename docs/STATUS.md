# Status

What has been run on hardware, what hasn't, and how the deck is configured out of the box.
Facts about the current build — read it as a map, not a warning label.

## Verified on hardware

| | |
|---|---|
| Panel and touch | ILI9341 + XPT2046 live on spi1 |
| First-boot touch calibration | runs on a fresh deck, unprompted |
| Input | buttons, joystick and encoder through the RP2040 to evdev |
| WiFi | `wlan0` associates and holds |
| Bluetooth | `hci0` on mainline `btusb` |
| Flipper header UART | loopback both directions, 9600 and 115200 |
| Flipper header I²C | `/dev/i2c-0` enumerates at 400 kHz |
| Flipper header SPI CS | `/dev/spidev1.4`, chip-select claimed |
| Flipper header GPIO | drives and releases |
| Radio socket J6 | addressable once its chip-select is declared |
| Tool catalogue | installed and reachable from the HMI |

## Not yet run on a panel

**The first-boot credential flow.** 37 tests cover it, including the full tap-to-credentials
path. It's a first-run branch only a deck with no prior state can take, so re-testing a
configured deck doesn't exercise it.

If it doesn't appear on a fresh card, check `/etc/cyberdeck/credentials-set` is absent and look
for the "no credentials on this deck" line in `journalctl -u fb-hmi`. The serial console is the
way in either way.

## How the image is built

The card image is provisioned in an **emulated arm64 chroot on a workstation**, not on a deck —
`binfmt_misc` runs the arm64 userspace, and everything provisioning does (apt, a venv, dtc, two
out-of-tree module builds) is userspace. Armbian builds its images the same way. The result is
then stripped of every per-deck secret and shrunk.

That's why a new image takes about half an hour and doesn't occupy the hardware.

## How the deck ships

Configuration choices, so you know what you're looking at rather than assuming something failed.

**Ethernet is installed and blacklisted.** `modprobe dwmac-sun60iw2` brings it up. The deck's
normal life is wireless and battery-powered.

**A plugged ethernet cable holds up U-Boot.** Boot first, plug in after.

**DisplayPort is disabled** by the `noedp` overlay. The deck's screen is the SPI panel. Drop the
overlay if you want DP out for a variant build.

**There is no audio path.** The A733 carries audio over DisplayPort and has no analog jack, so a
deck with DP disabled has nowhere to send it.

**The thermal trip is 60 °C at boot.** Every number in [`THERMAL.md`](THERMAL.md) is measured at
85 °C, and the trip resets each boot. Raising it is the change with the most headroom behind it
and it isn't in the image yet.

**The fan runs at one speed.** The A7S fan header's low-side FET doesn't conduct, so `fan_pwm` is
inert and airflow varies physically or not at all.

**The DVFS stepped-voltage change isn't in the image** — it needs a kernel rebuild rather than an
out-of-tree module.

## Hardware notes

**J5 / J5b, radio 1, is not populated** on the reference build. J6 carries the radio.

**J6 is soldered on the front face**, beside the Flipper header. Its 2×4 pad grid is symmetric
about its own centre, so every pin lands in its hole.

**J12 positions `SWC` and `SIO` are no-connect.** They're the Flipper's own STM32 debug lines and
there's no STM32 here. Full pinout in
[`../hardware/backplane/PINOUTS.md`](../hardware/backplane/PINOUTS.md).

**5 V on J12 is always live**, through polyfuse F1. A Flipper enables that rail on request, so
module power-up timing differs.

**Four A7S pins are spare and idle** on a running board — PB5, PL5, PL6, PL7, on J1 positions 12,
22, 13 and 15. Reach for those if you need GPIO.

## Documentation

**The guide's joystick renders predate `joy.stl`.** Cosmetic, doesn't change assembly; the renders
get regenerated at the next guide pass.

## Found something?

Open an issue. Every entry above got here because somebody ran it, and the fastest way this page
improves is another deck being built.
