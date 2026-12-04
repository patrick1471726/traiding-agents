"""Ablauf von run_hypothese_1d mit künstlichen Daten: Abbruch bei H1, Tresor bleibt geschlossen, nichts wird überschrieben,
und (nur im Test mit gelockerten Hürden) der Weg bis H8 mit Vergleichsgrößen."""

import json
import os

import numpy as np
import pandas as pd
import pytest

import run_hypothese_1d as R
from core import optimizer as O
from core.walkforward import make_plan

SMALL = {"warmup_bars": 40 * 96, "train_days": 40, "test_days": 15, "tresor_days": 20, "embargo_bars": 960}


def _csv(path, days=170, seed=4):
    n = days * 96
    rng = np.random.default_rng(seed)
    drift = np.repeat(rng.choice([-1, 1], size=n // (96 * 6) + 1) * 0.0006, 96 * 6)[:n]
    c = 30000 * np.exp(np.cumsum(drift + rng.normal(0, 0.002, n)))
    o = np.r_[c[0], c[:-1]]
    w = np.abs(rng.normal(0, 0.001, n))
    idx = pd.date_range("2025-01-01", periods=n, freq="15min", tz="UTC")
    pd.DataFrame({"open": o, "high": np.maximum(o, c) * (1 + w), "low": np.minimum(o, c) * (1 - w), "close": c,
                  "volume": rng.uniform(1, 50, n)}, index=idx).to_csv(path)
    return idx


@pytest.fixture
def env(tmp_path, monkeypatch):
    idx = _csv(tmp_path / "k.csv")
    plan = make_plan(idx, **SMALL)
    (tmp_path / "plan.json").write_text(json.dumps(plan.to_dict(), default=str))
    (tmp_path / "state.json").write_text(json.dumps({"trial_srs_diff": [0.0, 0.01, -0.01], "trial_srs_abs": [0.0, 0.01]}))
    monkeypatch.setenv("CANDLES_FILE", str(tmp_path / "k.csv"))
    monkeypatch.setenv("PLAN_FILE", str(tmp_path / "plan.json"))
    monkeypatch.setenv("STATE_FILE", str(tmp_path / "state.json"))
    monkeypatch.setenv("OUT", str(tmp_path / "out"))
    monkeypatch.delenv("BIS", raising=False)
    monkeypatch.delenv("DATENVERSION", raising=False)
    monkeypatch.setattr(R, "make_plan", lambda index: make_plan(index, **SMALL))
    return tmp_path, plan


def test_h1_abbruch_ohne_tresor(env, monkeypatch):
    tmp, plan = env
    monkeypatch.setitem(O.GATES, "min_oos_trades", 10 ** 6)
    seen = []
    real_prepare = O.prepare_ops
    monkeypatch.setattr(O, "prepare_ops", lambda df: seen.append(df.index[-1]) or real_prepare(df))
    for name in ("base_eval", "h2_champion", "h8_tresor"):
        monkeypatch.setattr(O, name, lambda *a, **k: (_ for _ in ()).throw(AssertionError("darf nicht laufen")))
    assert R.main() == 0
    res = json.load(open(tmp / "out" / "ergebnis.json"))
    assert res["status"] == "nicht ausreichend bewertbar – H1 nicht bestanden"
    assert res["nicht_berechnet"] == ["H2", "H5", "H4", "H3", "H6", "H7", "H8"]
    assert not res["tresor_geoeffnet"] and not os.path.exists(tmp / "out" / "tresor_blick.json")
    assert len(seen) == 1 and seen[0] < pd.Timestamp(plan.tresor_von)          # Tresorkerzen nie geladen
    assert len(res["h1_trades_je_fenster"]) == len(plan.folds)


def test_ueberschreibt_nichts(env):
    tmp, _ = env
    (tmp / "out").mkdir()
    (tmp / "out" / "ergebnis.json").write_text("alt")
    with pytest.raises(SystemExit):
        R.main()
    assert (tmp / "out" / "ergebnis.json").read_text() == "alt"


def test_ganzer_weg_mit_vergleichsgroessen_nur_im_test(env, monkeypatch):
    tmp, _ = env
    for k, v in {"min_oos_trades": 1, "min_fold_trades": 0, "tol_fitness": -1e9, "fold_win_share": 0.0, "regime_tol": 1e9,
                 "side_min_trades": 10 ** 6, "p_boot": 1.01, "dsr_min": -1.0, "tresor_min_trades": 1, "tresor_p": 1.0,
                 "tresor_random_n": 3}.items():
        monkeypatch.setitem(O.GATES, k, v)
    monkeypatch.setattr(O, "h3_costs", lambda *a, **k: O.gate("H3", True, "im Test aus"))
    monkeypatch.setattr(O, "h7_plateau", lambda *a, **k: O.gate("H7", True, "im Test aus"))
    monkeypatch.setattr(O, "h2_champion", lambda *a, **k: O.gate("H2", True, "im Test aus"))
    orig = R.random_long
    monkeypatch.setattr(R, "random_long", lambda prep, w, p, k, n=100: orig(prep, w, p, k, n=3))
    assert R.main() == 0
    res = json.load(open(tmp / "out" / "ergebnis.json"))
    assert res["tresor_geoeffnet"] and os.path.exists(tmp / "out" / "tresor_blick.json")
    v = res["vergleich_tresor"]
    bh = v["buy_and_hold"]
    assert bh["anteil"] == 0.5 and bh["kosten_preis"] == pytest.approx(0.006 + 0.0003 * bh["tage"], abs=1e-4)
    assert v["zufaellige_long_einstiege"]["laeufe"] == 3


def test_zufaellige_einstiege_nur_long_gleiche_regeln():
    n = 20 * 96
    idx = pd.date_range("2025-01-01", periods=n, freq="15min", tz="UTC")
    c = 30000 * np.exp(np.cumsum(np.random.default_rng(1).normal(0, 0.002, n)))
    df = pd.DataFrame({"open": c, "high": c * 1.001, "low": c * 0.999, "close": c, "volume": 1.0}, index=idx)
    one = np.ones(n)
    prep = {"df": df, "score": 0 * one, "bias": 0 * one, "conflict": 0 * one, "atr": {"1h": 0.005 * one, "4h": 0.01 * one},
            "hour": idx.hour.to_numpy(), "dow": idx.dayofweek.to_numpy()}
    from core.hypothese_1d import HYPOTHESE
    out = R.random_long(prep, (96, n), HYPOTHESE, 4, n=5)
    assert len(out) == 5 and all(1 <= k <= 4 for _, k in out)
    assert len({s for s, _ in out}) > 1                                  # verschiedene Zufallsläufe
