# Connector pinouts

Every connector on the v2 backplane, pin by pin. Reference designators match the silkscreen and
[`kicad/a7s_backplane_routed.kicad_pcb`](kicad/a7s_backplane_routed.kicad_pcb).

Net-level detail for all of it is in [`SCHEMATIC.md`](SCHEMATIC.md); the design rationale is in
[`BACKPLANE-DESIGN.md`](BACKPLANE-DESIGN.md).

| Ref | What | Where |
|---|---|---|
| [J1](#j1--a7s-30-pin-socket-2×15) | A7S 30-pin socket | mates the SBC |
| [J2](#j2--a7s-15-pin-socket-1×15) | A7S 15-pin socket | mates the SBC |
| [J3](#j3--28-tft--touch-1×14) | 2.8" TFT + touch | front |
| [J5 / J5b](#j5--j5b--radio-1) | Radio 1 socket + AUX | not populated on the reference build |
| [J6 / J6b](#j6--j6b--radio-2) | Radio 2 socket + AUX | J6 front face, J6b back |
| [J7](#j7--breakout-2×7) | Breakout | back |
| [J8](#j8--joystick-solder-field) | Joystick solder field | board edge |
| [J9](#j9--qwiic-1×4) | QWIIC / I²C | back |
| [J10](#j10--encoder-solder-field) | Encoder solder field | board edge |
| [J11](#j11--button-solder-field) | Buttons 5 and 6 | board edge |
| [J12](FLIPPER-HEADER.md) | Flipper expansion header | front |
| [TP1 / TP2](#tp1--tp2--console-test-points) | Serial console | back |

Supply rails: **+5V** reaches the board through F1, **+3V3** through F2. Both are polyfuses. An
unpopulated fuse position is an open rail — a wire link works if you don't have one.

---

## J1 — A7S 30-pin socket (2×15)

Mates the A7S's 30-pin header pin-for-pin. Socket pad *P* lands on A7S pin *P*.

| Pin | A7S | Net | | Pin | A7S | Net |
|--:|---|---|---|--:|---|---|
| 1 | 3V3 | +3V3_SBC | | 2 | 5V | +5V_IN |
| 3 | PJ23 | UART3_RX | | 4 | 5V | +5V_IN |
| 5 | PJ22 | UART3_TX | | 6 | GND | GND |
| 7 | PB0 | A7S_U2TX | | 8 | PB9 | CONSOLE_TX → TP1 |
| 9 | GND | GND | | 10 | PB10 | CONSOLE_RX → TP2 |
| 11 | PB1 | A7S_U2RX | | 12 | PB5 | spare, NC |
| 13 | PL6 | spare, NC | | 14 | GND | GND |
| 15 | PL7 | spare, NC | | 16 | PJ24 | RADIO1_CS |
| 17 | 3V3 | +3V3_SBC | | 18 | PJ25 | RADIO1_FLEXB |
| 19 | PD12 | SPI_MOSI | | 20 | GND | GND |
| 21 | PD13 | SPI_MISO | | 22 | PL5 | spare, NC |
| 23 | PD11 | SPI_SCK | | 24 | PD10 | TFT_CS |
| 25 | GND | GND | | 26 | PD14 | TFT_DC |
| 27 | PD17 | I2C_SDA | | 28 | PD16 | I2C_SCK |
| 29 | PB2 | TFT_RST | | 30 | GND | GND |

**+3V3_SBC** (pins 1, 17) is the A7S's own 3V3 output. It is brought to the socket and left
unloaded — peripheral 3V3 comes through F2 instead.

**PB5, PL5, PL6, PL7** (pins 12, 22, 13, 15) are routed to the socket and go nowhere else. They
are idle on a running board and are the pins to reach for if you need spare GPIO.

## J2 — A7S 15-pin socket (1×15)

| Pin | A7S | Net |
|--:|---|---|
| 1 | PB3 | RADIO1_FLEXA |
| 2 | PM3 | TOUCH_CS |
| 3 | PM4 | TOUCH_IRQ |
| 4 | GND | GND |
| 5 | PB6 | TFT_BL |
| 6 | PB4 | SPARE3 → J12 `1W` |
| 7 | PB8 | RADIO2_FLEXA |
| 8 | PB7 | RADIO2_CS |
| 9 | GND | GND |
| 10 | PG0 | RADIO2_FLEXB |
| 11 | PG1 | RADIO1_AUX |
| 12 | PG2 | RADIO2_AUX |
| 13 | PG3 | SPARE0 → J12 `PA4` (spi1 CS4) |
| 14 | PG4 | SPARE1 → J12 `PB2` |
| 15 | PG5 | SPARE2 → J12 `PC3` |

## J3 — 2.8" TFT + touch (1×14)

Module pin order is the TJCTM24028-SPI convention.

| Pin | Module | Net |
|--:|---|---|
| 1 | VCC (5 V) | +5V |
| 2 | GND | GND |
| 3 | CS | TFT_CS (PD10) |
| 4 | RESET | TFT_RST (PB2) |
| 5 | DC | TFT_DC (PD14) |
| 6 | SDI | SPI_MOSI (PD12) |
| 7 | SCK | SPI_SCK (PD11) |
| 8 | LED | TFT_BL (PB6) |
| 9 | SDO | **NC** |
| 10 | T_CLK | SPI_SCK (PD11) |
| 11 | T_CS | TOUCH_CS (PM3) |
| 12 | T_DIN | SPI_MOSI (PD12) |
| 13 | T_DO | SPI_MISO (PD13) |
| 14 | T_IRQ | TOUCH_IRQ (PM4) |

**Pin 9 (SDO) is no-connect.** The panel is write-only so that only one device drives MISO; the
touch controller and the radios tri-state when deselected.

The module is 5 V — it carries its own regulator and level shifter, and the XPT2046 runs off the
module's 3V3.

## J5 / J5b — Radio 1

2×4 socket in nRF24L01+ pin order, plus an offset single AUX pin. **Not populated on the
reference build.**

## J6 / J6b — Radio 2

Same footprint, populated. **J6 is soldered on the front face**, beside the Flipper header. The
2×4 pad grid is symmetric about its own centre, so every pin lands in its hole either way round.
**J6b, the AUX pin, is on the back.**

| Pin | Function | Radio 1 net | Radio 2 net | nRF24 | CC1101 / CC2500 | RFM / LoRa |
|--:|---|---|---|---|---|---|
| 1 | GND | GND | GND | GND | GND | GND |
| 2 | +3V3 | +3V3 | +3V3 | VCC | VCC | VCC |
| 3 | FLEX_A | PB3 | PB8 | CE | GDO0 | RESET |
| 4 | CS | PJ24 | PB7 | CSN | CSN | NSS |
| 5 | SCK | PD11 | PD11 | SCK | SCK | SCK |
| 6 | MOSI | PD12 | PD12 | MOSI | MOSI | MOSI |
| 7 | MISO | PD13 | PD13 | MISO | MISO (GDO1) | MISO |
| 8 | FLEX_B | PJ25 | PG0 | IRQ | GDO2 | DIO0 |
| 9 | AUX | PG1 | PG2 | — | — | DIO1 / ID |

Pins 4–7 are the universal SPI set. Pins 3 and 8 change meaning per module — read the module's
silkscreen and set them in software. CC1101 GDO numbering is vendor-specific.

Both sockets share SPI1 and each has its own chip-select, so both radios can be active at once.
Every radio line goes to an A7S header pin; none of them touch the RP2040.

Pin 9 is a plain GPIO — a bare 8-pin module never reaches it. Use it as a second interrupt.

## J7 — Breakout (2×7)

For wiring to breadboards mounted in the casing.

| Net | Pins | For |
|---|---|---|
| UART3_TX / UART3_RX | PJ22 / PJ23 | ESP-01, HC-12, HC-05 |
| I2C_SDA / I2C_SCK | PD17 / PD16 | I²C sensors, QWIIC, ID EEPROMs |
| +3V3 / +5V | via F2 / F1 | module power |
| GND ×2 | — | — |
| SPARE0–2 | PG3 / PG4 / PG5 | straps and general I/O — also on J12 |

UART3 is the only spare hardware UART that reaches here. UART0 is the console, UART2 is the
RP2040 link. For a second simultaneous UART radio, use a USB-serial dongle on an A7S USB port.

Feeding an ESP-01: 470 µF and 100 nF at the module, CH_PD/GPIO2/RST high, GPIO0 low to flash,
and **3V3 only — never 5 V**.

## J8 — Joystick solder field

Plated edge holes at 2.54 mm, Ø1.0–1.2 mm with a Ø2.2–2.5 mm ring, sized for a beginner's iron
and reachable from the side of the board. Wire the casing-mounted controls here rather than to
the RP2040's castellations.

| Hole | RP2040 |
|---|---|
| 3V3 | RP_3V3 |
| GND | GND |
| X | GP26 (ADC) |
| Y | GP27 (ADC) |
| SW | GP8 |

## J10 — Encoder solder field

For an EC11 with a push switch.

| Hole | RP2040 |
|---|---|
| A | GP12 |
| B | GP13 |
| SW | GP11 |
| GND | GND |

**Rotation is on GP12/GP13** on shipped v2 boards, which is what
[`../rp2040/code_deck.py`](../rp2040/code_deck.py) uses. `a7s_backplane.net` predates final
assembly and still lists GP9/GP10.

## J11 — Button solder field

| Hole | RP2040 |
|---|---|
| BTN5 | GP6 |
| BTN6 | GP7 |
| GND | GND |

## J9 — QWIIC (1×4)

| Pin | Net |
|--:|---|
| 1 | GND |
| 2 | +3V3 |
| 3 | I2C_SDA (PD17) |
| 4 | I2C_SCK (PD16) |

Same bus as J7 and J12. R1/R2 provide the 2.2 kΩ pull-ups.

## TP1 / TP2 — Console test points

The A7S's own UART0, brought out because the header pins sit underneath the backplane once it is
mated.

| Pad | Net | A7S |
|---|---|---|
| TP1 | CONSOLE_TX | PB9 |
| TP2 | CONSOLE_RX | PB10 |

**115200 8N1. Do not connect VCC.**

## SW1–SW4 — On-board buttons

6 mm tactile, under the printed keys. Active-low, using the RP2040's internal pull-ups.

| Switch | RP2040 |
|---|---|
| SW1 | GP2 |
| SW2 | GP3 |
| SW3 | GP4 |
| SW4 | GP5 |

## A1 — RP2040-Zero

| Pin | Net | | Pin | Net |
|---|---|---|---|---|
| 5V | +5V | | GP8 | JOY_SW |
| GND | GND | | GP11 | ENC_SW |
| 3V3 | RP_3V3 (out) | | GP12 / GP13 | ENC_A / ENC_B |
| GP0 | RP_TX → A7S PB1 | | GP16 | onboard WS2812 |
| GP1 | RP_RX ← A7S PB0 | | GP26 / GP27 | JOY_X / JOY_Y (ADC) |
| GP2–GP5 | BTN1–BTN4 | | GP9, GP10, GP14, GP15, GP28, GP29 | spare |
| GP6 / GP7 | BTN5 / BTN6 | | | |

The UART crosses over — GP0 (TX) goes to the A7S's RX — with 100 Ω series resistors R3/R4.

**No radio net reaches the RP2040.** It handles human input only.

The Zero's 5 V pin ties straight to its USB VBUS with no diode, so its USB-C can power the whole
board as a standalone test rig. With the backplane mated to a powered A7S, leave that USB
unplugged — it back-drives the A7S 5 V rail.
