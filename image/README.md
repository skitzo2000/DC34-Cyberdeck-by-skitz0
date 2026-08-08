# The card image

A whole deck on one card. Burn it, put it in, power on. No install step, no network, no
keyboard.

> **The first image isn't published yet.** It gets captured off a master deck on real
> hardware, and that session hasn't happened. Everything below is how it works and what the
> release will contain — the download goes live with the release. Watch the repo or check
> [Releases](../../releases).

## Download

Images ship as **[GitHub Releases](../../releases)**. They're a couple of gigabytes, which is
well past what belongs in a git repo.

Two files per release:

| File | |
|---|---|
| `a7s-deck-<date>.img.xz` | the image |
| `a7s-deck-<date>.img.xz.sha256` | its checksum |

Check it before you burn it. A truncated download gives you a card that boots most of the way
and then fails somewhere confusing:

```sh
sha256sum -c a7s-deck-<date>.img.xz.sha256
```

## What you need

- A **microSD card, 32 GB or bigger**, A1 or A2 rated. Class-10-without-an-A-rating works,
  but the deck feels slow — the HMI and the tool catalogue both do small random reads.
- A card reader.

## Burning it

**Graphically** — [Raspberry Pi Imager](https://www.raspberrypi.com/software/) or
[balenaEtcher](https://etcher.balena.io/). Both read `.xz` directly. In Imager, pick "Use
custom" and **skip the OS-customisation prompt** — it writes Raspberry Pi OS settings this
image doesn't read, and the deck asks you for what it needs on first boot anyway.

**From a shell:**

```sh
xzcat a7s-deck-<date>.img.xz | sudo dd of=/dev/sdX bs=4M status=progress conv=fsync
sync
```

`/dev/sdX` is the **whole card**, not a partition — `/dev/sdb`, not `/dev/sdb1`. Get it wrong
and you overwrite a disk you wanted. Run `lsblk` before and after inserting the card; the one
that appears is the one you want.

## First boot

Power the deck from its USB-C port with a supply that does **5 V at 3 A**. Under-power an
A733 and you get random reboots partway through boot, which looks exactly like a corrupt
card and sends people re-burning for an afternoon.

Then the deck walks itself through setup, on its own screen:

```
grow the filesystem  ──▶  CALIBRATE  ──▶  SET CREDENTIALS  ──▶  LOCK  ──▶  menu
   (first boot)          (four taps)      (password + PIN)     (every boot after)
```

1. **It grows its filesystem** to fill the card and generates its own SSH host keys. Takes a
   few seconds, happens once. Every deck gets its own keys, so no two decks off the same
   image can impersonate each other.
2. **It asks you to calibrate the touchscreen.** Four taps at the corners. It's a resistive
   panel and the calibration measures *your* panel, so it can't be baked into the image.
3. **It asks for a password and an unlock PIN.** Both twice, on the on-screen keyboard and
   the PIN pad. Neither is optional and neither can be skipped.
4. **It locks.** From then on the deck comes up locked and the PIN opens it. Three wrong
   tries and it locks you out for a while.

That order is load-bearing. Setup is all taps on small targets, so on an uncalibrated panel
they land in the wrong place — a deck that asked for a PIN before calibrating could be
impossible to get past. And locking a deck whose PIN was never set would brick it.

Then join your WiFi from the HMI and you've got a deck.

## What's on it

- **Debian trixie**, kernel **6.18.19-edge** for `sun60iw2`.
- The deck's **device-tree overlays**, compiled and enabled — panel, touch, the RP2040 link,
  and the Flipper header's UART, I²C and chip-select.
- The **HMI**, drawn straight to the framebuffer. No desktop, no display manager.
- The **input daemon**, turning RP2040 traffic into evdev events.
- **~113 packages** of radio, RF, network, forensics and hardware tooling, plus upstream
  binaries, all reachable from the HMI.
- **`cyberdeck-pins`, `cyberdeck-radio`, `cyberdeck-flipper`** — the deck-specific tools.
- A **`human`** operator account with sudo, whose password you set at first boot.

## What it can't do for you

The **RP2040 firmware isn't on the card** and can't be — it runs on the microcontroller on
the backplane, not the A7S. Flash it yourself from [`../hardware/rp2040/`](../hardware/rp2040/).
Skip it and the deck boots fine with every button, the joystick and the encoder dead.

## Recovery

**Forgot the PIN.** The HMI's terminal runs as root. Drop the stamp and the hash, reboot, and
setup runs again:

```sh
rm /etc/cyberdeck/auth.hash /etc/cyberdeck/credentials-set
reboot
```

**Touch lands in the wrong place.** Settings ▸ DISPLAY ▸ CALIBRATE TOUCH — same code the
first-boot flow runs, reached another way.

**Nothing on the panel at all.** Serial console on the backplane test points — **TP1 = TX,
TP2 = RX**, 115200 8N1, and don't connect VCC. That's the escape hatch for everything else.

**Card looks dead.** Re-burn it. If a second card does the same thing, it's the supply or the
deck, not the image — check for 5 V/3 A before suspecting anything else.

## Building the image yourself

You don't need to. But it's not a mystery blob either — scripts in the working repo build it
from a stock Radxa base image, provision it on a real deck, then strip every per-deck secret
and shrink it. The strip removes WiFi profiles, SSH host keys, `authorized_keys`, the machine
ID, the stored random seed, the touch calibration, the operator password, logs and shell
history, then re-arms every once-per-deck flow so the next boot behaves like a first boot.

That process lives in the working repo rather than here, because it needs the hardware, a
card reader and about an hour.
