import numpy as np
import pytest

import run_short as rs
from core.short_account import FUNDING_PER_DAY, ShortAccount
from tests.test_bot import downtrend, uptrend


def test_short_profits_when_price_falls():
    a = ShortAccount(300, fee=0, slippage=0)
    a.rebalance(-0.5, 100)
    assert a.units < 0 and a.position(100) == pytest.approx(-0.5)
    assert a.equity(80) > 300


def test_short_loses_when_price_rises():
    a = ShortAccount(300, fee=0, slippage=0)
    a.rebalance(-0.5, 100)
    assert a.equity(120) < 300


def test_fees_and_funding_cost_money():
    a = ShortAccount(300)
    a.rebalance(-0.5, 100)
    e0 = a.equity(100)
    a.charge_funding(100)
    assert a.funding_paid == pytest.approx(-a.units * 100 * FUNDING_PER_DAY)
    assert a.equity(100) < e0 and a.fees_paid > 0


def test_round_trip_flat_costs_only_fees():
    a = ShortAccount(300)
    a.rebalance(-0.5, 100)
    a.rebalance(0, 100)
    assert a.units == pytest.approx(0, abs=1e-9)
    assert 290 < a.cash < 300


def test_invalid_inputs():
    a = ShortAccount(300)
    with pytest.raises(ValueError):
        a.rebalance(2, 100)
    with pytest.raises(ValueError):
        a.rebalance(0.5, float("nan"))


def test_downtrend_goes_short_in_small_step(tmp_path):
    df = downtrend(420)
    r = rs.run_short_once(df, df.index[-1].date(), str(tmp_path))
    assert r["status"] == "ok" and r["trade"]["side"] == "SELL"
    assert -0.0501 <= r["position"] < 0
    assert rs.run_short_once(df, df.index[-1].date(), str(tmp_path))["status"] == "heute schon gelaufen"


def test_uptrend_goes_long(tmp_path):
    df = uptrend(420)
    r = rs.run_short_once(df, df.index[-1].date(), str(tmp_path))
    assert r["trade"]["side"] == "BUY" and r["position"] > 0


def test_many_trades_per_day_each_at_most_five_percent(tmp_path):
    import datetime as dt
    df = downtrend(420)
    day = df.index[-1]
    res = []
    for h in range(6):
        now = dt.datetime(day.year, day.month, day.day, h, 17, tzinfo=dt.timezone.utc)
        res.append(rs.run_short_once(df, now, str(tmp_path), price=float(df["open"].iloc[-1])))
    trades = [r["trade"] for r in res if r.get("trade")]
    assert len(trades) >= 5                       # mehrere Trades am selben Tag
    for t in trades:
        assert t["value"] <= 0.0505 * 300 * 1.1   # je Trade höchstens ~5 % des Kontos
    assert res[-1]["position"] < -0.2             # Position wächst Schritt für Schritt


def test_same_hour_runs_only_once(tmp_path):
    import datetime as dt
    df = uptrend(420)
    day = df.index[-1]
    now = dt.datetime(day.year, day.month, day.day, 9, 17, tzinfo=dt.timezone.utc)
    rs.run_short_once(df, now, str(tmp_path))
    assert rs.run_short_once(df, now, str(tmp_path))["status"] == "heute schon gelaufen"


def test_24_trades_per_day_each_at_most_five_percent(tmp_path):
    import datetime as dt
    df = downtrend(420)
    day = df.index[-1]
    allt = []
    for h in range(24):
        now = dt.datetime(day.year, day.month, day.day, h, 17, tzinfo=dt.timezone.utc)
        r = rs.run_short_once(df, now, str(tmp_path), price=float(df["open"].iloc[-1]))
        allt += r["trades"]
    assert len(allt) == 24
    eq = float(open(tmp_path / "journal.csv").read().strip().splitlines()[-1].split(",")[2])
    for t in allt:
        assert t["value"] <= 0.0505 * eq * 1.2
    assert eq > 250                                   # Gebühren fressen nicht alles auf


def test_missed_hours_are_caught_up(tmp_path):
    import datetime as dt
    df = downtrend(420)
    day = df.index[-1]
    px = float(df["open"].iloc[-1])
    rs.run_short_once(df, dt.datetime(day.year, day.month, day.day, 0, 17, tzinfo=dt.timezone.utc), str(tmp_path), px)
    r = rs.run_short_once(df, dt.datetime(day.year, day.month, day.day, 3, 17, tzinfo=dt.timezone.utc), str(tmp_path), px)
    assert len(r["trades"]) == 3                      # Stunden 1-3 nachgeholt (Obergrenze 3)


def test_no_more_than_24_trades_a_day(tmp_path):
    import datetime as dt
    df = downtrend(420)
    day = df.index[-1]
    px = float(df["open"].iloc[-1])
    n = 0
    for h in (23, 23):
        r = rs.run_short_once(df, dt.datetime(day.year, day.month, day.day, h, 17 + h * 0, tzinfo=dt.timezone.utc), str(tmp_path), px)
        n += len(r.get("trades", []))
    assert n <= 24
