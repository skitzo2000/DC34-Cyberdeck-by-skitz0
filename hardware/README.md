# Hardware

Everything physical about the deck.

| | |
|---|---|
| [`printed-parts/`](printed-parts/) | The eight STLs. One of each. |
| [`backplane/`](backplane/) | The shield: schematic source, netlist, routed PCB, fab package, BOMs, design docs. |
| [`rp2040/`](rp2040/) | Input-MCU firmware. **You flash this yourself** — it's the one thing the card image can't deliver. |
| [`overlays/`](overlays/) | Device-tree overlays that make the backplane visible to Linux. Already on the card image. |

## The short version

Three things to order or make, and they're independent — start all three at once, because the
PCB is the long pole:

1. **Print the parts.** [`printed-parts/`](printed-parts/) — about a day of printer time.
2. **Order the PCB.** Upload
   [`backplane/kicad/a7s_backplane_v2_fab.zip`](backplane/kicad/a7s_backplane_v2_fab.zip) to
   JLCPCB, PCBWay, OSHPark, whoever. Two layers, 1.6 mm, any finish, any colour. Nothing about
   it is unusual, so take the cheap option.
3. **Order the parts.** [`backplane/BOM-DECK.md`](backplane/BOM-DECK.md) is the whole deck;
   [`backplane/BOM-SHIELD.md`](backplane/BOM-SHIELD.md) is what goes on the board.

Then follow [the guide](../guide/).

## What the A7S brings

The deck sits on a **Radxa Cubie A7S**. You buy this — it isn't something in this repo.

| | |
|---|---|
| SoC | Allwinner A733 — 2× Cortex-A76 @ 2.0 GHz, 6× Cortex-A55 @ 1.79 GHz |
| RAM | LPDDR4X, 4 or 8 GB |
| NPU | VIP9000, about 3 TOPS |
| Wireless | AIC8800D80 — WiFi 6 and Bluetooth, over USB |
| Wired | Gigabit ethernet |
| Storage | microSD; some SKUs add eMMC |
| Expansion | 30-pin + 15-pin GPIO headers — what the backplane mates with |

The reference deck runs the 8 GB / no-eMMC SKU. Either RAM size works.

## What the backplane adds

Two layers, all through-hole, fanning those 45 header pins into:

- two swappable radio sockets on a shared SPI bus,
- a Flipper-compatible 18-pin header with live UART, I²C and a chip-select,
- a 2.8" SPI TFT with resistive touch — the deck's screen,
- an RP2040-Zero running buttons, joystick and encoder,
- a 2×7 breakout, a QWIIC connector and spare GPIO.

No SMD anywhere. Every part is 2.54 mm through-hole and hand-solderable.

## Mechanical

The stack, bottom to top:

```
DECK CHASSIS ── the body everything lands in
  CPU CHASSIS ── blower tray; the saviour drops onto its internal ledge
    SAVIOUR ── retention frame; the A7S drops in from above, connectors UP
      A7S ── SoC and RAM face DOWN, toward the blower
        BACKPLANE ── presses onto the A7S's GPIO pins. Never soldered to it.
          CON + JOY ── control pods
            FACEPLATE ── over the printed keys, which sit under it
              THE TOP ── closes it
```

**Get the A7S orientation right**: connectors and ethernet up, SoC and RAM down toward the
blower. The guide shows this at the step where it matters.

The board never gets soldered to the backplane — the two only plug together, which is also what
lets you take a deck apart again.

## Cooling

The A733 will happily sit at its thermal ceiling under load, and the printed chassis is part of
the cooling system rather than a box around it. The blower and the chamber geometry are worth
about **+494 MHz of sustained A55 clock** over an earlier enclosure, and pulling the fan costs
**34.5 °C**. Method and numbers are in [`../docs/THERMAL.md`](../docs/THERMAL.md).

Short version: fit the blower, and don't print a variant that closes off the flow path.
