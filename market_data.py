"""
market_data.py
--------------
Shared data helpers for the scanners (added 2026-12-21, phase 2):

  * get_universe()        - S&P 500 + Nasdaq-100 tickers (Wikipedia)
  * bulk_history()        - daily OHLCV for many tickers in a few batched
                            yf.download calls (instead of one request per ticker)
  * rs_score()/rs_rating() - IBD-style Relative Strength rating 1..99
  * market_gate()         - one market-state verdict for all scanners:
                            open / caution / closed

IBD's exact RS formula is not public. The common approximation is used:
  score = 0.4 * return_3m + 0.2 * return_6m + 0.2 * return_9m + 0.2 * return_12m
and the rating is the percentile of that score inside the universe (1..99).
A rating of 70+ means the stock beat ~70% of the universe over the past year,
with extra weight on the last 3 months.

Survivorship note: the universe is TODAY's index members. In backtests this
flatters results (delisted losers are missing) - read backtests with that in mind.
"""

import time
from datetime import datetime
from io import StringIO
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests
import yfinance as yf

WIKI_HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                              "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
WIKI_SOURCES = [
    ("https://en.wikipedia.org/wiki/List_of_S%26P_500_companies", "Symbol"),
    ("https://en.wikipedia.org/wiki/Nasdaq-100", "Ticker"),
]

# trading-day lookbacks for the RS score
RS_WEIGHTS = {63: 0.4, 126: 0.2, 189: 0.2, 252: 0.2}
RS_MIN = 70               # "leader" threshold used in the reports


# ---------------------------------------------------------------- universe
def get_universe(min_size=400):
    tickers = []
    for url, col in WIKI_SOURCES:
        try:
            html = requests.get(url, headers=WIKI_HEADERS, timeout=30).text
            for t in pd.read_html(StringIO(html)):
                if col in t.columns:
                    tickers += t[col].dropna().astype(str).tolist()
                    break
        except Exception as e:
            print(f"[universe] {url} failed: {e}")
    tickers = sorted({t.strip().upper().replace(".", "-") for t in tickers if t.strip()})
    if len(tickers) < min_size:
        raise RuntimeError(f"universe too small ({len(tickers)}) - Wikipedia fetch failed")
    return tickers


# ----------------------------------------------------------- price history
def bulk_history(tickers, period="2y", chunk=100, pause=1.0, max_fail_ratio=0.2):
    """Returns dict field -> DataFrame (index=date, columns=tickers) for
    Open/High/Low/Close/Volume. Unadjusted prices (matches reversal_checker).
    Raises if too many tickers come back empty (data source blocked)."""
    tickers = list(dict.fromkeys(tickers))
    frames = {f: [] for f in ("Open", "High", "Low", "Close", "Volume")}
    for i in range(0, len(tickers), chunk):
        part = tickers[i:i + chunk]
        df = None
        for attempt in (1, 2):
            try:
                df = yf.download(part, period=period, interval="1d", group_by="column",
                                 auto_adjust=False, progress=False, threads=True)
                if df is not None and not df.empty:
                    break
            except Exception as e:
                print(f"[history] chunk {i // chunk + 1} attempt {attempt} failed: {e}")
            time.sleep(pause * 3)
        if df is None or df.empty:
            continue
        for f in frames:
            if f not in df.columns.get_level_values(0):
                continue
            sub = df[f]
            if isinstance(sub, pd.Series):          # single ticker
                sub = sub.to_frame(part[0])
            frames[f].append(sub)
        time.sleep(pause)

    out = {}
    for f, parts in frames.items():
        out[f] = (pd.concat(parts, axis=1) if parts else pd.DataFrame())
        out[f] = out[f].loc[:, ~out[f].columns.duplicated()].sort_index()
    close = out["Close"]
    got = [t for t in tickers if t in close.columns and close[t].notna().sum() > 0]
    missing = len(tickers) - len(got)
    print(f"[history] {len(got)}/{len(tickers)} tickers with data")
    if tickers and missing / len(tickers) > max_fail_ratio:
        raise RuntimeError(f"{missing}/{len(tickers)} tickers returned no data - source likely blocked")
    return out


def trim_incomplete_tail(hist, cols, min_coverage=0.8):
    """Drops trailing dates on which fewer than `min_coverage` of `cols` have
    a Close price, so RS and breadth are computed on the last COMPLETE session.

    Why (2026-12-23): hours after the close Yahoo already listed Tuesday's
    date, but with no price for most stocks. Using that row gave an empty RS
    list and 0% of stocks above their moving averages (a false "closed").

    Returns (trimmed_hist, dropped_dates)."""
    close = hist.get("Close")
    cols = [c for c in cols if close is not None and c in close.columns]
    if close is None or close.empty or not cols:
        return hist, []
    coverage = close[cols].notna().mean(axis=1)
    good = coverage[coverage >= min_coverage]
    if good.empty:
        return hist, []
    last_ok = good.index[-1]
    dropped = [str(d.date()) for d in close.index[close.index > last_ok]]
    if not dropped:
        return hist, []
    trimmed = {f: (df.loc[:last_ok] if not df.empty else df) for f, df in hist.items()}
    return trimmed, dropped


