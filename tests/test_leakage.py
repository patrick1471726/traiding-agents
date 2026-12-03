"""Leakage-Tests: Kein Wert, den Strategie oder Optimierung zum Zeitpunkt t benutzt, darf von Daten nach t abhängen.
Prüfung: Alles wird einmal auf den vollständigen und einmal auf abgeschnittenen Daten berechnet. Für jede Kerze, die in
beiden enthalten ist, müssen die Werte exakt gleich sein (Präfix-Invarianz)."""

import numpy as np
import pandas as pd

from core.optimizer import START_PARAMS, make_prep, prepare_ops
from core.system_backtest import simulate


def _df(days=45, seed=5):
    n = days * 96
    rng = np.random.default_rng(seed)
    c = 30000 * np.exp(np.cumsum(rng.normal(0, 0.003, n)))
    o = np.r_[c[0], c[:-1]]
    w = np.abs(rng.normal(0, 0.0015, n))
    idx = pd.date_range("2025-01-01", periods=n, freq="15min", tz="UTC")
    return pd.DataFrame({"open": o, "high": np.maximum(o, c) * (1 + w), "low": np.minimum(o, c) * (1 - w), "close": c,
                         "volume": rng.uniform(1, 50, n)}, index=idx)


def test_meinungen_und_schwankung_haengen_nicht_von_der_zukunft_ab():
    df = _df()
    full = prepare_ops(df)
    for cut in (30 * 96 + 7, 38 * 96 + 50, 44 * 96 + 95):       # mitten am Tag, mitten in der Stunde, Tagesende
        part = prepare_ops(df.iloc[:cut])
        for key, v in part["val"].items():
            np.testing.assert_array_equal(v, full["val"][key][:cut], err_msg=f"Leakage in Meinung {key} (Schnitt {cut})")
        for tf in ("1h", "4h"):
            np.testing.assert_array_equal(part["atr"][tf], full["atr"][tf][:cut], err_msg=f"Leakage in ATR {tf}")


def test_score_bias_konflikt_ohne_zukunft():
    df = _df()
    a, b = make_prep(prepare_ops(df)), make_prep(prepare_ops(df.iloc[:40 * 96 + 3]))
    for k in ("score", "bias", "conflict"):
        np.testing.assert_array_equal(b[k], a[k][:len(b[k])])


def test_trades_in_fenster_enden_im_fenster_und_nutzen_nur_vergangenheit():
    df = _df(60)
    prep = make_prep(prepare_ops(df))
    p = dict(START_PARAMS, threshold=0.05, max_hold=480)
    start, end = 20 * 96, 35 * 96
    trades, _ = simulate(prep, start, end, p)
    assert trades, "Test braucht Trades"
    for t in trades:
        assert start < t["i_ein"] <= t["i_aus"] <= end - 1          # Einstieg frühestens eine Kerze nach dem Signal
    # Gleiche Trades, wenn alle Daten NACH dem Fenster fehlen
    prep_cut = make_prep(prepare_ops(df.iloc[:end]))
    trades_cut, _ = simulate(prep_cut, start, end, p)
    assert trades == trades_cut


def test_stress_verschaerft_nur():
    df = _df(60)
    prep = make_prep(prepare_ops(df))
    p = dict(START_PARAMS, threshold=0.05)
    base, eq0 = simulate(prep, 20 * 96, len(df), p)
    same, eq1 = simulate(prep, 20 * 96, len(df), p, cost_mult=1.0, delay=0)
    assert base == same and eq0 == eq1
    dear, _ = simulate(prep, 20 * 96, len(df), p, cost_mult=2.0)
    assert [t["zeit"] for t in dear][:3] == [t["zeit"] for t in base][:3]
    assert dear[0]["eur"] < base[0]["eur"]
    late, _ = simulate(prep, 20 * 96, len(df), p, delay=1)
    assert late[0]["i_ein"] == base[0]["i_ein"] + 1
    import pytest
    with pytest.raises(ValueError):
        simulate(prep, 0, len(df), p, cost_mult=0.5)
