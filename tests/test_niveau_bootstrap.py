"""A7-Hilfsfunktionen: künstliche GARCH-t-Pfade haben die verlangte Korrelation und Schwankung."""

import numpy as np

from forschung.code import niveau_bootstrap as NB


def test_pfad_paar_eigenschaften():
    rng = np.random.default_rng(0)
    a, b = NB.pfad_paar(rng, 0.0, 0.0, 0.8, tage=20000)
    assert abs(np.corrcoef(a, b)[0, 1] - 0.8) < 0.03
    assert abs(a.std() / 0.02 - 1) < 0.15


def test_ablehnquote_deterministisch():
    assert NB.ablehnquote(3, 0, 0, 0.8, seed=5, ziehungen=99) == NB.ablehnquote(3, 0, 0, 0.8, seed=5, ziehungen=99)
