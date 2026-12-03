import numpy as np
import pandas as pd

from core.optimizer import START_PARAMS, accept, candidates, make_prep, prepare_ops
from core.system_backtest import prepare, simulate


def _df(n=96 * 40, seed=1):
    rng = np.random.default_rng(seed)
    c = 30000 * np.exp(np.cumsum(rng.normal(0, 0.002, n)))
    idx = pd.date_range("2025-01-01", periods=n, freq="15min", tz="UTC")
    return pd.DataFrame({"open": np.r_[c[0], c[:-1]], "high": c * 1.002, "low": c * 0.998, "close": c,
                         "volume": rng.uniform(1, 5, n)}, index=idx)


def test_schnelle_gewichtung_gleich_wie_combine():
    df = _df()
    a, b = make_prep(prepare_ops(df)), prepare(df)
    for k in ("score", "bias", "conflict"):
        assert np.abs(a[k] - b[k]).max() < 1e-12


def test_filter_parameter_wirken():
    df = _df()
    p = make_prep(prepare_ops(df))
    base, _ = simulate(p, 3000, len(df), dict(START_PARAMS))
    nur_long, _ = simulate(p, 3000, len(df), dict(START_PARAMS, sides="long"))
    assert all(t["seite"] == 1 for t in nur_long) and len(nur_long) <= len(base)
    nie, _ = simulate(p, 3000, len(df), dict(START_PARAMS, skip_hours=list(range(24))))
    assert nie == []


def test_auswahl_und_kandidaten():
    best = {"f_train": 1.0, "f_val": 1.0, "val": {"max_drawdown": -0.05}, "phasen_pos": 3}
    gut = {"f_train": 1.0, "f_val": 1.5, "val": {"max_drawdown": -0.05}, "phasen_pos": 3}
    assert accept(gut, best)[0]
    assert not accept(dict(gut, f_train=0.5), best)[0]            # Training schlechter
    assert not accept(dict(gut, f_val=1.05), best)[0]             # Verbesserung zu klein
    assert not accept(dict(gut, phasen_pos=2), best)[0]           # Marktphasen verloren
    assert not accept(dict(gut, val={"max_drawdown": -0.3}), best)[0]
    c = candidates(START_PARAMS, {("sides", "'long'")}, hints=("sides",))
    assert ("sides", "long") not in c and ("sides", "short") in c and c[0][0] == "sides"
