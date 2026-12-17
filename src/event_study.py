"""
Macro Event Impact Tracker: event study engine.

Measures how U.S. CPI releases, jobs reports (NFP) and FOMC decisions
move equities, volatility, the dollar, gold and Treasury yields on the day
of the release.

Method
- Event calendar: data/macro_events.csv (official BLS and Federal Reserve dates)
- Reaction day: first trading day on or after the event date
- Base day: last trading day before the event date
- 1-day reaction = close on reaction day vs. close on base day
  (% for prices, points for VIX, basis points for yields)
- Each series uses its own trading calendar, so a holiday in one market
  never misaligns another

Run from the repo root:  python src/event_study.py
"""

import os
import pandas as pd
import yfinance as yf

START = "2022-12-01"
END = "2026-01-01"

# Explicit name -> ticker map. Columns are selected BY TICKER, never by
# position, because yf.download returns tickers in alphabetical order.
YAHOO = {
    "SP500": "^GSPC",
    "NASDAQ": "^IXIC",
    "VIX": "^VIX",
    "DXY": "DX-Y.NYB",
    "GOLD": "GLD",
}
FRED = {"UST_2Y": "DGS2", "UST_10Y": "DGS10"}

# How each series' reaction is measured
UNITS = {
    "SP500": "ret_pct", "NASDAQ": "ret_pct", "DXY": "ret_pct", "GOLD": "ret_pct",
    "VIX": "chg_pts", "UST_2Y": "chg_bps", "UST_10Y": "chg_bps",
}


def load_yahoo(start=START, end=END):
    raw = yf.download(list(YAHOO.values()), start=start, end=end,
                      auto_adjust=True, progress=False)["Close"]
    return pd.DataFrame({name: raw[ticker] for name, ticker in YAHOO.items()})


def load_fred(start=START, end=END):
    # Public CSV endpoint: no API key needed
    out = {}
    for name, sid in FRED.items():
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}&cosd={start}&coed={end}"
        s = pd.read_csv(url, index_col=0, parse_dates=True, na_values=".").iloc[:, 0]
        out[name] = s
    return pd.DataFrame(out)


def load_market_data(path="data/market_data.csv", refresh=False):
    if os.path.exists(path) and not refresh:
        return pd.read_csv(path, index_col=0, parse_dates=True)
    df = load_yahoo().join(load_fred(), how="outer")
    df.index.name = "date"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path)
    return df


def load_events(path="data/macro_events.csv"):
    ev = pd.read_csv(path, keep_default_na=False)
    ev["event_date"] = pd.to_datetime(ev["event_date"])
    return ev


def one_day_reaction(series, event_date, unit):
    s = series.dropna()
    after = s[s.index >= event_date]
    before = s[s.index < event_date]
    if after.empty or before.empty:
        return None
    a, b = after.iloc[0], before.iloc[-1]
    if unit == "ret_pct":
        return round((a / b - 1) * 100, 3)
    if unit == "chg_bps":
        return round((a - b) * 100, 1)
    return round(a - b, 2)


def compute_reactions(market, events):
    rows = []
    for _, e in events.iterrows():
        row = {"event_id": e.event_id, "event_type": e.event_type,
               "event_date": e.event_date.date(), "decision": e.decision}
        for col, unit in UNITS.items():
            row[f"{col}_{unit}"] = one_day_reaction(market[col], e.event_date, unit)
        rows.append(row)
    return pd.DataFrame(rows)


def summarize(market, events, reactions):
    """Median absolute event-day move as a multiple of a normal day's move."""
    event_days = set(events["event_date"])
    out = []
    for col, unit in UNITS.items():
        s = market[col].dropna()
        daily = (s.pct_change() * 100) if unit == "ret_pct" else s.diff() * (100 if unit == "chg_bps" else 1)
        normal = daily[~daily.index.isin(event_days)].abs().median()
        for t, g in reactions.groupby("event_type"):
            med = g[f"{col}_{unit}"].abs().median()
            out.append({"asset": col, "event_type": t, "unit": unit,
                        "median_abs_event_move": round(med, 3),
                        "median_abs_normal_move": round(normal, 3),
                        "multiple_of_normal": round(med / normal, 2)})
    return pd.DataFrame(out)


if __name__ == "__main__":
    market = load_market_data(refresh=True)
    events = load_events()
    reactions = compute_reactions(market, events)
    summary = summarize(market, events, reactions)

    os.makedirs("outputs", exist_ok=True)
    reactions.to_csv("outputs/event_reactions_1d.csv", index=False)
    summary.to_csv("outputs/summary_vs_normal_day.csv", index=False)
    print(summary.pivot(index="asset", columns="event_type", values="multiple_of_normal"))
