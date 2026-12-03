import numpy as np
import pandas as pd

from core import leverage as lv


def frame(c, spread=0.0):
    c = np.asarray(c, float)
    return pd.DataFrame({"open": c, "high": c * (1 + spread), "low": c * (1 - spread), "close": c})


def test_flat_market_costs_only_fees():
    ends, flags = lv.window_outcomes_static(frame(np.full(200, 100.0)), 3, 30)
    assert not flags.any() and (ends < 300).all() and (ends > 280).all()


def test_crash_liquidates_high_leverage_but_not_low():
    c = np.concatenate([np.full(50, 100.0), np.linspace(100, 70, 20), np.full(100, 70.0)])
    ends5, f5 = lv.window_outcomes_static(frame(c), 5, 40)
    ends1, f1 = lv.window_outcomes_static(frame(c), 1, 40)
    assert f5.any() and not f1.any()
    assert ends5[f5].max() < 100


def test_steady_uptrend_gains_scale_with_leverage():
    c = 100 * np.exp(np.linspace(0, 1, 300))
    e1, _ = lv.window_outcomes_static(frame(c), 1, 30)
    e3, _ = lv.window_outcomes_static(frame(c), 3, 30)
    assert np.median(e3) > np.median(e1) > 300


def test_short_loses_in_uptrend():
    c = 100 * np.exp(np.linspace(0, 1, 300))
    e, _ = lv.window_outcomes_static(frame(c), 1, 30, side="short")
    assert np.median(e) < 300


def test_returns_model_ruin_and_summary():
    r = np.full(200, -0.05)
    ends, ruin = lv.window_outcomes_returns(r, 3, 30)
    assert ruin.all() and (ends == 0).all()
    s = lv.summarize(ends, ruin)
    assert s["p_total_loss"] == 1.0 and s["p_target"] == 0.0
