import datetime as dt
import os

import pandas as pd

from core.margin_account import MarginAccount
from core.scalp import BAND, LIMIT, STEP, hebel_tick, main_tick
from core.short_account import ShortAccount


def test_main_tick_baut_zum_ziel_auf_und_nimmt_gewinn_mit():
    acc, st = ShortAccount(300.0), {}
    price = 50000.0
    for _ in range(12):                                   # ohne Kursbewegung: nur Aufbau bis zum Ziel
        main_tick(acc, st, price, -0.3)
    assert abs(acc.position(price) + 0.3) < 0.01
    n = acc.trade_count
    p2 = price * 0.995                                    # Kurs fällt 0,5 %: Gewinn mitnehmen (Rückkauf)
    t = main_tick(acc, st, p2, -0.3)
    assert len(t) == 1 and t[0]["side"] == "BUY" and acc.trade_count == n + 1
    assert acc.position(p2) > -0.3 + 0.04


def test_main_tick_hoechstens_ein_trade_und_grenzen():
    acc, st = ShortAccount(300.0), {}
    for i in range(200):
        price = 50000 * (1 + 0.004 * ((-1) ** i))
        out = main_tick(acc, st, price, -0.5)
        assert len(out) <= 1
        assert -LIMIT - 0.02 <= acc.position(price) <= 0.02
    assert acc.position(price) <= 0.0 + 0.02


def test_main_tick_ohne_signal_geht_Richtung_null():
    acc, st = ShortAccount(300.0), {}
    acc.rebalance(-0.2, 50000.0)
    for _ in range(10):
        main_tick(acc, st, 50000.0, 0.0)
    assert abs(acc.position(50000.0)) < 0.01


def test_hebel_tick_gewinn_mitnehmen_und_wiedereinstieg():
    acc, st = MarginAccount(300.0), {}
    ev = hebel_tick(acc, st, 50000.0, -1, "t0", now_ts=1000.0)
    assert ev and ev[0]["action"] == "OPEN" and acc.pos["side"] == -1
    ev = hebel_tick(acc, st, 49700.0, -1, "t1", now_ts=1060.0)        # -0,6 % für Short = Gewinn
    assert ev and ev[0]["action"] == "CLOSE" and ev[0]["why"] == "GEWINN" and ev[0]["pnl"] != 0
    assert hebel_tick(acc, st, 49710.0, -1, "t2", now_ts=1120.0) == []  # noch kein Rücklauf: warten
    ev = hebel_tick(acc, st, 49900.0, -1, "t3", now_ts=1180.0)         # +0,4 % Gegenbewegung: wieder short
    assert ev and ev[0]["action"] == "OPEN"


def test_hebel_tick_stopp_setzt_pause():
    acc, st = MarginAccount(300.0), {}
    hebel_tick(acc, st, 50000.0, -1, "t0", now_ts=1000.0)
    ev = hebel_tick(acc, st, 52200.0, -1, "t1", now_ts=1060.0)         # +4,4 %: Stopp
    assert ev and ev[0]["why"] in ("STOPP", "LIQUIDATION")
    assert st["cooldown_until"] > 1060.0
    assert hebel_tick(acc, st, 52200.0, -1, "t2", now_ts=1120.0) == []


def test_loop_schreibt_dateien(tmp_path, monkeypatch):
    import run_scalp
    idx = pd.date_range("2024-01-01", periods=400, freq="D", tz="UTC")
    candles = pd.DataFrame({"open": range(400), "high": range(400), "low": range(400), "close": range(400)}, index=idx)
    monkeypatch.setattr(run_scalp, "target_position", lambda c: -0.3)
    monkeypatch.setattr(run_scalp, "hebel_signal", lambda c: -1)
    clock = [dt.datetime(2026, 12, 3, 22, 0, tzinfo=dt.timezone.utc)]
    prices = iter([50000, 49700, 49900, 50100, 49600, 49800, 49500] + [49500] * 50)

    def now():
        return clock[0]

    def sleep(_):
        clock[0] += dt.timedelta(seconds=60)

    run_scalp.run_loop(str(tmp_path), lambda: next(prices), lambda: candles, now_fn=now, sleep=sleep, minutes=15)
    assert (tmp_path / "short" / "state.json").exists() and (tmp_path / "hebel" / "state.json").exists()
    assert (tmp_path / "short" / "trades.csv").exists()
    assert (tmp_path / "short" / "journal.csv").exists()
