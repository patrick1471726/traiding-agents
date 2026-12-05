import numpy as np
import pandas as pd

from run_rsi_research import RsiBrake, RsiBufferBrake, weekly


def _df(n=300, seed=1):
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(0, 0.04, n)))
    return pd.DataFrame({"close": close},
                        index=pd.date_range("2020-01-01", periods=n, tz="UTC"))


def test_rsi_bremsen_ohne_blick_in_die_zukunft():
    df = _df()
    for cls in (RsiBrake, RsiBufferBrake):
        full = cls().multiplier_series(df)
        pd.testing.assert_series_equal(full.iloc[:200], cls().multiplier_series(df.iloc[:200]))
        assert full.isin([0.5, 1.0]).all()


def test_wochentakt_nutzt_nur_montagswerte():
    s = pd.Series(np.arange(21.0), index=pd.date_range("2024-01-01", periods=21, tz="UTC"))
    assert weekly(s).tolist() == [0.0] * 7 + [7.0] * 7 + [14.0] * 7
