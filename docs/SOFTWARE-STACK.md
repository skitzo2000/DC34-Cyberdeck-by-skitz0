# The software stack

What's on the card, why each piece is there, and where to look when something misbehaves.

## The shape of it

```
        HMI  ──drawn straight to /dev/fb0──▶  the SPI panel
         │
         ├── input daemon ◀── UART2 ◀── RP2040 ◀── buttons, joystick, encoder
         ├── touch ◀── XPT2046 on SPI1
         └── tools: cyberdeck-pins · cyberdeck-radio · cyberdeck-flipper · ~113 packages

  Debian trixie · kernel 6.18.19-edge (sun60iw2)
  device-tree overlays: cyberdeck-shield, cyberdeck-noedp
```

**No desktop environment, no display manager, no X.** The HMI owns the panel and draws to the
framebuffer directly. That isn't minimalism for its own sake — a 320×240 resistive panel is a
bad fit for a desktop, and a compositor between the deck and its screen is a whole class of
things that can fail on boot.

## The HMI

Lives in [`cyberdeck-hmi`](https://github.com/skitzo2000/cyberdeck-hmi). It's what you see when
the deck comes up: menu, settings, network config, a terminal, the tool catalogue.

Its first-boot sequence is a hard-ordered state machine, and the order is load-bearing:

```
CALIBRATE  ──▶  SET CREDENTIALS  ──▶  LOCK  ──▶  menu
(no cal file)   (no stamp)           (every boot after)
```

Each step needs the one before it. Setup is all taps on small targets, so on an uncalibrated
resistive panel they land in the wrong place — a deck that asked for a PIN before calibrating
could be impossible to get past. And locking a deck whose PIN was never set would brick it
outright. Neither flow can be escaped: Back steps *backwards* through setup, and does nothing
at all on the lock screen.

Per-deck state, none of which is in the image:

| File | Written by |
|---|---|
| `/etc/cyberdeck/touch-cal.json` | calibration |
| `/etc/cyberdeck/credentials-set` | setup, when it completes |
| `/etc/cyberdeck/auth.hash` | the PIN hash |
| `/etc/cyberdeck/auth.lockout` | the failed-attempt counter |

Lock behaviour is configurable in `prefs.json` under `lock` — `enabled`, `pin_length`,
`max_attempts`, `lockout_duration_seconds`, `lock_on_wake`. Setting `lock.enabled: false`
skips the lock screen but **not** setup: the system password isn't optional.

## Input

The RP2040-Zero on the backplane owns every human input — four on-board buttons, two
off-board, the thumbstick and the encoder — and emits one line per edge over UART2 at 115200.
`deck-input` on the A7S turns those into evdev events, so applications see an ordinary
keyboard and never know there's a microcontroller involved.

The encoder is on **GP12/GP13** on shipped v2 boards.

The firmware isn't on the card image and can't be — flash it yourself from
[`../hardware/rp2040/`](../hardware/rp2040/).

Note the Zero's 5 V pin ties straight to USB VBUS. That makes an unmated backplane a free
standalone test rig — but once it's mated to a powered A7S, **don't plug the RP2040's USB**,
because VBUS back-drives the A7S's 5 V rail. Reprogram it with the A7S unpowered.

## Deck tools

Three tools exist because the deck has hardware a generic distro knows nothing about:

| | |
|---|---|
| **`cyberdeck-pins`** | GPIO census. Forces each pin's internal pull both ways — a pin with nothing on it follows the bias, a pin with hardware on it refuses. `--listen` watches lines for traffic; `--save`/`--diff` compares two censuses, so you can pull a module and see exactly which pins changed. |
| **`cyberdeck-radio`** | Drives the radio sockets. |
| **`cyberdeck-flipper`** | Speaks the Flipper expansion-module protocol host-side — idles the way the firmware does, answers an announcing module with a heartbeat, handles the baud-rate handshake. |

## The catalogue

Roughly **113 packages** plus a set of upstream binaries: radio and SDR, wireless auditing,
network analysis, forensics, hardware and bus tools, and enough of a shell environment to live
in. All reachable from the HMI without a keyboard.

## The fixes that make the hardware behave

These aren't obvious, aren't in any base image, and each one cost real time to find. Build a
card from a stock image instead of the released one and this is what you're missing.

**WiFi enumeration.** The AIC8800 sits behind an onboard WCH USB2 hub. The kernel powers the
WiFi rails, but EHCI1 enumeration races ahead of the AIC module coming ready, so the hub never
enumerates and there's no `wlan0` **at all**. `aic-hub-rescue` rebinds the EHCI1 controller
after the rails settle, retrying six times. It's `WantedBy=sysinit.target` because it has to
precede NetworkManager — which also means auditing `multi-user.target.wants` doesn't show it,
and that's how it stayed missing.

**WiFi calibration.** Without the firmware symlinks the driver falls back to a txpower table
about 2 dB above the board's own calibration. It associates fine, then degrades EVM at high
MCS — retries and dropped links that look like poor coverage.

**Bluetooth.** The vendor `aic_btusb` driver is blacklisted outright. The deck uses mainline
`btusb`, which wins deterministically once the vendor module is out of the way.

**Idle.** `a7s-noidle-deep` avoids a PSCI deep-idle Oops.

**Module policy.** Load order, blacklists and the regulatory domain are pinned rather than left
to whatever probes first.

**Per-deck identity.** On first boot the deck expands its filesystem to fill the card and
generates its own SSH host keys. Every deck from the same image gets different keys — without
that, any deck could impersonate any other.

## Where to look when something's wrong

| Symptom | Look at |
|---|---|
| No `wlan0` at all | `lsusb -d 1a86:8091` — if the hub's missing, `systemctl status aic-hub-rescue` |
| WiFi associates then drops | `dmesg \| grep userconfig` — expect the subdir path and "userconfig download complete" |
| No `hci0` | `lsmod \| grep -c aic_btusb` should be `0` |
| Blank panel on boot | `journalctl -u fb-hmi` |
| Taps land in the wrong place | Settings ▸ DISPLAY ▸ CALIBRATE TOUCH |
| Buttons dead | `systemctl status deck-input`, then check UART2 traffic directly. If it's all of them, the RP2040 probably has no firmware. |
| No NPU | `test -c /dev/vipcore`; `lsmod \| grep vipcore` |
| No ethernet | It's blacklisted on purpose — `modprobe dwmac-sun60iw2` |
| Nothing at all on the panel | Serial console, TP1/TP2, 115200 8N1 |

## The rule

> **Anything done to a deck goes in the repo, in the same change.**

This exists because three defects once lived only on a single hand-built card and had never
been committed — an ordering cycle in a systemd unit, a missing dependency, and the WiFi
calibration symlinks. All three were invisible while one deck existed, and all three surfaced
the moment a card got built from source.

A fix applied to hardware and not written down is a fix you're going to lose, and you find out
at the worst possible moment.
