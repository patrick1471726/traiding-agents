"""Entscheidungsanalyse fester Anteil: nur künstliche Zahlen. Prüft Kalibrierung, Theorie (Kelly) und Auswahlregel."""

import numpy as np
import pytest

from forschung.code import anteil_analyse as A


def test_kalibrierung_volatilitaet_und_erwartung():
    r = A.tagesrenditen(0.2, 0.6, 2000, 400, np.random.default_rng(1))
    assert np.std(r) * np.sqrt(365) == pytest.approx(0.6, rel=0.03)
    assert r.mean() * 365 == pytest.approx(0.2, abs=0.05)


def test_log_wachstum_folgt_der_kelly_naeherung():
    r = A.tagesrenditen(0.2, 0.6, 3650, 400, np.random.default_rng(2))
    for f in (0.2, 0.5, 1.0):
        theorie = f * 0.2 - 0.5 * (f * 0.6) ** 2
        assert A.kennzahlen(r, f)["log_wachstum"] == pytest.approx(theorie, abs=0.03)


def test_rueckgang_steigt_mit_anteil():
    r = A.tagesrenditen(0.1, 0.65, 365, 500, np.random.default_rng(3))
    p = [A.kennzahlen(r, f)["p_dd30"] for f in (0.1, 0.3, 0.6, 1.0)]
    assert p == sorted(p) and p[0] < 0.05 and p[-1] > 0.5


def test_auswahl_deterministisch_und_im_raster():
    k = dict(mu_werte=(0.0, 0.2), sigma_werte=(0.6,), anteile=(0.1, 0.3, 0.6), n_tage=365, pfade=300)
    a, b = A.analyse(**k), A.analyse(**k)
    assert a == b and a["wahl"] in (0.1, 0.3, 0.6)
