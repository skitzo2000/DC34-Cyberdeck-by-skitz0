# Device-tree overlays

These make the deck's hardware appear to Linux. Both ship on the card image, compiled and
enabled during provisioning, so you don't need to touch them to build a deck.

They're here because a routed pin the device tree never switches on is indistinguishable from
dead hardware. When you go to use a pin the guide doesn't cover, this is the file that tells you
whether it's live.

| File | What it does |
|---|---|
| [`sun60i-a733-cyberdeck-shield.dts`](sun60i-a733-cyberdeck-shield.dts) | The backplane. SPI1 and its chip-selects, the ILI9341 panel, the XPT2046 touch controller, UART2 to the RP2040, UART3 and I²C on the Flipper header, and the radio sockets. |
| [`sun60i-a733-cyberdeck-noedp.dts`](sun60i-a733-cyberdeck-noedp.dts) | Turns off the eDP/DisplayPort output. The deck's screen is the SPI panel, and leaving the DP pipeline up costs boot time and log noise for an output nothing is plugged into. |

## Building them by hand

If you're working outside the card image:

```sh
dtc -@ -I dts -O dtb -o sun60i-a733-cyberdeck-shield.dtbo sun60i-a733-cyberdeck-shield.dts
cp sun60i-a733-cyberdeck-shield.dtbo /boot/dtb/allwinner/overlay/
```

then add the overlay name to `overlays=` in `/boot/armbianEnv.txt` and reboot.

`-@` isn't optional — without it the overlay has no symbol table and won't apply.

## What's on which pin

The overlay is the implementation. The pin map it implements is in
[`../backplane/SCHEMATIC.md`](../backplane/SCHEMATIC.md), and the Flipper header specifically is
in [`../backplane/FLIPPER-HEADER.md`](../backplane/FLIPPER-HEADER.md), with a column for what
each pin can actually do on a running deck.
