# The build guide

**[DC34-MAKER-VILLAGE-CYBERDECK-BUILD.pdf](DC34-MAKER-VILLAGE-CYBERDECK-BUILD.pdf)** — print
this one.

[DC34-MAKER-VILLAGE-CYBERDECK-BUILD.html](DC34-MAKER-VILLAGE-CYBERDECK-BUILD.html) is the same
document for reading on a screen. It's fully self-contained — every image embedded, no
JavaScript, no network. Save it and it still works.

## What's in it

Two phases, in the order you do them.

**Phase 1 — solder the backplane.** Sockets, the RP2040, the buttons, the Flipper header, the
radio socket, the wire runs out to the joystick and encoder, and the TFT last. Every step shows
the real routed board with the real component models, so what's on the page is what's in front
of you.

**Phase 2 — build the deck.** A7S into the saviour, saviour into the CPU chassis, the blower,
the control pods, the backplane pressed onto the A7S's GPIO pins, the printed keys, the
faceplate, the top.

There's a shared parts page up front — the eight printed parts, the electronics, and the phase 1
solder BOM — so you can lay everything out and check it before you start.

**No glue anywhere.** If something needs forcing, it's in the wrong orientation.

## Ten pages, on purpose

Ten pages, and staying short is a requirement rather than an accident. People carry stacks of
these around a workshop. Steps aren't one-per-page — each is a self-contained block and the
print layout packs two or three to a sheet, so the page count stays flat as detail gets added.

If you regenerate it, check the page count afterwards.

## Print settings

Letter or A4, colour, double-sided is fine. Margins come from the document, so print at 100%.
"Fit to page" shrinks the pin callouts on the soldering steps, and those are the ones you
actually need to read.

## Before you start

The guide covers the build. Two things sit outside it:

- **Burn the card** first — [`../image/`](../image/).
- **Flash the RP2040** — [`../hardware/rp2040/`](../hardware/rp2040/). Easiest with the
  backplane unmated, so do it during phase 1.

## Errata

Nothing yet. If you build from this guide and something's wrong, misleading or missing, open an
issue. It's worth more to the next builder than to you, which is exactly why it's easy to skip.
