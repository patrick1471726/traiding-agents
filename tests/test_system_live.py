import numpy as np
import pandas as pd

from core.system_account import SystemAccount
from core.system_live import DEFAULT_PARAMS, analyse, plan_trade
from core.risk_gate import evaluate
from tests.test_system import _df


def test_analyse_und_plan():
    df15 = _df(96 * 320, seed=5, drift=0.0004)
    df1d = df15.resample("1D").agg({"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"})
    ops, atr = analyse(df15, df1d, fear_greed=30, headlines=["Bitcoin rebound"])
    assert {tf for tf, _ in ops} >= {"15m", "1h", "4h", "1d"} and atr["1h"] > 0
    p = dict(DEFAULT_PARAMS, threshold=0.0, max_conflict=9.0)
    d, stop, tp, g = plan_trade(ops, atr, float(df15["close"].iloc[-1]), p, 300.0, 300.0, 300.0, 0, 1e9)
    assert d.reasons is not None
    if d.direction:
        assert stop and tp and g.approved and g.margin <= 15.0 + 1e-9
        assert (stop < tp) == (d.direction == 1)


def test_account_stop_ziel_zeit():
    acc = SystemAccount(300.0)
    g = evaluate(1, 50000.0, 49000.0, 53000.0, 300.0, 300.0, 300.0, 0)
    assert acc.open_trade(1, g, 50000.0, 49000.0, 53000.0, "t", 3600)
    assert acc.check(50500.0, 100.0) is None
    ev = acc.check(48900.0, 200.0)
    assert ev and ev["why"] == "STOPP" and acc.pos is None
    g2 = evaluate(-1, 50000.0, 51000.0, 47000.0, acc.equity(50000.0), 300.0, 300.0, 0)
    acc.open_trade(-1, g2, 50000.0, 51000.0, 47000.0, "t", 3600)
    assert acc.check(46900.0, 10.0)["why"] == "ZIEL"
    acc.open_trade(1, evaluate(1, 50000.0, 49000.0, 53000.0, acc.equity(50000.0), 300.0, 300.0, 0), 50000.0, 49000.0, 53000.0, "t", 60)
    acc.check(50100.0, 1000.0)
    assert acc.check(50100.0, 10 ** 9) is None          # kein Zeitlimit mehr


def test_loop_schreibt_entscheidung_und_zustand(tmp_path):
    import datetime as dt
    import run_system
    df15 = _df(96 * 320, seed=5, drift=0.0004)
    df1d = df15.resample("1D").agg({"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"})
    clock = [dt.datetime(2026, 12, 3, 22, 0, tzinfo=dt.timezone.utc)]

    def sleep(_):
        clock[0] += dt.timedelta(seconds=60)

    price = float(df15["close"].iloc[-1])
    run_system.run_loop(str(tmp_path), lambda: price, lambda: df15, lambda: df1d, lambda: 30.0,
                        now_fn=lambda: clock[0], sleep=sleep, minutes=40,
                        params=dict(DEFAULT_PARAMS, threshold=0.05, max_conflict=9.0))
    assert (tmp_path / "system" / "state.json").exists()
    assert (tmp_path / "system" / "journal.csv").exists()
    assert (tmp_path / "system" / "decisions.csv").exists()


def test_analyse_mit_minutenkerzen_hat_alle_sieben_zeiteinheiten():
    import numpy as np
    import pandas as pd
    from core.system_live import analyse
    rng = np.random.default_rng(3)

    def mk(n, freq):
        c = 30000 * np.exp(np.cumsum(rng.normal(0, 0.001, n)))
        idx = pd.date_range("2026-01-01", periods=n, freq=freq, tz="UTC")
        return pd.DataFrame({"open": np.r_[c[0], c[:-1]], "high": c * 1.001, "low": c * 0.999, "close": c,
                             "volume": rng.uniform(1, 5, n)}, index=idx)
    ops, atr = analyse(mk(3500, "15min"), mk(800, "1D"), None, (), df1m=mk(1500, "1min"))
    assert {t for t, _ in ops} >= {"1m", "5m", "15m", "30m", "1h", "4h", "1d"}
    ops2, _ = analyse(mk(3500, "15min"), mk(800, "1D"))
    assert "1m" not in {t for t, _ in ops2} and "30m" in {t for t, _ in ops2}
