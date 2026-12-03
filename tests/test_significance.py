import numpy as np
import pandas as pd

from core.significance import daily_pnl, dsr, expected_max_sharpe, paired_bootstrap, psr, sign_test


def test_bootstrap_erkennt_echten_vorteil_und_keinen():
    rng = np.random.default_rng(1)
    good = rng.normal(0.004, 0.01, 300)
    none = rng.normal(0.0, 0.01, 300)
    assert paired_bootstrap(good, seed=1)["p"] < 0.01
    assert paired_bootstrap(none, seed=1)["p"] > 0.05
    assert paired_bootstrap(-good, seed=1)["p"] > 0.95


def test_bootstrap_falsch_positiv_rate_unter_kontrolle():
    rng = np.random.default_rng(2)
    hits = sum(paired_bootstrap(rng.normal(0, 0.01, 200), n=500, seed=s)["p"] < 0.05 for s in range(200))
    assert hits / 200 < 0.10          # Soll ca. 5 %; großzügige Grenze wegen Zufall


def test_psr_und_dsr_strenger_mit_mehr_versuchen():
    rng = np.random.default_rng(3)
    x = rng.normal(0.002, 0.01, 250)
    srs = list(rng.normal(0, 0.06, 200))
    assert psr(x) > 0.9
    few = dsr(x, 2, srs[:2])["dsr"]
    many = dsr(x, 200, srs)["dsr"]
    assert many < few
    assert expected_max_sharpe(1000, 0.01) > expected_max_sharpe(10, 0.01) > 0
    assert expected_max_sharpe(1, 0.01) == 0.0


def test_vorzeichentest():
    assert abs(sign_test(6, 6) - 1 / 64) < 1e-12
    assert sign_test(0, 0) == 1.0
    assert sign_test(3, 6) > 0.5


def test_tagesreihe_enthaelt_tage_ohne_trade():
    idx = pd.date_range("2025-01-01", periods=96 * 10, freq="15min", tz="UTC")
    trades = [{"aus": str(idx[100]), "pct": 0.01}, {"aus": str(idx[120]), "pct": -0.005}, {"aus": str(idx[900]), "pct": 0.02}]
    s = daily_pnl(trades, idx, [(0, 96 * 5), (96 * 6, 96 * 10)])
    assert len(s) == 9                               # Tag 6 liegt zwischen den Fenstern
    assert abs(s.iloc[1] - 0.005) < 1e-12 and s.iloc[0] == 0.0
    assert abs(s.sum() - 0.025) < 1e-12
