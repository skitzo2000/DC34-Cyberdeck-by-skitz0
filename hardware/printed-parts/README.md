# Printed parts

Eight parts, one of each. Nothing here gets printed in multiples.

| Guide name | File | What it is |
|---|---|---|
| **SAVIOUR** | [`saviour.stl`](saviour.stl) | Board retention frame. The A7S drops into it from above, connectors up. |
| **CPU CHASSIS** | [`cpu-chassis.stl`](cpu-chassis.stl) | Blower tray with a camera wing. The saviour sits *inside* it, on the internal ledge. |
| **DECK CHASSIS** | [`deck-chassis.stl`](deck-chassis.stl) | The main body everything else lands in. |
| **CON** | [`con.stl`](con.stl) | Control pod — button field and the joystick window. |
| **JOY** | [`joy.stl`](joy.stl) | Joystick pod. |
| **FACEPLATE** | [`faceplate.stl`](faceplate.stl) | Screen and controls face. |
| **BUTTONS** | [`buttons.stl`](buttons.stl) | Four printed context keys, printed as one strip. |
| **THE TOP** | [`top.stl`](top.stl) | Closing cover. |

Left column matches the names the build guide uses, so you can lay the printed parts out and
match them to steps without cross-referencing filenames.

## Printing

Developed on a 0.4 mm nozzle in PLA, and that's what the reference deck is printed in. Nothing
here is thin-walled or overhung enough to be fussy — the geometry is built around plate-down
orientations.

Two worth thinking about before you hit print:

- **DECK CHASSIS** is the biggest part and sets fit for everything else. Print it first and
  dry-fit the A7S in the saviour before committing to the rest.
- **BUTTONS** is a strip of four keys that ends up *under* the faceplate, not on it. They need
  to sit flat, so print on a clean plate and take the elephant's foot off.

Dimensional accuracy matters most where parts snap together — chassis to faceplate, and the
saviour's ledge. If your first faceplate fights the chassis, that's the pairing to adjust, and
it's normally the printer rather than the model.

## Fit references

Not printed. Here so you can check clearances, design a mount, or model a variant against real
geometry:

- The Radxa Cubie A7S 3D model is published by Radxa — grab it from
  [radxa.com](https://radxa.com/products/cubie/a7s/) rather than from this repo, so you always
  have their current revision.
- The backplane's 3D geometry comes out of KiCad:
  [`../backplane/kicad/a7s_backplane_routed.kicad_pcb`](../backplane/kicad/a7s_backplane_routed.kicad_pcb),
  then `File ▸ Export ▸ STEP` for the board with components placed.

## About the source files

These eight are exported from an iterating design whose working directory holds every
intermediate version. What's in *this* folder is the current set — print these. Pull parts from
somewhere else and the guide's images may not match what's in your hands.

One known drift: **`joy.stl` is newer than the guide's renders.** The pictures show the previous
joy pod. The difference is cosmetic and doesn't change assembly, but that's why the render and
the part aren't byte-identical.
