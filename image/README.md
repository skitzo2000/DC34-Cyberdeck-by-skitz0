# DC34 CyberDeck — SD card image

Everything is already installed. Flash the card, put it in the deck, power it on.

**Version:** 1.1
**Download:** [`DC34-Cyberdeck.img.xz`](../../releases/latest) (1.2 GB) from
[Releases](../../releases/latest)
**Card:** microSD, **16 GB or larger**

---

## 1. Flash it

The image is a standard `.img.xz`. Every tool below reads it directly — **do not decompress it
first**.

| Tool | Platform | Notes |
|---|---|---|
| [balenaEtcher](https://etcher.balena.io/) | Win / macOS / Linux | Easiest. Select image → select card → Flash. |
| [Raspberry Pi Imager](https://www.raspberrypi.com/software/) | Win / macOS / Linux | *Choose OS ▸ Use custom*. Skip the customisation prompt — it does not apply here. |
| Rufus | Windows | Pick **DD mode** if asked. |
| `dd` | Linux / macOS | Below. |

```bash
xz -dc DC34-Cyberdeck.img.xz | sudo dd of=/dev/sdX bs=4M conv=fsync status=progress
sync
```

`/dev/sdX` is the **whole card**, not a partition — `/dev/sdb`, never `/dev/sdb1`. Run `lsblk`
immediately before flashing to confirm the letter: they are assigned in plug order and change
between insertions.

**Verify the download first** (optional):

```bash
sha256sum -c DC34-Cyberdeck.img.xz.sha256
```

## 2. First boot

Card into the deck, then power on **with the ethernet cable unplugged** — plug it in later if you
want it. Power is 5 V at 3 A into the A7S's USB-C port.

The first boot runs four things once:

1. **Grows the filesystem** to fill your card, whatever size it is.
2. **Generates this deck's own SSH host keys**, so no two decks share an identity.
3. **Touch calibration** — four taps, one per corner.
4. **Set your password and unlock PIN.**

Give it a minute before the UI appears; the filesystem grows first.

**There is no default password.** You set both credentials yourself, on the panel, on first boot:

- **Password** — for the `human` account. Used for `sudo`, SSH and the serial console. Minimum
  6 characters.
- **PIN** — 4 digits, unlocks the deck from the lock screen.

Then the deck comes up in the HMI. Join your network from **Settings ▸ Network** — the image
carries no WiFi credentials.

## 3. The one thing the card can't do for you

The **RP2040 input firmware** isn't on this image and can't be — it runs on the microcontroller on
the backplane, not the A7S. Flash it from [`../hardware/rp2040/`](../hardware/rp2040/); it's a
single file copy onto a USB drive.

Skip it and the deck boots fine with every button, the joystick and the encoder dead.

## 4. If something looks wrong

| Symptom | Fix |
|---|---|
| Taps land off-target | **Settings ▸ DISPLAY ▸ CALIBRATE TOUCH** |
| Card didn't grow | `sudo systemctl start cyberdeck-expand-rootfs` |
| Forgot the PIN | From the HMI terminal: `rm /etc/cyberdeck/auth.hash /etc/cyberdeck/credentials-set`, then reboot — setup runs again |
| Need a console | Serial on TP1/TP2, **115200 8N1**, with a USB-TTL adapter |
| No WiFi | `sudo systemctl restart aic-hub-rescue` then re-scan |
| Buttons and joystick dead | The RP2040 has no firmware — see section 3 |
| Reboots partway through boot | Underpowered. The A733 wants 5 V at 3 A. |

## What's on it

- **Linux 6.18.19** (`6.18.19-edge-sun60iw2`) with the A7S drivers — GMAC ethernet and the
  VIP9000 NPU, both built for this kernel
- **CyberDeck HMI** on the 2.8" SPI panel: touch, buttons, joystick
- **Tool catalogue** — recon, wireless, forensics, crypto and the rest, browsable from Explore
- `human` account with `sudo`; root login disabled

Two tools (`ffuf`, `gobuster`) are not in this build. Install them from the HMI's tool screen once
the deck has a network.

---

Built for **DEF CON 34 Maker Village** · by skitz0
