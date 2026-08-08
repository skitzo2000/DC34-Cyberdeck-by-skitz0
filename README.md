# DC34 Cyberdeck

A handheld cyberdeck built on the **Radxa Cubie A7S** — eight cores, a working 3 TOPS NPU,
and a hand-solderable backplane that turns its GPIO into two swappable radio sockets, a
Flipper-compatible header, a 2.8" touch panel and a dedicated input MCU.

Eight printed parts, one PCB, one SD card. Everything you need to build one is in here.

<p align="center">
  <img src="docs/img/deck-exploded.png" alt="Exploded view of the deck: faceplate, A7S, backplane, blower chassis and deck body" width="440">
</p>

| | |
|---|---|
| **Start here** | [`guide/`](guide/) — ten pages. Print it and work through it. |
| **Print these** | [`hardware/printed-parts/`](hardware/printed-parts/) — the eight STLs |
| **Order this** | [`hardware/backplane/kicad/a7s_backplane_v2_fab.zip`](hardware/backplane/kicad/a7s_backplane_v2_fab.zip) — upload to any fab house |
| **Buy these** | [`BOM-DECK.md`](hardware/backplane/BOM-DECK.md) · [`BOM-SHIELD.md`](hardware/backplane/BOM-SHIELD.md) |
| **Burn this** | [`image/`](image/) — the card image |
| **Flash this** | [`hardware/rp2040/`](hardware/rp2040/) — input firmware, one file copy |
| **Understand it** | [`docs/`](docs/) — how the board works |

---

## What it is

Two halves that meet at a 45-pin header.

**Below the header** sits the A7S: two Cortex-A76 at 2.0 GHz, six A55 at 1.79 GHz, LPDDR4X,
WiFi 6, Bluetooth, gigabit ethernet, USB 3, and a VIP9000 that runs YOLOv8 at about 79 FPS.
It boots Debian trixie on a 6.18 kernel off the card you burn from here.

**Above the header** is the backplane — two layers, all through-hole, solder it in an evening:

| | |
|---|---|
| **Two radio sockets** | 8+1 pin, nRF24L01+ pin order. Drop in an nRF24, CC1101, CC2500, or an ESP-01 on the AUX pin. Both run at once on a shared SPI bus. |
| **Flipper GPIO header** | The real two-connector geometry — 1×8 + 1×10 at 17.78 mm — as a female socket on the front. UART, I²C and a dedicated SPI chip-select are all live. |
| **2.8" SPI TFT** | ILI9341 with XPT2046 resistive touch. This is the deck's screen, and it calibrates itself on first boot. |
| **RP2040-Zero** | Four on-board buttons, two off-board, a thumbstick and an encoder, handed to Linux as an ordinary keyboard. |
| **Breakout + QWIIC** | UART3, I²C, spare GPIO and 5V/3V3 on a 2×7, plus QWIIC for the usual sensor ecosystem. |

Everything is 2.54 mm through-hole. No SMD, no reflow, no pick-and-place. An iron and an
afternoon is the whole tooling requirement.

**Around both** is an eight-part printed chassis — a frame that cradles the A7S, a blower
chassis that keeps it off its thermal ceiling, a body, a faceplate, a lid and the control
cluster. The guide prints and assembles them in order.

## What it runs

The card image is a finished deck, not a base OS with homework attached:

- **Debian trixie**, kernel **6.18.19-edge** for `sun60iw2`, with the deck's device-tree
  overlays baked in. The panel, touch, the Flipper header's UART, I²C and chip-select, and
  the radio sockets are live at boot.
- **An on-glass HMI.** The deck drives its own panel straight from the framebuffer. No
  desktop, no keyboard needed — it calibrates the touchscreen, asks for a password and an
  unlock PIN, then comes up locked every boot after that.
- **The input daemon**, turning RP2040 traffic into evdev events.
- **~113 packages** plus a set of upstream binaries — radio, RF, network, forensics and
  hardware tooling, all reachable from the HMI.
- **Deck tools** — `cyberdeck-pins` for GPIO census work, `cyberdeck-radio`,
  `cyberdeck-flipper` for the expansion protocol.
- **The fixes that make the hardware behave**: USB hub rescue so WiFi enumerates at all, the
  AIC8800 calibration paths, module load policy, and a first-boot pass that expands the
  filesystem and gives the deck its own SSH host keys.

## Why this repo exists

