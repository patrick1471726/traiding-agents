import numpy as np
import pandas as pd

import run_active as ra


def candles(closes):
    idx = pd.date_range("2026-01-01", periods=len(closes), freq="h")
    c = pd.Series(closes, index=idx, dtype=float)
    return pd.DataFrame({"open": c, "high": c, "low": c, "close": c})


def test_buys_in_uptrend_in_steps(tmp_path):
    df = candles(100 * np.exp(np.linspace(0, 0.3, 200)))
    r = ra.step_active(df, "2026-01-09 08:00", str(tmp_path))
    assert r["trade"]["side"] == "BUY"
    assert r["trade"]["value"] <= 0.051 * 300 + 1e-6      # höchstens ~5 %


def test_no_trade_in_downtrend(tmp_path):
    df = candles(100 * np.exp(np.linspace(0, -0.3, 200)))
    r = ra.step_active(df, "2026-01-09 08:00", str(tmp_path))
    assert r["trade"] is None


def test_same_hour_not_run_twice(tmp_path):
    df = candles(100 * np.exp(np.linspace(0, 0.3, 200)))
    ra.step_active(df, "h1", str(tmp_path))
    assert ra.step_active(df, "h1", str(tmp_path))["status"] == "schon gelaufen"


def test_drawdown_stop():
    s = pd.Series(100 * np.exp(np.linspace(0, 0.3, 100)))
    assert ra.desired_target(s, 1000, 600) == 0.0
    assert ra.desired_target(s, 1000, 990) == ra.TARGET
