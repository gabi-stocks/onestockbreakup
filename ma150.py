#!/usr/bin/env python3
"""
ma150.py
--------
Flags watchlist symbols (tickers.txt) that, on the last COMPLETED daily candle:
  * crossed ABOVE their 150-day simple moving average from below
    (close above MA150 now, and at or below it on at least one of the
     previous CROSS_LOOKBACK trading days), or
  * are approaching MA150 from below while rising
    (close at most APPROACH_PCT % below MA150, and close higher than
     RISE_LOOKBACK trading days ago).

Writes reports/ma150.md (only the relevant symbols) and reports/ma150.json
(every symbol, for audit). The daily news digest reads ma150.md because its
sandbox cannot reach Yahoo Finance directly.

Independent of the reversal scanner: it never touches latest.md / latest.json.
"""

import json
import os
from datetime import datetime
from zoneinfo import ZoneInfo

import yfinance as yf

import market_data as md

TICKERS_FILE = "tickers.txt"
REPORT_DIR = "reports"
MA_LEN = 150
CROSS_LOOKBACK = int(os.environ.get("MA150_CROSS_LOOKBACK", "5"))
APPROACH_PCT = float(os.environ.get("MA150_APPROACH_PCT", "3"))
RISE_LOOKBACK = int(os.environ.get("MA150_RISE_LOOKBACK", "5"))
ET = ZoneInfo("America/New_York")


def load_tickers():
    out = []
    for line in open(TICKERS_FILE, encoding="utf-8"):
        t = line.split("#", 1)[0].strip().upper()
        if t and t not in out:
            out.append(t)
    return out


SESSION = None     # last completed US session, set in main()


def completed_bars(symbol):
    """Daily bars up to the last completed session. If Yahoo's daily candle
    for that day is still missing, it is taken from the intraday chart; if
    that fails too, the stock is marked stale. Returns (df, data_status)."""
    df = yf.Ticker(symbol).history(period="2y", interval="1d", auto_adjust=False)
    df = df.dropna(subset=["Close"])
    now_et = datetime.now(ET)
    if len(df) and df.index[-1].date() == now_et.date():
        if (now_et.hour, now_et.minute) < (16, 30):
            df = df.iloc[:-1]
    return md.ensure_latest_bar(symbol, df, SESSION)


def d(iso):
    y, m, dd = iso.split("-")
    return f"{int(dd)}.{int(m)}.{y}"


def analyze(sym):
    df, data_status = completed_bars(sym)
    need = MA_LEN + max(CROSS_LOOKBACK, RISE_LOOKBACK) + 1
    if len(df) < need:
        raise ValueError(f"only {len(df)} bars (need {need})")
    close = df["Close"]
    ma = close.rolling(MA_LEN).mean()
    c, m = float(close.iloc[-1]), float(ma.iloc[-1])
    dist_pct = (c / m - 1) * 100
    rise_pct = (c / float(close.iloc[-1 - RISE_LOOKBACK]) - 1) * 100
    ma_slope_pct = (m / float(ma.iloc[-1 - RISE_LOOKBACK]) - 1) * 100

    status, cross_date = None, None
    if c > m:
        # most recent day on which close moved from <= MA150 to > MA150
        for k in range(1, CROSS_LOOKBACK + 1):
            if float(close.iloc[-1 - k]) <= float(ma.iloc[-1 - k]):
                cross_date = df.index[-k].date().isoformat()
                status = "crossed_up"
                break
    elif -dist_pct <= APPROACH_PCT and rise_pct > 0:
        status = "approaching_up"

    return {
        "ticker": sym,
        "date": df.index[-1].date().isoformat(),
        "data_status": data_status,
        "close": round(c, 2),
        "ma150": round(m, 2),
        "dist_pct": round(dist_pct, 2),
        "rise_pct": round(rise_pct, 2),
        "ma150_slope_pct": round(ma_slope_pct, 2),
        "status": status,
        "cross_date": cross_date,
    }


