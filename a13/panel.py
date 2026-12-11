"""Events (13D / 13G originals), day-0 alignment and market-adjusted returns around each event."""
import os, duckdb, numpy as np, pandas as pd

RAW = os.environ.get("A13_RAW", "data/raw/")
PRE, POST = 21, 60
FORMS = {"13D": ("SC 13D", "SCHEDULE 13D"), "13G": ("SC 13G", "SCHEDULE 13G")}


def events(raw=RAW, start="2001-01-01", end="2026-08-31"):
    con = duckdb.connect(); out = []
    for k, forms in FORMS.items():
        f = ",".join(f"'{x}'" for x in forms)
        e = con.execute(f"""select symbol, cik, accession_number acc, filing_date fd, acceptance_date_time acc_t
                            from '{raw}stock_sec_filing.parquet' where form_type in ({f}) and filing_date between '{start}' and '{end}'""").df()
        e = e[e.acc.str[:10] != e.cik.str.zfill(10)]                        # company filing about another company
        e["kind"] = k; out.append(e)
    e = pd.concat(out, ignore_index=True)
    t = pd.to_datetime(e.acc_t, utc=True, errors="coerce").dt.tz_convert("America/New_York")
    e["fd"] = pd.to_datetime(e.fd)
    e["after"] = (t.dt.date == e.fd.dt.date) & ((t.dt.hour * 60 + t.dt.minute) >= 16 * 60)
    return e[["symbol", "kind", "fd", "after"]].drop_duplicates()


def first_per_year(e):
    keep = []
    for (s, k), g in e.sort_values("fd").groupby(["symbol", "kind"]):
        last = None
        for _, r in g.iterrows():
            if last is None or (r.fd - last).days > 365:
                keep.append(r); last = r.fd
    return pd.DataFrame(keep).reset_index(drop=True)


def prices(symbols, raw=RAW):
    con = duckdb.connect(); con.register("s", pd.DataFrame({"symbol": sorted(set(symbols) | {"SPY"})}))
    px = con.execute(f"""select p.symbol, cast(report_date as date) dt, cast(close as double) c from '{raw}stock_prices.parquet' p join s using(symbol)
                         where report_date >= '2000-06-01' and close > 0""").df()
    dv = con.execute(f"""select d.symbol, cast(report_date as date) dt, sum(cast(amount as double)) dv from '{raw}stock_dividend_events.parquet' d
                         join s using(symbol) group by 1, 2""").df()
    px = px.merge(dv, on=["symbol", "dt"], how="left").fillna({"dv": 0.0})
    px["dt"] = pd.to_datetime(px.dt)
    return px


def car_matrix(ev, px):
    """Return (ev with day0 and price filter, AR matrix events x days -PRE..+POST)."""
    spy = px[px.symbol == "SPY"].set_index("dt").sort_index()
    cal = spy.index
    rspy = ((spy.c + spy.dv) / spy.c.shift(1) - 1).values
    pos = {d: i for i, d in enumerate(cal)}
    rows, keep = [], []
    by = {k: v for k, v in ev.groupby("symbol")}
    for sym, g in px[px.symbol != "SPY"].groupby("symbol"):
        if sym not in by: continue
        g = g.set_index("dt").sort_index().reindex(cal)
        c = g.c.values; r = (c + g.dv.fillna(0).values) / np.r_[np.nan, c[:-1]] - 1
        r[np.abs(r) > 2] = np.nan                                     # bad prints
        ar = r - rspy
        for i, e in by[sym].iterrows():
            j = cal.searchsorted(e.fd)                                  # first trading day on/after filing date
            if j < len(cal) and e.after and cal[j] == e.fd: j += 1
            if j - PRE < 1 or j + POST >= len(cal): continue
            if not (c[j - PRE] >= 1) or np.isnan(ar[j - PRE + 1:j + POST + 1]).any(): continue
            rows.append(ar[j - PRE + 1:j + POST + 1]); keep.append((i, cal[j]))
    idx, d0 = zip(*keep)
    out = ev.loc[list(idx)].copy(); out["day0"] = list(d0)
    return out.reset_index(drop=True), np.vstack(rows)                 # columns = days -20 .. +60
