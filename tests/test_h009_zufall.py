"""H-009 V-4: Reproduzierbarkeit der Zufallspfade, Ziehungsregel, p-Wert und Fehlerniveau (nur künstliche Zähler)."""

import random

import pytest

from forschung.code import h009_zufall as Z

START = [1, 2, 3, 4, 5, 4, 3, 2, 1]
UEB = [[(10 if i == j else 1) for j in range(9)] for i in range(9)]


def test_festwerte_regression():
    """Gleicher Startwert → exakt dieselben Pfade. Festwerte schützen gegen jede stille Änderung."""
    a = Z.pfade(START, UEB, 12, n=3)
    assert a == [[0, 0, 0, 2, 2, 7, 3, 3, 5, 5, 1, 2], [5, 2, 0, 0, 7, 5, 4, 1, 8, 8, 8, 8],
                 [6, 3, 3, 3, 8, 8, 1, 1, 1, 1, 4, 4]]
    assert Z.pfad_hash(a) == "09b04d27c1bc6c593399e7556718014e9c315c5a4bc3a635d2e7dceebb4d9e07"
    assert Z.SEED == 20261205 and Z.SIMULATIONEN == 9999


def test_wiederholbar_und_seedabhaengig():
    assert Z.pfad_hash(Z.pfade(START, UEB, 50, n=20)) == Z.pfad_hash(Z.pfade(START, UEB, 50, n=20))
    assert Z.pfad_hash(Z.pfade(START, UEB, 50, n=20, seed=1)) != Z.pfad_hash(Z.pfade(START, UEB, 50, n=20))


def test_ziehung_ganzzahlig_exakt():
    z = [0, 3, 0, 1, 0, 0, 0, 0, 0]                        # Summe 4: m=0,1,2 → Stufe 1; m=3 → Stufe 3
    assert [Z._ziehe(x, z) for x in (0.0, 0.26, 0.74, 0.75, 0.9999)] == [1, 1, 1, 3, 3]


def test_startverteilung_und_uebergaenge_werden_getroffen():
    p = Z.pfade(START, UEB, 2, n=20000, seed=7)
    anteil = [sum(1 for x in p if x[0] == k) / len(p) for k in range(9)]
    for k in range(9):
        assert anteil[k] == pytest.approx(START[k] / sum(START), abs=0.01)
    bleibt = sum(1 for x in p if x[1] == x[0]) / len(p)
    assert bleibt == pytest.approx(10 / 18, abs=0.01)


def test_leere_zeile_bleibt_und_verbraucht_eine_zahl():
    ueb = [row[:] for row in UEB]
    ueb[4] = [0] * 9
    p = Z.pfade([0, 0, 0, 0, 1, 0, 0, 0, 0], ueb, 5, n=2)
    assert all(x == [4] * 5 for x in p)
    # gleiche Zahl verbrauchter Zufallszahlen: die zweite Simulation hängt nicht von Zeile 4 ab
    rng = random.Random(Z.SEED)
    for _ in range(5):
        rng.random()
    assert Z._ziehe(rng.random(), [0, 0, 0, 0, 1, 0, 0, 0, 0]) == p[1][0]


def test_eingaben_geprueft():
    with pytest.raises(ValueError):
        Z.pfade(START[:8], UEB, 3, n=1)
    with pytest.raises(ValueError):
        Z.pfade([0.5] + START[1:], UEB, 3, n=1)


def test_p_wert_und_gleichstand():
    assert Z.p_wert(1.0, [0.5] * 9999) == pytest.approx(1 / 10000)
    assert Z.p_wert(1.0, [1.0] * 9999) == 1.0                          # Gleichstand zählt gegen A
    assert Z.p_wert(1.0, [2.0] * 498 + [0.0] * 9501) == pytest.approx(499 / 10000)    # < 0,05: bestanden
    assert Z.p_wert(1.0, [2.0] * 499 + [0.0] * 9500) == pytest.approx(500 / 10000)    # = 0,05: nicht bestanden


def test_fehlerniveau_unter_nullhypothese():
    """Ist A unter H0 austauschbar mit den Zufallsstrategien, verwirft der Test höchstens in 5 % der Fälle."""
    rng = random.Random(3)
    m, n_rep, verworfen = 199, 4000, 0                     # α·(m+1) = 10, ganzzahlig wie bei 9 999
    for _ in range(n_rep):
        a = rng.random()
        verworfen += Z.p_wert(a, [rng.random() for _ in range(m)]) < 0.05
    assert verworfen / n_rep <= 0.05 + 3 * (0.05 * 0.95 / n_rep) ** 0.5
