#!/usr/bin/env python3
"""
backtest.py
-----------
Walk-forward backtest of the reversal_checker.py signal logic.

For each ticker and each historical trading day, recomputes the 6-parameter
checklist using ONLY data available up to that day (no lookahead / no
future data leakage), and whenever BUY_TRIGGER fires, records the forward
return over several holding periods.

Runs two parameter sets side by side so you can compare them on the same
data:

  BASELINE  -- exact thresholds currently in reversal_checker.py
  IMPROVED  -- a proposed alternative meant to address weaknesses found in
               a design review of the baseline:
                 * market-regime filter: only trust signals when SPY is
                   above its 200d moving average (skip bear-market chop)
                 * tighter RSI pass condition (>55 instead of >50, since 50
                   is barely above "neutral" and passes very easily)
                 * volume-profile POC computed on a rolling recent window
                   (120 trading days) instead of the full lookback period,
                   so it reflects where money has traded recently rather
                   than a stale level from a year ago
                 * a floor on the "up-volume > down-volume" branch of the
                   volume check, so it can't pass on a quiet, low-activity
                   week

This script does NOT assume IMPROVED is actually better -- that is exactly
what its output tells you. Read both columns in reports/backtest_results.md
before changing reversal_checker.py's thresholds.

Important caveats baked into the results, read before trusting them:
  - Overlapping trades are de-duplicated: after a trade triggers, there's a
    cooldown (default = longest horizon, 20 trading days) before another
    trade can be recorded, so no two trades share a forward-return window.
    n_triggers is therefore a count of INDEPENDENT trades; n_raw_signal_days
    (reported alongside) shows how many raw signal-days that was collapsed
    from, so you can see how much a ticker's signal tends to "stay on".
  - Sample sizes can still be small even after de-duplication. Winrates on
    <10 independent trades are not statistically meaningful -- look at
    n_triggers before trusting a winrate.
  - This backtests the SIGNAL only, not a trading strategy: no position
    sizing, no stop-loss, no transaction costs/slippage. A positive average
    forward return does not mean a strategy built on this signal would be
    profitable after costs.
  - Survivorship / selection bias: tickers in tickers.txt were picked by
    hand (partly because they already look interesting), not sampled
    neutrally, so results here may not generalize to other stocks.
  - Prices are unadjusted (auto_adjust=False, matching reversal_checker.py)
    so large splits/dividends could distort forward returns around their
    ex-dates for a given ticker.

Added 2026-12-21 (phase 2):
  - entry at the NEXT day's open (the signal is known only after the close),
    round-trip cost COST_PCT subtracted in the "net" column
  - every trade is also measured against SPY over the same days ("excess")
  - a random-entry baseline (same stocks, same regime filter) to beat
  - calibration / test split at SPLIT_DATE
  - third variant IMPROVED_RS: IMPROVED + RS rating >= 70 on the signal day
  - a day without a valid market-regime value never triggers (fail closed)

Usage: python backtest.py
Writes: reports/backtest_results.md, reports/backtest_results.json
"""

import os
import json
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import yfinance as yf

from reversal_checker import rsi, macd, pivots  # reuse the exact same indicator math

TICKERS_FILE = "tickers.txt"
HISTORY_PERIOD = "6y"           # ~1y warmup + calibration years + 2025-26 test period
HORIZONS = [5, 10, 20]          # forward-return windows, in trading days
PIVOT_L, PIVOT_R = 3, 3
WARMUP = 260                    # skip first ~1y so all indicators are valid


def load_tickers():
    if os.path.exists(TICKERS_FILE):
        syms = []
        for line in open(TICKERS_FILE, encoding="utf-8"):
            line = line.split("#")[0].strip().upper()
            if line:
                syms.append(line)
        if syms:
            return syms
    return ["ORCL"]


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


