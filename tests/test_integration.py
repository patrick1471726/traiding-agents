"""Zusammenspiel: Execution + Portfolio + Trailing Stop + Risikomodul."""
from types import SimpleNamespace as NS

import pytest

from config import CONFIG
from core.execution import ExecutionAgent
from core.portfolio import Portfolio
from core.trailing_stop import TrailingStopAgent


def setup():
    pf = Portfolio()
    return pf, ExecutionAgent(pf)


def candle(o, h, l):
    return NS(open=o, high=h, low=l, close=o)


def test_open_long_sets_stop_and_distance():
    pf, ex = setup()
    assert ex.open_position("LONG", 100.0)
    p = pf.positions[0]
    assert p.stop < p.entry
    assert p.trail_distance == pytest.approx(p.entry - p.stop)
    assert p.trail_distance == pytest.approx(p.entry * CONFIG.TRAILING_RISK_PERCENT)
    assert p.notional == pytest.approx(30.0, rel=1e-3)   # 10 % von 300


def test_open_short_sets_stop_above_entry():
    pf, ex = setup()
    assert ex.open_position("SHORT", 100.0)
    p = pf.positions[0]
    assert p.stop > p.entry


@pytest.mark.parametrize("side", ["LONG", "SHORT"])
def test_cash_change_equals_net_pnl(side):
    pf, ex = setup()
    ex.open_position(side, 100.0)
    ex.close_position(pf.positions[0], 100.0)
    assert not pf.positions
    assert pf.cash - CONFIG.START_CAPITAL == pytest.approx(pf.history[0]["pnl"])
    assert pf.history[0]["pnl"] < 0        # Gebühren + Slippage kosten Geld


def test_trailing_stop_exit_through_execution():
    pf, ex = setup()
    ex.open_position("LONG", 100.0)
    p = pf.positions[0]
    ts = TrailingStopAgent()
    exit_price = None
    for high in [105, 115, 125, 135]:
        exit_price = ts.update(p, candle(high - 1, high, high - 2))
        assert exit_price is None
    assert p.stop > p.entry                # Stop liegt im Gewinn
    exit_price = ts.update(p, candle(120, 121, 100))   # Kurs fällt durch den Stop
    assert exit_price is not None and exit_price > p.entry
    ex.close_position(p, exit_price, "TRAILING_STOP")
    assert pf.history[0]["pnl"] > 0


def test_daily_loss_limit_blocks_third_trade():
    pf, ex = setup()
    for _ in range(2):
        assert ex.open_position("LONG", 100.0)
        p = pf.positions[0]
        ex.close_position(p, p.stop)       # jeder Trade verliert am Stop
    assert pf.cash < CONFIG.START_CAPITAL - 5.9
    assert ex.open_position("LONG", 100.0) is False
    assert not pf.positions


def test_max_open_positions():
    pf, ex = setup()
    for _ in range(CONFIG.MAX_OPEN_POSITIONS):
        assert ex.open_position("LONG", 100.0)
    assert ex.open_position("LONG", 100.0) is False


def test_invalid_inputs_rejected():
    pf, ex = setup()
    assert ex.open_position("LONG", 0) is False
    assert ex.open_position("LONG", -5) is False
    assert ex.open_position("FLAT", 100.0) is False


def test_live_trading_flag_raises():
    pf, ex = setup()
    object.__setattr__(CONFIG, "LIVE_TRADING", True)
    try:
        with pytest.raises(RuntimeError):
            ex.open_position("LONG", 100.0)
    finally:
        object.__setattr__(CONFIG, "LIVE_TRADING", False)


def test_kill_switch_blocks_trades():
    pf, ex = setup()
    from datetime import datetime, timezone
    today = datetime.now(timezone.utc).date()
    ex.risk.update(300.0, today)
    ex.risk.update(260.0, today)           # -13 %
    assert ex.risk.kill_switch
    pf.cash = 260.0
    assert ex.open_position("LONG", 100.0) is False
