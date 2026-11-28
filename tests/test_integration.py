"""Zusammenspiel: Execution + Portfolio + Trailing Stop + Risikomodul."""
from types import SimpleNamespace as NS

import pytest

from config import CONFIG
from core.execution import ExecutionAgent
from core.portfolio import Portfolio
from core.trailing_stop import TrailingStopAgent

ATR = 1.0          # bei Kurs 100 -> Stop-Abstand 2 (2 %)


def setup():
    pf = Portfolio()
    return pf, ExecutionAgent(pf)


def candle(o, h, l):
    return NS(open=o, high=h, low=l, close=o)


@pytest.fixture
def short_allowed():
    object.__setattr__(CONFIG, "ALLOW_SHORT", True)
    yield
    object.__setattr__(CONFIG, "ALLOW_SHORT", False)


def test_open_long_uses_atr_stop_and_risk_sizing():
    pf, ex = setup()
    assert ex.open_position("LONG", 100.0, ATR)
    p = pf.positions[0]
    assert p.trail_distance == pytest.approx(CONFIG.ATR_STOP_MULTIPLIER * ATR)
    assert p.stop == pytest.approx(p.entry - p.trail_distance)
    # Verlust am Stop (inkl. Gebühren) ~ 1 % von 300 = 3 EUR
    loss = p.quantity * (p.trail_distance + p.entry * 2 * CONFIG.FEE_RATE)
    assert loss == pytest.approx(3.0, rel=1e-6)


def test_loss_at_stop_is_close_to_risk_budget():
    pf, ex = setup()
    ex.open_position("LONG", 100.0, ATR)
    p = pf.positions[0]
    ex.close_position(p, p.stop)
    assert -3.3 < pf.history[0]["pnl"] < -2.9


def test_position_size_is_capped():
    pf, ex = setup()
    ex.open_position("LONG", 100.0, 0.05)       # sehr enger Stop
    p = pf.positions[0]
    assert p.notional <= 300 * CONFIG.MAX_POSITION_PERCENT + 1e-9


def test_short_is_blocked_by_default():
    pf, ex = setup()
    assert ex.open_position("SHORT", 100.0, ATR) is False


def test_short_stop_above_entry(short_allowed):
    pf, ex = setup()
    assert ex.open_position("SHORT", 100.0, ATR)
    assert pf.positions[0].stop > pf.positions[0].entry


@pytest.mark.parametrize("side", ["LONG", "SHORT"])
def test_cash_change_equals_net_pnl(side, short_allowed):
    pf, ex = setup()
    ex.open_position(side, 100.0, ATR)
    ex.close_position(pf.positions[0], 100.0)
    assert not pf.positions
    assert pf.cash - CONFIG.START_CAPITAL == pytest.approx(pf.history[0]["pnl"])
    assert pf.history[0]["pnl"] < 0


def test_trailing_stop_exit_through_execution():
    pf, ex = setup()
    ex.open_position("LONG", 100.0, ATR)
    p = pf.positions[0]
    ts = TrailingStopAgent(breakeven_buffer_pct=0.006)
    for high in [103, 106, 109, 112]:
        assert ts.update(p, candle(high - 1, high, high - 0.5)) is None
    assert p.stop > p.entry
    exit_price = ts.update(p, candle(108, 109, 90))
    assert exit_price is not None and exit_price > p.entry
    ex.close_position(p, exit_price, "TRAILING_STOP")
    assert pf.history[0]["pnl"] > 0


def test_daily_loss_limit_blocks_third_trade():
    pf, ex = setup()
    for _ in range(2):
        assert ex.open_position("LONG", 100.0, ATR)
        p = pf.positions[0]
        ex.close_position(p, p.stop)
    assert pf.cash < CONFIG.START_CAPITAL - 5.9
    assert ex.open_position("LONG", 100.0, ATR) is False
    assert not pf.positions


def test_only_one_position_at_a_time():
    pf, ex = setup()
    assert ex.open_position("LONG", 100.0, ATR)
    assert ex.open_position("LONG", 100.0, ATR) is False


@pytest.mark.parametrize("price,atr", [
    (0, 1.0), (-5, 1.0), (100.0, 0), (100.0, -1), (100.0, float("nan")),
    (float("nan"), 1.0), (100.0, float("inf")),
])
def test_invalid_inputs_rejected(price, atr):
    pf, ex = setup()
    assert ex.open_position("LONG", price, atr) is False


def test_unknown_side_rejected():
    pf, ex = setup()
    assert ex.open_position("FLAT", 100.0, ATR) is False


def test_stop_below_zero_rejected():
    pf, ex = setup()
    assert ex.open_position("LONG", 1.0, 5.0) is False     # Stop wäre < 0


def test_live_trading_flag_raises():
    pf, ex = setup()
    object.__setattr__(CONFIG, "LIVE_TRADING", True)
    try:
        with pytest.raises(RuntimeError):
            ex.open_position("LONG", 100.0, ATR)
    finally:
        object.__setattr__(CONFIG, "LIVE_TRADING", False)


def test_kill_switch_blocks_trades():
    from datetime import datetime, timezone
    pf, ex = setup()
    today = datetime.now(timezone.utc).date()
    ex.risk.update(300.0, today)
    ex.risk.update(260.0, today)
    assert ex.risk.kill_switch
    pf.cash = 260.0
    assert ex.open_position("LONG", 100.0, ATR) is False
