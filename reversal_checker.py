#!/usr/bin/env python3
"""
reversal_checker.py
-------------------
Daily trend-reversal scanner based on a 6-parameter checklist.

Checks per ticker:
  1. Price structure  -> Higher Low + break of last swing High (Higher High)
  2. Moving averages  -> close above MA10 & MA20, MA10 rising
  3. MACD (12,26,9)   -> MACD above Signal AND histogram rising
  4. RSI (14)         -> RSI > RSI_THRESHOLD  OR  bullish divergence with RSI rising
  5. Volume / RVOL    -> reversal day on high RVOL  OR  up-volume > down-volume (with an RVOL floor)
  6. Volume Profile   -> close holding above the POC (heaviest-volume price)

BUY trigger only if >= MIN_SIGNALS confirm AND (#1 structure) AND (#5 volume)
AND (if REQUIRE_MARKET_REGIME) SPY is above its 200d MA.
All thresholds are env-configurable -- see the Config section below for current
defaults and reports/backtest_results.md for why they're set where they are.

Each signal is also tagged on-time / late (distance from the 20-day low), and
a separate EARLY ALERT flags the start of a reversal before the checklist
confirms it (see the Early alert config block for its definition and results).

The emailed report only lists tickers that either fully triggered (green,
BUY_TRIGGER), raised an EARLY ALERT (blue), or came close
(>= EMAIL_MIN_CONFIRMED out of 6) -- everything
else is computed and kept in reports/latest.json for the record, but left
out of the email itself to keep it focused on what's actually worth a look.

Optional email (Gmail SMTP) + optional MORNING_MODE.
Analysis tooling, not investment advice.
"""

import os
import re
import json
import sys
import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import yfinance as yf

import market_data as md

# ---------------- Config (via env / GitHub Secrets) ----------------
TICKERS = [t.strip().upper() for t in os.environ.get("TICKERS", "ORCL").split(",") if t.strip()]
PERIOD = "1y"
MIN_SIGNALS = int(os.environ.get("MIN_SIGNALS", "4"))
MORNING_MODE = os.environ.get("MORNING_MODE", "false").lower() == "true"
EMAIL_ONLY_ON_TRIGGER = os.environ.get("EMAIL_ONLY_ON_TRIGGER", "false").lower() == "true"
EMAIL_MIN_CONFIRMED = int(os.environ.get("EMAIL_MIN_CONFIRMED", "5"))
PIVOT_L, PIVOT_R = 3, 3
REPORT_DIR = "reports"
TICKERS_FILE = "tickers.txt"

# --- Backtested thresholds (2026-08-01, backtest.py on 6 tickers / 5y) ---
# Defaults below match the "IMPROVED" variant, which beat the original
# ("BASELINE": RSI_THRESHOLD=50, RVOL_SOFT_FLOOR=0, POC_WINDOW=full-history,
# REQUIRE_MARKET_REGIME=false) on 10d/20d winrate and avg forward return,
# at the cost of ~fewer, more selective signals. See reports/backtest_results.md
# for the numbers and rerun backtest.py if tickers.txt changes materially.
# Set any of these env vars in the workflow to override / revert to baseline.
RSI_THRESHOLD = float(os.environ.get("RSI_THRESHOLD", "55"))
RVOL_THRESHOLD = float(os.environ.get("RVOL_THRESHOLD", "1.5"))
RVOL_SOFT_FLOOR = float(os.environ.get("RVOL_SOFT_FLOOR", "1.1"))
_poc_window_env = os.environ.get("POC_WINDOW", "120")
POC_WINDOW = int(_poc_window_env) if _poc_window_env.strip() else None
# 2026-12-22 (Gabi): SPY vs its 200d MA no longer BLOCKS triggers by default.
# It is shown as information instead (how far SPY is above/below the MA, or
# "no SPY data"). Set REQUIRE_MARKET_REGIME=true to restore the old blocking.
REQUIRE_MARKET_REGIME = os.environ.get("REQUIRE_MARKET_REGIME", "false").lower() == "true"

# --- Entry timing tag: "on time" vs "late" (added 2026-10-18) ---
# backtest_early.py (branch early-backtest, 5y, 70 tickers) showed the trigger
# usually fires after the stock already bounced ~16% off its 20-day low. Triggers
# that fired while price was still <= LATE_THRESHOLD_PCT above that low did
# better: 20d win rate 60.7% vs 55.8% for all triggers, and the stop (under the
# 10-day low) was about half as far away (6.5% vs 11.8% median). This tag does
# NOT change BUY_TRIGGER itself -- it only labels each signal so a late one
# isn't chased.
LATE_THRESHOLD_PCT = float(os.environ.get("LATE_THRESHOLD_PCT", "10"))
LOW_LOOKBACK = 20

# --- Early alert (added 2026-10-18) ---
# Fires at the START of a reversal, before the full checklist confirms.
# Definition is identical to EARLY_D + squeeze + pullback in backtest_early.py /
# backtest_params.py (branch early-backtest, 5y, 68 tickers): 313 independent
# trades, 20d win rate 62.3%, 20d median +3.29%, entry median 6.5% above the
# 20-day low, consistent in 2022-24 (61.6%) and 2025-26 (63.3%). Stops under
# the 10-day low got hit in roughly half the trades, so size accordingly.
EARLY_ALERT = os.environ.get("EARLY_ALERT", "true").lower() == "true"
EARLY_SQUEEZE_PCTL = 0.25          # band width in bottom 25% of its last 120 days...
EARLY_SQUEEZE_WITHIN = 10          # ...at some point in the last 10 days
EARLY_PULLBACK_MIN, EARLY_PULLBACK_MAX = -35.0, -10.0   # 20d low vs 120d high, %
STOP_LOOKBACK, STOP_BUFFER = 10, 0.01

# --- Next earnings date (added 2026-10-18) ---
# The backtests did not separate trades with an earnings report inside the
# 20-trading-day window, and a report can move a stock more than any technical
# signal. So every card shows the next report date, with a warning when it
# falls within EARNINGS_WARN_DAYS calendar days (~20 trading days).
EARNINGS_WARN_DAYS = int(os.environ.get("EARNINGS_WARN_DAYS", "30"))


def load_tickers():
    """Priority: tickers.txt (one symbol per line, '#'=comment) -> TICKERS env -> ORCL."""
    if os.path.exists(TICKERS_FILE):
        syms = []
        for line in open(TICKERS_FILE, encoding="utf-8"):
            line = line.split("#")[0].strip().upper()
            if line:
                syms.append(line)
        if syms:
            return syms
    return [t.strip().upper() for t in os.environ.get("TICKERS", "ORCL").split(",") if t.strip()]


# ---------------- Indicators ----------------
def rsi(series, period=14):
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def macd(series, fast=12, slow=26, signal=9):
    ema_fast = series.ewm(span=fast, adjust=False).mean()
    ema_slow = series.ewm(span=slow, adjust=False).mean()
    line = ema_fast - ema_slow
    sig = line.ewm(span=signal, adjust=False).mean()
    return line, sig, line - sig


def pivots(values, left, right, kind="low"):
    out = []
    n = len(values)
    for i in range(left, n - right):
        seg = values[i - left:i + right + 1]
        if kind == "low" and values[i] == seg.min():
            out.append(i)
        if kind == "high" and values[i] == seg.max():
            out.append(i)
    return out


def volume_profile_poc(close, volume, bins=50):
    lo, hi = float(close.min()), float(close.max())
    if hi <= lo:
        return float(close.iloc[-1])
    edges = np.linspace(lo, hi, bins + 1)
    idx = np.clip(np.digitize(close.values, edges) - 1, 0, bins - 1)
    vol_bin = np.zeros(bins)
    for b, v in zip(idx, volume.values):
        vol_bin[b] += v
    poc = int(vol_bin.argmax())
    return float((edges[poc] + edges[poc + 1]) / 2)


MAX_NEWS_ITEMS = int(os.environ.get("MAX_NEWS_ITEMS", "3"))
NEWS_LOOKBACK_DAYS = int(os.environ.get("NEWS_LOOKBACK_DAYS", "30"))