The deck was built for the **DEF CON 34 Maker Village**, where a room full of people build
one at the same time from the same parts and the same card. That sets a hard bar. The guide
has to work for someone who's never seen the board. The image has to boot on a card nobody
prepared for them. And the hardware sources have to be complete enough that a fab house and a
printer are the only things between a stranger and a deck.

There's a longer reason too, and it's the one that matters.

This deck lived for months as **one hand-built card**. Fixes went onto it live — a service
ordering fix here, a firmware symlink there — and none got written down. The day that card
was replaced, the deck regressed, and three defects that had been "fixed" for weeks turned
out to exist nowhere but on a single SD card that no longer worked. Recovering them cost far
more than writing them down would have.

So the rule here is:

> **Anything done to a deck goes in the repo, in the same change.**

That's what makes this a *master* repo instead of a release drop. Guide, STLs, fab package,
schematic sources, overlays, firmware and card image all live together and stay in step, so
the deck is reproducible by anyone — including me, a year from now. A deck you can't rebuild
is a deck you're one dead card away from losing.

## Long term

The con is a milestone, not the point. Going forward, this repo is for:

- **Keeping the deck buildable.** Parts go out of stock, printers change. The BOM, the STLs
  and the guide stay current, and revisions land here with their history intact.
- **Carrying the hardware forward.** The backplane is at v2 and there's a v3's worth of
  improvements already identified — see [`docs/KNOWN-ISSUES.md`](docs/KNOWN-ISSUES.md). Board
  revisions ship here with the reasoning attached, not as a silent file swap.
- **Tracking the A733 as it opens up.** Mainline support for `sun60i` is young and moving.
  The image is honest today about which parts are vendor-driver and which are mainline. As
  that balance shifts, the image shifts with it.
- **Being a starting point, not a kit.** The interesting thing about this deck is that every
  net is documented and every pin is reachable. The breakout header, the QWIIC connector, the
  spare GPIO and the second radio socket are there so the build ends with your ideas, not
  mine. Fork it, cut the chassis differently, put a different radio in it.

## Building one

Start the first three at once — the PCB is the long pole.

1. **Print the parts** — [`hardware/printed-parts/`](hardware/printed-parts/). About a day of
   printer time.
2. **Order the board** — upload
   [`a7s_backplane_v2_fab.zip`](hardware/backplane/kicad/a7s_backplane_v2_fab.zip) to JLCPCB,
   PCBWay, OSHPark, whoever. Two layers, 1.6 mm, any finish. Nothing about it is unusual, so
   take the cheap option.
3. **Order the parts** — [`BOM-DECK.md`](hardware/backplane/BOM-DECK.md) for the deck,
   [`BOM-SHIELD.md`](hardware/backplane/BOM-SHIELD.md) for the board.
4. **Burn the card** — [`image/`](image/).
5. **Flash the RP2040** — [`hardware/rp2040/`](hardware/rp2040/). One file copy onto a USB
   drive, and the only software step the card image can't do for you.
6. **Follow the guide** — [`guide/`](guide/). Phase 1 solders the backplane, phase 2 builds
   the deck around it. Ten pages, on purpose.

## Layout

```
guide/              The build guide — HTML and print-ready PDF
image/              Card image: what's on it, how to burn it, first boot
hardware/
  printed-parts/    The eight STLs, named the way the guide names them
  backplane/        The shield: schematic source, netlist, PCB, fab package, BOMs
    kicad/          Routed board, gerbers + drills, fab zip, renders
    footprints/     Custom footprints (TFT, RP2040-Zero, Flipper header)
    refs/           Measured mechanical datums the header geometry is built on
  rp2040/           Input-MCU firmware — you flash this by hand
  overlays/         Device-tree overlays the image compiles and loads
docs/               How the board works, what's on the card, what's still open
```

## Related repos

| | |
|---|---|
| [`cyberdeck-hmi`](https://github.com/skitzo2000/cyberdeck-hmi) | The on-glass interface, input service and deck tools |
| [`a7s-linux-drivers`](https://github.com/skitzo2000/a7s-linux-drivers) | Out-of-tree kernel drivers ported to 6.18 for the A733 |

## Credits and licence

Flipper GPIO footprints come from
[kbembedded/flipper-gpio-eda](https://github.com/kbembedded/flipper-gpio-eda) under
BSD-2-Clause — see
[`ATTRIBUTION.md`](hardware/backplane/footprints/ATTRIBUTION.md). Everything else is original
to this project.

Licensing is per-domain, each the ordinary choice for its kind of file. See
[`LICENSE`](LICENSE) — short version: build it, sell it, fork it, just keep the notices.
