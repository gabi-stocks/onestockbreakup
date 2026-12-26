#!/usr/bin/env python3
"""
signal_tracker.py
-----------------
Weekly: measures every logged scanner signal against SPY.

Sources (one CSV per system, same columns):
  reports/signals.csv in this repo                     (reversal checker)
  capitulation-scanner/signals.csv via raw.githubusercontent.com

For each signal: entry = next trading day's open (the signal is known only
after the close). Returns at 5 / 10 / 20 / 60 trading days to that day's
close, and "excess" = the same return minus SPY over the same days.

Writes reports/signal_performance.md + .json. No weekly email.
A single email per signal type is sent once, when that type reaches
MILESTONE_N matured independent signals (remembered in reports/milestones.json).
"""

import json
import os
from io import StringIO

import numpy as np
import pandas as pd
import requests

import market_data as md
from mailer import send_email

REPORT_DIR = "reports"
HORIZONS = [5, 10, 20, 60]
MAIN_H = 20
MILESTONE_N = 30   # matured signals needed before the one-time email
MILESTONE_FILE = os.path.join(REPORT_DIR, "milestones.json")
SOURCES = {
    "reversal": os.path.join(REPORT_DIR, "signals.csv"),
    "capitulation": "https://raw.githubusercontent.com/gabi-stocks/capitulation-scanner/main/signals.csv",
}
SYSTEM_HE = {"reversal": "בודק ההיפוך", "capitulation": "סורק ההתאוששות"}
SETUP_HE = {"trigger": "טריגר", "early": "התראה מוקדמת", "recovery": "התאוששות"}


def load_signals():
    frames = []
    for system, src in SOURCES.items():
        try:
            if src.startswith("http"):
                r = requests.get(src, timeout=30)
                if r.status_code == 404:
                    print(f"{system}: no signal log yet")
                    continue
                r.raise_for_status()
                df = pd.read_csv(StringIO(r.text))
            elif os.path.exists(src):
                df = pd.read_csv(src)
            else:
                print(f"{system}: no signal log yet")
                continue
            df["system"] = df.get("system", system)
            frames.append(df)
            print(f"{system}: {len(df)} signals")
        except Exception as e:
            print(f"WARNING: could not read {system} signals ({e})")
    if not frames:
        return pd.DataFrame()
    out = pd.concat(frames, ignore_index=True)
    out["date"] = pd.to_datetime(out["date"])
    return out.drop_duplicates(subset=["date", "system", "ticker", "setup"])


def measure(sig, hist):
    o, c = hist["Open"], hist["Close"]
    rows = []
    for _, s in sig.iterrows():
        t = s["ticker"]
        row = s.to_dict()
        row["date"] = str(s["date"].date())
        if t not in c.columns:
            row["status"] = "no data"
            rows.append(row)
            continue
        idx = c.index
        after = idx[idx > s["date"]]
        if len(after) == 0:
            row["status"] = "pending"
            rows.append(row)
            continue
        i0 = idx.get_loc(after[0])
        entry, spy_entry = o[t].iloc[i0], o["SPY"].iloc[i0]
        row["entry"] = None if pd.isna(entry) else round(float(entry), 2)
        done = 0
        for h in HORIZONS:
            j = i0 + h - 1
            if j >= len(idx) or pd.isna(entry) or pd.isna(c[t].iloc[j]):
                row[f"ret_{h}"] = row[f"exc_{h}"] = None
                continue
            ret = (c[t].iloc[j] / entry - 1) * 100
            spy = (c["SPY"].iloc[j] / spy_entry - 1) * 100
            row[f"ret_{h}"] = round(float(ret), 2)
            row[f"exc_{h}"] = round(float(ret - spy), 2)
            done += 1
        row["status"] = "done" if done == len(HORIZONS) else "in progress"
        rows.append(row)
    return pd.DataFrame(rows)


COOLDOWN = 20   # trading days: repeat signals on the same move are not independent


def mark_independent(df):
    """The same stock often re-signals on consecutive days during one move.
    Only the first signal per (system, ticker, setup) in each 20-trading-day
    window counts in the statistics (like backtest.py's cooldown); the rest
    are kept in the table but marked as repeats."""
    df = df.sort_values("date").copy()
    df["independent"] = False
    last = {}
    for i, r in df.iterrows():
        key = (r["system"], r["ticker"], r["setup"])
        d = pd.Timestamp(r["date"]).date()
        if key not in last or np.busday_count(last[key], d) > COOLDOWN:
            df.at[i, "independent"] = True
            last[key] = d
    return df


