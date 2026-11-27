from types import SimpleNamespace as NS

import pytest

from core.trailing_stop import TrailingStopAgent


def pos(side="LONG", entry=100.0, dist=10.0):
    stop = entry - dist if side == "LONG" else entry + dist
    return NS(side=side, entry=entry, stop=stop, highest=entry,
              lowest=entry, trail_distance=dist)


def candle(o, h, l, c=None):
    return NS(open=o, high=h, low=l, close=c if c is not None else o)


def run(agent, p, highs):
    for h in highs:
        assert agent.update(p, candle(h - 1, h, h - 2)) is None


def test_trailing_distance_stays_constant_long():
    a, p = TrailingStopAgent(breakeven_trigger=None), pos()
    run(a, p, [110, 120, 130, 140, 150])
    assert p.stop == pytest.approx(140.0)  # Hoch 150 - Abstand 10


def test_does_not_freeze_at_entry():
    a, p = TrailingStopAgent(breakeven_trigger=None), pos()
    run(a, p, [110, 200])
    assert p.stop == pytest.approx(190.0)


def test_stop_never_moves_down_long():
    a, p = TrailingStopAgent(breakeven_trigger=None), pos()
    run(a, p, [130])
    before = p.stop
    a.update(p, candle(125, 126, 124))
    assert p.stop == before


def test_stop_never_moves_up_short():
    a, p = TrailingStopAgent(breakeven_trigger=None), pos("SHORT")
    a.update(p, candle(80, 81, 70))
    before = p.stop
    a.update(p, candle(75, 80, 74))
    assert p.stop == before


def test_short_trails_down_with_constant_distance():
    a, p = TrailingStopAgent(breakeven_trigger=None), pos("SHORT")
    for low in [90, 80, 70, 60]:
        assert a.update(p, candle(low + 1, low + 2, low)) is None
    assert p.stop == pytest.approx(70.0)  # Tief 60 + Abstand 10


def test_long_exit_at_stop_when_no_gap():
    a, p = TrailingStopAgent(), pos()
    assert a.update(p, candle(95, 96, 88)) == pytest.approx(90.0)


def test_long_gap_down_exits_at_open_not_stop():
    a, p = TrailingStopAgent(), pos()
    assert a.update(p, candle(80, 85, 78)) == pytest.approx(80.0)


def test_short_gap_up_exits_at_open_not_stop():
    a, p = TrailingStopAgent(), pos("SHORT")
    assert a.update(p, candle(120, 125, 118)) == pytest.approx(120.0)


def test_breakeven_lifts_stop_above_entry_with_buffer():
    a, p = TrailingStopAgent(breakeven_trigger=0.5), pos()
    a.update(p, candle(104, 106, 103))   # Gewinn 6 >= 0.5 * 10
    assert p.stop >= 100.0 * 1.002 - 1e-9


def test_breakeven_short_mirror():
    a, p = TrailingStopAgent(breakeven_trigger=0.5), pos("SHORT")
    a.update(p, candle(96, 97, 94))
    assert p.stop <= 100.0 * (1 - 0.002) + 1e-9


@pytest.mark.parametrize("bad", [
    candle(float("nan"), 10, 9), candle(10, 9, 10), candle(0, 1, 1),
    candle(10, float("inf"), 9),
])
def test_invalid_candle_is_ignored(bad):
    a, p = TrailingStopAgent(), pos()
    before = p.stop
    assert a.update(p, bad) is None
    assert p.stop == before


def test_missing_trail_distance_raises():
    a, p = TrailingStopAgent(), pos(dist=10.0)
    p.trail_distance = 0.0
    with pytest.raises(ValueError):
        a.update(p, candle(100, 101, 99))
