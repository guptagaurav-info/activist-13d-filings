# Pre-registration: do activist stakes still move stocks?

Committed before any result was computed (daily build, 11 Dec 2026).

## Question
When an investor crosses 5% of a US company's shares with an intent to influence it, they must file a Schedule 13D within days. Brav, Jiang, Partnoy and Thomas (2008, *Journal of Finance*) found that targets of hedge fund activism earned abnormal returns of about 7% around the filing, with no reversal afterwards. Passive holders crossing 5% file the shorter Schedule 13G instead. Do 13D filings still move prices in 2001–2026, does an investor who reads the filing the next day still earn anything, and is the effect specific to 13D rather than to any large stake?

## Data (real, public, checksum-pinned)
defeatbeta Yahoo Finance mirror on Hugging Face (ODC-BY): `stock_sec_filing.parquet` (sha256 87c2f008…; SEC EDGAR filing index by company: form type, filing date, acceptance time), `stock_prices.parquet` (ef14bb75…; daily closes, split-adjusted), `stock_dividend_events.parquet` (ce90a534…). Market benchmark: SPY total return.

## Construction
- Events: original Schedule 13D filings (form "SC 13D" or "SCHEDULE 13D", amendments excluded) listed under a company with price data, filed January 2001 – August 2026. Filings whose accession number starts with the company's own CIK (the company itself as filer) are excluded. Only the first 13D per company in any 12-month window is kept. Control events: original Schedule 13G filings built the same way.
- Day 0 is the filing date, or the next trading day if the filing was accepted after 4:00 pm New York time.
- Returns: daily total returns from closes and dividends; market-adjusted return = stock minus SPY. Events need a close of at least $1 on day −21 and complete prices from day −21 to day +60. Each event's cumulative abnormal return is winsorized at the 1st and 99th percentiles of all events.
- Inference: events are grouped by calendar month of day 0, each month's mean is taken, and the t-statistic is computed on the monthly means (this handles clustering of events in time).

## Hypotheses
- H1 (announcement): the mean market-adjusted return over days −1 to +1 around 13D filings is positive with t > 2.
- H2 (tradable drift): buying at the close of day +1 and holding to day +60 earns a positive mean market-adjusted return with t > 2.
- H3 (13D-specific): the 13D announcement return (days −1 to +1) exceeds the 13G announcement return, difference t > 2.
- H4 (stable): the 13D announcement return is positive in both halves, 2001–2013 and 2014–Aug 2026.

## Also reported (descriptive)
The run-up from day −20 to day −2; the average path from day −20 to +60; results by year; the share of 13D filers that are not activist funds cannot be identified from this data and is stated as a limit.

## What would change the conclusion
If H1 fails, 13D filings no longer move prices in this broad sample. If H1 holds and H2 fails, the move is over by the time a reader of the filing can act. Any change after results will be listed in the README as a deviation.
