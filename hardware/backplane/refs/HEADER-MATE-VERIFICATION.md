# Header-mate verification

Which A7S pin each shield pad physically contacts on the v2 board.

**Result: pad *P* mates A7S pin *P*, on both headers.** Supplies land on supplies, grounds land on
grounds, every signal reaches the pin its net names.

This follows from placing J1 and J2 at `rot = 270°`, which is locked in `build_pcb.py`. The
measured geometry those placements are built on is in [MECH-DATUMS.md](MECH-DATUMS.md).

## What to check before you power a freshly soldered board

The mate is verified in the layout, so this is confirming your soldering rather than the design.
It costs a minute and it happens before any power reaches the stack.

On the **bare board**, with an ohmmeter:

1. **J1 pads 1, 2, 4 and 17 → every GND pad** (J1.6, 9, 14, 20, 25, 30 and J2.4, 9) all read
   **open**. Those are the supply pads; a short here is the one that matters.
2. **J1.1 ↔ J1.2** (3V3 ↔ 5V) reads open.
3. All GND pads are continuous with each other.

Then dry-fit the sockets on an **unpowered** A7S and confirm by eye that J1 is the 30-pin row, J2
is the 15-pin row, and the silkscreen pin numbers line up with the A7S's own pin 1.

Re-run checks 1 and 2 **through the soldered pins** after the sockets are on, and again after each
subsequent stage. Full sequence in [../BRINGUP-V2.md](../BRINGUP-V2.md).

## The pin map

Both headers, pad by pad, are in [../PINOUTS.md](../PINOUTS.md) — J1 as a 2×15 table and J2 as a
1×15 table, each with the A7S pin and the net it carries.
