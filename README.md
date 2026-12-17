## Macro Event Impact Tracker

An event study of how U.S. macro releases move markets. It measures the 1-day reaction of equities, volatility, the dollar, gold and Treasury yields to every **CPI release, jobs report (NFP) and FOMC decision from January 2023 to December 2025**: 94 events in total.

## Results at a Glance

![Event-day moves vs. normal days](charts/event_vs_normal_day.svg)

- **Jobs reports move markets the most.** On NFP days the 2-year yield moves a median **11 bps**, about **2.75x** a normal day (4 bps), and the S&P 500 moves about 2x its normal daily range
- **CPI and FOMC days run about 1.5–1.75x normal** for stocks and the 2-year yield
- **The dollar reacts to the Fed and jobs data (~1.8x) far more than to CPI (1.15x)**, and gold barely reacts to CPI at all (0.87x, below a normal day)

![2-year yield reaction to every event](charts/ust2y_reaction_timeline.svg)

- The biggest single-day market reaction was the **December 18, 2024 FOMC**: a 25 bp cut with hawkish guidance sent the S&P 500 down 2.9% and the VIX up 11.75 points
- The largest 2-year yield moves all came from jobs reports, including **−30 bps on March 10, 2023** and **−28 bps on August 2, 2024**

## Key Questions

- Which macro releases move markets the most, relative to a normal trading day?
- Which assets are most sensitive to each type of release?
- How consistent are the reactions over a full rate cycle (hikes in 2023, holds, then cuts in 2024–25)?

## Data Sources

- **Event dates:** official BLS release archives (CPI, Employment Situation) and the Federal Reserve FOMC calendar. Includes the 2025 shutdown schedule changes (no October 2025 CPI; delayed September and November releases)
- **Prices:** Yahoo Finance via `yfinance` (S&P 500, Nasdaq, VIX, U.S. Dollar Index, GLD)
- **Yields:** FRED public data (DGS2, DGS10), no API key required

## Methodology

1. Build the event calendar (`data/macro_events.csv`), including the FOMC decision for each meeting
2. Pull daily closes and merge them into `data/market_data.csv` (created when you run the script)
3. For each event, compare the close on the release day with the close on the prior trading day. Each series uses its own trading calendar; if a market was closed on the release date (e.g., Good Friday 2023), the next trading day is used
4. Measure reactions in % (prices), points (VIX) and basis points (yields)
5. Compare the **median absolute** event-day move with the median move on all non-event days. Medians keep single shocks from dominating the results

## Outputs

| File | What it contains |
|---|---|
| `outputs/event_reactions_1d.csv` | 1-day reaction of all 7 assets for each of the 94 events |
| `outputs/summary_vs_normal_day.csv` | Median event-day move, normal-day move, and the multiple, by asset and event type |
| `charts/` | Result charts and yield curve charts |

## How to Run

```bash
pip install -r requirements.txt
python src/event_study.py
```

## Caveats

- Daily closes capture the whole day, not just the minutes after a release, so other news on the same day is included
- Some event days overlapped with other shocks: March 10, 2023 (Silicon Valley Bank failure), April 4 and 10, 2025 (tariff sell-off), and June 12, 2024 (CPI and FOMC on the same day)
- 94 events is a modest sample. Results describe 2023–2025 and may not hold in other rate regimes

## Yield Curve Analytics Engine

This repository also includes a yield curve visualization and analytics engine designed to monitor U.S. Treasury term structure dynamics under both real and simulated scenarios.

### Features

- Synthetic yield curve scenarios (normal, flat, inverted, steep)
- Live U.S. Treasury yields pulled from FRED
- Robust handling of weekends and holidays
- Yield curve comparison across time
- 10Y–2Y spread calculation
- Automatic regime classification (Normal / Flat / Inverted)

### Outputs

- Static yield curve charts saved to the `/charts` directory
- Terminal-based analytics summarizing curve slope and regime classification

This component mirrors how macro and rates analysts monitor interest-rate conditions and assess recession risk through yield curve behavior.

## Scope Note

This project is intended for analytical demonstration and portfolio use and is not a trading or investment system.
