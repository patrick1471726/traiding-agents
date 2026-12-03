import datetime as dt

import numpy as np
import pandas as pd
import pytest

import run_leverage as rl
from core.margin_account import MarginAccount


def candle(o, h, l):
    return {"open": o, "high": h, "low": l, "close": o}


def test_open_sizes_position_with_leverage_ten():
    a = MarginAccount(300)
    ev = a.open(1, 15, 100)
    assert ev["notional"] == pytest.approx(150)
    assert a.cash < 285 and a.liq_price() == pytest.approx(ev["price"] * (1 - 0.085))


def test_trailing_stop_exits_with_limited_loss():
    a = MarginAccount(300)
    a.open(1, 15, 100)
    ev = rl.manage_candle(a, candle(100, 101, 95), "t")        # fällt auf 95: Stopp bei ~96
    assert ev and ev["why"] == "STOPP"
    assert -0.6 * 15 < ev["pnl"] < -0.3 * 15                   # etwa -40 % der Margin plus Gebühren
    assert a.cash > 280                                        # Gesamtverlust klein (< 7 % des Kontos)


def test_trailing_stop_locks_in_profit():
    a = MarginAccount(300)
    a.open(1, 15, 100)
    assert rl.manage_candle(a, candle(100, 110, 100), "t1") is None
    ev = rl.manage_candle(a, candle(108, 109, 105), "t2")      # Stopp 110*0.96 = 105.6
    assert ev["why"] == "STOPP" and ev["pnl"] > 0


def test_gap_beyond_liquidation_loses_margin_only():
    a = MarginAccount(300)
    a.open(1, 15, 100)
    ev = rl.manage_candle(a, candle(85, 86, 80), "t")          # Lücke weit unter Liquidation
    assert ev["why"] == "LIQUIDATION" and ev["pnl"] == pytest.approx(-15)
    assert a.cash == pytest.approx(300 - 15 - 15 * 10 * 0.0025 - 0, abs=1.0)
    assert a.pos is None


def test_short_side_symmetry():
    a = MarginAccount(300)
    a.open(-1, 15, 100)
    ev = rl.manage_candle(a, candle(100, 105, 99), "t")        # Stopp bei 100*1.04 = 104
    assert ev["why"] == "STOPP" and ev["pnl"] < 0


def test_margin_shrinks_after_losses_never_grows():
    assert rl.margin_share(0) == rl.margin_share(1) == 0.05
    assert rl.margin_share(2) == 0.025 and rl.margin_share(3) == 0.0125
    assert rl.margin_share(10) == 0.01
    assert all(rl.margin_share(n) <= 0.05 for n in range(20))


def frames(trend):
    idx = pd.date_range("2025-01-01", periods=420, freq="D", tz="UTC")
    c = 100 * np.exp(np.linspace(0, 1.0 * trend, 420))
    d = pd.DataFrame({"open": c, "high": c * 1.001, "low": c * 0.999, "close": c}, index=idx)
    hi = pd.date_range(end=idx[-1] + pd.Timedelta(hours=5), periods=60, freq="h", tz="UTC")
    h = pd.DataFrame({"open": c[-1], "high": c[-1] * 1.001, "low": c[-1] * 0.999, "close": c[-1]}, index=hi)
    return d, h, c[-1]


def test_step_opens_short_in_downtrend_with_five_percent_margin(tmp_path):
    d, h, px = frames(-1)
    now = h.index[-1].to_pydatetime()
    r = rl.step(d, h, px, now, str(tmp_path))
    ev = r["events"][0]
    assert ev["side"] == "SHORT" and ev["margin"] == pytest.approx(300 * 0.05, rel=0.01)
    assert (tmp_path / "trades.csv").exists() and (tmp_path / "state.json").exists()


def test_step_opens_long_in_uptrend(tmp_path):
    d, h, px = frames(1)
    r = rl.step(d, h, px, h.index[-1].to_pydatetime(), str(tmp_path))
    assert r["events"][0]["side"] == "LONG"


def test_entry_candle_does_not_trigger_stop(tmp_path):
    d, h, px = frames(-1)
    now = h.index[-1].to_pydatetime()
    rl.step(d, h, px, now, str(tmp_path))
    # nächste Stunde: neue Kerze davor hatte hohes Hoch vor dem Einstieg -> darf nicht stoppen
    h2 = h.copy()
    h2.iloc[-1, h2.columns.get_loc("high")] = px * 1.2
    h2 = pd.concat([h2, pd.DataFrame({"open": px, "high": px, "low": px, "close": px},
                                     index=[h.index[-1] + pd.Timedelta(hours=1)])])
    r = rl.step(d, h2, px, (h.index[-1] + pd.Timedelta(hours=1)).to_pydatetime(), str(tmp_path))
    assert not [e for e in r["events"] if e["action"] == "CLOSE"]


def test_cooldown_after_stop(tmp_path):
    d, h, px = frames(-1)
    now = h.index[-1].to_pydatetime()
    rl.step(d, h, px, now, str(tmp_path))
    h2 = pd.concat([h, pd.DataFrame({"open": px, "high": px * 1.06, "low": px, "close": px},
                                    index=[h.index[-1] + pd.Timedelta(hours=1)]),
                    pd.DataFrame({"open": px, "high": px, "low": px, "close": px},
                                 index=[h.index[-1] + pd.Timedelta(hours=2)])])
    r = rl.step(d, h2, px, (h.index[-1] + pd.Timedelta(hours=2)).to_pydatetime(), str(tmp_path))
    kinds = [e["action"] for e in r["events"]]
    assert "CLOSE" in kinds and "OPEN" not in kinds            # Pause nach dem Stopp
