"""Technische Abbildung der Hypothese H-1d im bestehenden Backtest (nur künstliche Daten, keine echten Ergebnisse)."""

import ast
import os

import numpy as np
import pandas as pd
import pytest

from core import hypothese_1d as H
from core import optimizer as O
from core.opt_store import REPO_ROOT
from core.system_backtest import simulate
from core.walkforward import make_plan


def _df(days=120, seed=11):
    n = days * 96
    rng = np.random.default_rng(seed)
    drift = np.repeat(rng.choice([-1, 1], size=n // (96 * 8) + 1) * 0.0006, 96 * 8)[:n]
    c = 30000 * np.exp(np.cumsum(drift + rng.normal(0, 0.002, n)))
    o = np.r_[c[0], c[:-1]]
    w = np.abs(rng.normal(0, 0.001, n))
    idx = pd.date_range("2025-01-01", periods=n, freq="15min", tz="UTC")
    return pd.DataFrame({"open": o, "high": np.maximum(o, c) * (1 + w), "low": np.minimum(o, c) * (1 - w), "close": c,
                         "volume": rng.uniform(1, 50, n)}, index=idx)


@pytest.fixture(scope="module")
def setup():
    df = _df()
    ops = O.prepare_ops(df)
    plan = make_plan(df.index, warmup_bars=40 * 96, train_days=30, test_days=10, tresor_days=15, embargo_bars=960)
    E = H.HypEvaluator(ops, plan)
    return df, ops, E


def test_variante_eindeutig():
    assert H.AENDERUNG == {"sides": "long", "tw": "T_nur_1d", "atr_tf": "4h", "max_hold": 288}
    p = H.HYPOTHESE
    assert (p["threshold"], p["max_conflict"], p["atr_mult"], p["rr"], p["bias_block"], p["cooldown"]) == (0.2, 0.5, 2.0, 3.0, 0.1, 0)
    assert p["aw"] == "A_basis" and p["skip_hours"] == [] and p["skip_weekend"] is False


def test_nicht_im_suchraum_des_optimierers():
    assert H.TW_KEY not in O.TW_VARIANTS and H.TW_KEY not in O.CHOICES["tw"]
    assert not O.live_faehig(H.HYPOTHESE)          # Paper/Live kennen diese Variante nicht


def test_score_nur_aus_1d_und_einmal_je_tag(setup):
    df, ops, E = setup
    prep = E.prep(H.HYPOTHESE)
    day = df.index.floor("1D")
    s = pd.Series(prep["score"], index=df.index)
    assert (s.groupby(day).nunique() <= 1).all()                    # innerhalb eines Tages konstant
    np.testing.assert_array_equal(prep["bias"], prep["score"])      # 1d ist höhere Zeitebene: Bias = Score
    v = ops["val"]
    w = {a: H.AW[a] for a in ("technical", "structure", "flow")}
    exp = sum(w[a] * v[("1d", a)] for a in w) / sum(w.values())
    np.testing.assert_allclose(prep["score"], exp, atol=1e-12)


def test_ohne_zukunft(setup):
    df, _, E = setup
    full = E.prep(H.HYPOTHESE)
    part = H.make_prep(O.prepare_ops(df.iloc[:90 * 96 + 37]), H.AW, H.TW_NUR_1D)
    for k in ("score", "bias", "conflict"):
        np.testing.assert_array_equal(part[k], full[k][:len(part[k])])


def test_nur_long_stop_4h_haltedauer_3_tage(setup):
    df, ops, E = setup
    prep = E.prep(H.HYPOTHESE)
    tr, _ = simulate(prep, 40 * 96, len(df), H.HYPOTHESE)
    assert tr, "keine Trades im künstlichen Datensatz"
    o = df["open"].to_numpy()
    for t in tr:
        assert t["seite"] == 1
        e0 = t["i_ein"]
        a4 = ops["atr"]["4h"][e0 - 1]
        rr_dist = t["bewegung"]
        assert t["i_aus"] - e0 <= 288
        if t["grund"] == "Zeit":
            assert t["i_aus"] - e0 == 288 or t["i_aus"] == len(df) - 1
        if t["grund"] == "Stop":
            assert rr_dist <= -2.0 * a4 + 1e-9                     # Stop 2 x ATR(4h) unter dem Einstieg (oder Lücke darunter)
        if t["grund"] == "Ziel":
            assert rr_dist == pytest.approx(6.0 * a4)              # Ziel 3 x Stopabstand
        assert o[e0] > 0
    assert all(t["anteil"] <= 0.5 + 1e-9 for t in tr)                  # Positionsgröße höchstens 50 % des Kontos


def test_kosten_je_trade(setup):
    df, _, E = setup
    tr, _ = simulate(E.prep(H.HYPOTHESE), 40 * 96, len(df), H.HYPOTHESE)
    for t in tr:
        assert t["kosten"] == pytest.approx(0.006 + 0.0003 * t["bars"] / 96)


def test_h7_nachbarn_sind_192_und_480():
    nb = O.neighbours(O.START_PARAMS, H.AENDERUNG)
    assert sorted(p["max_hold"] for p in nb) == [192, 480]
    assert all(dict(p, max_hold=288) == H.HYPOTHESE for p in nb)


def test_zufallsrichtung_und_tresorfenster_laufen(setup):
    _, _, E = setup
    from core.system_backtest import random_direction_test
    w = E.plan.folds[0].test                                           # nur ein künstliches Testfenster, kein Tresor
    rt = random_direction_test(E.prep(H.HYPOTHESE), w[0], w[1], H.HYPOTHESE, n=5)
    assert set(rt) >= {"real", "random_mean", "p_value", "trades"}


def test_keine_live_importe():
    tree = ast.parse(open(os.path.join(REPO_ROOT, "core", "hypothese_1d.py"), encoding="utf-8").read())
    mods = {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    assert mods <= {"core.decision_engine", "core.optimizer"}


def test_zeitausstieg_genau_nach_3_tagen():
    """Ruhiger Kurs, dauerhaftes Long-Signal: Stop und Ziel werden nie erreicht, der Ausstieg erfolgt nach 288 Kerzen."""
    n = 10 * 96
    idx = pd.date_range("2025-01-01", periods=n, freq="15min", tz="UTC")
    c = 30000 * (1 + 0.0001 * np.sin(np.arange(n) / 7))
    df = pd.DataFrame({"open": c, "high": c * 1.0001, "low": c * 0.9999, "close": c, "volume": 1.0}, index=idx)
    one = np.ones(n)
    prep = {"df": df, "score": 0.5 * one, "bias": 0.5 * one, "conflict": 0 * one, "atr": {"1h": 0.005 * one, "4h": 0.01 * one},
            "hour": idx.hour.to_numpy(), "dow": idx.dayofweek.to_numpy()}
    tr, _ = simulate(prep, 0, n, H.HYPOTHESE)
    assert [t["grund"] for t in tr[:2]] == ["Zeit", "Zeit"]
    assert tr[0]["i_aus"] - tr[0]["i_ein"] == 288
    assert tr[1]["i_ein"] == tr[0]["i_aus"] + 2          # Wiedereinstieg: Signal an der Folgekerze, Einstieg zur nächsten Eröffnung
    assert tr[0]["kosten"] == pytest.approx(0.006 + 0.0003 * 289 / 96)
    assert tr[0]["anteil"] == pytest.approx(0.5)
