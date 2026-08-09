# J12 — the Flipper-compatible expansion header

An 18-position female socket on the **front face**, in the published Flipper Zero GPIO geometry:
two connectors, 1×8 and 1×10, 17.78 mm apart. Flipper-ecosystem modules mate with it directly.

Pin functions verified against the running kernel on v2 hardware, 6.18.19-edge-sun60iw2.

## Pinout

Read the silkscreen label off the board and find it here.

| Silkscreen | Flipper function | Our net | SoC pin | On the deck |
|---|---|---|---|---|
| `5V` | +5 V out | +5V | — | via F1 |
| `3V3` | +3.3 V out | +3V3 | — | via F2 |
| `GND` ×3 | ground | GND | — | — |
| `PA7` | SPI MOSI | SPI_MOSI | PD12 | spi1, shared with the panel |
| `PA6` | SPI MISO | SPI_MISO | PD13 | spi1 |
| `PB3` | SPI SCK | SPI_SCK | PD11 | spi1 |
| `PA4` | SPI CS | SPARE0 | PG3 | spi1 CS4 → `/dev/spidev1.4` |
| `TX` | USART TX | UART3_TX | PJ22 | uart3 → `/dev/ttyS2`, pull-up |
| `RX` | USART RX | UART3_RX | PJ23 | uart3, no bias |
| `PC1` | I²C SDA | I2C_SDA | PD17 | twi2 → `/dev/i2c-0` @ 400 kHz |
| `PC0` | I²C SCL | I2C_SCK | PD16 | twi2 |
| `PB2` | GPIO — nRF24 CE, CC1101 GDO0 | SPARE1 | PG4 | free GPIO |
| `PC3` | GPIO | SPARE2 | PG5 | free GPIO |
| `1W` | 1-Wire / iButton | SPARE3 | PB4 | free GPIO |
| `SWC` | Flipper SWD clock | — | — | **NC** |
| `SIO` | Flipper SWD data | — | — | **NC** |

`SWC` and `SIO` are the Flipper's own STM32 debug lines. There is no STM32 on this board, so both
positions are no-connect.

## Verified on hardware

- UART passes loopback in both directions at 9600 and 115200.
- `/dev/i2c-0` enumerates.
- `/dev/spidev1.4` exists with its chip-select claimed (`gpio-195 … spi1 CS4`).
- The GPIOs drive and release.

## Notes

**5 V is always on.** It comes through F1, which is a polyfuse — a module sees 5 V present the
instant it seats. A Flipper enables that rail on request instead, so power-up timing differs.

**SPI1 is shared** with the panel and the radio socket. Keep it at 8 MHz or below with modules
populated.

**A pin the device tree hasn't enabled reads exactly like dead hardware** — it follows whatever
internal pull you apply and never transitions. `cyberdeck-pins` tells the two apart: it forces
each pin's internal pull both ways, and a pin with hardware on it refuses to follow.

## Tools

All three ship on the [card image](../../image/):

- `cyberdeck-pins` — GPIO census. `--listen` watches lines for traffic; `--save`/`--diff` compares
  two censuses, so you can pull a module and see which pins changed.
- `cyberdeck-flipper` — expansion-protocol host. Idles the way the Flipper firmware does (header
  high-Z, pull-up and falling-edge watch on RX only), answers an announcing module with a
  heartbeat, and handles the baud-rate and control handshake.
- `cyberdeck-radio` — the radio socket.

## Module notes

A **NewHail / Quectel L76K GNSS module** has been tried on this header and did not enumerate —
it powers up, holds both serial lines idle-high, and does not transmit. Pin mux, both bias
configurations, six baud rates, four vendor wake-sentence dialects and the full expansion
handshake were all exercised from the host side. Seating and contact were not isolated as
variables. Treat this as an untested combination rather than a characterised one.

Other Flipper-ecosystem modules have not been surveyed.
