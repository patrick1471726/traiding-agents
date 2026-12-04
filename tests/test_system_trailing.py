import pytest

from core.system_account import SystemAccount


def acc(side):
    a = SystemAccount(300.0)
    a.open(side, 15.0, 100.0, "t")
    e = a.pos["entry"]
    a.pos.update({"stop": e * (1 - side * 0.05), "tp": e * (1 + side * 0.15), "deadline": 0.0, "max_hold_s": 86400})
    return a


@pytest.mark.parametrize("side", [1, -1])
def test_stop_follows_and_never_moves_back(side):
    a = acc(side)
    e = a.pos["entry"]
    assert a.check(e * (1 + side * 0.09), 0.0) is None
    s = a.pos["stop"]
    assert s == pytest.approx(e * (1 + side * 0.09) * (1 - side * 0.05))
    assert a.check(e * (1 + side * 0.06), 60.0) is None
    assert a.pos["stop"] == s


@pytest.mark.parametrize("side", [1, -1])
def test_exit_after_breakeven_is_not_a_loss(side):
    a = acc(side)
    e = a.pos["entry"]
    a.check(e * (1 + side * 0.03), 0.0)
    ev = a.check(a.pos["stop"], 60.0)
    assert ev["why"] == "STOPP"
    assert a.cash - 300.0 >= 0


@pytest.mark.parametrize("side", [1, -1])
def test_signal_exit_only_when_signal_turns(side):
    a = acc(side)
    e = a.pos["entry"]
    assert a.signal_exit(side * 0.3, 0.2, e) is None
    assert a.signal_exit(-side * 0.1, 0.2, e) is None
    assert a.signal_exit(-side * 0.25, 0.2, e)["why"] == "SIGNAL"
    assert a.pos is None
