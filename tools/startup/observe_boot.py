#!/usr/bin/env python3
"""Watch one Duo's Linux USB enumeration without starting ADB or fastboot."""

import argparse
from datetime import datetime, timezone
from pathlib import Path
import time


def devices(root, serial):
    result = []
    for path in root.glob("[0-9]*-*"):
        if ":" in path.name:
            continue  # USB interface, not device
        try:
            if (path / "serial").read_text().strip() != serial:
                continue
            fields = [path.name]
            for name in ("idVendor", "idProduct", "devnum"):
                fields.append((path / name).read_text().strip())
            result.append("{} {}:{} dev={}".format(*fields))
        except OSError:
            continue  # unplugged mid-read
    return ", ".join(sorted(result)) or "absent"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("serial", help="exact USB serial (never printed)")
    args = parser.parse_args()
    if not args.serial.strip():
        parser.error("missing serial")
    root = Path("/sys/bus/usb/devices")
    if not root.is_dir():
        parser.error("Linux USB sysfs unavailable")
    start = time.monotonic()
    previous = None
    try:
        while True:
            state = devices(root, args.serial)
            if state != previous:
                stamp = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
                print(stamp, f"+{time.monotonic() - start:.3f}s", state, flush=True)
                previous = state
            time.sleep(0.2)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