def main():
    global SESSION
    SESSION = md.latest_completed_session()
    print(f"Last completed session: {SESSION}")
    os.makedirs(REPORT_DIR, exist_ok=True)
    generated = datetime.now(ZoneInfo("Asia/Jerusalem"))
    rows, errors = [], []
    for sym in load_tickers():
        try:
            rows.append(analyze(sym))
        except Exception as e:
            errors.append({"ticker": sym, "error": str(e)})

    data = {
        "generated_at_israel": generated.strftime("%Y-%m-%d %H:%M"),
        "source": "Yahoo Finance via yfinance (daily bars, auto_adjust=False)",
        "rules": {
            "ma_len": MA_LEN, "cross_lookback_days": CROSS_LOOKBACK,
            "approach_pct": APPROACH_PCT, "rise_lookback_days": RISE_LOOKBACK,
        },
        "session": str(SESSION) if SESSION else None,
        "rows": rows,
        "errors": errors,
    }
    with open(os.path.join(REPORT_DIR, "ma150.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    crossed = sorted([r for r in rows if r["status"] == "crossed_up"], key=lambda r: r["cross_date"], reverse=True)
    near = sorted([r for r in rows if r["status"] == "approaching_up"], key=lambda r: r["dist_pct"], reverse=True)
    last_date = str(SESSION) if SESSION else max((r["date"] for r in rows), default=None)

    def slope(r):
        s = r["ma150_slope_pct"]
        return "עולה" if s > 0 else "יורד" if s < 0 else "שטוח"

    L = [
        "# ממוצע נע 150 – חציות ומתקרבות מלמטה",
        "",
        f"- נוצר: {generated.strftime('%d.%m.%Y %H:%M')} שעון ישראל",
        f"- יום המסחר האחרון בנתונים: {d(last_date) if last_date else 'לא ידוע'}",
        f"- עברה מלמטה: סגירה מעל ממוצע 150, אחרי סגירה מתחתיו באחד מ-{CROSS_LOOKBACK} ימי המסחר הקודמים.",
        f"- מתקרבת בעלייה: סגירה עד {APPROACH_PCT:g}% מתחת לממוצע 150, והמחיר עלה ב-{RISE_LOOKBACK} ימי המסחר האחרונים.",
        f"- נבדקו {len(rows)} סימולים; שגיאות: {len(errors)}",
    ]
    stale = [r["ticker"] for r in rows if r.get("data_status") == "stale"]
    if stale:
        L.append(f"- ⚠️ שער לא עדכני (אין סגירה מ-{d(str(SESSION))}, החישוב לפי השער הקודם): {', '.join(stale)}")
    L += [
        "",
        "## עברו את ממוצע 150 מלמטה",
        "",
    ]
    if crossed:
        for r in crossed:
            L.append(f"- {r['ticker']}: חצתה ב-{d(r['cross_date'])}; סגירה {r['close']} מול ממוצע 150 של {r['ma150']} "
                     f"({r['dist_pct']:+.2f}%); שינוי ב-{RISE_LOOKBACK} ימים {r['rise_pct']:+.2f}%; שיפוע הממוצע {slope(r)}")
    else:
        L.append("- אין")
    L += ["", "## מתקרבות לממוצע 150 בעלייה", ""]
    if near:
        for r in near:
            L.append(f"- {r['ticker']}: סגירה {r['close']}, {abs(r['dist_pct']):.2f}% מתחת לממוצע 150 ({r['ma150']}); "
                     f"שינוי ב-{RISE_LOOKBACK} ימים {r['rise_pct']:+.2f}%; שיפוע הממוצע {slope(r)}")
    else:
        L.append("- אין")
    if errors:
        L += ["", "## שגיאות", ""] + [f"- {e['ticker']}: {e['error']}" for e in errors]
    with open(os.path.join(REPORT_DIR, "ma150.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
