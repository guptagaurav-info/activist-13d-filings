import numpy as np, pandas as pd
from a13.panel import first_per_year, car_matrix, PRE, POST
from a13.pipeline import window, monthly_t, DAYS


def test_first_per_year():
    e = pd.DataFrame({"symbol": "X", "kind": "13D", "fd": pd.to_datetime(["2010-01-05", "2010-06-01", "2011-02-01"]), "after": False})
    assert first_per_year(e).fd.dt.strftime("%Y-%m").tolist() == ["2010-01", "2011-02"]


def _px(jump_day):
    days = pd.bdate_range("2015-01-01", periods=150)
    spy = pd.DataFrame({"symbol": "SPY", "dt": days, "c": 100.0, "dv": 0.0})
    c = np.full(150, 10.0); c[jump_day:] = 11.0
    x = pd.DataFrame({"symbol": "X", "dt": days, "c": c, "dv": 0.0})
    return pd.concat([spy, x]), days


def test_day0_after_close_moves_to_next_day():
    px, days = _px(60)
    ev = pd.DataFrame({"symbol": ["X", "X"], "kind": "13D", "fd": [days[59], days[59]], "after": [False, True]})
    out, ar = car_matrix(ev, px)
    assert out.day0.tolist() == [days[59], days[60]] and ar.shape == (2, PRE - 1 + POST + 1)
    ann = window(ar, -1, 1)
    assert abs(ann[0] - 0.1) < 1e-12 and abs(ann[1] - 0.1) < 1e-12    # +10% jump on day 60 falls in both windows


def test_monthly_t():
    d0 = pd.to_datetime(["2020-01-02", "2020-01-03", "2020-02-03", "2020-03-02"])
    r = monthly_t(np.array([0.01, 0.03, 0.02, 0.04]), pd.Series(d0))
    assert r["months"] == 3 and abs(r["monthly_mean"] - 0.0266666) < 1e-6