def evaluate_day(sub, params):
    """Replicates the reversal checklist using ONLY sub (data up to and
    including 'today'). Returns True/False for BUY_TRIGGER."""
    if len(sub) < 60:
        return False

    close, high, low, vol, op = sub["Close"], sub["High"], sub["Low"], sub["Volume"], sub["Open"]
    last_close = float(close.iloc[-1])

    ma10, ma20 = close.rolling(10).mean(), close.rolling(20).mean()
    rsi_s = rsi(close)
    macd_line, sig_line, hist = macd(close)
    rvol = vol / vol.rolling(20).mean()

    plows = pivots(low.values, PIVOT_L, PIVOT_R, "low")
    phighs = pivots(high.values, PIVOT_L, PIVOT_R, "high")

    checks = {}

    # 1) Price structure (mandatory)
    higher_low = broke_high = False
    if len(plows) >= 2:
        higher_low = low.iloc[plows[-1]] > low.iloc[plows[-2]]
    if phighs:
        last_swing_high = float(high.iloc[phighs[-1]])
        broke_high = last_close > last_swing_high
    checks["1_price_structure"] = bool(higher_low and broke_high)

    # 2) Moving averages
    above_short = last_close > ma10.iloc[-1] and last_close > ma20.iloc[-1]
    ma10_rising = len(ma10) >= 3 and ma10.iloc[-1] > ma10.iloc[-3]
    checks["2_moving_averages"] = bool(above_short and ma10_rising)

    # 3) MACD
    hist_rising = len(hist) >= 3 and hist.iloc[-1] > hist.iloc[-2] > hist.iloc[-3]
    macd_above = macd_line.iloc[-1] > sig_line.iloc[-1]
    checks["3_macd"] = bool(macd_above and hist_rising)

    # 4) RSI (+ bullish divergence), threshold is tunable per variant
    bull_div = False
    if len(plows) >= 2:
        p1, p2 = plows[-2], plows[-1]
        bull_div = (low.iloc[p2] < low.iloc[p1]) and (rsi_s.iloc[p2] > rsi_s.iloc[p1])
    rsi_now = float(rsi_s.iloc[-1])
    rsi_rising = len(rsi_s) >= 2 and rsi_s.iloc[-1] > rsi_s.iloc[-2]
    checks["4_rsi"] = bool(rsi_now > params["rsi_threshold"] or (bull_div and rsi_rising))

    # 5) Volume / RVOL (mandatory), soft-floor is tunable per variant
    rvol_today = float(rvol.iloc[-1]) if not np.isnan(rvol.iloc[-1]) else 0.0
    # "Up day" = closed above the previous close. A green candle (close > open)
    # after a gap down is still a down day, so it must not count as one.
    prev_close = float(close.iloc[-2]) if len(close) >= 2 else float(op.iloc[-1])
    latest_up = last_close > prev_close
    latest_up_or_flat = last_close >= prev_close
    chg = sub["Close"].diff()
    recent = sub.tail(10)
    rchg = chg.tail(10)
    up_vol = recent.loc[rchg >= 0, "Volume"].mean()
    down_vol = recent.loc[rchg < 0, "Volume"].mean()
    up_gt_down = np.nan_to_num(up_vol) > np.nan_to_num(down_vol)
    checks["5_volume"] = bool(
        (latest_up and rvol_today > params["rvol_threshold"])
        or (latest_up_or_flat and up_gt_down and rvol_today > params["rvol_soft_floor"])
    )

    # 6) Volume Profile POC, window is tunable per variant (None = full sub)
    window = params["poc_window"]
    poc_close = close.tail(window) if window else close
    poc_vol = vol.tail(window) if window else vol
    poc = volume_profile_poc(poc_close, poc_vol)
    checks["6_volume_profile"] = bool(last_close > poc)

    n_conf = sum(checks.values())
    mandatory = checks["1_price_structure"] and checks["5_volume"]
    return n_conf >= params["min_signals"] and mandatory


COST_PCT = 0.2                  # round-trip cost + slippage, in % of the position
SPLIT_DATE = pd.Timestamp("2025-01-01")   # calibration period < SPLIT_DATE <= test period
RS_MIN = 70


def forward_return(df, i, horizon):
    """Return in % from the NEXT day's open (the signal is only known after
    today's close) to the close `horizon` trading days after the signal."""
    if i + horizon >= len(df):
        return None
    p0 = float(df["Open"].iloc[i + 1])
    p1 = float(df["Close"].iloc[i + horizon])
    if p0 <= 0:
        return None
    return (p1 / p0 - 1) * 100


def spy_forward(spy, date_entry, date_exit):
    """SPY return in % over the same calendar window (entry open -> exit close)."""
    try:
        p0 = float(spy["Open"].loc[date_entry])
        p1 = float(spy["Close"].loc[date_exit])
        return (p1 / p0 - 1) * 100
    except Exception:
        return None


def trade_row(df, spy, i):
    row = {"date": str(df.index[i].date()), "close": float(df["Close"].iloc[i])}
    for h in HORIZONS:
        fwd = forward_return(df, i, h)
        row[f"fwd_{h}d_%"] = fwd
        if fwd is None or spy is None:
            row[f"excess_{h}d_%"] = None
            continue
        s = spy_forward(spy, df.index[i + 1], df.index[i + h])
        row[f"excess_{h}d_%"] = None if s is None else fwd - s
    return row


