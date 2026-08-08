#!/usr/bin/env python3
"""Bench monitor for the A7S cyberdeck RP2040-Zero input firmware (code_deck.py).

Reads the firmware's USB-serial debug mirror and renders live control state, so
joystick / encoder / buttons can be verified on a laptop with no A7S involved.

  ./deck_bench.py                 # auto-find the CircuitPython CDC port
  ./deck_bench.py /dev/ttyACM0    # explicit port
  ./deck_bench.py --raw           # dump protocol lines verbatim

Protocol (input/code_deck.py): "Bn:D"/"Bn:U" n=1..8, "E:+"/"E:-", "J:x,y"
(0..1023, centre 512), "HB" every 5 s.  No third-party deps — raw termios.
"""

import os
import select
import sys
import termios
import time

BTN_NAMES = {
    1: "B1 SW1  (GP2)",
    2: "B2 SW2  (GP3)",
    3: "B3 SW3  (GP4)",
    4: "B4 SW4  (GP5)",
    5: "B5 BTN5 (GP6)  A",
    6: "B6 BTN6 (GP7)  B",
    7: "B7 JOY_SW (GP8)",
    8: "B8 ENC_SW (GP11)",
}
CENTRE = 512
DEADZONE = 40
GRID_W, GRID_H = 21, 11  # joystick crosshair box

ESC = "\x1b["
CLEAR, HOME, HIDE, SHOW = ESC + "2J", ESC + "H", ESC + "?25l", ESC + "?25h"
GREEN, DIM, BOLD, AMBER, RED, RESET = (
    ESC + "32m",
    ESC + "2m",
    ESC + "1m",
    ESC + "33m",
    ESC + "31m",
    ESC + "0m",
)


def find_port():
    cands = sorted(
        "/dev/" + n for n in os.listdir("/dev") if n.startswith(("ttyACM", "ttyUSB"))
    )
    return cands[0] if cands else None


