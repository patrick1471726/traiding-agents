"""Walk-Forward-Suche: nur künstliche Kurse. Ohne Effekt darf die Suche außerhalb der Stichprobe nichts finden, mit
eingebautem Effekt soll sie ihn finden; ein Vorgriff wird erkannt."""

import numpy as np
import pandas as pd
import pytest

from forschung.sim import walkforward_suche as W

KOSTEN = 0.003   # je Positionswechsel (Anteil), wie Gebühr + Slippage je Seite


def kurse(n, phi=0.0, vol=0.03, seed=0):
    """Tagesrenditen AR(1) mit Koeffizient phi (phi > 0 = Trendbeständigkeit, also ein echter Effekt)."""
    rng = np.random.default_rng(seed)
    e = rng.normal(0, vol, n)
    r = np.empty(n)
    r[0] = e[0]
    for t in range(1, n):
        r[t] = phi * r[t - 1] + e[t]
    c = 100 * np.exp(np.cumsum(r))
    idx = pd.date_range("2050-01-01", periods=n, freq="D", tz="UTC")
    return pd.DataFrame({"open": np.r_[100, c[:-1]], "close": c}, index=idx)


def trend(df, p):
    """Long, wenn Schluss über dem Mittel der letzten p Schlusskurse, sonst flach; Entscheidung am Schluss t−1."""
    c = df["close"]
    pos = (c > c.rolling(p).mean()).astype(float).shift(1).fillna(0.0)
    r = c.pct_change().fillna(0.0)
    return pos * r - KOSTEN * pos.diff().abs().fillna(0.0)


def mit_vorgriff(df, p):
    c = df["close"]
    pos = (c.shift(-1) > c).astype(float)
    return pos * c.pct_change().shift(-1).fillna(0.0)


def test_folds_ohne_ueberlappung_mit_embargo():
    fs = W.folds(1000, 300, 100, 20)
    assert len(fs) == 6
    for f in fs:
        assert f.test[0] - f.train[1] == 20 and f.train[1] - f.train[0] == 300
    assert all(a.test[1] <= b.test[0] for a, b in zip(fs, fs[1:]))
    assert W.folds(1000, 300, 100, 20, verankert=True)[-1].train[0] == 0


def test_kausalitaet():
    df = kurse(400)
    assert W.pruefe_kausal(trend, df, 20, ab=250)
    assert not W.pruefe_kausal(mit_vorgriff, df, 0, ab=250)


def test_suche_ohne_effekt_findet_nichts_ausserhalb():
    ergebnisse = []
    for s in range(6):
        e = W.suche(kurse(3000, 0.0, seed=s), list(range(5, 205, 5)), trend, train=730, test=180, embargo=200)
        ergebnisse.append((e["is_guete_mittel"], e["oos_guete"]))
    is_m, oos_m = np.mean(ergebnisse, axis=0)
    assert is_m > 0.02 and oos_m < is_m - 0.02          # Auswahl sieht im Training gut aus, außerhalb nicht
    assert oos_m < 0.02


def test_suche_mit_effekt_findet_ihn():
    e = W.suche(kurse(3000, 0.15, seed=1), list(range(5, 105, 5)), trend, train=730, test=180, embargo=100)
    assert e["oos_guete"] > 0.04 and e["folds"] == 12


def test_erwartetes_maximum_waechst_mit_versuchen():
    v = 1 / 365
    assert 0 == W.erwartetes_maximum_sharpe(1, v) < W.erwartetes_maximum_sharpe(10, v) < \
        W.erwartetes_maximum_sharpe(100, v)
    assert W.erwartetes_maximum_sharpe(37, 1.0) == pytest.approx(2.1, abs=0.15)
