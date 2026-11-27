from datetime import date

import pytest

from core.risk import RiskManager

D1, D2 = date(2026, 1, 5), date(2026, 1, 6)


def rm():
    return RiskManager(300.0, 0.02, 0.10, 3)


def test_ok_at_start():
    r = rm()
    r.update(300.0, D1)
    assert r.allow_new_trade(0) == (True, "OK")


def test_daily_loss_blocks_including_unrealized():
    r = rm()
    r.update(300.0, D1)
    r.update(293.9, D1)           # -6.1 EUR >= 2 % von 300
    ok, reason = r.allow_new_trade(0)
    assert not ok and "Tagesverlust" in reason


def test_daily_loss_resets_next_day():
    r = rm()
    r.update(300.0, D1)
    r.update(293.0, D1)
    assert not r.allow_new_trade(0)[0]
    r.update(293.0, D2)           # neuer Tag, neuer Startwert
    assert r.allow_new_trade(0)[0]


def test_loss_just_below_limit_allowed():
    r = rm()
    r.update(300.0, D1)
    r.update(294.5, D1)           # -5.5 < 6
    assert r.allow_new_trade(0)[0]


def test_kill_switch_triggers_and_stays_after_recovery():
    r = rm()
    r.update(300.0, D1)
    r.update(268.0, D1)           # -10.7 % unter Hoch
    assert r.kill_switch
    r.update(300.0, D2)           # Erholung hebt Sperre NICHT auf
    ok, reason = r.allow_new_trade(0)
    assert not ok and "Notbremse" in reason


def test_manual_reset_works():
    r = rm()
    r.update(300.0, D1)
    r.update(268.0, D1)
    r.reset_kill_switch()
    r.update(268.0, D2)
    assert r.allow_new_trade(0)[0]


def test_peak_tracks_gains():
    r = rm()
    r.update(300.0, D1)
    r.update(350.0, D1)
    r.update(314.0, D2)           # 10.3 % unter Hoch 350
    assert r.kill_switch


def test_max_positions():
    r = rm()
    r.update(300.0, D1)
    assert not r.allow_new_trade(3)[0]
    assert r.allow_new_trade(2)[0]


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), -1.0, None])
def test_invalid_equity_blocks(bad):
    r = rm()
    r.update(300.0, D1)
    r.update(bad, D1)
    assert not r.allow_new_trade(0)[0]


def test_invalid_config_raises():
    with pytest.raises(ValueError):
        RiskManager(0, 0.02, 0.1, 3)
    with pytest.raises(ValueError):
        RiskManager(300, float("nan"), 0.1, 3)
