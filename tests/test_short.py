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
