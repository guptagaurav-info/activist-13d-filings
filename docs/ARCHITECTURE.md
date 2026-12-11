# Architecture

```mermaid
flowchart LR
  A["SEC filing index, daily prices, dividends (sha256 pinned)"] --> B["Original 13D and 13G filings, 2001–Aug 2026; first per company per year"]
  B --> C["Day 0 = filing date, next day if after 4 pm ET"]
  C --> D["Daily returns minus SPY, days −20 to +60"]
  D --> E["Announcement −1..+1; drift +2..+60; run-up −20..−2"]
  E --> F["Monthly means, t-stats; 13D vs 13G; two halves"]
  F --> G["Verdict: four tests fixed in advance"]
```

- `a13/ingest.py` downloads and checks the mirror files.
- `a13/panel.py` builds the 13D and 13G events (originals only, first per company per 12 months), aligns day 0 and computes daily returns minus SPY around each event.
- `a13/pipeline.py` runs the pre-registered tests and writes `reports/metrics.json`, `reports/events.csv` and the figures.
