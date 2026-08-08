# v2 Shield Bring-up — screen + buttons

Ordered checklist for first assembly and power-up of the fabbed v2 backplane. Goal of this pass:
**working TFT + working front buttons.** Radios, joystick, encoder, Flipper header come later.

> **⚠ Board #2 is the only living A7S.** Rev1's header mirror killed board #1 the moment it was
> seated. v2 is verified pin-for-pin on paper ([refs/HEADER-MATE-VERIFICATION.md](refs/HEADER-MATE-VERIFICATION.md))
> but **not yet fab-verified** — every powered step below is gated by an ohmmeter step first.

**As-built power tree (netlist truth — simpler than the §5 design-doc vision, no LDO / no load switch):**

```
A7S 5V  (J1.2, J1.4)  -> F1 (1A polyfuse) -> +5V  -> RP2040-Zero 5V, TFT VCC (J3.1), Flipper J12.1
A7S 3V3 (J1.1, J1.17) -> F2 (polyfuse)    -> +3V3 -> radio sockets J5.2/J6.2, C1/C2, Flipper J12.9
```

- **F1 and F2 are the ONLY links** from the header rails to the shield rails. Unpopulated fuse =
  dead rail. If no polyfuse on hand, a wire jumper works (fuse is a firebreak, not required).
- For screen+buttons only, **F2 can stay empty** (nothing on +3V3 is needed this pass); C1/C2
  optional (radio decap).
- TFT is a 5 V module (onboard regulator + level shifter); XPT2046 runs from the TFT module's own 3V3.

---

## Phase 0 — bare board, before/while soldering (ohmmeter only)

- [ ] **The rev1-killer check** (bare board): J1 pads **1, 2, 4, 17 → any GND pad** (J1.6/9/14/20/25/30,
      J2.4/9) all read **OPEN**. J1.2 ↔ J1.1 (5V↔3V3) open.
- [ ] All GND pads continuous with each other.
- [ ] Dry-fit the female headers on the **unpowered** A7S to confirm J1 = 30-pin north row,
      J2 = 15-pin south row, silk pin numbers line up with the A7S's own pin 1.

## Phase 1 — solder order (re-check 5V↔GND / 3V3↔GND open after each stage)

1. [ ] **J1 + J2 female headers** (if not already on). Re-run the Phase-0 short check *through the
       soldered pins*.
2. [ ] **F1** (and F2 if fusing 3V3 now) — polyfuse or jumper.
3. [ ] **SW1–SW4** buttons (nets: SW*.1 → RP2040 GP2..GP5, SW*.2 → GND — active-low, internal pull-ups).
4. [ ] **A1 RP2040-Zero**. Orientation per silk; castellated or pin-soldered.
5. [ ] **J3 TFT socket** (1×14 female) — or solder the module direct. Module pin order
       (TJCTM24028-SPI): `1 VCC(5V) · 2 GND · 3 CS · 4 RESET · 5 DC · 6 SDI · 7 SCK · 8 LED · 9 SDO(NC!)
       · 10 T_CLK · 11 T_CS · 12 T_DIN · 13 T_DO · 14 T_IRQ`. **Pin 9 SDO is intentionally
       unconnected** — the TFT is write-only on the shared bus; do not "fix" it.
6. [ ] Skip for this pass: J5/J6 radio sockets, J8/J10/J11 solder fields, J12 Flipper socket, C1/C2.

Final ohm check: +5V↔GND ≥ kΩ-range (bulk caps will show charging), 3V3↔GND open (F2 empty) — and
**J3.1 ↔ J1.2 continuity through F1** (proves the fuse path).

## Phase 2 — shield alone, powered over RP2040 USB (no A7S anywhere near it)

The RP2040-Zero's 5V pin ties straight to its USB VBUS, so its USB-C powers the whole +5V rail —
a free standalone test rig.

- [ ] Plug RP2040 USB-C. Expect the CIRCUITPY drive.
- [ ] Copy **[`../rp2040/code_phase2_screen_buttons.py`](../rp2040/code_phase2_screen_buttons.py)** → `CIRCUITPY/code.py`. It gives:
      onboard WS2812 green heartbeat (= RP2040 powered, visible without USB console),
      SW1–SW4 DOWN/UP events on the serial console, and an optional standalone TFT test.
- [ ] Buttons: `screen /dev/ttyACM0 115200`, press SW1–SW4. Validates the button path end-to-end
      before the A7S is ever involved.
