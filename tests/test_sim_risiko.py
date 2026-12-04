"""Quant-Werkzeuge: nur künstliche Zahlen mit bekannter Lösung."""

import math

import numpy as np
import pandas as pd
import pytest

from forschung.sim import risiko as R


def test_kennzahlen_bekannter_verlauf():
    konto = pd.Series([100, 110, 99, 120.0])
    k = R.kennzahlen(konto, [{"ergebnis": 10}, {"ergebnis": -11}, {"ergebnis": 21}], perioden=3)
    assert k["gesamtrendite"] == pytest.approx(0.2) and k["cagr"] == pytest.approx(0.2)
    assert k["max_rueckgang"] == pytest.approx(0.1)
    assert k["profitfaktor"] == pytest.approx(31 / 11) and k["trefferquote"] == pytest.approx(2 / 3)
    assert k["log_wachstum_jahr"] == pytest.approx(math.log(1.2))


def test_kelly_und_log_wachstum():
    mu, var = 0.001, 0.0004
    f = R.kelly_anteil(mu, var)
    assert f == pytest.approx(2.5)
    g = [R.log_wachstum(x, mu, var) for x in (f - 0.5, f, f + 0.5)]
    assert g[1] > g[0] and g[1] > g[2]
    assert R.log_wachstum(2 * f, mu, var) == pytest.approx(0.0)      # doppeltes Kelly: kein Wachstum mehr


def test_kelly_vorsichtig_null_ohne_nachweisbaren_vorteil():
    rng = np.random.default_rng(1)
    assert R.kelly_vorsichtig(rng.normal(0.0, 0.03, 1000))["f"] == 0.0
    stark = R.kelly_vorsichtig(rng.normal(0.01, 0.03, 5000), f_max=10)
    assert 0 < stark["f"] < stark["kelly_voll"]


def test_log_wachstum_empirisch_ruin():
    assert R.log_wachstum_empirisch([0.1, -0.5], 2.0) == float("-inf")
    assert R.log_wachstum_empirisch([0.1, -0.1], 1.0) == pytest.approx(0.5 * math.log(0.99))


def test_var_cvar():
    x = np.arange(1, 101) / 100 - 0.5          # −0,49 … 0,50
    h = R.var_cvar(x, 0.95, "historisch")
    assert h["var"] == pytest.approx(-np.quantile(x, 0.05)) and h["cvar"] > h["var"]
    rng = np.random.default_rng(0)
    n = rng.normal(0, 0.02, 200000)
    nv, cf = R.var_cvar(n, 0.99, "normal"), R.var_cvar(n, 0.99, "cornish_fisher")
    assert nv["var"] == pytest.approx(2.326 * 0.02, rel=0.01) and cf["var"] == pytest.approx(nv["var"], rel=0.01)
    t = rng.standard_t(3, 200000) * 0.02
    assert R.var_cvar(t, 0.99, "cornish_fisher")["var"] > R.var_cvar(t, 0.99, "normal")["var"]


def test_garch_findet_bekannte_parameter():
    rng = np.random.default_rng(7)
    omega, alpha, beta, n = 2e-5, 0.10, 0.85, 6000
    h, r = omega / (1 - alpha - beta), np.empty(n)
    for t in range(n):
        r[t] = math.sqrt(h) * rng.standard_normal()
        h = omega + alpha * r[t] ** 2 + beta * h
    g = R.garch11(r)
    assert g["alpha"] == pytest.approx(alpha, abs=0.03) and g["beta"] == pytest.approx(beta, abs=0.05)
    assert g["persistenz"] < 1 and g["prognose_var"] > 0


def test_vol_ziel_begrenzt():
    assert R.vol_ziel_gewicht(0.8, 0.4) == pytest.approx(0.5)
    assert R.vol_ziel_gewicht(0.1, 0.4, max_gewicht=1.0) == 1.0 and R.vol_ziel_gewicht(0.0, 0.4) == 0.0


def test_risk_parity_gleiche_beitraege():
    S = np.array([[0.04, 0.006, 0.0], [0.006, 0.09, 0.01], [0.0, 0.01, 0.16]])
    w = R.risk_parity(S)
    beitrag = w * (S @ w)
    assert w.sum() == pytest.approx(1) and np.ptp(beitrag / beitrag.sum()) < 1e-6
    d = R.risk_parity(np.diag([0.04, 0.16]))
    assert d == pytest.approx(np.array([2, 1]) / 3)


def test_markowitz_minimum_varianz_und_long_only():
    S = np.array([[0.04, 0.0], [0.0, 0.01]])
    assert R.markowitz(None, S) == pytest.approx([0.2, 0.8], abs=1e-6)
    w = R.markowitz([0.10, -0.05], S, risikoaversion=1.0)
    assert w == pytest.approx([1.0, 0.0], abs=1e-9)


def test_ruin():
    rng = np.random.default_rng(3)
    r = rng.normal(0.0, 0.04, 2000)
    assert R.ruin_wahrscheinlichkeit(r, 0.0)["ruin"] == 0.0
    klein, gross = R.ruin_wahrscheinlichkeit(r, 0.5), R.ruin_wahrscheinlichkeit(r, 5.0)
    assert gross["ruin"] > 0.5 > klein["ruin"]
    assert R.ruin_wahrscheinlichkeit(r, 2.0, seed=9) == R.ruin_wahrscheinlichkeit(r, 2.0, seed=9)


def test_liquidationsabstand():
    assert R.liquidationsabstand(1, 0.0) == pytest.approx(1.0)
    assert R.liquidationsabstand(10, 0.005) == pytest.approx((0.1 - 0.005) / 0.995)
    with pytest.raises(ValueError):
        R.liquidationsabstand(0.5)
