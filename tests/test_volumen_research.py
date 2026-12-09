import numpy as np
import pandas as pd

from run_volumen_research import VolumeBrake, VolumeSpikeBrake


def _df(n=300, seed=1):
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(0, 0.04, n)))
    return pd.DataFrame({"close": close, "high": close * 1.02, "low": close * 0.98, "volume": np.random.default_rng(2).uniform(1, 100, n)},
                        index=pd.date_range("2020-01-01", periods=n, tz="UTC"))


def test_volumen_bremsen_ohne_blick_in_die_zukunft():
    df = _df()
    for cls in (VolumeBrake, VolumeSpikeBrake):
        full = cls().multiplier_series(df)
        pd.testing.assert_series_equal(full.iloc[:200], cls().multiplier_series(df.iloc[:200]))
        assert full.isin([0.5, 1.0]).all()
