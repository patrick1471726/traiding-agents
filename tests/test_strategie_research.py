import numpy as np
import pandas as pd

from run_strategie_research import IDEAS


def _df(n=300, seed=1):
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(0, 0.04, n)))
    return pd.DataFrame({"open": close, "high": close * 1.02, "low": close * 0.98,
                         "close": close, "volume": rng.lognormal(3, 1, n)},
                        index=pd.date_range("2020-01-01", periods=n, tz="UTC"))


def test_bremsen_ohne_blick_in_die_zukunft_und_nur_verkleinernd():
    df = _df()
    for cls in IDEAS.values():
        full = cls().multiplier_series(df)
        part = cls().multiplier_series(df.iloc[:200])
        pd.testing.assert_series_equal(full.iloc[:200], part)
        assert full.between(0, 1).all()