def open_serial(dev):
    fd = os.open(dev, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
    t = termios.tcgetattr(fd)
    t[0] = t[1] = t[3] = 0  # iflag oflag lflag: raw
    t[2] = termios.CS8 | termios.CREAD | termios.CLOCAL
    t[4] = t[5] = termios.B115200
    t[6][termios.VMIN] = 0
    t[6][termios.VTIME] = 0
    termios.tcsetattr(fd, termios.TCSANOW, t)
    return fd


class State:
    def __init__(self):
        self.buttons = dict.fromkeys(BTN_NAMES, False)
        self.presses = dict.fromkeys(BTN_NAMES, 0)
        self.enc = 0
        self.enc_cw = self.enc_ccw = 0
        self.x = self.y = CENTRE
        self.joy_samples = 0
        self.xmin = self.ymin = 1023
        self.xmax = self.ymax = 0
        self.hb = 0
        self.last_hb = None
        self.junk = []
        self.total = 0

    def feed(self, line):
        self.total += 1
        try:
            if line.startswith("B") and ":" in line:
                n, act = line[1:].split(":", 1)
                n = int(n)
                if n in self.buttons:
                    down = act == "D"
                    self.buttons[n] = down
                    if down:
                        self.presses[n] += 1
                    return
            elif line == "E:+":
                self.enc += 1
                self.enc_cw += 1
                return
            elif line == "E:-":
                self.enc -= 1
                self.enc_ccw += 1
                return
            elif line.startswith("J:"):
                x, y = (int(v) for v in line[2:].split(","))
                self.x, self.y = x, y
                self.joy_samples += 1
                self.xmin, self.xmax = min(self.xmin, x), max(self.xmax, x)
                self.ymin, self.ymax = min(self.ymin, y), max(self.ymax, y)
                return
            elif line == "HB":
                self.hb += 1
                self.last_hb = time.monotonic()
                return
        except ValueError:
            pass
        self.junk.append(line)
        del self.junk[:-4]


def joy_box(s):
    """Crosshair grid showing the stick position within 0..1023."""
    cx = round(s.x / 1023 * (GRID_W - 1))
    cy = round(s.y / 1023 * (GRID_H - 1))
    centred = abs(s.x - CENTRE) <= DEADZONE and abs(s.y - CENTRE) <= DEADZONE
    mark = f"{DIM}o{RESET}" if centred else f"{BOLD}{GREEN}@{RESET}"
    rows = ["┌" + "─" * GRID_W + "┐"]
    for r in range(GRID_H):
        cells = []
        for c in range(GRID_W):
            if r == cy and c == cx:
                cells.append(mark)
            elif r == GRID_H // 2 and c == GRID_W // 2:
                cells.append(f"{DIM}+{RESET}")
            else:
                cells.append(f"{DIM}·{RESET}")
        rows.append("│" + "".join(cells) + "│")
    rows.append("└" + "─" * GRID_W + "┘")
    return rows


def render(s, port, connected_at):
    out = [HOME]
    up = time.monotonic() - connected_at
    hb_age = "—" if s.last_hb is None else f"{time.monotonic() - s.last_hb:4.1f}s"
    hb_col = (
        RED if (s.last_hb is None and up > 7) or
        (s.last_hb and time.monotonic() - s.last_hb > 7) else GREEN
    )
    out.append(
        f"{BOLD}A7S deck — RP2040 bench{RESET}  {DIM}{port}{RESET}   "
        f"link {hb_col}HB×{s.hb} ({hb_age} ago){RESET}   "
        f"{DIM}{s.total} lines · {up:5.0f}s · Ctrl-C to quit{RESET}{ESC}K\n\n"
    )

    box = joy_box(s)
    dx, dy = s.x - CENTRE, s.y - CENTRE
    centred = abs(dx) <= DEADZONE and abs(dy) <= DEADZONE
    right = [
        f"{BOLD}JOYSTICK{RESET}  GP26/GP27 (ADC)",
        f"  X {s.x:4d}  Δ{dx:+5d}   range {s.xmin if s.xmin<=1023 else 0}–{s.xmax}",
        f"  Y {s.y:4d}  Δ{dy:+5d}   range {s.ymin if s.ymin<=1023 else 0}–{s.ymax}",
        f"  {DIM}centred{RESET}" if centred else f"  {GREEN}{BOLD}OFF-CENTRE{RESET}",
        f"  {DIM}{s.joy_samples} samples · deadzone ±{DEADZONE}{RESET}",
        "",
        f"{BOLD}ENCODER{RESET}  GP9/GP10",
        f"  position {AMBER}{BOLD}{s.enc:+5d}{RESET}   "
        f"CW {s.enc_cw}  CCW {s.enc_ccw}",
    ]
    for i, row in enumerate(box):
        pad = right[i] if i < len(right) else ""
        out.append(f"  {row}   {pad}{ESC}K\n")
    out.append(ESC + "K\n")

    out.append(f"  {BOLD}BUTTONS{RESET}{ESC}K\n")
    for n in sorted(BTN_NAMES):
        down = s.buttons[n]
        badge = f"{GREEN}{BOLD}[### DOWN ###]{RESET}" if down else f"{DIM}[     up    ]{RESET}"
        cnt = s.presses[n]
        cc = f"{AMBER}{cnt:3d}{RESET}" if cnt else f"{DIM}  0{RESET}"
        out.append(f"    {BTN_NAMES[n]:<20} {badge}  {DIM}presses{RESET} {cc}{ESC}K\n")

    out.append(ESC + "K\n")
    if s.junk:
        out.append(f"  {DIM}other serial output:{RESET}{ESC}K\n")
        for line in s.junk[-3:]:
            out.append(f"    {DIM}{line[:76]}{RESET}{ESC}K\n")
    out.append(ESC + "J")
    sys.stdout.write("".join(out))
    sys.stdout.flush()


def main(argv):
    raw = "--raw" in argv
    args = [a for a in argv if not a.startswith("-")]
    port = args[0] if args else find_port()
    if not port:
        sys.exit(
            "no /dev/ttyACM* or /dev/ttyUSB* found — is the RP2040-Zero plugged in\n"
            "(and running CircuitPython with code.py)?"
        )
    try:
        fd = open_serial(port)
    except OSError as e:
        sys.exit(f"cannot open {port}: {e}")

    s = State()
    started = time.monotonic()
    buf = b""
    last_draw = 0.0
    if not raw:
        sys.stdout.write(CLEAR + HIDE)
    try:
        while True:
            r, _, _ = select.select([fd], [], [], 0.1)
            if r:
                try:
                    chunk = os.read(fd, 512)
                except OSError:
                    break
                if not chunk and not os.path.exists(port):
                    break
                buf += chunk
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    line = line.strip().decode("utf-8", "replace")
                    if not line:
                        continue
                    if raw:
                        print(line, flush=True)
                    else:
                        s.feed(line)
            if not raw and time.monotonic() - last_draw > 0.05:
                render(s, port, started)
                last_draw = time.monotonic()
            if not os.path.exists(port):
                break
    except KeyboardInterrupt:
        pass
    finally:
        if not raw:
            sys.stdout.write(SHOW + "\n")
            sys.stdout.flush()
        os.close(fd)
    if not os.path.exists(port):
        print(f"{port} disappeared — device unplugged or reset.")


if __name__ == "__main__":
    main(sys.argv[1:])
