# The Radxa Cubie A7S, and what it does in a deck

The deck runs on a **Radxa Cubie A7S** — an Allwinner **A733** SBC. Here's what the board is,
what works, and where the interesting parts are. Written for someone deciding whether to
build one, or trying to use a pin the guide doesn't cover.

## The chip

| | |
|---|---|
| SoC | Allwinner **A733**, die `sun60iw2` |
| CPU | 2× Cortex-**A76** @ 2.0 GHz + 6× Cortex-**A55** @ 1.79 GHz |
| RAM | LPDDR4X, 4 GB or 8 GB |
| GPU | Imagination PowerVR BXM-4-64 |
| **NPU** | **VIP9000, ~3 TOPS** |
| PMIC | AXP8191 |
| Wireless | AIC8800D80 — WiFi 6 + Bluetooth, behind an internal USB hub |
| Wired | Gigabit ethernet, YT8531 PHY |
| Storage | microSD; eMMC on some SKUs; PCIe Gen3 ×1 over an FFC add-on |
| Display out | DisplayPort over USB-C. **No HDMI connector, no MIPI-DSI.** |
| Headers | 30-pin + 15-pin GPIO — what the backplane mates with |

Two A76s is what makes this feel different from the usual eight-A55 SBC. Single-thread work —
a shell, a Python tool, anything interactive — lands on a core roughly twice as fast as the
little cluster, and the HMI is noticeably better for it.

## The NPU is the reason to pick this board

The **VIP9000 works on retail silicon**. It shows up as `/dev/vipcore` and runs through
Imagination's VIPLite runtime. YOLOv8n quantised to int16 does an inference in about
**12.6 ms — call it 79 FPS**.

That's unusual. The same accelerator is fused off on several sibling parts, and buying a board
where it's live is most of why this SoC got picked. Models compile ahead of time with
Allwinner's ACUITY toolchain into an `.nb` network binary targeting the A733 specifically —
you can't hand it an ONNX file at runtime.

One trap: **quantise to int16, not uint8.** uint8 gives you detections that look plausible and
are wrong.

## What the deck actually uses

The A7S in a deck isn't the A7S on a desk. Most of what the board offers, the deck ignores:

| Block | In the deck |
|---|---|
| **CPU** | Both clusters, `ondemand`, per-cluster cpufreq. Cooling story is [`THERMAL.md`](THERMAL.md). |
| **NPU** | Available. `/dev/vipcore` comes up at boot. |
| **WiFi / Bluetooth** | Both work. Getting there took a USB hub rescue and firmware calibration paths — [`SOFTWARE-STACK.md`](SOFTWARE-STACK.md). |
| **microSD** | This is root. |
| **GPIO headers** | The whole point. SPI1, UART2, UART3, I²C and a pile of GPIO go to the backplane. |
| **Display out** | **Deliberately off.** The deck's screen is the SPI panel. |
| **Ethernet** | Works, but isn't the deck's normal path. See below. |
| **GPU** | Unused. The HMI draws to the framebuffer. |
| **PCIe / NVMe** | Unused. Needs the Radxa A7-series HAT and its own FPC cable. |
| **Audio** | The A7S routes audio over DisplayPort and has no analog jack, so a deck with no DP output has no audio path. |

### On disabling DisplayPort

The deck ships an overlay that turns the eDP/DP pipeline off. That's not a workaround for
anything — the deck's display is the SPI panel, nothing ever gets plugged into the USB-C
display path, and leaving an unused pipeline enabled costs boot time and fills the log. If you
want DP out for a variant build, drop the `noedp` overlay.

### On ethernet

The driver is out-of-tree, built during provisioning, and **installed but not auto-loaded**.
`modprobe dwmac-sun60iw2` brings the link up when you want it. It's off by default because the
deck's normal life is wireless and battery-powered, where a wired NIC is dead weight.

Also: **a plugged ethernet cable blocks U-Boot.** The deck won't finish booting with a live
cable attached. Boot first, then plug in. This one gets everybody once.

## Mainline Linux

Worth knowing if you plan to chase upstream kernels: **`sun60i` support is young.** As of now
there are essentially no A733 lines merged into mainline — pinctrl, the clock controller and
the RTC exist as RFC and v1 patch series, and the biggest missing piece is open DRAM init,
without which mainline U-Boot only gets reached through the vendor first-stage loader.

So the card image runs a **6.18 vendor-derived kernel**, not a mainline one. That's an honest
description of where the platform is, not a permanent state. It moves, and the image moves
with it.

If you want to experiment, do it on a separate card. The deck's card is a working deck.

## Serial console

The escape hatch for everything. **UART0 on the 30-pin header** — pin 8 TX, pin 10 RX, pin 6
GND, **115200 8N1**. Don't connect VCC.

Once the backplane is on, those pins are underneath it, so they're brought out to the shield's
test points instead: **TP1 = TX, TP2 = RX**.

## Powering it

**5 V at 3 A** into the A7S's own USB-C port. Under-powering an A733 looks like random reboots
partway through boot, which reads exactly like a corrupt SD card. If a deck reboots during
boot, check the supply before anything else.

The backplane pulls its 5 V and 3V3 off the A7S header through polyfuses. There's no second
battery.