def summarize(df, h=MAIN_H):
    col = f"exc_{h}"
    if "independent" in df:
        df = df[df["independent"]]
    d = df[df[col].notna()] if col in df else df.iloc[0:0]
    if d.empty:
        return {"n": 0}
    return {
        "n": int(len(d)),
        "avg_ret": round(float(d[f"ret_{h}"].mean()), 2),
        "avg_excess": round(float(d[col].mean()), 2),
        "median_excess": round(float(d[col].median()), 2),
        "beat_spy_pct": round(float((d[col] > 0).mean() * 100), 1),
    }


def groups(df):
    out = []
    for (system, setup), g in df.groupby(["system", "setup"]):
        out.append((f"{SYSTEM_HE.get(system, system)} · {SETUP_HE.get(setup, setup)}", summarize(g)))
    if "rs" in df:
        rs = pd.to_numeric(df["rs"], errors="coerce")
        out.append(("כל האותות עם RS 70 ומעלה", summarize(df[rs >= 70])))
        out.append(("כל האותות עם RS מתחת ל-70", summarize(df[rs < 70])))
    if "gate" in df:
        for state, he in (("open", "פתוח"), ("caution", "זהירות"), ("closed", "סגור")):
            sub = df[df["gate"] == state]
            if len(sub):
                out.append((f"מצב שוק {he}", summarize(sub)))
    return out


def fmt(v, suffix="%"):
    return "-" if v is None else f"{v}{suffix}"


def build_reports(df, grp):
    lines = ["# מעקב אותות מול SPY\n",
             f"אופק עיקרי: {MAIN_H} ימי מסחר. כניסה בפתיחה של היום שאחרי האות. "
             "\"עודף\" = תשואת המניה פחות SPY באותם ימים.\n",
             "אות שחוזר על אותה מניה בתוך 20 ימי מסחר נחשב חזרה ולא נספר שוב.\n",
             "| קבוצה | אותות שהבשילו | תשואה ממוצעת | עודף ממוצע | עודף חציוני | הכו את SPY |",
             "|---|---|---|---|---|---|"]
    for name, st in grp:
        if not st.get("n"):
            lines.append(f"| {name} | 0 | - | - | - | - |")
            continue
        lines.append(f"| {name} | {st['n']} | {fmt(st['avg_ret'])} | {fmt(st['avg_excess'])} | "
                     f"{fmt(st['median_excess'])} | {fmt(st['beat_spy_pct'])} |")
    pending = int((df["status"] != "done").sum()) if "status" in df else 0
    lines.append(f"\nאותות שעדיין לא הבשילו לכל האופקים: {pending}. "
                 "פחות מ-30 אותות בקבוצה = לא מובהק, לא לשנות פרמטרים לפי זה.\n")
    lines.append("\n## כל האותות\n")
    cols = ["date", "system", "setup", "ticker", "independent", "rs", "gate"] + \
           [f"exc_{h}" for h in HORIZONS] + ["status"]
    cols = [c for c in cols if c in df.columns]
    t = df[cols].sort_values("date", ascending=False)
    lines.append("| " + " | ".join(cols) + " |")
    lines.append("|" + "---|" * len(cols))
    for _, r in t.iterrows():
        lines.append("| " + " | ".join("" if pd.isna(r[c]) else str(r[c]) for c in cols) + " |")
    return "\n".join(lines)


SETUP_EXPLAIN = {
    "trigger": "טריגר הוא האות המלא של בודק ההיפוך: כל תנאי הקנייה שלו התקיימו.",
    "early": "התראה מוקדמת היא אות מקדים של בודק ההיפוך, לפני שכל תנאי הקנייה התקיימו.",
    "recovery": "אות התאוששות מגיע מסורק ההתאוששות, שמחפש מניות שמתאוששות אחרי ירידה חדה.",
}


def ltr(v):
    return f"<span dir='ltr'>{v:+.1f}%</span>"


def verdict(st):
    """(headline, what to do) for a group's summary."""
    good = [st["avg_excess"] > 0, st["median_excess"] > 0, st["beat_spy_pct"] > 50]
    if all(good):
        return ("עד עכשיו האות הזה עדיף על SPY",
                "אפשר להמשיך להשתמש בו, ולבדוק שוב אחרי עוד אותות.")
    if not any(good):
        return ("עד עכשיו האות הזה חלש מ-SPY",
                "לא לקנות לפיו. כדאי להחליט אם לתקן אותו או לכבות אותו.")
    return ("התוצאה מעורבת",
            "המדדים לא מצביעים לאותו כיוון. לא להסתמך על האות לבדו, ולהמשיך למדוד.")


