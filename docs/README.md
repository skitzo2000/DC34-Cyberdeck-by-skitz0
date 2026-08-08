# Documentation

How the deck works, for when the [build guide](../guide/) has run out and you want to do
something it doesn't cover.

| | |
|---|---|
| [**THE-BOARD.md**](THE-BOARD.md) | The Radxa Cubie A7S — what the silicon is, what the deck uses, what it deliberately doesn't, and where mainline Linux stands on this SoC. |
| [**SOFTWARE-STACK.md**](SOFTWARE-STACK.md) | What's on the card: the HMI, the input path, the deck tools, and the non-obvious fixes that make the hardware behave. Has a symptom-to-look-here table. |
| [**THERMAL.md**](THERMAL.md) | What the cooling is worth, measured, with the method and the caveats. Read this before printing a chassis variant. |
| [**KNOWN-ISSUES.md**](KNOWN-ISSUES.md) | What's incomplete, what a next board revision would change, and exactly which parts are unverified. |

## The electrical docs live with the hardware

Anything about a specific net, pin or connector sits next to the board files:

| | |
|---|---|
| [`../hardware/backplane/SCHEMATIC.md`](../hardware/backplane/SCHEMATIC.md) | The authoritative connectivity — every component, every net, every pin, and the A7S header fan-out. Start here for "what is this pin". |
| [`../hardware/backplane/BACKPLANE-DESIGN.md`](../hardware/backplane/BACKPLANE-DESIGN.md) | The full design doc and pin maps. |
| [`../hardware/backplane/FLIPPER-HEADER.md`](../hardware/backplane/FLIPPER-HEADER.md) | The expansion header pin by pin, with a column for what each one can actually do on a running deck. |
| [`../hardware/backplane/BRINGUP-V2.md`](../hardware/backplane/BRINGUP-V2.md) | First-power-up checklist. Ohmmeter checks come first. |
| [`../hardware/rp2040/`](../hardware/rp2040/) | The input firmware and the bench tools for debugging a control that won't respond. |
| [`../hardware/overlays/`](../hardware/overlays/) | The device-tree overlays that switch all of it on. |

## A note on reading these

These are working documents cleaned up for publication, not marketing copy. Where something is
unverified, they say so. Where a measurement has a confound, the confound is written down next
to the number.

That's deliberate. A document that only records successes is one you can't trust when it tells
you something works — and on a board this young, knowing which claims are measured and which are
inferred is most of the value.