def run_variant(df, regime_by_date, params, spy=None, rs_by_date=None, cooldown_days=None):
    """Walk forward and record BUY_TRIGGER days.

    IMPORTANT: a signal that stays True for several consecutive days (very
    common -- the same reversal move keeps re-qualifying) is NOT several
    independent trades. After a trigger fires, a cooldown of `cooldown_days`
    (default: the longest horizon) blocks new trades, so no two recorded
    trades have overlapping forward-return windows.

    Regime: a day with NO valid regime value (e.g. SPY data missing) never
    triggers - the same "fail closed" rule the live checker uses.
    RS: with params["min_rs"], a trigger needs RS >= min_rs on that day.
    """
    if cooldown_days is None:
        cooldown_days = max(HORIZONS)
    triggers = []
    raw_signal_days = 0
    next_eligible_i = WARMUP
    for i in range(WARMUP, len(df) - 1):
        date = df.index[i]
        if params.get("require_market_regime"):
            if not bool(regime_by_date.get(date, False)):
                continue
        if params.get("min_rs"):
            rs = None if rs_by_date is None else rs_by_date.get(date)
            if rs is None or pd.isna(rs) or rs < params["min_rs"]:
                continue
        sub = df.iloc[:i + 1]
        if evaluate_day(sub, params):
            raw_signal_days += 1
            if i < next_eligible_i:
                continue  # still in cooldown from a previous independent trade
            triggers.append(trade_row(df, spy, i))
            next_eligible_i = i + cooldown_days + 1
    return triggers, raw_signal_days


def baseline_rows(df, regime_by_date, spy, params):
    """'Random entry' baseline: EVERY eligible day of the same stock, under the
    same regime filter, treated as an entry. Its average is what buying on
    a random day would have earned - a signal is only useful if it beats this."""
    rows = []
    step = 5      # every 5th day is enough and keeps it fast
    for i in range(WARMUP, len(df) - 1, step):
        date = df.index[i]
        if params.get("require_market_regime") and not bool(regime_by_date.get(date, False)):
            continue
        rows.append(trade_row(df, spy, i))
    return rows


BASELINE_PARAMS = {
    "min_signals": 4,
    "rsi_threshold": 50,
    "rvol_threshold": 1.5,
    "rvol_soft_floor": 0.0,   # original had no floor on the up>down-volume OR branch
    "poc_window": None,       # None = full available history (original behavior)
    "require_market_regime": False,
}

IMPROVED_PARAMS = {
    "min_signals": 4,
    "rsi_threshold": 55,
    "rvol_threshold": 1.5,
    "rvol_soft_floor": 1.1,   # up>down volume only counts with some above-average activity
    "poc_window": 120,        # recent volume profile, not a stale full-history level
    "require_market_regime": True,
}

# IMPROVED + only stocks that are already relative-strength leaders.
# Tests the main idea from the Dec 2026 review: "buy strength, not weakness".
IMPROVED_RS_PARAMS = dict(IMPROVED_PARAMS, min_rs=RS_MIN)

VARIANTS = (("BASELINE", BASELINE_PARAMS), ("IMPROVED", IMPROVED_PARAMS),
            ("IMPROVED_RS", IMPROVED_RS_PARAMS))


def _r(x, n=2):
    return None if x is None else round(float(x), n)


def pooled_stats(triggers):
    if not triggers:
        return {"n_triggers": 0}
    out = {"n_triggers": len(triggers)}
    for h in HORIZONS:
        vals = [t[f"fwd_{h}d_%"] for t in triggers if t[f"fwd_{h}d_%"] is not None]
        exc = [t[f"excess_{h}d_%"] for t in triggers if t.get(f"excess_{h}d_%") is not None]
        if vals:
            out[f"avg_fwd_{h}d_%"] = _r(np.mean(vals))
            out[f"median_fwd_{h}d_%"] = _r(np.median(vals))
            out[f"winrate_{h}d_%"] = _r(100 * np.mean([v > 0 for v in vals]), 1)
            out[f"avg_net_{h}d_%"] = _r(np.mean(vals) - COST_PCT)
        else:
            out[f"avg_fwd_{h}d_%"] = out[f"median_fwd_{h}d_%"] = out[f"winrate_{h}d_%"] = None
            out[f"avg_net_{h}d_%"] = None
        if exc:
            out[f"avg_excess_{h}d_%"] = _r(np.mean(exc))
            out[f"median_excess_{h}d_%"] = _r(np.median(exc))
            out[f"beat_spy_{h}d_%"] = _r(100 * np.mean([v > 0 for v in exc]), 1)
        else:
            out[f"avg_excess_{h}d_%"] = out[f"median_excess_{h}d_%"] = out[f"beat_spy_{h}d_%"] = None
    return out


