# The backplane

A hand-solderable shield for the [Radxa Cubie A7S](https://radxa.com/products/cubie/a7s/).
It takes the A7S's 45 header pins and fans them into the deck's I/O: two swappable radio
sockets, an input microcontroller, a touchscreen, and a Flipper-compatible expansion header.

Two layers, all through-hole, DRC-clean, routed with zero unconnected nets.

<p align="center">
  <img src="../../docs/img/backplane-iso.png" alt="The routed backplane, isometric view" width="520">
</p>

| | |
|---|---|
| **Order this** | [`kicad/a7s_backplane_v2_fab.zip`](kicad/a7s_backplane_v2_fab.zip) — gerbers + drills, upload as-is |
| **Buy these** | [`BOM-SHIELD.md`](BOM-SHIELD.md) |
| **Board file** | [`kicad/a7s_backplane_routed.kicad_pcb`](kicad/a7s_backplane_routed.kicad_pcb) |
| **Schematic** | [`a7s_backplane.kicad_sch`](a7s_backplane.kicad_sch) · [PDF](a7s_backplane_schematic_kicad.pdf) · [connectivity diagram](a7s_backplane_schematic.svg) |
| **Source of truth** | [`a7s_backplane_skidl.py`](a7s_backplane_skidl.py) — the netlist generator |

## Fab settings

Nothing here is demanding. Defaults are correct at every house:

| | |
|---|---|
| Layers | 2 |
| Thickness | 1.6 mm |
| Copper | 1 oz |
| Min track / clearance | well inside any standard process |
| Finish, mask, silk colour | your choice |
| Panelisation | none |

Upload `a7s_backplane_v2_fab.zip` without unpacking it — it contains the gerbers, both drill
files and the job file. `fab_v2/` is the same set unpacked, if you want to look at them.

## What's on it

| Block | Detail |
|---|---|
| **Two radio sockets** | 8+1 pin, nRF24L01+ pin order, on a shared SPI1 bus. nRF24L01+, nRF24L01+PA+LNA, CC1101 and CC2500 all drop straight in; the AUX pin 9 takes an ESP-01 or a jumper. Both sockets can run at once. |
| **Flipper GPIO header** | The real two-connector geometry — 1×8 + 1×10 at 17.78 mm — as a female socket on the front face, so genuine Flipper-ecosystem modules mate. |
| **2.8" SPI TFT** | ILI9341 with an XPT2046 resistive touch controller, on a 1×14 socket. |
| **RP2040-Zero** | Human input only: four on-board buttons, two off-board, an analog thumbstick and a rotary encoder. It speaks to the A7S over UART2. No radio line touches it — every radio net goes straight to an A7S header pin. |
| **Breakout + QWIIC** | UART3, I²C, spare GPIO and 5 V / 3V3 on a 2×7, plus a QWIIC connector. |
| **Power** | 5 V and 3V3 tapped from the A7S header through polyfuses. The A7S itself is powered from its own USB-C port. |

## Design notes

- **All through-hole, hand-soldered.** No SMD, no reflow, no stencil.
- **The schematic is generated**, not drawn. [`a7s_backplane_skidl.py`](a7s_backplane_skidl.py)
  is the source of truth; the KiCad schematic and the netlist are derived from it. If you
  change the design, change the Python.
- **The header geometry sits on measured datums** ([`refs/MECH-DATUMS.md`](refs/MECH-DATUMS.md))
  taken off the A7S's published STEP model, so the sockets mate pin-for-pin.
- **The TFT is write-only.** Its SDO pin is deliberately unconnected — one driver per MISO
  line, so the radios and the touch controller can share the bus. Don't "fix" it.
- **Run SPI1 at 8 MHz or below** when radios are populated. It's a multi-drop bus with
  module wiring on it, and signal integrity is the limit, not the controller.

## Documents

| | |
|---|---|
| [`PINOUTS.md`](PINOUTS.md) | **Every connector, pin by pin.** J1, J2, the TFT, both radio sockets, the breakout, the solder fields, QWIIC, the console pads, the buttons and the RP2040. |
| [`SCHEMATIC.md`](SCHEMATIC.md) | The authoritative connectivity — every component, every net, the full net list. |
| [`BACKPLANE-DESIGN.md`](BACKPLANE-DESIGN.md) | The full design document and pin maps. |
| [`SCHEMATIC-DIAGRAM.md`](SCHEMATIC-DIAGRAM.md) | Block-level connectivity view. |
| [`FLIPPER-HEADER.md`](FLIPPER-HEADER.md) | The expansion header pin by pin, with what each pin can actually do on a running deck — verified against the kernel, not against a datasheet. |
| [`BRINGUP-V2.md`](BRINGUP-V2.md) | Ordered first-power-up checklist, with the ohmmeter checks that come before anything is energised. |
| [`BOM-SHIELD.md`](BOM-SHIELD.md) · [`BOM-DECK.md`](BOM-DECK.md) | Parts, with sourcing options. |
| [`refs/`](refs/) | Measured mechanical datums and the header-mate verification. |

## Regenerating

You don't need any of this to build a deck — the fab package is ready to order.

```sh
# netlist, from the source of truth
python3 a7s_backplane_skidl.py            # -> a7s_backplane.net

# fab package, from the routed board
kicad-cli pcb export gerbers -o kicad/fab_v2/ kicad/a7s_backplane_routed.kicad_pcb
kicad-cli pcb export drill   -o kicad/fab_v2/ kicad/a7s_backplane_routed.kicad_pcb
```

Placement is hand-done in pcbnew — there's no script that reproduces it, and running an
autoplacer against the routed board discards the layout and the routing both.

If you re-import a Specctra session file after routing, **check that the board outline is
still closed**. `ImportSpecctraSES` silently drops `Edge.Cuts` segments, and a board with a
gap in its outline fabs as a surprise.

## Credits

Flipper GPIO footprints from
[kbembedded/flipper-gpio-eda](https://github.com/kbembedded/flipper-gpio-eda) (BSD-2-Clause)
— see [`footprints/ATTRIBUTION.md`](footprints/ATTRIBUTION.md). Everything else is original
to this project.
