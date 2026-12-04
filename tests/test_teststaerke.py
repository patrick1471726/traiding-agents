"""Teststärke-Näherung: Monotonie und Abgleich mit Simulation (nur künstliche Daten)."""

import pytest

from forschung.code import teststaerke as TS


def test_monotonie():
    assert TS.mindestvorsprung(3, 0.7) > TS.mindestvorsprung(10, 0.7) > TS.mindestvorsprung(10, 0.9)


def test_formel_passt_zur_simulation():
    d = TS.mindestvorsprung(3, 0.8)
    assert TS.simulation(3, 0.8, d, n=600, seed=4) == pytest.approx(0.80, abs=0.05)
    assert TS.simulation(3, 0.8, 0.0, n=600, seed=5) == pytest.approx(0.05, abs=0.03)
