#!/usr/bin/env python3
"""
rs_rating.py
------------
Daily, after the close (runs right before reversal_checker.py):
  * RS rating (1..99) for every S&P 500 + Nasdaq-100 stock and every
    ticker in tickers.txt, relative to the index universe
  * one market-state verdict (open / caution / closed) for all scanners

Writes:
  reports/rs_ratings.json   {"date":..., "ratings": {"AAPL": 85, ...}}
  reports/market_gate.json  see market_data.market_gate()

Other repos (e.g. capitulation-scanner) read these files from
https://raw.githubusercontent.com/gabi-stocks/onestockbreakup/main/reports/...
"""

import json
import os
import sys
import time

import market_data as md

REPORT_DIR = "reports"

# If the newest session is still incomplete at the data source (see
# market_data.trim_incomplete_tail), wait and download again before falling
# back to the last complete session.
RETRIES = int(os.environ.get("RS_INCOMPLETE_RETRIES", "2"))
RETRY_WAIT_MIN = float(os.environ.get("RS_INCOMPLETE_WAIT_MIN", "20"))
# Wait and download again while more than this share of the index has no
# close for the last session; the rest is filled from intraday data.
MAX_MISSING_SHARE = float(os.environ.get("RS_MAX_MISSING_SHARE", "0.2"))


def load_watchlist(path="tickers.txt"):
    syms = []
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            line = line.split("#")[0].strip().upper()
            if line:
                syms.append(line)
    return syms


def main():
    universe = md.get_universe()
    watch = load_watchlist()
    tickers = universe + watch + ["SPY"]
    # The last US session that has closed, from SPY's intraday bars. Every
    # ticker must have its close from THAT day.
    session = md.latest_completed_session()
    print(f"[session] last completed session: {session}")
    missing = []
    for attempt in range(RETRIES + 1):
        hist = md.bulk_history(tickers, period="2y")
        if session is None:
            missing = []
            break
        missing = md.missing_on(hist["Close"], tickers, session)
        share = len(set(missing) & set(universe)) / max(1, len(universe))
        print(f"[history] {len(missing)} tickers without a {session} close "
              f"({share:.0%} of the index; attempt {attempt + 1}/{RETRIES + 1})")
        if share <= MAX_MISSING_SHARE or attempt == RETRIES:
            break
        time.sleep(RETRY_WAIT_MIN * 60)
    # Whatever is still missing: take that day's candle from the intraday chart.
    still = []
    if session is not None and missing:
        hist, filled, still = md.fill_session(hist, missing, session)
        print(f"[session] {len(filled)} filled from intraday data; still missing: {still}")
    # Rows after the session (a running day in a manual run) are not complete.
    if session is not None:
        hist = {f: (df[[i.date() <= session for i in df.index]] if not df.empty else df)
                for f, df in hist.items()}
    # Safety net: never compute RS / breadth on a mostly empty newest row.
    hist, dropped = md.trim_incomplete_tail(hist, universe)
    incomplete = dropped[-1] if dropped else None
    stale_watch = [t for t in watch if t in still]
    close = hist["Close"]

    uni_cols = [t for t in universe if t in close.columns]
    rs = md.rs_rating(close.tail(300), universe=uni_cols)
    last = rs.iloc[-1].dropna()
    ratings = {t: int(v) for t, v in last.items()}

    gate = md.market_gate(hist, universe)
    # Set when the newest session never filled in: the report then says the
    # numbers are from the previous close.
    gate["incomplete_session"] = incomplete
    gate["session"] = str(session) if session else None
    gate["stale_tickers"] = stale_watch

    os.makedirs(REPORT_DIR, exist_ok=True)
    date = str(close.index[-1].date())
    with open(os.path.join(REPORT_DIR, "rs_ratings.json"), "w", encoding="utf-8") as f:
        json.dump({"date": date, "universe_size": len(uni_cols), "ratings": ratings,
                   "incomplete_session": incomplete,
                   "session": str(session) if session else None,
                   "stale_tickers": stale_watch}, f,
                  indent=0, sort_keys=True)
    with open(os.path.join(REPORT_DIR, "market_gate.json"), "w", encoding="utf-8") as f:
        json.dump(gate, f, ensure_ascii=False, indent=2)

    leaders = sum(1 for t in uni_cols if ratings.get(t, 0) >= md.RS_MIN)
    print(f"RS ratings for {len(ratings)} tickers ({leaders} index stocks >= {md.RS_MIN})")
    print("Watchlist:", ", ".join(f"{t}={ratings.get(t, '-')}" for t in watch))
    print("Market gate:", json.dumps(gate, ensure_ascii=False))
    if gate.get("state") == "unknown":
        sys.exit(1)


if __name__ == "__main__":
    main()