# ------------------------------------------------- latest session per stock
ET = ZoneInfo("America/New_York")
_OHLCV = ("Open", "High", "Low", "Close", "Volume")


def _after_close(now):
    return (now.hour, now.minute) >= (16, 5)


def latest_completed_session(index_ticker="SPY"):
    """Date (New York) of the last US session that has already closed.

    Read from SPY's 5-minute bars, which appear during the session, while
    Yahoo's DAILY candle of some stocks can stay missing for hours after the
    close (24.12.2026: 34 of 78 watchlist stocks still showed 22.12 at 04:38
    Israel time). Falls back to SPY's daily bars. None if both fail."""
    now = datetime.now(ET)
    for interval, period in (("5m", "5d"), ("1d", "1mo")):
        try:
            h = yf.Ticker(index_ticker).history(period=period, interval=interval,
                                                auto_adjust=False).dropna(subset=["Close"])
            if h.empty:
                continue
            idx = h.index.tz_convert(ET) if h.index.tz is not None else h.index
            dates = sorted(set(idx.date))
            if dates[-1] == now.date() and not _after_close(now):
                dates = dates[:-1]
            if dates:
                return dates[-1]
        except Exception as e:
            print(f"[session] {index_ticker} {interval} failed: {e}")
    return None


def _as_et_date(x):
    if isinstance(x, (int, float)):
        return datetime.fromtimestamp(int(x), ET).date()
    if hasattr(x, "tz_convert"):
        return x.tz_convert(ET).date()
    if hasattr(x, "date"):
        return x.date()
    return None


def session_bar(symbol, session):
    """One daily candle (dict Open/High/Low/Close/Volume) for `session`, built
    from Yahoo's intraday chart when the daily candle is still missing.
    Close, High, Low and Volume are taken from the chart's official
    regular-session values when they refer to that day; otherwise from the
    5-minute bars (their volume sum can be a little below the official one).
    None when the intraday chart has no bars for that day."""
    t = yf.Ticker(symbol)
    h = t.history(period="5d", interval="5m", auto_adjust=False).dropna(subset=["Close"])
    if h.empty:
        return None
    idx = h.index.tz_convert(ET) if h.index.tz is not None else h.index
    day = h[idx.date == session]
    if day.empty:
        return None
    bar = {"Open": float(day["Open"].iloc[0]), "High": float(day["High"].max()),
           "Low": float(day["Low"].min()), "Close": float(day["Close"].iloc[-1]),
           "Volume": float(day["Volume"].sum())}
    try:
        meta = t.history_metadata or {}
        if meta.get("regularMarketPrice") and _as_et_date(meta.get("regularMarketTime")) == session:
            bar["Close"] = float(meta["regularMarketPrice"])
            if meta.get("regularMarketDayHigh"):
                bar["High"] = max(float(meta["regularMarketDayHigh"]), bar["Close"])
            if meta.get("regularMarketDayLow"):
                bar["Low"] = min(float(meta["regularMarketDayLow"]), bar["Close"])
            if meta.get("regularMarketVolume"):
                bar["Volume"] = float(meta["regularMarketVolume"])
    except Exception as e:
        print(f"[session] {symbol} chart meta unreadable: {e}")
    if any(not np.isfinite(v) for v in bar.values()) or bar["Close"] <= 0:
        return None
    return bar


def ensure_latest_bar(symbol, df, session):
    """Makes sure a daily-bar DataFrame (one ticker, from Ticker.history)
    ends on `session`. Returns (df, status):
      ok      - the daily candle of `session` is there
      filled  - it was missing; added from the intraday chart (session_bar)
      stale   - still missing; df unchanged, its last close is older
      unknown - the session date itself couldn't be determined"""
    if session is None or df is None or df.empty:
        return df, "unknown"
    if df.index[-1].date() >= session:
        return df, "ok"
    try:
        bar = session_bar(symbol, session)
    except Exception as e:
        print(f"[session] {symbol} intraday fetch failed: {e}")
        bar = None
    if not bar:
        return df, "stale"
    ts = pd.Timestamp(session)
    if df.index.tz is not None:
        ts = ts.tz_localize(df.index.tz)
    row = {}
    for c in df.columns:
        if c in bar:
            row[c] = bar[c]
        elif c == "Adj Close":
            row[c] = bar["Close"]
        else:                       # Dividends / Stock Splits / Capital Gains
            row[c] = 0.0
    new = pd.DataFrame([row], index=pd.DatetimeIndex([ts], name=df.index.name))
    return pd.concat([df, new]), "filled"


def missing_on(close, tickers, session):
    """Tickers without a close price on `session` in a wide Close frame."""
    ts = [i for i in close.index if i.date() == session]
    if not ts:
        return [t for t in tickers if t in close.columns]
    row = close.loc[ts[-1]]
    return [t for t in tickers if t in close.columns and pd.isna(row.get(t))]


