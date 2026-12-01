#!/usr/bin/env python3
"""Write pi-status.json for the personal dashboard.

Run on the Raspberry Pi from the website folder, or on a timer:
  python3 scripts/write-pi-status.py

The site serves the JSON next to index.html. Temperature comes from
/sys/class/thermal/thermal_zone0/temp.
"""

import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "pi-status.json"


def read_temp_c():
    path = Path("/sys/class/thermal/thermal_zone0/temp")
    if not path.exists():
        return None
    return int(path.read_text().strip()) / 1000


def main():
    uptime = float(Path("/proc/uptime").read_text().split()[0])
    load1 = float(Path("/proc/loadavg").read_text().split()[0])
    payload = {
        "temp_c": read_temp_c(),
        "uptime_sec": round(uptime),
        "load1": round(load1, 2),
        "reported_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    OUT.write_text(json.dumps(payload) + "\n")
    print(OUT)


if __name__ == "__main__":
    main()
