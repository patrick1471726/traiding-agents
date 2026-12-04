"""Prüfbausteine P2 mit künstlichen Daten: kein Look-ahead, Kosten, Tests erkennen echten und fehlenden Vorteil."""

import numpy as np
import pandas as pd
import pytest

from forschung.code import tagesbewertung as T


def _df(n=1500, seed=0, drift=0.0005):
    rng = np.random.default_rng(seed)
    r = rng.normal(drift, 0.03, n)
    o = 10000 * np.exp(np.cumsum(r))
    idx = pd.date_range("2015-01-01", periods=n, freq="D", tz="UTC")
    return pd.DataFrame({"open": o, "high": o * 1.01, "low": o * 0.99, "close": o, "volume": 1.0}, index=idx)


def test_position_ohne_vorgriff():
    s = pd.Series([0, 1, 1, 0, 1], dtype=float)
    assert T.position(s).tolist() == [0, 0, 1, 1, 0]
    assert T.position(s, delay=1).tolist() == [0, 0, 0, 1, 1]
    with pytest.raises(ValueError):
        T.position(s, delay=-1)


def test_prefix_invarianz_der_nettorendite():
    df = _df()
    state = df["close"] > df["close"].rolling(50).mean()
    full = T.net_returns(df, T.position(state))
    cut = df.iloc[:900]
    part = T.net_returns(cut, T.position(cut["close"] > cut["close"].rolling(50).mean()))
    np.testing.assert_allclose(part.to_numpy(), full.iloc[:len(part)].to_numpy())


def test_kosten_und_leihgebuehr():
    df = _df(10)
    pos = pd.Series([0, 1, 1, -1, -1, 0, 0, 0, 0, 0], index=df.index, dtype=float)
    r = T.open_returns(df)
    x = T.net_returns(df, pos, cost_side=0.003, borrow_day=0.0003)
    assert x.iloc[1] == pytest.approx(r.iloc[1] - 0.003)
    assert x.iloc[3] == pytest.approx(-r.iloc[3] - 2 * 0.003 - 0.0003)
    assert x.iloc[4] == pytest.approx(-r.iloc[4] - 0.0003)
    assert x.iloc[5] == pytest.approx(-0.003)
    x2 = T.net_returns(df, pos, cost_mult=2.0)
    assert x2.iloc[3] == pytest.approx(-r.iloc[3] - 2 * (2 * 0.003 + 0.0003))
    with pytest.raises(ValueError):
        T.net_returns(df, pos, cost_mult=0.5)


def test_sharpe_differenz_erkennt_vorteil_und_keinen():
    rng = np.random.default_rng(1)
    b = rng.normal(0.0, 0.02, 3000)
    a_gut = b * 0.5 + rng.normal(0.002, 0.01, 3000)
    a_gleich = rng.normal(0.0, 0.02, 3000)
    assert T.sharpe_diff_test(a_gut, b, n=500)["p"] < 0.01
    ps = [T.sharpe_diff_test(rng.normal(0, 0.02, 1500), rng.normal(0, 0.02, 1500), n=300, seed=s)["p"] for s in range(20)]
    assert 0.2 < np.mean(ps) < 0.8                                     # ohne Vorteil kein systematisch kleiner p
    assert T.sharpe_diff_test(a_gleich, b, n=300)["p"] > 0.05


def test_mittelwert_test():
    rng = np.random.default_rng(2)
    assert T.mean_test(rng.normal(0.003, 0.02, 3000), n=500)["p"] < 0.01
    assert T.mean_test(rng.normal(-0.001, 0.02, 3000), n=500)["p"] > 0.5


def test_gleiche_quote_und_zufallstiming():
    df = _df(2000, seed=3, drift=0.0)
    state = pd.Series(np.random.default_rng(4).random(len(df)) > 0.5, index=df.index)
    pos = T.position(state)
    bench, q = T.exposure_matched(df, pos)
    assert 0.4 < q < 0.6 and bench.iloc[1:].std() > 0
    mask = np.ones(len(df) - 1, bool)
    rt = T.random_timing(df, pos, mask, n=200)
    assert rt["p"] > 0.05                                               # Zufallssignal: kein Timing-Vorteil
    perfect = T.position(df["open"].shift(-2) > df["open"].shift(-1))   # absichtlich mit Zukunft: muss auffallen
    assert T.random_timing(df, perfect.fillna(0), mask, n=200)["p"] < 0.01


def test_holm():
    assert T.holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])


def test_erwartetes_maximum_waechst_mit_versuchen():
    assert T.expected_max_sharpe(1, 0.5) == 0.0
    assert T.expected_max_sharpe(500, 0.5) > T.expected_max_sharpe(30, 0.5) > 0
