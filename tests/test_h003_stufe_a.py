"""H-003 Stufe A mit künstlichen Tageskerzen: gleiche Rechnung wie das Original, Benchmarks, strenge Holm-Korrektur,
Datenende, kein Überschreiben. Keine echten Daten."""

import json
import os

import numpy as np
import pandas as pd
import pytest

from config import CONFIG
from core.bot_backtest import desired_exposures, run_bot_backtest
from forschung.code import h003_stufe_a as A


def _csv(path, n=1600, seed=7):
    rng = np.random.default_rng(seed)
    regime = np.repeat(rng.choice([-1, 1], size=n // 120 + 1) * 0.004, 120)[:n]
    c = 1000 * np.exp(np.cumsum(regime + rng.normal(0, 0.03, n)))
    o = np.r_[c[0], c[:-1]]
    idx = pd.date_range("2022-08-01", periods=n, freq="D", tz="UTC")
    df = pd.DataFrame({"open": o, "high": np.maximum(o, c) * 1.01, "low": np.minimum(o, c) * 0.99, "close": c,
                       "volume": 1.0}, index=idx)
    df.to_csv(path, float_format="%.8f")
    return df


def test_gleiche_rechnung_wie_original(tmp_path):
    _csv(tmp_path / "x.csv")
    df, _ = A.load(str(tmp_path / "x.csv"))
    des = desired_exposures(df)
    ours = A.run_bot(df, des)
    orig = run_bot_backtest(df, des)
    np.testing.assert_allclose(ours["equity"].to_numpy(), orig["equity"].to_numpy(), rtol=0, atol=1e-9)
    assert ours["trades"] == len(orig["trades"]) and ours["fees"] == pytest.approx(orig["fees"])
    assert ((ours["exposure"] >= 0) & (ours["exposure"] <= CONFIG.BOT_MAX_EXPOSURE + 0.06)).all()


def test_datenende_und_pruefsumme(tmp_path):
    _csv(tmp_path / "x.csv")
    df, sha = A.load(str(tmp_path / "x.csv"))
    assert df.index[-1] < pd.Timestamp(A.ENDE_EXKLUSIV, tz="UTC")
    assert df.index[-1] == pd.Timestamp("2026-12-03", tz="UTC")
    with pytest.raises(SystemExit):
        A.load(str(tmp_path / "x.csv"), sha="0" * 64)


def test_benchmarks(tmp_path):
    df = _csv(tmp_path / "x.csv")
    df, _ = A.load(str(tmp_path / "x.csv"))
    start = df.index[300]
    bh, n_bh = A.constant_account(df, start, 1.0, band=1.0)
    assert n_bh == 1
    move = df["close"].iloc[-1] / df["open"].loc[start]
    cost = (1 + CONFIG.SLIPPAGE_RATE) * (1 + CONFIG.FEE_RATE)
    assert bh.iloc[-1] / CONFIG.START_CAPITAL == pytest.approx(move / cost, rel=1e-6)
    qe, n_q = A.constant_account(df, start, 0.3)
    assert n_q >= 2 and (qe.loc[:start].iloc[:-1] == CONFIG.START_CAPITAL).all()


def test_holm_streng():
    adj = A.holm_strict([0.001, 0.02, 0.009])
    assert adj == pytest.approx([0.006, 0.08, 0.045])          # Multiplikatoren 6, 4, 5 (fehlende Werte p=1)


def test_ganzer_lauf_und_kein_ueberschreiben(tmp_path, monkeypatch):
    _csv(tmp_path / "x.csv")
    monkeypatch.setenv("BTC_FILE", str(tmp_path / "x.csv"))
    monkeypatch.setenv("OUT", str(tmp_path / "out"))
    monkeypatch.setattr(A, "N_BOOT", 200)
    monkeypatch.setattr(A, "N_RANDOM", 5)
    assert A.main() == 0
    res = json.load(open(tmp_path / "out" / "stufe_a.json"))
    assert res["huerden"][0]["huerde"] == "P2-1"
    assert res["status"] and set(res["nicht_berechnet"]).isdisjoint(h["huerde"] for h in res["huerden"])
    with pytest.raises(SystemExit):
        A.main()


def test_nur_btc():
    src = open(os.path.join(os.path.dirname(A.__file__), "h003_stufe_a.py"), encoding="utf-8").read().lower()
    for coin in ("ethusd", "ltcusd", "xrpusd"):
        assert coin not in src
