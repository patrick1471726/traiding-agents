import numpy as np
import pytest

from core.stress import (block_bootstrap_paths, percentile_table,
                         summarize_paths)


def test_bootstrap_shape_and_determinism():
    r = np.random.default_rng(1).normal(0, 0.01, 500)
    a = block_bootstrap_paths(r, 50, 100, 10, seed=3)
    b = block_bootstrap_paths(r, 50, 100, 10, seed=3)
    assert a.shape == (50, 100) and np.array_equal(a, b)
    assert set(np.round(a.ravel(), 12)) <= set(np.round(r, 12))


def test_bootstrap_keeps_blocks():
    r = np.arange(200, dtype=float)
    p = block_bootstrap_paths(r, 5, 40, 10, seed=0)
    assert np.all(np.diff(p[:, :10], axis=1) == 1)


def test_bootstrap_rejects_short_input():
    with pytest.raises(ValueError):
        block_bootstrap_paths(np.ones(5), 3, 10, 10)


def test_summarize_drawdown_exact():
    paths = np.array([[0.1, -0.5, 0.0]])
    s = summarize_paths(paths)
    assert s["max_dd"][0] == pytest.approx(0.5)
    assert s["final"][0] == pytest.approx(1.1 * 0.5)
    assert not s["killed"][0]


def test_summarize_kill_switch_freezes():
    paths = np.array([[-0.3, 0.5, 0.5]])
    s = summarize_paths(paths, kill_drawdown=0.25)
    assert s["killed"][0] and s["final"][0] == pytest.approx(0.7)
    s2 = summarize_paths(np.array([[0.01] * 3]), kill_drawdown=0.25)
    assert not s2["killed"][0]


def test_percentiles():
    t = percentile_table(np.arange(101), (50, 95))
    assert t[50] == 50 and t[95] == 95


def test_short_research_signs_and_costs():
    import pandas as pd
    from core.short_research import apply_band, simulate_signed
    idx = pd.date_range("2020-01-01", periods=6, freq="D")
    df = pd.DataFrame({"open": [100, 90, 81, 72.9, 65.6, 59.0]}, index=idx)
    tgt = pd.Series([-1.0] * 6, index=idx)
    ret, pos, n = simulate_signed(df, tgt, 0.5, 0.0, cost=0.0, short_daily_cost=0.0)
    assert (pos.iloc[1:] == -0.5).all() and ret.iloc[2] > 0     # Short gewinnt im Fall
    ret2, _, _ = simulate_signed(df, tgt, 0.5, 0.0, cost=0.003, short_daily_cost=0.001)
    assert ret2.iloc[2] < ret.iloc[2]                           # Kosten wirken
    t = pd.Series([0.0, 0.5, 0.52, 0.9, 0.0], index=idx[:5])
    assert list(apply_band(t, 0.1)) == [0.0, 0.5, 0.5, 0.9, 0.0]


def test_signed_target_long_short_range():
    import numpy as np
    import pandas as pd
    from core.short_research import signed_target
    idx = pd.date_range("2020-01-01", periods=400, freq="D")
    c = pd.Series(100 * np.exp(np.linspace(0, -1.5, 400)), index=idx)
    df = pd.DataFrame({"open": c, "high": c * 1.001, "low": c * 0.999, "close": c, "volume": 1.0})
    ls, lo = signed_target(df, True), signed_target(df, False)
    assert ls.iloc[-1] == -1.0 or ls.iloc[-1] < -0.5
    assert lo.iloc[-1] == 0.0
