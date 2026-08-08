# J12 — the Flipper-Zero-compatible header

Status as of 2026-08-03, verified on v2 hardware running kernel
6.18.19-edge-sun60iw2. **Read the "Known not working" section before promising
anyone that a Flipper module will run on this deck.**

## Pinout, and what actually works

The socket is wired to the published Flipper pinout (docs.flipper.net/zero/gpio-and-modules).
Column 4 is what the deck can do with each pin *today*, all confirmed against the
running kernel rather than against a document.

| silkscreen | Flipper function | our net (SoC) | deck status |
|---|---|---|---|
| `5V` | +5V out | +5V (via F1) | live, **always on** — see below |
| `PA7` | SPI MOSI | SPI_MOSI (PD12) | spi1, shared with the panel |
| `PA6` | SPI MISO | SPI_MISO (PD13) | spi1 |
| `PA4` | SPI CS | SPARE0 (PG3) | **spi1 CS4 → `/dev/spidev1.4`** |
| `PB3` | SPI SCK | SPI_SCK (PD11) | spi1 |
| `PB2` | GPIO (nRF24 CE, CC1101 GDO0) | SPARE1 (PG4) | free GPIO |
| `PC3` | GPIO | SPARE2 (PG5) | free GPIO |
| `GND` ×3 | ground | GND | ok |
| `3V3` | +3.3V out | +3V3 (via F2) | live |
| `SWC` | Flipper SWD clock | **not connected** | **bare pad — v2 defect** |
| `SIO` | Flipper SWD data | **not connected** | **bare pad — v2 defect** |
| `TX` | USART TX | UART3_TX (PJ22) | **uart3 → `/dev/ttyS2`**, pull-up |
| `RX` | USART RX | UART3_RX (PJ23) | uart3, **no bias** (deliberate) |
| `PC1` | I2C SDA | I2C_SDA (PD17) | **twi2 → `/dev/i2c-0`** @ 400 kHz |
| `PC0` | I2C SCL | I2C_SCK (PD16) | twi2 |
| `1W` | 1-Wire / iButton | SPARE3 (PB4) | free GPIO |

Verified on hardware: the UART passes a loopback in both directions at 9600 and
115200; `/dev/i2c-0` enumerates; `/dev/spidev1.4` exists with its chip-select
claimed (`gpio-195 … spi1 CS4`); the GPIOs drive and release.

Three of those functions did not exist before 2026-08-03 — `PA4` was not in
`cs-gpios`, and neither `uart3` nor `twi2` was enabled. A routed pin that the
device tree never switches on is indistinguishable from dead hardware, which is
the same failure that made a working CC1101 in radio socket J6 look dead.

## Known not working: the NewHail / Quectel L76K GNSS module

**A GNSS module that works on a real Flipper does not work on this deck.** It
powers up (blue LED lit), holds both serial lines idle-high, and never boots —
its LED never releases, it never transmits a byte, and it never answers anything.
On a Flipper the same module boots in about half a second and streams NMEA.

Eliminated by experiment, none of which changed the behaviour:

- pin mux confirmed (`uart3` on PJ22/PJ23, mux 0x4 per `pinctrl-sun60iw2.c`)
- both bias configurations on RX, and pull-up vs high-Z on TX
- all six baud rates (4800 … 115200), raw listen and active probing
- both serial channels — USART pins 13/14 *and* LPUART pins 15/16
- wake/config sentences: CASIC `$PCAS`, Airoha `$PAIR`, MTK `$PMTK`, u-blox UBX, serial break
- the expansion-module handshake, host side implemented (see `cyberdeck-flipper`)
- the Flipper's idle header state: every pin high-Z, single pull-up + falling-edge
  watch on RX only, host silent (`furi_hal_resources_init_early` + expansion arm)
- `1W` driven high, and released; I2C enabled, and released
- UART counters confirm our side transmits (tx:1780) and the module never sends
  a byte or even pulls the line low (rx:0, no break events)

What the module needs, per both NMEA apps, is only pins 9, 11, 13 and 14 —
3V3, GND, TX, RX — and all four are present and proven.

**Remaining suspects, all hardware, none testable on v2:**

1. **5V is permanently live on pin 1.** A Flipper leaves it off by default on
   battery (`furi_hal_power_enable_otg()` turns it on, and the GPS app calls it).
   Ours comes straight through F1, which is a fuse, not a switch, so the module
   sees 5V present at the instant it seats. Different power-up condition.
2. **+3V3 under load.** Never measured with the module drawing. A lit LED with a
   chip stuck in reset is what a browning-out rail looks like. **This is the
   measurement to make next** — +3V3 is the same net at **J5.2/J6.2** on the
   radio sockets, which are not under the screen, unlike J12.
3. The two bare pads (below), though both NMEA apps say this module never
   touches them.

## v2 defect: pads 10 and 12 are unrouted

`SWC` and `SIO` have **no net and no copper** — verified in the routed layout
that produced `fab_v2/`: nothing within 1.27 mm of either hole, the nearest
tracks (1.26–1.39 mm away) belonging to pins 9, 11 and 13 passing by. They read
as "traces on every pin" by eye; they are the neighbours' copper.

They were left unconnected on purpose — "Flipper-internal STM32 debug → NC here"
in `a7s_backplane_skidl.py` — and that was wrong. An 18-pin Flipper header has to
present 18 pins; a module that touches either one gets a defined level on a
Flipper and an open pad here.

**Fix for a future revision:** four A7S header pins are spare and confirmed idle
on the running board — **PB5 (J1.12), PL6 (J1.13), PL7 (J1.15), PL5 (J1.22)**.
Route two of them to J12.10 and J12.12; PL6/PL7 are adjacent on J1 and land on
the same gpiochip. No fix is possible on built v2 boards: the header is soldered
and the board is sandwiched on the A7S, so there is no wire path.

## Tools

All three ship on the [card image](../../image/):

- `cyberdeck-pins` — GPIO census: force each pin's internal pull both ways; a pin
  with nothing on it follows the bias, a pin with hardware on it refuses.
  `--listen` watches many lines for traffic, `--save`/`--diff` compares two
  censuses so you can pull a module and see which pins changed.
- `cyberdeck-flipper` — expansion-protocol host. Idles the way the firmware does
  (header high-Z, pull-up + falling-edge watch on RX only), answers an announcing
  module with a HEARTBEAT, and handles the BAUD RATE / CONTROL handshake.
- `cyberdeck-radio` — the radio sockets, unrelated to this header but the same
  class of bug and the same fix.