def split_periods(rows):
    cal = [t for t in rows if pd.Timestamp(t["date"]) < SPLIT_DATE]
    test = [t for t in rows if pd.Timestamp(t["date"]) >= SPLIT_DATE]
    return cal, test


def load_rs_history(tickers):
    """RS rating per date for every ticker, relative to S&P 500 + Nasdaq-100.
    Returns DataFrame (dates x tickers) or None if the universe can't be fetched."""
    try:
        import market_data as md
        universe = md.get_universe()
        hist = md.bulk_history(universe + list(tickers), period="6y")
        uni = [t for t in universe if t in hist["Close"].columns]
        return md.rs_rating(hist["Close"], universe=uni)
    except Exception as e:
        print(f"WARNING: RS history unavailable ({e}); IMPROVED_RS variant will have no trades.")
        return None


def pct(v):
    return "-" if v is None else f"{v}%"


def he_summary(agg, base, split):
    """Hebrew summary table at the top of the report (20-day horizon)."""
    h = 20
    names = {"BASELINE": "בסיס", "IMPROVED": "משופרת (בשימוש)", "IMPROVED_RS": "משופרת + RS 70 ומעלה",
             "RANDOM": "כניסה אקראית (דגימה כל 5 ימי מסחר)"}

    def line(label, st):
        if not st or not st.get("n_triggers"):
            return f"| {names[label]} | 0 | - | - | - | - |"
        return (f"| {names[label]} | {st['n_triggers']} | {pct(st.get(f'winrate_{h}d_%'))} | "
                f"{pct(st.get(f'avg_net_{h}d_%'))} | {pct(st.get(f'avg_excess_{h}d_%'))} | "
                f"{pct(st.get(f'beat_spy_{h}d_%'))} |")

    out = ["# סיכום: בדיקה היסטורית של בודק ההיפוך\n",
           f"אופק: {h} ימי מסחר. כניסה בפתיחה של היום שאחרי האות. עלות {COST_PCT}% לעסקה. "
           f"\"עודף\" = התשואה פחות SPY באותם ימים.\n",
           "| גרסה | עסקאות | הצלחה | תשואה נטו ממוצעת | עודף על SPY | הכתה את SPY |",
           "|---|---|---|---|---|---|"]
    for label, _ in VARIANTS:
        out.append(line(label, agg.get(label)))
    out.append(line("RANDOM", base))
    out.append(f"\n## הפרדה בזמן: כיול (עד {SPLIT_DATE:%d.%m.%Y}) מול מבחן (מ-{SPLIT_DATE:%d.%m.%Y})\n")
    out.append("| גרסה | עסקאות בכיול | עודף בכיול | עסקאות במבחן | עודף במבחן | הכתה את SPY במבחן |")
    out.append("|---|---|---|---|---|---|")
    for label, _ in VARIANTS + (("RANDOM", None),):
        c, t = split.get(label, ({}, {}))
        out.append(f"| {names[label]} | {c.get('n_triggers', 0)} | {pct(c.get(f'avg_excess_{h}d_%'))} | "
                   f"{t.get('n_triggers', 0)} | {pct(t.get(f'avg_excess_{h}d_%'))} | "
                   f"{pct(t.get(f'beat_spy_{h}d_%'))} |")
    out.append("\n**איך לקרוא:** גרסה שווה משהו רק אם העודף שלה על SPY חיובי, גבוה מזה של הכניסה האקראית, "
               "ונשאר חיובי גם בתקופת המבחן. הפרמטרים כוילו על נתונים שכוללים את 2025, ולכן גם תקופת "
               "המבחן לא נקייה לגמרי. מכאן ואילך לא לכוונן פרמטרים לפי תקופת המבחן. "
               "רשימת המניות נבחרה ידנית והיקום של דירוג RS הוא מרכיבי המדדים של היום, "
               "ושני אלה מייפים את התוצאות. פחות מ-30 עסקאות = לא מובהק.\n")
    return out


