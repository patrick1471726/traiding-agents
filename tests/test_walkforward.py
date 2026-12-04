import numpy as np
import pandas as pd
import pytest

from core.optimizer import CHOICES
from core.walkforward import check_plan, make_plan, regimes


def _index(days, start="2021-01-01"):
    return pd.date_range(start, periods=days * 96, freq="15min", tz="UTC")


def test_folds_ueberlappen_nicht_und_halten_embargo():
    idx = _index(900)
    plan = make_plan(idx)
    assert len(plan.folds) >= 8
    assert check_plan(plan, len(idx))
    for f in plan.folds:
        assert f.train[1] <= f.test[0] - plan.embargo_bars + 1
        assert f.train[0] >= plan.warmup_bars
    for f, g in zip(plan.folds, plan.folds[1:]):
        assert f.test[1] <= g.test[0]


def test_tresor_bleibt_unberuehrt():
    idx = _index(900)
    plan = make_plan(idx)
    last = max(f.test[1] for f in plan.folds)
    assert last + plan.embargo_bars <= plan.tresor[0] + 1
    assert plan.tresor[1] == len(idx)
    assert plan.tresor[1] - plan.tresor[0] >= 90 * 96


def test_embargo_mindestens_laengste_haltedauer():
    plan = make_plan(_index(900))
    assert plan.embargo_bars >= max(CHOICES["max_hold"]) + 1


def test_grenzen_stabil_bei_neuen_daten():
    """Kalenderraster: neue Daten verschieben bestehende Testfenster nicht, sie fügen neue hinzu."""
    a = make_plan(_index(800))
    b = make_plan(_index(900))
    tests_a = {(f.test_von, f.test_bis) for f in a.folds}
    tests_b = {(f.test_von, f.test_bis) for f in b.folds}
    assert tests_a <= tests_b and len(tests_b) > len(tests_a)
    assert b.tresor_von > a.tresor_von


def test_zu_wenig_daten_gibt_wenige_folds():
    plan = make_plan(_index(500))
    assert len(plan.folds) < 4


def test_check_plan_erkennt_verletzung():
    plan = make_plan(_index(900))
    import dataclasses
    f = plan.folds[0]
    bad = dataclasses.replace(f, train=(f.train[0], f.test[0]))           # Training bis direkt an den Test
    broken = dataclasses.replace(plan, folds=(bad,) + plan.folds[1:])
    with pytest.raises(AssertionError):
        check_plan(broken, 900 * 96)


def test_marktphasen_nur_aus_vergangenheit():
    """Die Phase einer Kerze ändert sich nicht, wenn spätere Daten fehlen (kein Blick in die Zukunft)."""
    idx = _index(200)
    rng = np.random.default_rng(0)
    c = 30000 * np.exp(np.cumsum(rng.normal(0, 0.003, len(idx))))
    df = pd.DataFrame({"open": c, "high": c, "low": c, "close": c, "volume": 1.0}, index=idx)
    full = regimes(df)
    cut = regimes(df.iloc[:150 * 96 + 37])
    assert (full.iloc[:len(cut)].to_numpy() == cut.to_numpy()).all()
    assert set(full.unique()) <= {"unbekannt"} | {f"{t}/{v}" for t in ("auf", "ab", "seit") for v in ("hoch", "niedrig")}


def test_embargo_auch_bei_datenluecken():
    """Echte Börsendaten haben Lücken (Ausfälle). Das Embargo muss in Kerzen eingehalten werden, nicht nur in Kalenderzeit."""
    idx = _index(900)
    rng = np.random.default_rng(4)
    keep = np.ones(len(idx), dtype=bool)
    for start in rng.integers(300 * 96, 880 * 96, size=40):        # 40 Lücken von 1 bis 30 Stunden
        keep[start:start + int(rng.integers(4, 120))] = False
    gappy = idx[keep]
    plan = make_plan(gappy)
    assert len(plan.folds) >= 8
    assert check_plan(plan, len(gappy))
    for f in plan.folds:
        assert f.test[0] - f.train[1] >= plan.embargo_bars
    assert plan.tresor[0] - plan.folds[-1].test[1] >= plan.embargo_bars
