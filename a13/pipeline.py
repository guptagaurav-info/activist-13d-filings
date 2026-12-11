"""Pre-registered 13D event study. Writes reports/metrics.json, reports/events.csv and figures."""
import json, numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from a13.panel import events, first_per_year, prices, car_matrix, PRE

DAYS = np.arange(-PRE + 1, 61)                       # -20 .. +60
HALVES = {"2001-2013": (2001, 2013), "2014-2026": (2014, 2026)}


def window(ar, a, b):
    return ar[:, (DAYS >= a) & (DAYS <= b)].sum(axis=1)


def wins(x, lo, hi):
    return np.clip(x, lo, hi)


def monthly_t(x, d0):
    m = pd.Series(x).groupby(pd.PeriodIndex(d0, freq="M")).mean()
    return {"mean": float(np.mean(x)), "median": float(np.median(x)), "months": int(len(m)), "events": int(len(x)),
            "monthly_mean": float(m.mean()), "t": float(m.mean() / (m.std(ddof=1) / np.sqrt(len(m))))}


def main():
    ev = first_per_year(events())
    ev, ar = car_matrix(ev, prices(ev.symbol))
    W = {"ann": (-1, 1), "runup": (-20, -2), "drift": (2, 60), "total": (-20, 60)}
    cars = {k: window(ar, *v) for k, v in W.items()}
    bounds = {k: np.percentile(v, [1, 99]) for k, v in cars.items()}   # winsorize over all events (13D and 13G)
    for k in cars: cars[k] = wins(cars[k], *bounds[k]); ev[k] = cars[k]
    ev.to_csv("reports/events.csv", index=False)
    res = {"events": ev.kind.value_counts().to_dict(), "first": str(ev.day0.min().date()), "last": str(ev.day0.max().date()),
           "after_close_share": float(ev.after.mean())}
    for kind in ("13D", "13G"):
        m = (ev.kind == kind).values
        res[kind] = {k: monthly_t(cars[k][m], ev.day0[m]) for k in W}
        res[kind]["halves"] = {h: monthly_t(cars["ann"][m & ev.day0.dt.year.between(a, b).values], ev.day0[m & ev.day0.dt.year.between(a, b).values]) for h, (a, b) in HALVES.items()}
        res[kind]["drift_periods"] = {h: monthly_t(cars["drift"][m & ev.day0.dt.year.between(a, b).values], ev.day0[m & ev.day0.dt.year.between(a, b).values])
                                      for h, (a, b) in list(HALVES.items()) + [("2021-2026", (2021, 2026))]}   # descriptive, not pre-registered
        res[kind]["path"] = [float(x) for x in np.cumsum(np.clip(ar[m], -0.5, 0.5).mean(axis=0))]
        res[kind]["by_year"] = {int(y): float(v) for y, v in pd.Series(cars["ann"][m]).groupby(ev.day0[m].dt.year.values).mean().items()}
    # H3: difference of monthly means
    md = pd.Series(cars["ann"][(ev.kind == "13D").values]).groupby(pd.PeriodIndex(ev.day0[ev.kind == "13D"], freq="M")).mean()
    mg = pd.Series(cars["ann"][(ev.kind == "13G").values]).groupby(pd.PeriodIndex(ev.day0[ev.kind == "13G"], freq="M")).mean()
    dd = (md - mg).dropna()
    res["H3_diff"] = {"mean": float(dd.mean()), "t": float(dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd)))), "months": int(len(dd))}
    res["drift_13D_minus_13G"] = {}                      # descriptive, not pre-registered: is the drift specific to 13D?
    for h, (a, b) in [("2001-2026", (2001, 2026))] + list(HALVES.items()) + [("2021-2026", (2021, 2026))]:
        s = ev[ev.day0.dt.year.between(a, b)]
        mm = s.groupby([s.day0.dt.to_period("M"), "kind"]).drift.mean().unstack().dropna(); d = mm["13D"] - mm["13G"]
        res["drift_13D_minus_13G"][h] = {"mean": float(d.mean()), "t": float(d.mean() / (d.std(ddof=1) / np.sqrt(len(d)))), "months": int(len(d))}
    D = res["13D"]
    res["hypotheses"] = {"H1": D["ann"]["monthly_mean"] > 0 and D["ann"]["t"] > 2,
                         "H2": D["drift"]["monthly_mean"] > 0 and D["drift"]["t"] > 2,
                         "H3": res["H3_diff"]["mean"] > 0 and res["H3_diff"]["t"] > 2,
                         "H4": all(D["halves"][h]["monthly_mean"] > 0 for h in HALVES)}
    json.dump(res, open("reports/metrics.json", "w"), indent=1)

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    for k, col, lab in [("13D", "#0b2545", "Schedule 13D (intent to influence)"), ("13G", "#c9a227", "Schedule 13G (passive)")]:
        ax.plot(DAYS, np.array(res[k]["path"]) * 100, color=col, lw=2, label=f"{lab}, {res['events'][k]:,} filings")
    ax.axvline(0, color="grey", ls="--", lw=0.8); ax.axhline(0, color="black", lw=0.6)
    ax.axvspan(-1, 1, color="#0b2545", alpha=0.07)
    ax.set_xlabel("Trading days relative to the filing (day 0)"); ax.set_ylabel("Cumulative return minus SPY, %")
    ax.legend(frameon=False, fontsize=9); ax.set_title("Average path around 5% stake filings, US stocks, 2001–2026", loc="left", fontsize=10.5)
    ax.spines[["top", "right"]].set_visible(False); fig.tight_layout(); fig.savefig("reports/figures/path.png", dpi=180); plt.close(fig)
    dy = pd.Series(cars["drift"][(ev.kind == "13D").values]).groupby(ev.day0[ev.kind == "13D"].dt.year.values).mean()
    res["13D"]["drift_by_year"] = {int(y): float(v) for y, v in dy.items()}
    yrs = sorted(D["by_year"]); fig, ax = plt.subplots(figsize=(8.5, 4.2)); x = np.arange(len(yrs)); wd = 0.4
    ax.bar(x - wd / 2, [D["by_year"][y] * 100 for y in yrs], wd, color="#0b2545", label="Announcement, days −1 to +1")
    ax.bar(x + wd / 2, [dy[y] * 100 for y in yrs], wd, color="#c9a227", label="After the filing, days +2 to +60")
    ax.set_xticks(x); ax.set_xticklabels([str(y)[2:] for y in yrs], fontsize=8.5); ax.set_xlabel("Year of filing (20xx)")
    ax.axhline(0, color="black", lw=0.6); ax.set_ylabel("Return minus SPY, %"); ax.legend(frameon=False, fontsize=9)
    ax.set_title("13D filings by year: the pop stayed, the drift turned negative", loc="left", fontsize=10.5)
    ax.spines[["top", "right"]].set_visible(False); fig.tight_layout(); fig.savefig("reports/figures/by_year.png", dpi=180); plt.close(fig)
    print(json.dumps(res["hypotheses"]))


if __name__ == "__main__":
    main()
