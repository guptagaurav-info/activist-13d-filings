# Do activist stakes still move stocks? 13D filings and US stock returns, 2001–2026

An investor who buys more than 5% of a US company with an intent to influence it must file a Schedule 13D; a passive holder files the shorter 13G. Brav, Jiang, Partnoy and Thomas (2008) found that targets of hedge fund activism earned abnormal returns of about 7% around the filing. This project tests, on 8,746 13D filings and 38,748 13G filings from January 2001 to August 2026, whether a 13D still moves the stock, whether someone who reads the filing the next day still earns anything, and whether the effect is specific to 13D. The design and pass marks were committed before any result (`PREREGISTRATION.md`, first commit).

## Results

- **The filing still moves the stock.** Over days −1 to +1 the average 13D target beat SPY by 1.1% (t = 11.5 on monthly means), against 0.2% for 13G filings: a gap of 0.9 points (t = 7.3). It held in both halves: 1.0% in 2001–2013 and 1.2% in 2014–2026.
- **Much of the move comes before the filing.** From day −20 to day −2 the targets had already beaten SPY by 1.8% on average (t = 7.4): investors cross 5% over days or weeks, and prices rise as they buy.
- **The after-filing drift passed the test but has turned.** Buying at the close the day after the filing and holding 60 trading days beat SPY by 1.9% on the pre-registered measure (monthly means, t = 3.8), so the hypothesis holds. But the average filing earned only 0.4%, and the drift was +5.0% in 2001–2013 against −1.3% in 2014–2026 and −4.6% in 2021–2026 (t = −5.1).
- **The recent negative drift is not about activism.** 13G filings showed the same pattern (+3.6% then −4.4% in 2021–2026). The 13D-minus-13G drift was +1.4 points in 2001–2013 (t = 2.3) and −0.2 points in 2021–2026 (t = −0.2).

Pre-registered hypotheses: **H1** 13D announcement return positive, t > 2: **holds** (t = 11.5). **H2** post-filing drift positive, t > 2: **holds** (t = 3.8), with the reversal above. **H3** 13D above 13G at announcement, t > 2: **holds** (t = 7.3). **H4** positive in both halves: **holds**.

![Average path](reports/figures/path.png)

![By year](reports/figures/by_year.png)

## The commercial case

| Element | What it is |
|---|---|
| Who pays | Event-driven and special-situations funds, equity long/short teams, corporate IR and defence advisers, governance research providers |
| The problem | 13D filings are public within hours, but teams lack a tested read on what a filing means for the price, and how that has changed |
| The product | A 13D/13G event monitor: same-day classification of new stake filings, historical reaction and drift by period, and an alert feed for portfolios and coverage lists |
| Proof | 47,494 filings over 25 years; design fixed in advance; checksum-pinned data |
| Pricing logic | Illustrative: $30–60k a year per team; one avoided post-filing drawdown in a concentrated position covers it |
| Adoption risk | The tradable drift has faded; value is in monitoring and positioning, not a standalone trade |
| KPI | Coverage-list filings flagged within a day; position decisions taken before day +2 |

## Method

1. Data: the defeatbeta mirror's SEC filing index (form type, filing date, acceptance time), daily closes and dividends, checksum-pinned (`make ingest`).
2. Events: original 13D and 13G filings (amendments excluded) listed under a company, filed January 2001 – August 2026, excluding filings made by the company itself; the first per company per 12 months.
3. Day 0 = filing date, or the next trading day if accepted after 4 pm New York time. Returns minus SPY total return from day −20 to +60; at least $1 on day −21 and complete prices.
4. Each event's window return is winsorized at the 1st and 99th percentiles; inference uses calendar-month means of events.

No deviations from the pre-registration. The drift by period and the 13D-minus-13G drift are descriptive, added after the results to explain the H2 result, and are labelled as such in `reports/metrics.json`.

```mermaid
flowchart LR
  A["SEC filing index, prices, dividends (sha256 pinned)"] --> B["Original 13D and 13G filings, 2001–Aug 2026"]
  B --> C["Day 0; next day if after 4 pm ET"]
  C --> D["Returns minus SPY, days −20 to +60"]
  D --> E["Announcement, drift, run-up"]
  E --> F["Monthly means; 13D vs 13G; halves"]
  F --> G["Verdict: four tests fixed in advance"]
```

## Run it

```
pip install -r requirements.txt
make ingest
make run     # about 10 minutes
make test
```

## Limits

- The filing index does not say who filed. A 13D can come from an activist fund, a strategic buyer, a founder or a private-equity holder; the 2008 study hand-classified hedge fund activists, so this is a broader and noisier sample.
- Filings are listed by company; filings where the listed company is the filer, not the target, are removed only when the accession number starts with its own CIK.
- Returns are measured against SPY, not a size- or style-matched benchmark; targets are often small companies, so part of any drift may be the small-cap premium or discount of the period.
- Closing prices; small targets can cost much more than 10 bp to trade.

## Sources

- defeatbeta Yahoo Finance mirror (SEC filing index, prices, dividends): huggingface.co/datasets/defeatbeta/yahoo-finance-data, ODC-BY.
- Brav, A., Jiang, W., Partnoy, F. and Thomas, R. (2008). "Hedge Fund Activism, Corporate Governance, and Firm Performance." *Journal of Finance* 63(4), 1729–1775.

Independent research on public data, not investment advice. Analysis, code, charts and text were produced with AI assistance and reviewed by the author.
