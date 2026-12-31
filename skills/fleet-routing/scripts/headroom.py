#!/usr/bin/env python3
"""Read one local QuotaBar snapshot. No provider access or active refresh."""
import json
import os
from pathlib import Path
import sys
import time

POOLS = {
    "Codex weekly (price weighted)": 300,
    "Claude weekly": 300,
    "Gemini weekly": 900,
    "AGY Claude + GPT weekly": 900,
    "Kiro monthly": 300,
}


def render(rows, now):
    lines = []
    for label, ttl in POOLS.items():
        line = label + " unknown"
        try:
            row, = [r for r in rows if isinstance(r, dict) and r.get("label") == label]
            checked, deadline = row["checked"], row["deadline"]
            if checked > 0 and checked <= now < deadline and now - checked < ttl:
                short = row["session"] if now < row["sessionDeadline"] else "5h unknown"
                bank = row["resets"] if now < row["resetDeadline"] else "resets unknown"
                fields = [row["overall"], short, bank]
                if all(isinstance(s, str) and s.isprintable() and len(s) <= 512 for s in fields):
                    line = label + " " + " | ".join(fields) + f" | {int(now - checked)}s old"
        except (KeyError, TypeError, ValueError, OverflowError):
            pass
        lines.append(line)
    return "\n".join(lines)


def main():
    if sys.platform == "darwin":
        helper = Path.home() / "Applications/Quota Bar.app/Contents/MacOS/QuotaLimits"
        if helper.is_file() and os.access(helper, os.X_OK):
            os.execv(helper, [str(helper), "--headroom"])
    try:
        path = Path.home() / ".cache/quotabar/headroom.json"
        with path.open("rb") as stream:
            rows = json.loads(stream.read(8193))
    except (OSError, ValueError):
        rows = []
    print(render(rows if isinstance(rows, list) else [], time.time()))


if __name__ == "__main__":
    main()
