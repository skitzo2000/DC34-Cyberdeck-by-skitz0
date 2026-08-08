#!/usr/bin/env python3
"""Run a snippet on the RP2040 via the CircuitPython raw REPL, then resume code.py.

  ./deck_repl.py snippet.py      # exec a file
  ./deck_repl.py -               # exec stdin

Ctrl-C interrupts code.py, Ctrl-A enters raw REPL, the snippet is sent + run with
Ctrl-D, then Ctrl-B + Ctrl-D soft-reboots so code.py takes over again.
"""

import os
import select
import sys
import termios
import time

PORT = os.environ.get("DECK_PORT", "/dev/ttyACM0")


def open_serial(dev):
    fd = os.open(dev, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
    t = termios.tcgetattr(fd)
    t[0] = t[1] = t[3] = 0
    t[2] = termios.CS8 | termios.CREAD | termios.CLOCAL
    t[4] = t[5] = termios.B115200
    t[6][termios.VMIN] = 0
    t[6][termios.VTIME] = 0
    termios.tcsetattr(fd, termios.TCSANOW, t)
    return fd


def read_until(fd, needles, timeout=6.0):
    """Accumulate until any needle appears (or timeout). Returns the buffer."""
    buf = b""
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        r, _, _ = select.select([fd], [], [], 0.05)
        if r:
            try:
                chunk = os.read(fd, 1024)
            except OSError:
                break
            buf += chunk
        if any(n in buf for n in needles):
            return buf
    return buf


def write_slow(fd, data, chunk=48):
    """CircuitPython's raw-REPL input buffer is small; feed it in chunks."""
    for i in range(0, len(data), chunk):
        os.write(fd, data[i : i + chunk])
        time.sleep(0.02)


def drain(fd, seconds):
    """Swallow whatever code.py is currently spewing (the J:/HB flood)."""
    buf = b""
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        r, _, _ = select.select([fd], [], [], 0.05)
        if r:
            try:
                buf += os.read(fd, 4096)
            except OSError:
                break
    return buf


def main(argv):
    if not argv:
        sys.exit(__doc__)
    src = sys.stdin.read() if argv[0] == "-" else open(argv[0]).read()

    fd = open_serial(PORT)
    try:
        drain(fd, 0.5)  # clear the in-flight event flood first
        for _ in range(5):  # one Ctrl-C often lands mid-print and is missed
            os.write(fd, b"\x03")
            time.sleep(0.15)
        if b">>>" not in drain(fd, 1.5):
            sys.exit("no REPL prompt after Ctrl-C — is code.py trapping it?")
        os.write(fd, b"\x01")  # raw REPL
        if b"raw REPL" not in read_until(fd, [b"raw REPL"], 3.0):
            sys.exit("could not enter raw REPL")

        write_slow(fd, src.encode() + b"\x04")
        out = read_until(fd, [b"\x04>"], float(os.environ.get("DECK_TIMEOUT", "25")))

        body = out.split(b"OK", 1)[-1]
        parts = body.split(b"\x04")
        stdout = parts[0].decode(errors="replace") if parts else ""
        stderr = parts[1].decode(errors="replace") if len(parts) > 1 else ""
        print(stdout.strip())
        if stderr.strip():
            print("--- device stderr ---", file=sys.stderr)
            print(stderr.strip(), file=sys.stderr)
    finally:
        os.write(fd, b"\x02")  # leave raw REPL
        time.sleep(0.2)
        os.write(fd, b"\x04")  # soft reboot -> code.py resumes
        time.sleep(0.4)
        os.close(fd)


if __name__ == "__main__":
    main(sys.argv[1:])