- [ ] **Standalone screen test (optional, proves the panel without the A7S):** TFT module *out of
      J3*, jumpered to the unpopulated solder-field holes per the map in the firmware header
      (VCC→J12.1, GND→J12.8, CS/RST/DC→J10.1-3, SDI→J11.2, SCK→J11.1, LED→J8.5). On boot the
      firmware lights the backlight and draws red|green|blue bars → panel verified.

> **⚠ Never dual-power:** once the shield is mated to a powered A7S, do **not** plug the RP2040's
> USB — VBUS would back-drive the A7S 5V rail (no diode on the Zero). Reprogram the RP2040 only
> with the A7S unpowered/unmated. (UF2 bootloader alternative later: BOOTSEL over UART-triggered reset.)

## Phase 3 — first mate

1. [ ] A7S **alone** boots first (baseline): **ethernet unplugged** (plugged eth blocks U-Boot),
       power via USB-C1, hotplug eth after boot, ssh to the board works. Power off, unplug.
2. [ ] Mate the shield. Visual: no bent pins, headers fully seated, right port edge clear.
3. [ ] Power on (battery/bank ≥ 5V/3A into USB-C1, eth unplugged). Watch/smell for 10 s.
       A7S boot LED behaves exactly like the baseline boot.
4. [ ] Multimeter on the mated stack: +5V rail ≈ 5 V (e.g. at J3.1), GND common.
5. [ ] Hotplug eth, then ssh in. If no ssh: serial console is on the shield testpads
       **TP1 = CONSOLE_TX (PB9) / TP2 = CONSOLE_RX (PB10)** — CH341 @ 115200 8N1.
6. [ ] First sign of life for the display path, from the A7S shell: pinmux-check then toggle the
       backlight GPIO **PB6** high → backlight lights. (Check claimed lines with `gpioinfo` first.)

## Phase 4 — screen software (A7S side; no RP2040 involvement)

Driver plan depends on which image the board is booting (BSP 5.15 bullseye r6 vs mainline 6.18
liberated chain) — detect with `uname -r` first.

- Common DT shape (design doc §6): `spi1` with `cs-gpios = <PD10>,<PM3>`; child 0 = ILI9341
  (DC=PD14, RESET=PB2, backlight=PB6/PWM0), child 1 = ads7846/XPT2046 (IRQ=PM4).
- **BSP 5.15:** `fbtft` ili9341 + `ads7846` (confirm both in `bsp_defconfig`), fbcon on the panel.
- **Mainline 6.18:** DRM tiny `ili9341` (`adafruit,yx240qv29`) + `ads7846`; needs spi1 pinmux in the
  sun60iw2 DT port; `gpio-backlight` on PB6 if PWM isn't up yet.
- Start **SPI ≤ 8 MHz** (shared-bus rule); screen-only can be raised later, drop back when radios arrive.
- Test ladder: `gpioinfo` pinmux → backlight on → panel probe dmesg → `/dev/fb0`/DRM card →
  test pattern → fbcon/console on TFT. Touch after display: `evtest` on the ads7846 node.

## Phase 5 — buttons end-to-end (RP2040 → A7S)

Buttons already work at the RP2040 (Phase 2). The remaining piece is the **UART2 event link**
(design: events-only, was still TODO at bench bring-up):

- Wiring (netlist): RP2040 **GP0 (TX) → A7S PB1 (UART2 RX, J1.11)**, **GP1 (RX) ← A7S PB0 (UART2 TX, J1.7)**.
- [ ] RP2040 firmware: emit one line per edge, e.g. `B1:D`/`B1:U`, 115200 8N1.
- [ ] A7S: enable `uart2` (PB0/PB1) in DT → `/dev/ttySn`; verify raw events with picocom while
      pressing buttons.
- [ ] Then a small daemon (python-uinput/evdev) mapping lines → key events, so buttons act as a
      normal keyboard to apps.

## Debug cheatsheet

| Symptom | Look at |
|---|---|
| A7S dead/no LED after mate | UNPLUG FAST; re-run Phase 0 short check mated (rails ↔ GND) |
| Boots but no ssh | eth plugged too early (boot blocker); TP1/TP2 serial console |
| Backlight never lights | PB6 pinmux (`gpioinfo`), then J3.8 continuity to J2.5 |
| Panel init fails / garbage | SPI speed (≤8 MHz), CS=PD10 muxing, DC/RST lines (J1.26/J1.29) |
| Touch dead | TOUCH_CS PM3 (J2.2), IRQ PM4 (J2.3); ads7846 shares SPI — needs its own CS in DT |
| Buttons dead on A7S but fine on USB | UART2 DT node; GP0/GP1 crossover; common GND via headers |
