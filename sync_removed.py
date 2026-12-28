#!/usr/bin/env python3
"""
Applies the deletions made on the stock dashboard to the scanners.

The dashboard publishes the symbols deleted there at REMOVED_URL. This script:
  * switches those symbols off in tickers.txt (the line becomes "# הוסר באתר: XYZ"),
    so the scanner, MA150 report, news and daily digest stop following them;
  * switches a line back on when the symbol was added to the dashboard again;
  * writes removed.txt, which the whole-market scanners in the other repos read.

Any problem reading the list leaves both files exactly as they are.
"""
import json
import os
import re
import sys
import urllib.request

REMOVED_URL = os.environ.get("REMOVED_URL", "https://stock-dashboard-709ed.web.app/api/removed")
TICKERS_FILE = "tickers.txt"
REMOVED_FILE = "removed.txt"
MARK = "# הוסר באתר: "
SYMBOL = re.compile(r"[A-Z0-9.\-^=]{1,12}")


def norm(t):
    return t.strip().upper().replace(".", "-")


def fetch_removed():
    with urllib.request.urlopen(REMOVED_URL, timeout=60) as r:
        lst = json.load(r)["tickers"]
    if not isinstance(lst, list) or not all(isinstance(t, str) and SYMBOL.fullmatch(t) for t in lst):
        raise ValueError("unexpected answer")
    return {norm(t) for t in lst}


def apply(text, removed):
    """tickers.txt after switching symbols off / back on. Returns (text, off, on)."""
    out, off, on = [], [], []
    for line in text.splitlines():
        if line.startswith(MARK):
            original = line[len(MARK):]
            sym = norm(original.split("#")[0])
            if sym and sym not in removed:
                line = original
                on.append(sym)
        else:
            sym = norm(line.split("#")[0])
            if sym and sym in removed:
                line = MARK + line
                off.append(sym)
        out.append(line)
    return "\n".join(out) + "\n", off, on


def main():
    try:
        removed = fetch_removed()
    except Exception as e:
        print(f"::warning::could not read the deleted list ({type(e).__name__}: {e}) - nothing changed")
        return 0
    with open(TICKERS_FILE, encoding="utf-8") as f:
        old = f.read()
    new, off, on = apply(old, removed)
    if off or on:
        with open(TICKERS_FILE, "w", encoding="utf-8") as f:
            f.write(new)
    with open(REMOVED_FILE, "w", encoding="utf-8") as f:
        f.write("# Symbols deleted on the stock dashboard. Written by sync_removed.py - do not edit.\n")
        f.writelines(t + "\n" for t in sorted(removed))
    print(f"deleted on the site: {len(removed)} | switched off: {off} | switched on: {on}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
