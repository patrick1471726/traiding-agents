import numpy as np
import pandas as pd

from core import analyse_v1 as A
from core.optimizer import START_PARAMS, make_prep, prepare_ops
from core.walkforward import make_plan


def _df(days=330, seed=2):
    n = days * 96
    rng = np.random.default_rng(seed)
    c = 30000 * np.exp(np.cumsum(rng.normal(0, 0.003, n)))
    o = np.r_[c[0], c[:-1]]
    w = np.abs(rng.normal(0, 0.0015, n))
    idx = pd.date_range("2021-01-01", periods=n, freq="15min", tz="UTC")
    return pd.DataFrame({"open": o, "high": np.maximum(o, c) * (1 + w), "low": np.minimum(o, c) * (1 - w), "close": c,
                         "volume": rng.uniform(1, 50, n)}, index=idx)


def test_nur_testfenster_und_brutto_netto_rechnung():
    df = _df()
    plan = make_plan(df.index, warmup_bars=30 * 96, train_days=60, test_days=20, tresor_days=40)
    ops = prepare_ops(df)
    trades = A.run_on_tests(make_prep(ops), plan, dict(START_PARAMS, threshold=0.1))
    assert trades
    windows = [f.test for f in plan.folds]
    for t in trades:
        assert any(a < t["i_ein"] <= t["i_aus"] < b for a, b in windows)      # nie im Tresor, nie im Training
        assert t["i_aus"] < plan.tresor[0]
    tab = A.trade_table(trades)
    assert abs(tab["brutto_summe"] - tab["kosten_summe"] - tab["netto_summe"]) < 1e-9
    assert tab["kosten_je_trade"] > 0


def test_varianten_vollstaendig():
    names = [v[0] for v in A.variants()]
    assert len(names) == 17 and names[0].startswith("Gesamtsystem")
    for a in A.AGENTS4:
        assert f"nur {A.NAMES[a]}" in names and f"ohne {A.NAMES[a]}" in names
    for tf in A.TFS4:
        assert f"nur {tf}" in names and f"ohne {tf}" in names


def test_kostenfaktor_bis_null():
    assert A.break_even({"brutto_je_trade": 0.002, "kosten_je_trade": 0.002}) == 1.0
    assert A.break_even({"brutto_je_trade": -0.001, "kosten_je_trade": 0.002}) < 0