def fetch_recent_headlines(ticker, max_items=MAX_NEWS_ITEMS, lookback_days=NEWS_LOOKBACK_DAYS):
    """Free headline pull from Yahoo Finance via yfinance -- no API key, no cost.
    Returns a list of {title, publisher, link, date} for the most recent items
    within lookback_days, newest first (sorted by exact publish timestamp, not
    just by day, so same-day items are still ordered correctly). Returns [] on
    any failure (format changes, network hiccup, no news available) so this
    never blocks the run. yfinance's .news shape has changed across versions,
    so this handles both the flat dict format and the newer nested 'content'
    format defensively."""
    try:
        raw = yf.Ticker(ticker).news or []
    except Exception as e:
        print(f"WARNING: headline fetch failed for {ticker} ({e}); skipping.")
        return []

    cutoff = datetime.now(timezone.utc).timestamp() - lookback_days * 86400
    items = []
    for entry in raw:
        node = entry.get("content", entry) if isinstance(entry, dict) else {}
        title = node.get("title") or entry.get("title")
        if not title:
            continue
        publisher = (
            (node.get("provider") or {}).get("displayName")
            or node.get("publisher")
            or entry.get("publisher")
            or ""
        )
        link = (
            (node.get("canonicalUrl") or {}).get("url")
            or (node.get("clickThroughUrl") or {}).get("url")
            or entry.get("link")
            or ""
        )
        ts = entry.get("providerPublishTime")
        pub_date = node.get("pubDate") or node.get("displayTime")
        epoch = None
        if isinstance(ts, (int, float)):
            epoch = ts
        elif isinstance(pub_date, str):
            try:
                epoch = datetime.fromisoformat(pub_date.replace("Z", "+00:00")).timestamp()
            except Exception:
                epoch = None
        if epoch is not None and epoch < cutoff:
            continue
        date_str = (
            datetime.fromtimestamp(epoch, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
            if epoch is not None else ""
        )
        # Items with no timestamp sort last (treated as oldest) rather than
        # landing wherever the API happened to return them.
        items.append({"title": title, "publisher": publisher, "link": link,
                       "date": date_str, "_epoch": epoch if epoch is not None else -1})

    items.sort(key=lambda x: x["_epoch"], reverse=True)
    for it in items:
        del it["_epoch"]
    return items[:max_items]


def material_news(ticker, max_items=MAX_NEWS_ITEMS):
    """Only material news, in Hebrew, no links. Reuses news_digest.py's keyword
    rules (earnings, M&A, regulation, contracts, capital, management, legal,
    analysts) so both emails judge materiality the same way. Same-story items
    from several publishers are merged and counted as corroboration."""
    try:
        import news_digest as nd  # lazy: news_digest imports this module
    except Exception as e:
        print(f"WARNING: news_digest import failed ({e}); no news shown.")
        return []
    raw = fetch_recent_headlines(ticker, max_items=40)
    try:
        info = yf.Ticker(ticker).info or {}
    except Exception:
        info = {}
    name = nd.clean_company_name(info.get("shortName") or info.get("longName") or "")
    first = name.split()[0] if name else ""
    items = []
    for h in raw:
        title = h["title"]
        # Must be about this company (ticker or company name in the headline) --
        # Yahoo attaches general market wraps to every ticker they mention.
        if not (re.search(rf"\b{re.escape(ticker)}\b", title)
                or (len(first) >= 3 and re.search(rf"\b{re.escape(first)}", title, re.I))):
            continue
        if title.rstrip().endswith("?"):
            continue  # opinion / speculation pieces ("Is X a buy?")
        cat = nd.classify(title)
        if not cat:
            continue
        try:
            dt = datetime.strptime(h["date"], "%Y-%m-%d %H:%M UTC").replace(tzinfo=timezone.utc)
        except Exception:
            continue  # undated items can't be judged for relevance -> skip
        items.append({"title": h["title"], "publisher": h["publisher"], "link": h["link"],
                      "dt": dt, "cat": cat})
    out = []
    for c in nd.cluster(items):
        f = c["first"]
        text = " ".join(i["title"] for i in c["items"])
        out.append({
            "title_he": nd.to_hebrew(f["title"]) or f["title"],
            "cat_he": nd.CAT[c["cat"]][1],
            "prio": nd.CAT[c["cat"]][2],
            "date_il": nd.fmt_il(f["dt"]),
            "_dt": f["dt"],
            "impact": nd.impact(text),
            "forward": bool(nd.FORWARD.search(text)),
            "n_sources": len(c["publishers"]),
            "title": f["title"], "publisher": f["publisher"], "date": h_date(f["dt"]),
        })
    out.sort(key=lambda x: (x["prio"], x["_dt"]), reverse=True)
    out = out[:max_items]
    out.sort(key=lambda x: x["_dt"], reverse=True)
    for o in out:
        del o["_dt"]
    return out


def h_date(dt):
    return dt.strftime("%Y-%m-%d %H:%M UTC")


def _as_date(x):
    """Best-effort conversion of a date / datetime / Timestamp / string to a date."""
    try:
        if hasattr(x, "date") and callable(x.date):
            return x.date()
        return pd.Timestamp(x).date()
    except Exception:
        return None


def fetch_next_earnings(ticker):
    """Next earnings report date from Yahoo Finance via yfinance (free).
    Returns {date, end, days, estimated} or None if nothing is known (e.g. an
    ETF, or the date isn't published yet). Two different dates from Yahoo mean
    only an estimated window is known. Never raises -- a failure just means no
    date is shown."""
    today = datetime.now(ZoneInfo("America/New_York")).date()
    dates = []
    try:
        cal = yf.Ticker(ticker).calendar
        raw = None
        if isinstance(cal, dict):
            raw = cal.get("Earnings Date")
        elif isinstance(cal, pd.DataFrame) and "Earnings Date" in cal.index:
            raw = list(cal.loc["Earnings Date"].values)
        if raw is not None and not isinstance(raw, (list, tuple)):
            raw = [raw]
        dates = [d for d in (_as_date(x) for x in (raw or [])) if d is not None and d >= today]
    except Exception as e:
        print(f"WARNING: earnings calendar failed for {ticker} ({e})")
    if not dates:
        try:
            ed = yf.Ticker(ticker).get_earnings_dates(limit=8)
            if ed is not None and len(ed):
                dates = [d for d in (_as_date(x) for x in ed.index) if d is not None and d >= today]
                dates = sorted(dates)[:1]
        except Exception as e:
            print(f"WARNING: earnings dates failed for {ticker} ({e})")
    if not dates:
        return None
    dates = sorted(set(dates))
    first = dates[0]
    return {"date": first.isoformat(),
            "end": dates[-1].isoformat() if len(dates) > 1 else None,
            "days": (first - today).days,
            "estimated": len(dates) > 1}


def fetch_spy_status():
    """SPY (ETF tracking the S&P 500) vs its 200-day MA, for display.
    Returns {"ok": True/False/None, "close", "ma200", "gap_pct", "date", "error"}.
    ok=None means the SPY data couldn't be fetched -- shown as "no SPY data".
    Only blocks triggers when REQUIRE_MARKET_REGIME=true (then None blocks too,
    "fail closed", like the backtest)."""
    last_err = None
    for attempt in (1, 2):
        try:
            spy = yf.Ticker("SPY").history(period="2y", auto_adjust=False).dropna()
            if len(spy) < 200:
                last_err = f"only {len(spy)} SPY rows"
            else:
                close = float(spy["Close"].iloc[-1])
                ma200 = float(spy["Close"].rolling(200).mean().iloc[-1])
                return {"ok": close > ma200, "close": round(close, 2), "ma200": round(ma200, 2),
                        "gap_pct": round((close / ma200 - 1) * 100, 2),
                        "date": spy.index[-1].strftime("%Y-%m-%d"), "error": None}
        except Exception as e:
            last_err = e
        if attempt == 1:
            time.sleep(5)
    print(f"WARNING: SPY data unavailable ({last_err}).")
    return {"ok": None, "close": None, "ma200": None, "gap_pct": None, "date": None,
            "error": str(last_err)}


def spy_text_he(spy):
    """One Hebrew line: where SPY stands vs its 200d MA, or that there is no data."""
    if not spy or spy.get("ok") is None:
        return "אין נתון SPY (הנתונים לא התקבלו), ולכן לא ידוע אם הוא מעל או מתחת לממוצע 200."
    side = "מעל" if spy["ok"] else "מתחת ל"
    return (f"SPY {side}ממוצע 200 ב-{abs(spy['gap_pct']):.2f}% "
            f"(סגירה {spy['close']:.2f} מול ממוצע {spy['ma200']:.2f}, {spy['date']}).")


SPY_EXPLAIN_HE = ("SPY היא תעודת הסל הגדולה בעולם שעוקבת אחרי מדד S&P 500, ומשמשת מדד לשוק האמריקאי כולו. "
                  "ממוצע 200 יום שלה הוא קו מקובל בין שוק בריא (מעליו) לשוק חלש (מתחתיו). "
                  "כשהיא מתחת לממוצע, גם מניה עם טריגר טוב נוטה להיגרר עם השוק, ולכן כדאי זהירות יתרה.")


BACKTEST_RESULTS_FILE = os.path.join(REPORT_DIR, "backtest_results.json")


def load_reliability():
    """Per-ticker historical reliability from the last backtest.py run, read from
    the IMPROVED variant (it matches the thresholds actually in use here). Returns
    {ticker: {n_triggers, winrate_20d_%, avg_fwd_20d_%, ...}}, or {} if no backtest
    has been run yet / the file can't be read."""
    if not os.path.exists(BACKTEST_RESULTS_FILE):
        return {}
    try:
        with open(BACKTEST_RESULTS_FILE, encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print(f"WARNING: could not read {BACKTEST_RESULTS_FILE} ({e}); skipping reliability tags.")
        return {}
    out = {}
    for row in data.get("per_ticker", []):
        if row.get("variant") == "IMPROVED":
            out[row["ticker"]] = row
    return out


def reliability_label(row):
    """(short tier label, one-line explanation) from a ticker's backtested stats.
    Always names the actual n and win rate behind the label -- never just a bare
    tier -- so the reader can judge the label's own reliability too."""
    if not row or not row.get("n_triggers"):
        return ("אין נתונים",
                "לא נמצאו נתוני בדיקה היסטורית למניה הזו.")
    n = row["n_triggers"]
    win20 = row.get("winrate_20d_%")
    avg20 = row.get("avg_fwd_20d_%")
    if n < 5:
        return (f"מדגם קטן מדי ({n} עסקאות)",
                f"רק {n} טריגרים היסטוריים, מעט מדי כדי לשפוט. להתייחס בזהירות כפולה.")
    if win20 is None:
        return (f"נתונים חלקיים ({n} עסקאות)", "לא היו מספיק נתונים כדי לחשב אחוז הצלחה.")
    if win20 >= 55 and n >= 10:
        tier = "אמינות גבוהה יחסית"
    elif win20 >= 50:
        tier = "אמינות בינונית"
    else:
        tier = "אמינות נמוכה"
    detail = (f"בבדיקה ההיסטורית: {n} עסקאות, הצלחה אחרי 20 יום {win20}%, "
              f"תשואה ממוצעת {avg20}%.")
    beat = row.get("beat_spy_20d_%")
    exc = row.get("avg_excess_20d_%")
    if beat is not None and exc is not None:
        detail += f" מול SPY: הכתה אותו ב-{beat}% מהעסקאות, עודף ממוצע {exc}%."
    return (tier, detail)


def intraday_context(ticker):
    """Best-effort: today's open -> latest price (delayed). Used in morning mode."""
    try:
        intra = yf.Ticker(ticker).history(period="1d", interval="5m")
        if len(intra):
            o = float(intra["Open"].iloc[0])
            cur = float(intra["Close"].iloc[-1])
            return f"  [today so far: open {o:.2f} -> {cur:.2f} ({(cur/o-1)*100:+.2f}%) | DELAYED]"
    except Exception:
        pass
    return ""


def early_alert_state(close, high, low, ma10, ma20, rsi_s, hist):
    """Early-reversal alert, evaluated on the last bar. All five parts must hold:
      washout      : RSI < 40 or close >5% under MA20, at some point in the last 10 days
      first_above10: today is the FIRST close back above MA10
      hist_up2     : MACD histogram rose two days in a row
      squeeze      : Bollinger band width (20,2) in the bottom 25% of its last
                     120 days, at some point in the last 10 days
      pullback     : 20-day low is 10%..35% below the 120-day high
    Returns the parts, the alert flag and a suggested stop (1% under the 10-day low)."""
    washout = bool((rsi_s.rolling(10).min().iloc[-1] < 40)
                   or ((close / ma20 - 1).rolling(10).min().iloc[-1] < -0.05))
    above10 = close > ma10
    first_above10 = bool(above10.iloc[-1] and not above10.iloc[-2])
    hist_up2 = bool(hist.iloc[-1] > hist.iloc[-2] > hist.iloc[-3])
    bw = (4 * close.rolling(20).std()) / close.rolling(20).mean()
    bw_rank = bw.rolling(120).apply(lambda a: (a[:-1] < a[-1]).mean() if len(a) > 1 else np.nan, raw=True)
    squeeze = bool(bw_rank.rolling(EARLY_SQUEEZE_WITHIN).min().iloc[-1] <= EARLY_SQUEEZE_PCTL)
    pullback_pct = float(100 * (low.rolling(20).min().iloc[-1] / high.rolling(120).max().iloc[-1] - 1))
    pullback = bool(EARLY_PULLBACK_MIN <= pullback_pct <= EARLY_PULLBACK_MAX)
    stop = float(low.tail(STOP_LOOKBACK).min()) * (1 - STOP_BUFFER)
    last = float(close.iloc[-1])
    return {
        "alert": washout and first_above10 and hist_up2 and squeeze and pullback,
        "washout": washout, "first_above10": first_above10, "hist_up2": hist_up2,
        "squeeze": squeeze, "pullback": pullback, "pullback_pct": round(pullback_pct, 1),
        "stop": round(stop, 2), "risk_pct": round(100 * (last / stop - 1), 1),
    }


# ---------------- Core analysis ----------------
def analyze(ticker, morning=False, market_ok=True):
    try:
        df = yf.Ticker(ticker).history(period=PERIOD, auto_adjust=False).dropna()
    except Exception as e:
        return {"ticker": ticker, "error": f"data fetch failed: {e}"}
    if len(df) < 60:
        return {"ticker": ticker, "error": "not enough data"}

    ctx = ""
    if morning:
        # Drop today's PARTIAL daily bar so we analyze only completed candles.
        try:
            today_et = datetime.now(ZoneInfo("America/New_York")).date()
            if df.index[-1].date() == today_et:
                df = df.iloc[:-1]
        except Exception:
            pass
        ctx = intraday_context(ticker)

    # Every stock must end on the last completed session (SESSION). Yahoo's
    # daily candle can lag by hours for some stocks; then take that day's
    # candle from the intraday chart, or mark the stock as stale.
    df, data_status = md.ensure_latest_bar(ticker, df, SESSION)
    if data_status == "filled":
        print(f"{ticker}: {SESSION} candle taken from intraday data")
    elif data_status == "stale":
        print(f"WARNING: {ticker}: no {SESSION} close, last close is {df.index[-1].date()}")

    close, high, low, vol, op = df["Close"], df["High"], df["Low"], df["Volume"], df["Open"]
    last_close = float(close.iloc[-1])

    ma10, ma20, ma50 = close.rolling(10).mean(), close.rolling(20).mean(), close.rolling(50).mean()
    rsi_s = rsi(close)
    macd_line, sig_line, hist = macd(close)
    rvol = vol / vol.rolling(20).mean()

    plows = pivots(low.values, PIVOT_L, PIVOT_R, "low")
    phighs = pivots(high.values, PIVOT_L, PIVOT_R, "high")

    checks, detail = {}, {}

    # 1) Price structure
    higher_low = broke_high = False
    if len(plows) >= 2:
        higher_low = low.iloc[plows[-1]] > low.iloc[plows[-2]]
    last_swing_high = float(high.iloc[phighs[-1]]) if phighs else float("nan")
    if phighs:
        broke_high = last_close > last_swing_high
    checks["1_price_structure"] = bool(higher_low and broke_high)
    detail["1_price_structure"] = f"HigherLow={higher_low}, brokeSwingHigh={broke_high} (last swing high={last_swing_high:.2f})"

    # 2) Moving averages
    above_short = last_close > ma10.iloc[-1] and last_close > ma20.iloc[-1]
    ma10_rising = ma10.iloc[-1] > ma10.iloc[-3]
    golden_short = ma10.iloc[-1] > ma50.iloc[-1]
    checks["2_moving_averages"] = bool(above_short and ma10_rising)
    detail["2_moving_averages"] = (f"close>{ma10.iloc[-1]:.2f}(MA10) & >{ma20.iloc[-1]:.2f}(MA20)={above_short}, "
                                   f"MA10 rising={ma10_rising}, MA10>MA50={golden_short}")

    # 3) MACD
    hist_rising = hist.iloc[-1] > hist.iloc[-2] > hist.iloc[-3]
    macd_above = macd_line.iloc[-1] > sig_line.iloc[-1]
    checks["3_macd"] = bool(macd_above and hist_rising)
    detail["3_macd"] = (f"MACD={macd_line.iloc[-1]:.2f} vs Signal={sig_line.iloc[-1]:.2f} (above={macd_above}), "
                        f"hist={hist.iloc[-1]:.2f} rising={hist_rising}")

    # 4) RSI (+ bullish divergence)
    bull_div = False
    if len(plows) >= 2:
        p1, p2 = plows[-2], plows[-1]
        bull_div = (low.iloc[p2] < low.iloc[p1]) and (rsi_s.iloc[p2] > rsi_s.iloc[p1])
    rsi_now = float(rsi_s.iloc[-1])
    rsi_rising = rsi_s.iloc[-1] > rsi_s.iloc[-2]
    checks["4_rsi"] = bool(rsi_now > RSI_THRESHOLD or (bull_div and rsi_rising))
    detail["4_rsi"] = f"RSI={rsi_now:.2f} rising={rsi_rising}, bullishDivergence={bull_div}"

    # 5) Volume / RVOL
    rvol_today = float(rvol.iloc[-1]) if not np.isnan(rvol.iloc[-1]) else 0.0
    # "Up day" = closed above the previous close. A green candle (close > open)
    # after a gap down is still a down day, so it must not count as one.
    prev_close = float(close.iloc[-2]) if len(close) >= 2 else float(op.iloc[-1])
    latest_up = last_close > prev_close
    latest_up_or_flat = last_close >= prev_close
    chg = df["Close"].diff()
    recent = df.tail(10)
    rchg = chg.tail(10)
    up_vol = recent.loc[rchg >= 0, "Volume"].mean()
    down_vol = recent.loc[rchg < 0, "Volume"].mean()
    up_gt_down = np.nan_to_num(up_vol) > np.nan_to_num(down_vol)
    checks["5_volume"] = bool(
        (latest_up and rvol_today > RVOL_THRESHOLD)
        or (latest_up_or_flat and up_gt_down and rvol_today > RVOL_SOFT_FLOOR)
    )
    # Info only (does NOT affect the check): 5-day RVOL = avg volume of the last
    # 5 days vs the 50 days before them. Shows whether a weak single-day RVOL is
    # just one quiet day inside a steadily active move. Backtest (Nov 2026)
    # showed using it as the gate didn't improve results, so it stays display-only.
    base5 = vol.shift(5).rolling(50).mean().iloc[-1]
    rvol5 = float(vol.tail(5).mean() / base5) if base5 and not np.isnan(base5) else float("nan")
    detail["5_volume"] = (f"day up={latest_up}, RVOL={rvol_today:.2f}, up>downVol={up_gt_down}, "
                          f"RVOL5d={rvol5:.2f} (info only)")

    # 6) Volume Profile POC (rolling window if POC_WINDOW is set, else full history)
    poc_close = close.tail(POC_WINDOW) if POC_WINDOW else close
    poc_vol = vol.tail(POC_WINDOW) if POC_WINDOW else vol
    poc = volume_profile_poc(poc_close, poc_vol)
    checks["6_volume_profile"] = bool(last_close > poc)
    detail["6_volume_profile"] = f"close={last_close:.2f} vs POC={poc:.2f} (above={last_close > poc})"

    # Plain-Hebrew values for the email (the English `detail` stays for the .md report)
    yn = lambda b: "כן" if b else "לא"
    ok = lambda b: "✓" if b else "✗"
    poc_gap = (last_close / poc - 1) * 100 if poc else 0.0
    he_values = {
        "1_price_structure": (f"שפל אחרון גבוה מהקודם: {yn(higher_low)}<br>"
                              f"פריצת הפסגה האחרונה ({last_swing_high:.2f}): {yn(broke_high)}"),
        # Each required condition gets its own ✓/✗ so it's clear which one failed;
        # MA50 is shown as context only (not part of the pass rule).
        "2_moving_averages": (f"{ok(last_close > ma10.iloc[-1])} סגירה {last_close:.2f} מעל <bdi>MA10</bdi> ({ma10.iloc[-1]:.2f})<br>"
                              f"{ok(last_close > ma20.iloc[-1])} סגירה מעל <bdi>MA20</bdi> ({ma20.iloc[-1]:.2f})<br>"
                              f"{ok(ma10_rising)} <bdi>MA10</bdi> עולה (לפני יומיים {ma10.iloc[-3]:.2f}, היום {ma10.iloc[-1]:.2f})<br>"
                              f"<span style='color:#888'>לעיון: <bdi>MA50</bdi> {ma50.iloc[-1]:.2f} · "
                              f"<bdi>MA10</bdi> מעל <bdi>MA50</bdi>: {yn(golden_short)}</span>"),
        "3_macd": (f"MACD {macd_line.iloc[-1]:.2f} מול Signal {sig_line.iloc[-1]:.2f} (מעליו: {yn(macd_above)})<br>"
                   f"היסטוגרמה {hist.iloc[-1]:.2f}, עולה יומיים ברציפות: {yn(hist_rising)}"),
        "4_rsi": (f"ערך {rsi_now:.1f}, עולה: {yn(rsi_rising)}<br>"
                  f"<bdi>Bullish Divergence</bdi>: {yn(bull_div)}"),
        "5_volume": (f"יום עלייה: {yn(latest_up)} · מחזור עליות גובר על ירידות: {yn(up_gt_down)}<br>"
                     f"RVOL היום: <b>{rvol_today:.2f}</b> (סף {RVOL_THRESHOLD:g}, רצפה {RVOL_SOFT_FLOOR:g})<br>"
                     f"RVOL 5 ימים: {rvol5:.2f} (לעיון בלבד)"),
        "6_volume_profile": (f"<bdi>POC</bdi>: <b>{poc:.2f}</b><br>"
                             f"סגירה {last_close:.2f}, "
                             f"{abs(poc_gap):.1f}% {'מעל ה-POC' if last_close > poc else 'מתחת ל-POC'}"),
    }

    n_conf = sum(checks.values())
    mandatory = checks["1_price_structure"] and checks["5_volume"]
    buy = bool(n_conf >= MIN_SIGNALS and mandatory and (market_ok is True or not REQUIRE_MARKET_REGIME))

    # Entry timing: how far price already ran from its recent low
    low20 = float(low.tail(LOW_LOOKBACK).min())
    from_low_pct = (last_close / low20 - 1) * 100 if low20 > 0 else 0.0
    timing = "on_time" if from_low_pct <= LATE_THRESHOLD_PCT else "late"
    max_entry = low20 * (1 + LATE_THRESHOLD_PCT / 100)

    # Early alert: the start of a reversal, before the checklist confirms
    early = early_alert_state(close, high, low, ma10, ma20, rsi_s, hist)

    # --- Proximity score per parameter (0..1, higher = closer to passing) ---
    # Based on how many sub-conditions are met + light momentum credit.
    def c01(x):
        return max(0.0, min(1.0, float(x)))

    progress = {
        "1_price_structure": np.mean([bool(higher_low), bool(broke_high)]),
        "2_moving_averages": np.mean([last_close > ma10.iloc[-1],
                                      last_close > ma20.iloc[-1], bool(ma10_rising)]),
        "3_macd": np.mean([bool(macd_above), bool(hist_rising)]),
        "4_rsi": np.mean([rsi_now > RSI_THRESHOLD, bool(rsi_rising), bool(bull_div)]),
        "5_volume": np.mean([bool(latest_up and rvol_today > RVOL_THRESHOLD),
                             bool(up_gt_down), rvol_today > RVOL_SOFT_FLOOR]),
        "6_volume_profile": 1.0 if last_close > poc else 0.5 * c01(last_close / poc),
    }
    progress = {k: round(float(v), 3) for k, v in progress.items()}
    # closest FAILING parameter (what to watch next)
    failing = {k: progress[k] for k in checks if not checks[k]}
    closest = max(failing, key=failing.get) if failing else None

    return {
        "ticker": ticker,
        "date": df.index[-1].strftime("%Y-%m-%d"),
        "session": str(SESSION) if SESSION else None,
        "data_status": data_status,
        "close": round(last_close, 2),
        "rsi": round(rsi_now, 1),
        "confirmed": n_conf,
        "mandatory_met": mandatory,
        "market_regime_ok": market_ok,
        "BUY_TRIGGER": buy,
        "context": ctx,
        "checks": checks,
        "detail": detail,
        "he_values": he_values,
        "poc": round(poc, 2),
        "progress": progress,
        "closest": closest,
        "low20": round(low20, 2),
        "from_low20_pct": round(from_low_pct, 1),
        "timing": timing,
        "max_entry": round(max_entry, 2),
        "early_alert": bool(EARLY_ALERT and early["alert"]),
        "early": early,
    }


# ---------------- Email ----------------
# send_email() lives in mailer.py (Gmail SMTP, reads the GitHub secrets).
# It returns True on success / skipped, False when sending failed.
from mailer import send_email


# ---------------- RS rating, market gate, signal log (phase 2, 2026-12-21) ----------
RS_FILE = os.path.join(REPORT_DIR, "rs_ratings.json")
GATE_FILE = os.path.join(REPORT_DIR, "market_gate.json")
SIGNALS_FILE = os.path.join(REPORT_DIR, "signals.csv")
RS_LEADER = 70
GATE_HE = {"open": "פתוח", "caution": "זהירות", "closed": "סגור", "unknown": "לא ידוע"}


def load_rs_and_gate():
    """Reads the files written by rs_rating.py earlier in the same run.
    Missing / unreadable files -> ({}, None); the report then just omits them.
    Display only: RS and the gate do NOT change BUY_TRIGGER until the backtest
    (backtest.py, variant IMPROVED+RS) shows they help."""
    ratings, gate = {}, None
    try:
        with open(RS_FILE, encoding="utf-8") as f:
            ratings = json.load(f).get("ratings", {})
    except Exception as e:
        print(f"RS ratings not available ({e})")
    try:
        with open(GATE_FILE, encoding="utf-8") as f:
            gate = json.load(f)
    except Exception as e:
        print(f"Market gate not available ({e})")
    return ratings, gate


def rs_text(r):
    rs = r.get("rs")
    if rs is None:
        return None, False
    if rs >= RS_LEADER:
        return (f"RS {rs}: המניה חזקה מ-{rs}% ממניות S&P 500 ונאסד\"ק 100 בשנה האחרונה "
                f"(משקל כפול לשלושת החודשים האחרונים)."), False
    return (f"RS {rs}: מתחת ל-{RS_LEADER}. המניה חלשה ביחס לשוק, ומחקרים מראים שמניות "
            f"מובילות ממשיכות להוביל יותר מאשר מניות חלשות מתהפכות."), True


def trigger_tier(r):
    """'strong' = BUY_TRIGGER and RS >= 70, 'regular' = BUY_TRIGGER with RS < 70,
    'unknown' = BUY_TRIGGER but no RS available, None = no trigger.
    Added 2026-12-21 after backtest run #6: in the 2025-26 test period, triggers
    with RS >= 70 beat SPY by +1.9% (median, 20 days, 54% beat SPY) while
    triggers with RS < 70 lagged it by -1.4% (median, 41% beat SPY)."""
    if not r.get("BUY_TRIGGER"):
        return None
    rs = r.get("rs")
    if rs is None:
        return "unknown"
    return "strong" if rs >= RS_LEADER else "regular"


TIER_HE = {
    "strong": ("💪 טריגר חזק",
               "<b>טריגר חזק</b> = כל תנאי ההיפוך עברו <b>וגם</b> RS של 70 ומעלה, כלומר מניה שכבר חזקה מרוב השוק. "
               "בבדיקה ההיסטורית, בתקופת המבחן 2025–2026, עסקה טיפוסית כזו הכתה את SPY ב-1.9% אחרי 20 ימי מסחר, "
               "ו-54% מהעסקאות הכו אותו. <b>זו הכניסה המומלצת.</b>"),
    "regular": ("טריגר רגיל",
                "<b>טריגר רגיל</b> = כל תנאי ההיפוך עברו, אבל RS מתחת ל-70, כלומר מניה חלשה ביחס לשוק שמנסה להתהפך. "
                "בבדיקה ההיסטורית, בתקופת המבחן 2025–2026, עסקה טיפוסית כזו פיגרה אחרי SPY ב-1.4% אחרי 20 ימי מסחר, "
                "ורק 41% הכו אותו. הרווח הגיע ממעט מקרים שזינקו. <b>לעיון, או בכמות קטנה בלבד.</b>"),
    "unknown": ("טריגר (דרגה לא ידועה)",
                "לא התקבל דירוג RS למניה הזו, ולכן אי אפשר לדעת אם זה טריגר חזק או רגיל. כדאי לבדוק ידנית "
                "אם המניה חזקה מרוב השוק בשנה האחרונה."),
}


def gate_html(gate):
    if not gate:
        return ""
    state = gate.get("state", "unknown")
    colors = {"open": ("#e8f5e9", "#1a7f37"), "caution": ("#fff7e6", "#7a5900"),
              "closed": ("#fdecea", "#8a1c12")}.get(state, ("#f4f4f4", "#444"))
    reasons = "; ".join(gate.get("reasons") or []) or "SPY מעל MA50 ו-MA200, רוב המניות מעל הממוצעים"
    breadth = ""
    if "pct_above_ma50" in gate:
        breadth = (f"<div style='font-size:13px;margin-top:3px'>מעל MA50: {gate['pct_above_ma50']}% · "
                   f"מעל MA200: {gate['pct_above_ma200']}% · ימי הפצה: {gate['distribution_days_25']}</div>")
    stale = ""
    if gate.get("incomplete_session"):
        stale = (f"<div style='font-size:13px;margin-top:3px'>⚠️ נתוני יום המסחר "
                 f"{_dmy(gate['incomplete_session'])} עדיין לא היו מלאים במקור הנתונים בזמן הריצה, "
                 f"ולכן המחירים, דירוג RS ומצב השוק מבוססים על הסגירה של {_dmy(gate.get('date'))}.</div>")
    return (f"<div style='background:{colors[0]};color:{colors[1]};border-radius:8px;padding:10px 12px;"
            f"margin:0 0 12px;font-size:15px'><b>מצב השוק: {GATE_HE.get(state, state)}</b> · {reasons}"
            f"{breadth}{stale}</div>")


def stale_text(r):
    """Hebrew warning when the stock's last close isn't from the last session."""
    if r.get("data_status") != "stale":
        return None
    return (f"השער האחרון הוא מ-{_dmy(r.get('date'))} ולא מיום המסחר האחרון "
            f"({_dmy(r.get('session'))}), כי מקור הנתונים עוד לא עדכן את המניה הזו. "
            f"הפרמטרים מחושבים לפי השער הישן.")


def _session_line(results):
    ok = [r for r in results if "error" not in r]
    stale = [r["ticker"] for r in ok if r.get("data_status") == "stale"]
    filled = [r["ticker"] for r in ok if r.get("data_status") == "filled"]
    line = f"Last session: {SESSION}"
    if filled:
        line += f" | candle from intraday data: {', '.join(filled)}"
    if stale:
        line += f" | STALE (no {SESSION} close): {', '.join(stale)}"
    return line + "\n\n"


def stale_summary_html(results):
    stale = [r["ticker"] for r in results if "error" not in r and r.get("data_status") == "stale"]
    if not stale:
        return ""
    return (f"<div style='background:#fdecea;color:#8a1c12;border-radius:8px;padding:8px 10px;"
            f"margin:0 0 12px;font-size:14px'>⚠️ <b>שער לא עדכני</b> אצל {len(stale)} מניות: "
            f"{', '.join(stale)}. מקור הנתונים עוד לא עדכן אותן ליום המסחר האחרון.</div>")


def _dmy(iso):
    """2026-12-22 -> 22.12.2026 (falls back to the input)."""
    try:
        y, m, d = str(iso).split("-")
        return f"{d}.{m}.{y}"
    except Exception:
        return str(iso)


SIGNAL_FIELDS = ["date", "system", "ticker", "setup", "timing", "rs", "gate",
                 "close", "earnings_in_window"]


def log_signals(results, gate):
    """Appends today's BUY_TRIGGER / early-alert signals to reports/signals.csv.
    signal_tracker.py later measures each one against SPY (5/10/20/60 days).
    One row per (date, ticker, setup) - re-runs on the same day don't duplicate."""
    import csv
    rows = []
    for r in results:
        if "error" in r:
            continue
        setup = "trigger" if r.get("BUY_TRIGGER") else ("early" if r.get("early_alert") else None)
        if not setup:
            continue
        e = r.get("earnings")
        rows.append({
            "date": r["date"], "system": "reversal", "ticker": r["ticker"], "setup": setup,
            "timing": r.get("timing", ""), "rs": r.get("rs", ""),
            "gate": (gate or {}).get("state", ""), "close": r["close"],
            "earnings_in_window": (e["days"] <= EARNINGS_WARN_DAYS) if e else "",
        })
    if not rows:
        return 0
    existing = set()
    new_file = not os.path.exists(SIGNALS_FILE)
    if not new_file:
        with open(SIGNALS_FILE, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                existing.add((row["date"], row["ticker"], row["setup"], row["system"]))
    added = 0
    with open(SIGNALS_FILE, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=SIGNAL_FIELDS)
        if new_file:
            w.writeheader()
        for row in rows:
            key = (row["date"], row["ticker"], row["setup"], row["system"])
            if key not in existing:
                w.writerow(row)
                added += 1
    print(f"Signal log: {added} new row(s) -> {SIGNALS_FILE}")
    return added


# ---------------- Reporting ----------------
def timing_text(r):
    """(label, explanation) for the on-time / late tag, in plain Hebrew,
    so the email itself reminds what the tag means and what to do with it."""
    if "timing" not in r:
        return None
    pct, low20, max_entry = r["from_low20_pct"], r["low20"], r["max_entry"]
    if r["timing"] == "on_time":
        return ("בזמן ✅",
                f"המחיר רק {pct}% מעל השפל של {LOW_LOOKBACK} הימים האחרונים ({low20}). "
                f"ההיפוך התחיל והמניה עוד לא ברחה, ולכן פקודת העצירה קרובה. "
                f"בבדיקה על 5 שנים, אותות כאלה הצליחו ב-61% מהמקרים אחרי 20 יום.")
    return ("מאוחרת ⚠️",
            f"המחיר כבר {pct}% מעל השפל של {LOW_LOOKBACK} הימים האחרונים ({low20}), "
            f"ולכן הכניסה מאוחרת: פקודת העצירה רחוקה יותר והסיכון גבוה יותר. "
            f"זה לא אומר שהעלייה נגמרה, אבל בבדיקה על 5 שנים אותות מאוחרים הצליחו "
            f"בפחות מקרים מאותות שנכנסו קרוב לשפל. כדאי לשקול כניסה בתיקון אל {max_entry} "
            f"ומטה (עד {LATE_THRESHOLD_PCT:g}% מעל השפל), או בכמות קטנה יותר.")


def early_text(r):
    """Plain-Hebrew explanation of an early alert, with the concrete stop level."""
    if not r.get("early_alert"):
        return None
    e = r["early"]
    return (f"תחילת היפוך, לפני שהטבלה מאשרת. המניה ירדה בתיקון בריא ({e['pullback_pct']}% מהשיא של חצי השנה), "
            f"נרגעה (התנודתיות התכווצה), והיום סגרה לראשונה מעל MA10 עם מומנטום MACD שמתחיל לעלות. "
            f"בגלל שזה מוקדם, רוב הפרמטרים בטבלה עדיין ייכשלו, וזה צפוי. "
            f"עצירה מוצעת: {e['stop']} (1% מתחת לשפל של 10 הימים, סיכון של {e['risk_pct']}%). "
            f"בבדיקה על 5 שנים: 62% הצלחה אחרי 20 יום, תשואה חציונית של ‎+3.3%, "
            f"אבל העצירה נפגעה בכמחצית מהעסקאות, ולכן מתאים לפוזיציה קטנה מהרגיל.")


def earnings_text(r):
    """(is_warning, plain-Hebrew line) about the next earnings report, or None
    if the lookup wasn't run for this ticker."""
    if "earnings" not in r:
        return None
    e = r["earnings"]
    if not e:
        return (False, "דוח כספי הבא: לא נמצא תאריך (למשל בקרן סל, או שהתאריך עוד לא פורסם). כדאי לבדוק ידנית לפני קנייה.")
    when = (f"{e['date']} (משוער, בין {e['date']} ל-{e['end']})" if e.get("estimated")
            else e["date"])
    days = e["days"]
    days_txt = "היום" if days == 0 else f"בעוד {days} ימים"
    if days <= EARNINGS_WARN_DAYS:
        return (True, f"דוח כספי {days_txt}: {when}. זה בתוך חלון העסקה של כ-20 ימי מסחר. "
                      f"דוח יכול להזיז את המניה יותר מכל אות טכני, לשני הכיוונים, והבדיקה ההיסטורית "
                      f"לא הפרידה מקרים כאלה. שקול לחכות לאחרי הדוח, או להקטין את המנה.")
    return (False, f"דוח כספי הבא: {when}, {days_txt}. מחוץ לחלון העסקה של כ-20 ימי מסחר.")


def render(r):
    if "error" in r:
        return f"## {r['ticker']}\n  ERROR: {r['error']}\n"
    names = {
        "1_price_structure": "1. Price structure (HL+HH)",
        "2_moving_averages": "2. Moving averages",
        "3_macd": "3. MACD",
        "4_rsi": "4. RSI",
        "5_volume": "5. Volume / RVOL",
        "6_volume_profile": "6. Volume Profile POC",
    }
    lines = [f"## {r['ticker']}  ({r['date']})  close={r['close']}  RSI={r['rsi']}{r['context']}"]
    st = stale_text(r)
    if st:
        lines.append(f"  [⚠️ שער לא עדכני] {st}")
    tier, rel_detail = reliability_label(r.get("reliability"))
    lines.append(f"  [אמינות היסטורית: {tier}] {rel_detail}")
    rst, _weak = rs_text(r)
    if rst:
        lines.append(f"  [{rst}]")
    et = early_text(r)
    if et:
        lines.append(f"  [התראה מוקדמת 🔵] {et}")
    tt = timing_text(r)
    if tt:
        lines.append(f"  [תזמון כניסה: {tt[0]}] {tt[1]}")
    ert = earnings_text(r)
    if ert:
        lines.append(f"  [{'⚠️ ' if ert[0] else ''}דוח כספי] {ert[1]}")
    if r.get("headlines"):
        lines.append("  [חדשות אחרונות, מהחדש לישן]")
        for h in r["headlines"]:
            date_part = f"{h['date']} " if h["date"] else ""
            lines.append(f"         - {date_part}{h['title']} ({h['publisher']})")
    for k, label in names.items():
        mark = "PASS" if r["checks"][k] else "----"
        lines.append(f"  [{mark}] {label}\n         {r['detail'][k]}")
    if r["BUY_TRIGGER"]:
        verdict = {"strong": "STRONG TRIGGER (RS >= 70) - reversal confirmed",
                   "regular": "REGULAR TRIGGER (RS < 70) - reversal confirmed, weak vs market",
                   }.get(trigger_tier(r), "BUY TRIGGER - reversal confirmed (RS unknown)")
    elif r.get("early_alert"):
        verdict = "EARLY ALERT - reversal starting, not yet confirmed"
    else:
        verdict = "NO ENTRY - wait for confirmation"
    lines.append(f"  >> {r['confirmed']}/6 confirmed | mandatory(structure+volume)={r['mandatory_met']}")
    if r.get("market_regime_ok", True) is not True and r["mandatory_met"] and r["confirmed"] >= MIN_SIGNALS:
        why = ("market state unknown (SPY data unavailable)" if r.get("market_regime_ok") is None
               else "SPY below its 200d MA")
        if REQUIRE_MARKET_REGIME:
            lines.append(f"  >> (would have triggered, but blocked: {why})")
        else:
            spy = r.get("spy") or {}
            if spy.get("ok") is False:
                why = f"SPY {abs(spy['gap_pct']):.2f}% below its 200d MA"
            lines.append(f"  >> (note, not blocking: {why})")
    lines.append(f"  >> {verdict}\n")
    return "\n".join(lines)


# ---- Hebrew labels + explanations for the HTML email ----
# Built dynamically so the explanation text always matches the thresholds in
# effect (RSI_THRESHOLD etc.), even if tuned via env vars.
def build_he():
    poc_desc = f"{POC_WINDOW} הימים האחרונים" if POC_WINDOW else "כל ההיסטוריה הזמינה"
    return {
        "1_price_structure": ("מבנה מחיר",
            "עובר כשנוצר שפל גבוה מהקודם והמחיר שובר את הפסגה האחרונה. הסימן העיקרי להיפוך אמיתי. חובה."),
        "2_moving_averages": ("ממוצעים נעים",
            "עובר כשהמחיר סוגר מעל MA10 ומעל MA20, וMA10 מתחיל לעלות."),
        "3_macd": ("MACD",
            "עובר כשMACD מעל Signal וההיסטוגרמה עולה יומיים ברציפות. היסטוגרמה שעולה לבדה היא רק האטה של הירידה."),
        "4_rsi": ("RSI",
            f"עובר כשהמדד מעל {RSI_THRESHOLD:g}, או כשיש Bullish Divergence והמדד עולה. מדד נמוך לבדו אינו אות קנייה."),
        "5_volume": ("Volume / RVOL",
            f"עובר ביום עלייה עם RVOL מעל {RVOL_THRESHOLD:g}, או כשמחזור העליות גובר על הירידות "
            f"והמחזור היחסי מעל {RVOL_SOFT_FLOOR:g}. RVOL = מחזור היום חלקי MA20 הימים. חובה."),
        "6_volume_profile": ("Volume Profile",
            f"POC = המחיר שבו נסחר הכי הרבה מחזור ב-{poc_desc}. "
            f"עובר כשהמחיר מעליה: רוב מי שסחר במניה ברווח, והרמה משמשת תמיכה."),
    }


# Short "what to watch next" hint for the closest-to-passing parameter
def build_closest_hint():
    return {
        "1_price_structure": "המבנה היורד עדיין שולט. צריך שפל גבוה יותר ושבירת הפסגה האחרונה.",
        "2_moving_averages": "המחיר מתחת לממוצעים. צריך סגירה מעל MA10 ואז מעל MA20.",
        "3_macd": "ההיסטוגרמה מתחילה להשתפר. לעקוב אחרי חציית MACD מעל Signal.",
        "4_rsi": f"RSI עוד לא התאושש. צריך עלייה מעל {RSI_THRESHOLD:g}.",
        "5_volume": f"המחזור כמעט מספיק. צריך יום עלייה עם RVOL מעל {RVOL_THRESHOLD:g}.",
        "6_volume_profile": "המחיר מתקרב לPOC. צריך סגירה מעליה.",
    }


# Mobile-first styles (≈6.3" phone, ~390px wide). Inline only: Gmail drops <style>.
_STRIP = "padding:10px 12px;font-size:15px;line-height:1.55;border-bottom:1px solid {b};background:{bg};color:{c}"


def _strip(bg, border, color, inner):
    return f'<div style="{_STRIP.format(b=border, bg=bg, c=color)}">{inner}</div>'


def render_html(r):
    if "error" in r:
        return f"<div style='font-size:15px;margin:10px 0'><b>{r['ticker']}</b>: <span style='color:#b00'>שגיאה: {r['error']}</span></div>"

    HE = build_he()
    buy = r["BUY_TRIGGER"]
    late = r.get("timing") == "late"
    tier = trigger_tier(r)
    tier_label = TIER_HE[tier][0] if tier else ""
    if buy and late:
        banner_bg = "#c76a00"
        banner_txt = (f"{tier_label}, אבל מאוחר ({r['confirmed']}/6). לא לרדוף: "
                      f"לחכות לתיקון אל {r['max_entry']} ומטה")
    elif buy and tier == "strong":
        banner_bg = "#0a7d33"
        banner_txt = f"{tier_label} בזמן: ההיפוך אושר ({r['confirmed']}/6) והמניה מובילה"
    elif buy:
        banner_bg = "#5f7f2a"
        banner_txt = f"{tier_label} בזמן: ההיפוך אושר ({r['confirmed']}/6), אבל המניה חלשה ביחס לשוק"
    elif r.get("early_alert"):
        banner_bg = "#1f4fb8"
        banner_txt = (f"התראה מוקדמת: ההיפוך מתחיל, עוד לא מאושר. "
                      f"עצירה מוצעת {r['early']['stop']} (סיכון {r['early']['risk_pct']}%)")
    else:
        banner_bg = "#b02a2a"
        banner_txt = f"אין כניסה: להמתין לאישור ({r['confirmed']}/6 בלבד)"

    strips = ""
    st = stale_text(r)
    if st:
        strips += _strip("#fdecea", "#f5c6c1", "#8a1c12", f"⚠️ <b>שער לא עדכני.</b> {st}")
    if tier:
        colors = {"strong": ("#e8f5e9", "#c8e6c9", "#1a4d1a"),
                  "regular": ("#fff7e6", "#f1e3c4", "#7a5900")}.get(tier, ("#f4f4f4", "#e2e2e2", "#444"))
        strips += _strip(*colors, TIER_HE[tier][1])
    et = early_text(r)
    if et:
        strips += _strip("#e8efff", "#c5d4f7", "#16357a", f"🔵 <b>התראה מוקדמת:</b> {et}")
    tt = timing_text(r)
    if tt:
        colors = ("#fff1e0", "#f3d3a8", "#7a3e00") if late else ("#e8f6ec", "#c6e8d0", "#0a5a26")
        strips += _strip(*colors, f"⏱️ <b>תזמון כניסה: {tt[0]}.</b> {tt[1]}")
    ert = earnings_text(r)
    if ert:
        warn, line = ert
        colors = ("#fdecea", "#f5c2bd", "#8a1c12") if warn else ("#f4f4f4", "#e2e2e2", "#444")
        strips += _strip(*colors, f"{'⚠️' if warn else '📅'} {line}")
    tier, rel_detail = reliability_label(r.get("reliability"))
    strips += _strip("#eef2ff", "#dde3fb", "#333", f"📊 <b>אמינות היסטורית: {tier}.</b> {rel_detail}")
    rst, weak = rs_text(r)
    if rst:
        colors = ("#fdecea", "#f5c2bd", "#8a1c12") if weak else ("#e8f5e9", "#c8e6c9", "#1a4d1a")
        strips += _strip(*colors, f"💪 {rst}")

    # Material news only, Hebrew, no links
    if r.get("headlines"):
        items = ""
        for h in r["headlines"]:
            imp_color = {"חיובית": "#1a7f37", "שלילית": "#c62828"}.get(h["impact"], "#555")
            verify = (f"<span style='color:#1a7f37'>אומת ב-{h['n_sources']} מקורות</span>" if h["n_sources"] > 1
                      else "<span style='color:#b54708'>מקור יחיד, לא אומת</span>")
            fwd = ("<br><span style='color:#b54708'>⏳ צופה פני עתיד, הסטטוס עשוי להשתנות</span>"
                   if h["forward"] else "")
            items += (f"<div style='margin-top:8px;padding:8px 10px;background:#fff;border-right:3px solid #9fd09f'>"
                      f"<span style='font-size:13px;background:#e3f2e3;border-radius:4px;padding:1px 6px'>{h['cat_he']}</span> "
                      f"<b>{h['title_he']}</b>"
                      f"<div style='font-size:13px;color:#555;margin-top:3px'>📅 {h['date_il']} · "
                      f"השפעה: <b style='color:{imp_color}'>{h['impact']}</b> · {verify}{fwd}</div></div>")
        strips += _strip("#f0f9f0", "#dceedc", "#1a4d1a", f"📰 <b>חדשות מהותיות</b>{items}")

    # closest-to-passing hint
    blocked_by_regime = (REQUIRE_MARKET_REGIME and (r.get("market_regime_ok", True) is not True)
                         and r["mandatory_met"] and r["confirmed"] >= MIN_SIGNALS)
    if buy and r.get("market_regime_ok") is None:
        hint = ("<b>כל הפרמטרים תומכים בהיפוך.</b><br>⚠️ אין נתון SPY, ולכן לא ידוע אם השוק הכללי "
                "מעל או מתחת לממוצע 200. כדאי לבדוק ידנית.")
    elif buy and r.get("market_regime_ok") is False:
        hint = ("<b>כל הפרמטרים תומכים בהיפוך.</b><br>⚠️ שים לב: השוק הכללי חלש. "
                + spy_text_he(r.get("spy")) + " הטריגר לא נחסם, אבל כדאי זהירות.")
    elif buy:
        hint = "<b>כל הפרמטרים תומכים בהיפוך.</b>"
    elif blocked_by_regime and r.get("market_regime_ok") is None:
        hint = ("⚠️ <b>כל הפרמטרים עברו, אבל מצב השוק הכללי לא ידוע</b> (נתוני SPY לא התקבלו), "
                "ולכן הטריגר נחסם. כדאי לבדוק ידנית אם SPY מעל MA200 יום.")
    elif blocked_by_regime:
        hint = "⚠️ <b>כל הפרמטרים עברו, אבל השוק הכללי חלש</b> (מדד SPY מתחת לMA200 יום), ולכן הטריגר נחסם."
    elif r.get("closest"):
        ck = r["closest"]
        pct = int(round(r["progress"][ck] * 100))
        hint = f"🔎 <b>הכי קרוב לעבור: {HE[ck][0]}</b> (כ-{pct}%). {build_closest_hint()[ck]}"
    else:
        hint = "אף פרמטר עדיין לא קרוב לעבור. המגמה היורדת חזקה."
    strips += _strip("#fff7e6", "#f1e3c4", "#7a5900", hint)

    params = ""
    for k, (label, _expl) in HE.items():
        ok = r["checks"][k]
        pill = (f"<span style='display:inline-block;min-width:26px;text-align:center;border-radius:12px;"
                f"padding:2px 8px;font-size:14px;color:#fff;background:{'#0a7d33' if ok else '#b02a2a'}'>"
                f"{'✓' if ok else '✗'}</span>")
        params += (f"<div style='padding:10px 12px;border-bottom:1px solid #eee'>"
                   f"<div style='font-size:16px;font-weight:700;color:#111'>{pill}&nbsp; {label}</div>"
                   f"<div style='font-size:14px;color:#444;margin-top:4px;line-height:1.6'>{r['he_values'][k]}</div>"
                   f"</div>")

    return f"""
    <div style="border:1px solid #ddd;border-radius:10px;overflow:hidden;margin-bottom:16px;background:#fff">
      <div style="background:#111;color:#fff;padding:12px">
        <div style="font-size:22px;font-weight:700">{r['ticker']}</div>
        <div style="font-size:14px;opacity:.85;margin-top:2px">נכון ל-{r['date']} · סגירה {r['close']} · RSI {r['rsi']}</div>
      </div>
      <div style="background:{banner_bg};color:#fff;padding:12px;font-size:17px;font-weight:700;line-height:1.45">
        {banner_txt}
      </div>{strips}
      {params}
    </div>
    """


def build_html(results, mode_he, gate=None, spy=None, all_results=None):
    body = "".join(render_html(r) for r in results)
    from zoneinfo import ZoneInfo
    _il = datetime.now(ZoneInfo("Asia/Jerusalem"))
    stamp = f"{_il.day}.{_il.month}.{_il.year} {_il:%H:%M} (שעון ישראל)"
    regime_line = ("נדרש שמדד SPY יהיה מעל MA200 יום שלו, אחרת הטריגר נחסם. " + SPY_EXPLAIN_HE
                   if REQUIRE_MARKET_REGIME else
                   "מוצג לידיעה בלבד ולא חוסם טריגר. " + SPY_EXPLAIN_HE)
    HE = build_he()
    params_legend = "".join(f"<li><b>{label}:</b> {expl}</li>" for label, expl in HE.values())
    legend = f"""
    <div style="border:1px solid #dde3fb;background:#f7f9ff;border-radius:10px;padding:12px;margin-top:8px;font-size:14px;line-height:1.65;color:#333">
      <div style="font-size:16px;font-weight:700;margin-bottom:6px">מקרא</div>
      <ul style="margin:0;padding-right:18px">
        <li><b>סף כניסה:</b> לפחות {MIN_SIGNALS} מתוך 6 פרמטרים, וחובה שיעברו מבנה מחיר ומחזור.</li>
        {params_legend}
        <li><b>RVOL 5 ימים (לעיון בלבד):</b> מחזור 5 הימים האחרונים לעומת 50 הימים שלפניהם. לא משפיע על הבדיקה. מעל 1 עם מחזור יומי נמוך = כנראה רק יום שקט בתוך תנועה פעילה.</li>
        <li><b>מצב שוק כללי:</b> {regime_line}.</li>
        <li><b>מצב השוק (פתוח / זהירות / סגור):</b> סגור = SPY מתחת ל-MA200 ופחות מ-40% מהמניות מעל MA200. זהירות = SPY מתחת ל-MA50, או 5 ימי הפצה ויותר ב-25 ימים, או פחות מ-40% מהמניות מעל MA50. כרגע לתצוגה בלבד, לא חוסם טריגר.</li>
        <li><b>💪 טריגר חזק / טריגר רגיל:</b> טריגר חזק = כל תנאי ההיפוך עברו וגם RS של 70 ומעלה (מניה מובילה). טריגר רגיל = אותו דבר, אבל RS מתחת ל-70 (מניה חלשה ביחס לשוק). בתקופת המבחן 2025–2026, עסקה טיפוסית מסוג חזק הכתה את SPY ב-1.9% אחרי 20 ימי מסחר, ומסוג רגיל פיגרה אחריו ב-1.4%. העדיפות לטריגר החזק.</li>
        <li><b>RS:</b> דירוג 1 עד 99 של עוצמת המניה מול מניות S&P 500 ונאסד"ק 100 בשנה האחרונה, עם משקל כפול לשלושת החודשים האחרונים. 70 ומעלה = מניה מובילה. קובע אם טריגר הוא חזק או רגיל, אבל לא מוחק אף טריגר.</li>
        <li><b>תזמון כניסה:</b> <b>בזמן</b> = עד {LATE_THRESHOLD_PCT:g}% מעל השפל של {LOW_LOOKBACK} הימים האחרונים. <b>מאוחרת</b> = יותר מזה: העצירה רחוקה יותר והסיכון גבוה יותר, וכדאי לשקול כניסה בתיקון או בכמות קטנה. בבדיקה על 5 שנים, טריגרים בזמן הצליחו ב-61% אחרי 20 יום, לעומת 56% לכל הטריגרים.</li>
        <li><b>🔵 התראה מוקדמת:</b> מזהה את תחילת ההיפוך לפני האישור המלא: ירידה חדה, תיקון של 10% עד 35% מהשיא, התכווצות תנודתיות, סגירה ראשונה מעל MA10 והיסטוגרמת MACD שעולה יומיים. בבדיקה: 62% הצלחה אחרי 20 יום, אבל העצירה נפגעה בכמחצית מהעסקאות. לכן כמות קטנה ועצירה במחיר שבכרטיס.</li>
        <li><b>📅 דוח כספי:</b> פס אדום אם הדוח בתוך {EARNINGS_WARN_DAYS} ימים, בתוך חלון העסקה. "משוער" = התאריך עוד לא אושר.</li>
        <li><b>אמינות היסטורית:</b> תוצאות האות במניה עצמה בבדיקה של 5 שנים אחורה. פחות מ-5 עסקאות = לא לסמוך.</li>
        <li><b>חדשות מהותיות:</b> רק למניות עם טריגר או התראה מוקדמת. מוצגות רק ידיעות מהותיות מ-{NEWS_LOOKBACK_DAYS} הימים האחרונים (דוחות, רכישות, רגולציה, חוזים, הנפקות, הנהלה, משפט, אנליסטים), עד {MAX_NEWS_ITEMS}, בתרגום אוטומטי.</li>
        <li><b>סינון תצוגה:</b> מוצגות רק מניות עם טריגר, התראה מוקדמת או לפחות {EMAIL_MIN_CONFIRMED}/6 פרמטרים.</li>
      </ul>
    </div>
    """
    return f"""<!DOCTYPE html>
<html dir="rtl" lang="he"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"></head>
<body style="font-family:Arial,Helvetica,sans-serif;background:#f2f2f2;margin:0;padding:8px;direction:rtl;text-align:right;-webkit-text-size-adjust:100%">
  <div style="max-width:600px;margin:0 auto">
    <div style="font-size:21px;font-weight:700;margin:4px 0 2px">דוח בודק היפוך מגמה</div>
    <div style="color:#666;margin:0 0 12px;font-size:14px">{stamp} · {mode_he}</div>
    <div style="background:{'#fff4e5' if (spy or {}).get('ok') is not True else '#f0f9f0'};border-radius:8px;padding:8px 10px;margin:0 0 12px;font-size:14px">📊 <b>מצב השוק הכללי:</b> {spy_text_he(spy)}</div>
    {gate_html(gate)}
    {stale_summary_html(all_results or [])}
    {body}
    {legend}
    <div style="color:#999;font-size:12px;margin:12px 0">כלי ניתוח אוטומטי. ✓ = הפרמטר תומך בהיפוך, ✗ = עדיין לא.</div>
  </div>
</body></html>"""


def qualifies_for_email(r):
    """Only these are worth surfacing in the email: a full green BUY_TRIGGER,
    or at least EMAIL_MIN_CONFIRMED/6 parameters passed even without the full
    trigger (e.g. structure or volume, the two mandatory ones, didn't line up
    yet but everything else did). Everything else still gets computed and
    saved in reports/latest.json, just not shown in the email itself."""
    if "error" in r:
        return False
    return (bool(r.get("BUY_TRIGGER")) or bool(r.get("early_alert"))
            or r.get("confirmed", 0) >= EMAIL_MIN_CONFIRMED)


SESSION = None     # last completed US session, set in main()


def main():
    global SESSION
    tickers = load_tickers()
    SESSION = md.latest_completed_session()
    print(f"Last completed session: {SESSION}")
    spy = fetch_spy_status()
    market_ok = spy["ok"]
    print(f"SPY vs 200d MA: {spy}")
    reliability = load_reliability()
    rs_ratings, gate = load_rs_and_gate()
    results = [analyze(t, morning=MORNING_MODE, market_ok=market_ok) for t in tickers]
    for r in results:
        if "error" not in r:
            r["spy"] = spy
            r["reliability"] = reliability.get(r["ticker"])
            if r["ticker"] in rs_ratings:
                r["rs"] = rs_ratings[r["ticker"]]

    shown = [r for r in results if qualifies_for_email(r)]
    # order: on-time triggers, early alerts, late triggers, near-misses
    # order: strong on-time, other on-time, early alerts, late triggers, near-misses
    def _rank(r):
        if r.get("BUY_TRIGGER") and r.get("timing") != "late":
            return 0 if trigger_tier(r) == "strong" else 1
        if r.get("early_alert") and not r.get("BUY_TRIGGER"):
            return 2
        if r.get("BUY_TRIGGER"):
            return 3
        return 4
    shown.sort(key=lambda r: (_rank(r), -r.get("confirmed", 0)))

    for r in shown:
        r["earnings"] = fetch_next_earnings(r["ticker"])

    news_calls = 0
    for r in shown:
        if (r.get("BUY_TRIGGER") or r.get("early_alert")) and news_calls < 10:
            r["headlines"] = material_news(r["ticker"])
            news_calls += 1

    mode = "MORNING (through last completed close)" if MORNING_MODE else "END-OF-DAY"
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    text = (f"# Reversal Checker — {datetime.now(timezone.utc):%Y-%m-%d %H:%M UTC} [{mode}]\n"
            f"(needs >= {MIN_SIGNALS}/6 + mandatory structure & volume; showing only "
            f"BUY_TRIGGER, EARLY ALERT or >= {EMAIL_MIN_CONFIRMED}/6 confirmed, {len(shown)}/{len(results)} tickers)\n"
            + (f"SPY vs 200d MA: {spy['gap_pct']:+.2f}% (close {spy['close']}, MA200 {spy['ma200']}, {spy['date']})"
               if spy["ok"] is not None else "SPY vs 200d MA: no SPY data")
            + (" -- blocks triggers\n" if REQUIRE_MARKET_REGIME else " -- info only, not blocking\n")
            + _session_line(results)
            + ("\n".join(render(r) for r in shown) if shown
               else "אף מניה לא עמדה היום בתנאי הסינון (טריגר מלא, התראה מוקדמת או "
                    f"{EMAIL_MIN_CONFIRMED}/6 לפחות).\n"))
    print(text)

    os.makedirs(REPORT_DIR, exist_ok=True)
    with open(os.path.join(REPORT_DIR, f"reversal_{stamp}.md"), "w") as f:
        f.write(text)
    with open(os.path.join(REPORT_DIR, "latest.md"), "w") as f:
        f.write(text)
    with open(os.path.join(REPORT_DIR, "latest.json"), "w") as f:
        json.dump(results, f, indent=2, default=str)  # full, unfiltered, for the record

    mode_he = "בוקר (עד סגירה מלאה אחרונה)" if MORNING_MODE else "סוף יום"
    html = build_html(shown, mode_he, gate, spy, all_results=results)
    if not MORNING_MODE:          # log only full-candle (scheduled after-close) runs
        log_signals(shown, gate)
    with open(os.path.join(REPORT_DIR, "latest.html"), "w") as f:
        f.write(html)

    trigger = len(shown) > 0
    if not EMAIL_ONLY_ON_TRIGGER or trigger:
        strong = [r["ticker"] for r in shown if r.get("BUY_TRIGGER") and r.get("timing") == "on_time"
                  and trigger_tier(r) == "strong"]
        on_time = [r["ticker"] for r in shown if r.get("BUY_TRIGGER") and r.get("timing") == "on_time"
                   and trigger_tier(r) != "strong"]
        late = [r["ticker"] for r in shown if r.get("BUY_TRIGGER") and r.get("timing") == "late"]
        early = [r["ticker"] for r in shown if r.get("early_alert") and not r.get("BUY_TRIGGER")]
        parts = []
        if strong:
            parts.append(f"💪 טריגר חזק: {','.join(strong)}")
        if on_time:
            parts.append(f"טריגר רגיל: {','.join(on_time)}")
        if early:
            parts.append(f"התראה מוקדמת: {','.join(early)}")
        if late:
            parts.append(f"מאוחר (לא לרדוף): {','.join(late)}")
        tag = " | ".join(parts) if parts else ("close" if shown else "no matches")
        ok = send_email(f"[Reversal] {tag} {stamp} - {','.join(tickers)}", text, html_body=html)
        if not ok:
            # Reports are already written; fail the run so GitHub marks it red
            # and notifies, instead of a silent "success" with no email.
            sys.exit(1)


if __name__ == "__main__":
    main()