def milestone_html(name, setup, st, g):
    col = f"exc_{MAIN_H}"
    d = g[g["independent"] & g[col].notna()].sort_values(col)
    head, todo = verdict(st)

    def box(title, body):
        return ("<div style='background:#fff;border:1px solid #ddd;border-radius:10px;"
                "padding:12px;margin-bottom:10px;font-size:16px;line-height:1.7'>"
                f"<div style='font-weight:700;font-size:17px'>{title}</div>{body}</div>")

    def stocks(rows):
        return "<br>".join(f"<b>{r['ticker']}</b> ({pd.Timestamp(r['date']):%d/%m/%Y}): {ltr(r[col])}"
                           for _, r in rows.iterrows())

    return f"""<!DOCTYPE html><html dir="rtl" lang="he"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"></head>
<body style="font-family:Arial,sans-serif;background:#f2f2f2;margin:0;padding:8px;direction:rtl;text-align:right">
<div style="max-width:600px;margin:0 auto">
<div style="font-size:21px;font-weight:700;margin:6px 0 12px">{name}: נאספו {st['n']} אותות</div>
{box(head, todo)}
{box("התוצאה", f"הכו את SPY: <b>{st['beat_spy_pct']}%</b> מהאותות<br>"
     f"הפער הממוצע מול SPY: <b>{ltr(st['avg_excess'])}</b><br>"
     f"הפער החציוני (פחות מושפע ממניה חריגה אחת): <b>{ltr(st['median_excess'])}</b>")}
{box("תזכורת: מה זה המייל הזה?",
     f"{SETUP_EXPLAIN.get(setup, '')} המעקב בודק אם מי שהיה קונה כל מניה שקיבלה את האות היה מרוויח יותר "
     f"מאשר בקניית SPY. לכל אות מניחים קנייה בפתיחה של יום המסחר הבא, ומשווים ל-SPY אחרי {MAIN_H} ימי מסחר. "
     "זה מבחן על הנייר, בלי עמלות ובלי סטופ.<br>"
     f"המייל נשלח פעם אחת בלבד לכל סוג אות, כשנאספו {MILESTONE_N} אותות. זה מדגם שאפשר להתחיל להתייחס אליו, לא הוכחה.")}
{box("החזקות ביותר מול SPY", stocks(d.tail(3).iloc[::-1]))}
{box("החלשות ביותר מול SPY", stocks(d.head(3)))}
<div style="color:#777;font-size:13px;line-height:1.6">הפירוט המלא: reports/signal_performance.md במאגר onestockbreakup</div>
</div></body></html>"""


def send_milestones(df):
    """One email per (system, setup), the first time it has MILESTONE_N
    matured signals. Returns False if an email was due but failed; it is
    then not recorded, so next week's run tries again."""
    sent = {}
    if os.path.exists(MILESTONE_FILE):
        with open(MILESTONE_FILE, encoding="utf-8") as f:
            sent = json.load(f)
    ok = True
    for (system, setup), g in df.groupby(["system", "setup"]):
        key, st = f"{system}/{setup}", summarize(g)
        if key in sent or st["n"] < MILESTONE_N:
            continue
        # mailer.py reports success when the secrets are missing; do not count that
        if not (os.environ.get("GMAIL_USER") and os.environ.get("GMAIL_APP_PASSWORD")):
            print(f"{key}: milestone reached but mail secrets are missing")
            ok = False
            continue
        name = f"{SYSTEM_HE.get(system, system)} · {SETUP_HE.get(setup, setup)}"
        if send_email(f"סיכום אמינות: {name} ({st['n']} אותות)", "ראה גרסת HTML",
                      html_body=milestone_html(name, setup, st, g)):
            sent[key] = {"date": str(pd.Timestamp.now().date()), **st}
            with open(MILESTONE_FILE, "w", encoding="utf-8") as f:
                json.dump(sent, f, ensure_ascii=False, indent=1)
        else:
            ok = False
    return ok


def main():
    sig = load_signals()
    os.makedirs(REPORT_DIR, exist_ok=True)
    if sig.empty:
        print("No signals logged yet - nothing to measure.")
        return
    period = "2y" if (pd.Timestamp.now() - sig["date"].min()).days < 600 else "5y"
    hist = md.bulk_history(sorted(set(sig["ticker"])) + ["SPY"], period=period, max_fail_ratio=0.5)
    for f in hist:
        hist[f].index = pd.to_datetime(hist[f].index).tz_localize(None) \
            if getattr(hist[f].index, "tz", None) is not None else pd.to_datetime(hist[f].index)
    df = mark_independent(measure(sig, hist))
    grp = groups(df)

    with open(os.path.join(REPORT_DIR, "signal_performance.md"), "w", encoding="utf-8") as f:
        f.write(build_reports(df, grp))
    with open(os.path.join(REPORT_DIR, "signal_performance.json"), "w", encoding="utf-8") as f:
        json.dump({"groups": [{"name": n, **s} for n, s in grp],
                   "signals": df.replace({np.nan: None}).to_dict(orient="records")},
                  f, ensure_ascii=False, indent=1, default=str)
    print("\n".join(f"{n}: {s}" for n, s in grp))

    if not send_milestones(df):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
