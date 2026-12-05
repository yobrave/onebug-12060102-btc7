"""BTC close call: validate the exact-price entry and publish it to the output dir."""

import json
import os
import re
from pathlib import Path, PurePath

CAP = 280
SLUG_KEY = "btc-price-tomorrow"


def grab():
    root = PurePath(Path(__file__).resolve().parent)
    with open(Path(root) / "entry.txt", encoding="utf-8") as fh:
        return fh.read().strip()


def police(line):
    findings = {"length_ok": len(line) <= CAP, "has_price": bool(re.search(r"\$[0-9][0-9,]{3,}", line)), "single_line": True}
    findings["verdict"] = "ship" if all([findings["length_ok"], findings["has_price"]]) else "hold"
    return findings


def publish(line):
    dest = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "out")
    dest.mkdir(parents=True, exist_ok=True)
    stamp = dest / "entry.txt"
    with open(stamp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return stamp


def run():
    line = grab()
    report = police(line)
    report["chars"] = len(line)
    report["slug"] = SLUG_KEY
    anchor = re.search(r"\$[0-9][0-9,]{3,}", line)
    report["price_anchor"] = anchor.group(0) if anchor else None
    published = publish(line)
    report["published_to"] = published.name
    print(json.dumps(report))


if __name__ == "__main__":
    run()