def fill_session(hist, tickers, session):
    """Adds the `session` candle, from the intraday chart, for every ticker in
    `tickers` that has no close on that day in the wide frames of
    bulk_history(). Returns (hist, filled, still_missing)."""
    filled, still = [], []
    ts = [i for i in hist["Close"].index if i.date() == session]
    if ts:
        key = ts[-1]
    else:
        tz = hist["Close"].index.tz
        key = pd.Timestamp(session).tz_localize(tz) if tz is not None else pd.Timestamp(session)
        for f in _OHLCV:
            if not hist[f].empty:
                hist[f].loc[key] = np.nan
                hist[f] = hist[f].sort_index()
    for t in tickers:
        try:
            bar = session_bar(t, session)
        except Exception as e:
            print(f"[session] {t} intraday fetch failed: {e}")
            bar = None
        if not bar:
            still.append(t)
            continue
        for f in _OHLCV:
            if t in hist[f].columns:
                hist[f].loc[key, t] = bar[f]
        filled.append(t)
    return hist, filled, still


# ------------------------------------------------------------- RS rating
def rs_score(close: pd.DataFrame) -> pd.DataFrame:
    """Weighted multi-horizon return for every date (rows) and ticker (cols).
    NaN until a ticker has 252 days of history."""
    score = None
    for n, w in RS_WEIGHTS.items():
        part = w * (close / close.shift(n) - 1)
        score = part if score is None else score + part
    return score


def rs_rating(close: pd.DataFrame, universe=None) -> pd.DataFrame:
    """RS rating 1..99 for every date and ticker. The percentile is computed
    against `universe` columns only (default: all columns), so watchlist
    tickers outside the index get a rating relative to the index."""
    score = rs_score(close)
    ref = score[universe] if universe is not None else score
    ref_vals = ref.to_numpy()
    out = pd.DataFrame(index=score.index, columns=score.columns, dtype=float)
    for r, (idx, row) in enumerate(score.iterrows()):
        base = ref_vals[r]
        base = np.sort(base[~np.isnan(base)])
        if len(base) < 50:
            continue
        vals = row.to_numpy(dtype=float)
        pct = np.searchsorted(base, vals, side="right") / len(base)
        pct = np.where(np.isnan(vals), np.nan, np.clip(np.round(pct * 99), 1, 99))
        out.iloc[r] = pct
    return out


# ----------------------------------------------------------- market gate
def distribution_days(close: pd.Series, volume: pd.Series, window=25):
    """IBD-style distribution days in the last `window` sessions: close down
    >= 0.2% on higher volume than the previous session."""
    chg = close.pct_change()
    dist = (chg <= -0.002) & (volume > volume.shift(1))
    return int(dist.tail(window).sum())


def market_gate(hist, universe, index_ticker="SPY"):
    """One verdict for all scanners.
       closed  : SPY below MA200 AND fewer than 40% of stocks above MA200
       caution : SPY below MA50, or >= 5 distribution days in 25 sessions,
                 or fewer than 40% of stocks above MA50
       open    : otherwise
    Returns a dict that is also written to reports/market_gate.json."""
    close, vol = hist["Close"], hist["Volume"]
    spy, spy_vol = close[index_ticker].dropna(), vol[index_ticker].dropna()
    if len(spy) < 200:
        return {"state": "unknown", "reason": "not enough SPY history"}
    spy_ma50 = spy.rolling(50).mean().iloc[-1]
    spy_ma200 = spy.rolling(200).mean().iloc[-1]
    uni = close[[t for t in universe if t in close.columns]]
    last = uni.iloc[-1]
    pct50 = float((last > uni.rolling(50).mean().iloc[-1]).mean() * 100)
    pct200 = float((last > uni.rolling(200).mean().iloc[-1]).mean() * 100)
    ddays = distribution_days(spy, spy_vol)

    above200 = bool(spy.iloc[-1] > spy_ma200)
    above50 = bool(spy.iloc[-1] > spy_ma50)
    reasons = []
    if not above200 and pct200 < 40:
        state = "closed"
        reasons.append("SPY מתחת ל-MA200 ופחות מ-40% מהמניות מעל MA200")
    else:
        state = "open"
        if not above50:
            reasons.append("SPY מתחת ל-MA50")
        if ddays >= 5:
            reasons.append(f"{ddays} ימי הפצה ב-25 הימים האחרונים")
        if pct50 < 40:
            reasons.append(f"רק {pct50:.0f}% מהמניות מעל MA50")
        if not above200:
            reasons.append("SPY מתחת ל-MA200")
        if reasons:
            state = "caution"
    return {
        "date": str(spy.index[-1].date()),
        "state": state,
        "reasons": reasons,
        "spy_close": round(float(spy.iloc[-1]), 2),
        "spy_above_ma50": above50,
        "spy_above_ma200": above200,
        "pct_above_ma50": round(pct50, 1),
        "pct_above_ma200": round(pct200, 1),
        "distribution_days_25": ddays,
    }


GATE_HE = {"open": "פתוח", "caution": "זהירות", "closed": "סגור", "unknown": "לא ידוע"}