def main():
    tickers = load_tickers()

    try:
        spy = yf.Ticker("SPY").history(period="6y", auto_adjust=False).dropna()
        spy.index = spy.index.tz_localize(None) if spy.index.tz is not None else spy.index
        spy_regime_series = (spy["Close"] > spy["Close"].rolling(200).mean())
        spy_regime_series[spy["Close"].rolling(200).mean().isna()] = False
    except Exception as e:
        print(f"WARNING: could not fetch SPY ({e}); regime-filtered variants and "
              f"excess returns will be empty (fail closed).")
        spy, spy_regime_series = None, pd.Series(dtype=bool)

    rs_hist = load_rs_history(tickers)
    if rs_hist is not None:
        rs_hist.index = pd.to_datetime(rs_hist.index)
        rs_hist.index = rs_hist.index.tz_localize(None) if rs_hist.index.tz is not None else rs_hist.index

    detail_lines = ["\n# Detail (English)\n"]
    detail_lines.append(
        f"Generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC. "
        f"History: {HISTORY_PERIOD}, warmup {WARMUP}d, horizons {HORIZONS}d. "
        f"Entry = next day's open, cost {COST_PCT}%, excess = vs SPY same window.\n"
    )

    pooled_by_variant = {label: [] for label, _ in VARIANTS}
    random_rows = []
    per_ticker_json = []

    for ticker in tickers:
        try:
            df = yf.Ticker(ticker).history(period=HISTORY_PERIOD, auto_adjust=False).dropna()
            df.index = df.index.tz_localize(None) if df.index.tz is not None else df.index
        except Exception as e:
            detail_lines.append(f"\n## {ticker}\nSKIPPED — data fetch failed: {e}\n")
            continue
        if len(df) < WARMUP + 30:
            detail_lines.append(f"\n## {ticker}\nSKIPPED — not enough history ({len(df)} rows)\n")
            continue

        regime_by_date = (spy_regime_series.reindex(df.index).ffill().fillna(False)
                          if len(spy_regime_series) else pd.Series(False, index=df.index))
        rs_by_date = (rs_hist[ticker].reindex(df.index).ffill()
                      if rs_hist is not None and ticker in rs_hist.columns else None)

        random_rows += baseline_rows(df, regime_by_date, spy, IMPROVED_PARAMS)

        detail_lines.append(f"\n## {ticker}")
        for label, params in VARIANTS:
            triggers, raw_days = run_variant(df, regime_by_date, params, spy=spy, rs_by_date=rs_by_date)
            for t in triggers:
                t["ticker"] = ticker
            pooled_by_variant[label] += triggers
            stats = pooled_stats(triggers)
            stats["n_raw_signal_days"] = raw_days
            per_ticker_json.append({"ticker": ticker, "variant": label, **stats})
            if stats["n_triggers"] == 0:
                detail_lines.append(f"  {label}: 0 independent trades ({raw_days} raw signal-days)")
                continue
            parts = [f"{label}: {stats['n_triggers']} trades (from {raw_days} raw signal-days)"]
            for h in HORIZONS:
                parts.append(f"{h}d avg={stats[f'avg_fwd_{h}d_%']}% win={stats[f'winrate_{h}d_%']}% "
                             f"excess={stats[f'avg_excess_{h}d_%']}%")
            detail_lines.append(" | ".join(parts))

    aggregate_json, split_json = {}, {}
    for label, _ in VARIANTS:
        aggregate_json[label] = pooled_stats(pooled_by_variant[label])
        cal, test = split_periods(pooled_by_variant[label])
        split_json[label] = (pooled_stats(cal), pooled_stats(test))
    random_stats = pooled_stats(random_rows)
    rc_, rt_ = split_periods(random_rows)
    split_json["RANDOM"] = (pooled_stats(rc_), pooled_stats(rt_))

    lines = he_summary(aggregate_json, random_stats, split_json) + detail_lines

    os.makedirs("reports", exist_ok=True)
    text = "\n".join(lines)
    with open("reports/backtest_results.md", "w", encoding="utf-8") as f:
        f.write(text)
    with open("reports/backtest_results.json", "w", encoding="utf-8") as f:
        json.dump({"per_ticker": per_ticker_json, "aggregate": aggregate_json,
                   "random_baseline": random_stats,
                   "split": {k: {"calibration": v[0], "test": v[1]} for k, v in split_json.items()},
                   "split_date": str(SPLIT_DATE.date()), "cost_pct": COST_PCT,
                   "trades": {k: v for k, v in pooled_by_variant.items()},
                   "baseline_params": BASELINE_PARAMS, "improved_params": IMPROVED_PARAMS,
                   "improved_rs_params": IMPROVED_RS_PARAMS},
                  f, indent=1, default=str)
    print(text)


if __name__ == "__main__":
    main()
