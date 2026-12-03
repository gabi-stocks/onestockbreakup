#!/usr/bin/env python3
"""
index_volume.py
---------------
Writes the total daily trading volume of the three major US indexes
(Nasdaq Composite ^IXIC, Dow Jones ^DJI, S&P 500 ^GSPC) for the last two
COMPLETED trading days to reports/index_volume.md and reports/index_volume.json.

Why this exists: the daily news digest runs in a sandbox that cannot reach
Yahoo Finance's data API, so it reads this file from the repo instead.
Runs inside the Reversal Checker workflow as an independent step; it does not
touch the scanner's reports (latest.md / latest.json) in any way.
"""

import json
import os
from datetime import datetime
from zoneinfo import ZoneInfo

import yfinance as yf

INDEXES = [
    ("^IXIC", "Nasdaq Composite", 'נאסד"ק המורכב'),
    ("^DJI", "Dow Jones", "דאו ג'ונס"),
    ("^GSPC", "S&P 500", "S&P 500"),
]
REPORT_DIR = "reports"
ET = ZoneInfo("America/New_York")


def completed_bars(symbol):
    """Daily bars, dropping today's bar if the US session hasn't closed yet."""
    df = yf.Ticker(symbol).history(period="1mo", interval="1d", auto_adjust=False)
    df = df.dropna(subset=["Volume"])
    df = df[df["Volume"] > 0]
    now_et = datetime.now(ET)
    if len(df) and df.index[-1].date() == now_et.date():
        # Volume keeps settling for a while after the 16:00 ET close.
        if (now_et.hour, now_et.minute) < (16, 30):
            df = df.iloc[:-1]
    return df


def main():
    os.makedirs(REPORT_DIR, exist_ok=True)
    generated = datetime.now(ZoneInfo("Asia/Jerusalem"))
    rows, errors = [], []

    for sym, name_en, name_he in INDEXES:
        try:
            df = completed_bars(sym)
            if len(df) < 2:
                raise ValueError(f"only {len(df)} completed bars")
            last, prev = df.iloc[-1], df.iloc[-2]
            v_last, v_prev = int(last["Volume"]), int(prev["Volume"])
            chg = (v_last - v_prev) / v_prev * 100 if v_prev else None
            rows.append({
                "symbol": sym, "name": name_en, "name_he": name_he,
                "last_date": df.index[-1].date().isoformat(),
                "last_volume": v_last,
                "prev_date": df.index[-2].date().isoformat(),
                "prev_volume": v_prev,
                "change_pct": round(chg, 2) if chg is not None else None,
                "direction": None if chg is None else ("up" if chg > 0 else "down" if chg < 0 else "flat"),
            })
        except Exception as e:  # keep going for the other indexes
            errors.append({"symbol": sym, "error": str(e)})

    data = {
        "generated_at_israel": generated.strftime("%Y-%m-%d %H:%M"),
        "source": "Yahoo Finance via yfinance (daily bars, auto_adjust=False)",
        "indexes": rows,
        "errors": errors,
    }
    with open(os.path.join(REPORT_DIR, "index_volume.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    def d(iso):
        y, m, dd = iso.split("-")
        return f"{int(dd)}.{int(m)}.{y}"

    lines = [
        "# מחזורי מסחר – מדדים מרכזיים",
        "",
        f"נוצר: {data['generated_at_israel']} (שעון ישראל). מקור: {data['source']}.",
        "",
        "| מדד | יום אחרון | מחזור | יום קודם | מחזור | שינוי |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        arrow = {"up": "📈", "down": "📉"}.get(r["direction"], "")
        chg = "לא חושב" if r["change_pct"] is None else f"{r['change_pct']:+.2f}% {arrow}"
        lines.append(
            f"| {r['name_he']} ({r['symbol']}) | {d(r['last_date'])} | {r['last_volume']:,} "
            f"| {d(r['prev_date'])} | {r['prev_volume']:,} | {chg} |"
        )
    for e in errors:
        lines.append(f"| {e['symbol']} | – | לא נמצא | – | – | שגיאה: {e['error']} |")
    with open(os.path.join(REPORT_DIR, "index_volume.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
