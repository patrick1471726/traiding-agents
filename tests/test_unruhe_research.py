import numpy as np
import pandas as pd

from run_unruhe_research import RangeRestless, VolOfVol


def _df(n=900, seed=1):
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(0, 0.04, n)))
    return pd.DataFrame({"close": close, "high": close * (1 + rng.uniform(0, 0.03, n)),
                         "low": close * (1 - rng.uniform(0, 0.03, n))},
                        index=pd.date_range("2020-01-01", periods=n, tz="UTC"))


def test_unruhe_bremsen_ohne_blick_in_die_zukunft():
    df = _df()
    for cls in (VolOfVol, RangeRestless):
        full = cls().multiplier_series(df)
        pd.testing.assert_series_equal(full.iloc[:700], cls().multiplier_series(df.iloc[:700]))
        assert full.isin([0.5, 1.0]).all()
        assert (full == 0.5).any()
