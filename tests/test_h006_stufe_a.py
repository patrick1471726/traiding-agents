"""H-006 Stufe A mit künstlichen Tageskerzen: Spezifikation, kein Vorgriff, Notbremse aus, Benchmark 23 %, Ablauf."""

import json
import os

import numpy as np
import pandas as pd
import pytest

from agents.trend_agent import TrendAgent
from config import CONFIG
from core.bot import TradingBot
from core.bot_backtest import desired_exposures
from forschung.code import h006_stufe_a as H
from forschung.code.h003_stufe_a import constant_account, load


def _csv(path, n=1650, seed=11, crash=False):
    rng = np.random.default_rng(seed)
    r = rng.normal(0.0008, 0.035, n)
    if crash:
        r[700:760] = -0.02                                   # langer Einbruch: > 30 % Rückgang auch bei 50 % Anteil
    c = 1000 * np.exp(np.cumsum(r))
    o = np.r_[c[0], c[:-1]]
    idx = pd.date_range("2022-08-01", periods=n, freq="D", tz="UTC")
    pd.DataFrame({"open": o, "high": np.maximum(o, c) * 1.01, "low": np.minimum(o, c) * 0.99, "close": c,
                  "volume": 1.0}, index=idx).to_csv(path, float_format="%.8f")


@pytest.fixture
def df(tmp_path):
    _csv(tmp_path / "x.csv")
    return load(str(tmp_path / "x.csv"))[0]


def test_gleich_strategie_a_ohne_trend(df):
    """w(t) entspricht Strategie A, deren Trend-Agent immer 'ja' sagt."""
    bot = TradingBot(trend=TrendAgent(members=(("immer", lambda d: pd.Series(True, index=d.index)),)))
    np.testing.assert_allclose(H.desired_vol(df).to_numpy(), desired_exposures(df, bot).to_numpy(), equal_nan=True)


def test_formel_und_grenzen(df):
    w = H.desired_vol(df)
    i = 400
    x = df["close"].iloc[:i].pct_change().iloc[-20:]
    sigma = x.std(ddof=1) * np.sqrt(365)
    from agents.brake_agents import combined_series, make_brakes
    brake = combined_series(make_brakes(("shock",)), df).iloc[i - 1]
    assert brake in (0.5, 1.0)
    assert w.iloc[i] == pytest.approx(min(1.0, 0.5 / sigma) * brake)
    assert w.iloc[:250].isna().all() and ((w.iloc[250:] >= 0) & (w.iloc[250:] <= 1)).all()
    _, start, V = H.run_variant(df)
    e = V["exposure"].loc[start:]
    assert e.min() >= 0 and e.max() <= CONFIG.BOT_MAX_EXPOSURE + CONFIG.BOT_REBALANCE_BAND


def test_ohne_vorgriff(df):
    full = H.desired_vol(df)
    part = H.desired_vol(df.iloc[:900])
    np.testing.assert_array_equal(part.to_numpy(), full.iloc[:900].to_numpy())


def test_notbremse_aus_nur_in_forschung(tmp_path):
    _csv(tmp_path / "c.csv", crash=True)
    d = load(str(tmp_path / "c.csv"))[0]
    des, start, V = H.run_variant(d)
    from forschung.code.h003_stufe_a import run_bot
    mit = run_bot(d, des)                                   # Live-Risiko-Agent: Notbremse würde auslösen
    assert mit["kill_day"] is not None and V["kill_day"] is None
    assert CONFIG.BOT_MAX_DRAWDOWN == 0.30                  # Konfiguration unverändert


def test_benchmark_23_prozent(df):
    start = df.index[250]
    eq, n = constant_account(df, start, H.FIX, band=H.FIX_BAND)
    assert H.FIX == 0.23 and H.FIX_BAND == 0.05 and n >= 2
    from core.paper_account import PaperAccount
    acc = PaperAccount(CONFIG.START_CAPITAL, fee=CONFIG.FEE_RATE, slippage=CONFIG.SLIPPAGE_RATE)
    k0 = df.index.get_loc(start)
    for i in range(k0, len(df)):                            # unabhängige Nachrechnung der Regel
        o = float(df["open"].iloc[i])
        if i == k0 or abs(acc.exposure(o) - 0.23) > 0.05:
            acc.rebalance(0.23, o)
    assert eq.iloc[-1] == pytest.approx(acc.equity(float(df["close"].iloc[-1])))


def test_holm_streng_acht():
    assert H.holm_strict([0.001, 0.004, 0.003, 0.002]) == pytest.approx([0.008, 0.020, 0.018, 0.014])


def test_ganzer_lauf_kein_ueberschreiben(tmp_path, monkeypatch):
    _csv(tmp_path / "x.csv")
    monkeypatch.setenv("BTC_FILE", str(tmp_path / "x.csv"))
    monkeypatch.setenv("OUT", str(tmp_path / "out"))
    monkeypatch.setattr(H, "N_BOOT", 200)
    monkeypatch.setattr(H, "N_RANDOM", 5)
    assert H.main() == 0
    res = json.load(open(tmp_path / "out" / "stufe_a.json"))
    assert res["parameter"]["risiko"] == {"max_drawdown": 1.0}
    assert {"a_buy_and_hold", "b_gleiche_quote", "c_fest_23", "d_strategie_a"} <= set(res["beschreibung"])
    with pytest.raises(SystemExit):
        H.main()


def test_nur_btc_kein_abruf():
    src = open(os.path.join(os.path.dirname(H.__file__), "h006_stufe_a.py"), encoding="utf-8").read().lower()
    for word in ("ethusd", "ltcusd", "xrpusd", "fetch_history", "requests"):
        assert word not in src
