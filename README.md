# Macro Event Impact Tracker

An event study of how U.S. macro releases move markets. It measures the 1-day reaction of stocks, volatility, the dollar, gold and Treasury yields to **every CPI release, jobs report (NFP) and FOMC decision from 2023 to 2025** (94 events).

![Event-day moves vs. normal days](charts/event_vs_normal_day.svg)

## Results

- **Jobs reports move markets the most.** The 2-year yield moves a median 11 bps on NFP days, about **2.75x** a normal day
- **CPI and FOMC days run about 1.5–1.75x normal** for stocks and the 2-year yield
- **The dollar reacts to the Fed and jobs data (~1.8x) far more than to CPI (1.15x).** Gold barely reacts to CPI at all
- **Biggest single day:** the December 18, 2024 FOMC, when a hawkish cut sent the S&P 500 down 2.9%

![2-year yield reaction to every event](charts/ust2y_reaction_timeline.svg)

## How It Works

- **Event dates:** BLS release archives and the Fed's FOMC calendar
- **Prices:** Yahoo Finance. **Yields:** FRED (no API key needed)
- **Reaction:** the release-day close vs. the prior close
- **Comparison:** the median event-day move vs. the median non-event day, so single shocks don't dominate

## Run It

```bash
pip install -r requirements.txt
python src/event_study.py
```

```
data/macro_events.csv            94 events with FOMC decisions
outputs/event_reactions_1d.csv   reaction of 7 assets to each event
outputs/summary_vs_normal_day.csv
src/                             event study + yield curve visualizer
```

Methodology, caveats and the yield curve engine: [METHODOLOGY.md](METHODOLOGY.md)
