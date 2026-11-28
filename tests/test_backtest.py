import numpy as np
import pandas as pd
import pytest

from config import CONFIG
from core.backtest import run_backtest, trend_filter


def make_df(n, seed=1, drift=0.0004, vol=0.01, freq="1h", start="2024-01-01"):
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(drift, vol, n)))
    # Eröffnung weicht leicht vom Vorschluss ab (Kurslücken wie in echten Daten)
    open_ = np.concatenate([[100.0], close[:-1]]) * (
        1 + rng.normal(0, vol / 3, n))
    spread = np.abs(rng.normal(0, vol / 2, n))
    idx = pd.date_range(start, periods=n, freq=freq, tz="UTC")
    return pd.DataFrame({
        "open": open_,
        "high": np.maximum(open_, close) * (1 + spread),
        "low": np.minimum(open_, close) * (1 - spread),
        "close": close,
        "volume": 10.0,
    }, index=idx)


def test_runs_and_money_is_conserved():
    df = make_df(3000)
    r = run_backtest(df)
    s = r["stats"]
    assert s["trades"] > 0
    total_pnl = sum(t["pnl"] for t in r["trades"])
    assert s["final_equity"] == pytest.approx(CONFIG.START_CAPITAL + total_pnl)


def test_no_trades_in_steady_decline():
    n = 1500
    close = 100 * np.exp(-0.001 * np.arange(n))
    df = pd.DataFrame({
        "open": np.concatenate([[100.0], close[:-1]]), "high": close * 1.001,
        "low": close * 0.999, "close": close, "volume": 1.0,
    }, index=pd.date_range("2024-01-01", periods=n, freq="1h", tz="UTC"))
    df["high"] = df[["open", "high"]].max(axis=1)
    r = run_backtest(df)
    assert r["stats"]["trades"] == 0
    assert r["stats"]["final_equity"] == pytest.approx(CONFIG.START_CAPITAL)


def test_single_trade_loss_stays_near_risk_budget():
    r = run_backtest(make_df(6000, seed=3))
    risk = CONFIG.START_CAPITAL * CONFIG.RISK_PER_TRADE_PERCENT
    worst = min(t["pnl"] for t in r["trades"])
    assert worst > -2.5 * risk          # synthetische Daten ohne große Lücken


def test_prefix_invariance_no_lookahead():
    """Ergebnisse vor Zeitpunkt T dürfen nicht von Daten NACH T abhängen."""
    df = make_df(4000, seed=7)
    k = 2500
    full = run_backtest(df)["trades"]
    part = run_backtest(df.iloc[:k])["trades"]
    last = df.index[k - 1]
    part_closed = [t for t in part if t["reason"] != "END"]
    full_closed = [t for t in full if t["exit_time"] <= last]
    key = lambda t: (t["entry_time"], t["exit_time"], round(t["pnl"], 8))
    assert [key(t) for t in part_closed] == [key(t) for t in full_closed]


def test_trend_filter_ignores_unfinished_higher_candle():
    exec_idx = pd.date_range("2024-01-01", periods=24 * 90, freq="1h", tz="UTC")
    daily = make_df(90, seed=2, freq="1D", drift=0.002)
    base = trend_filter(daily, exec_idx, 20)

    changed = daily.copy()
    changed.iloc[60, changed.columns.get_loc("close")] *= 0.2   # Crash am Tag 60
    other = trend_filter(changed, exec_idx, 20)

    day60 = (exec_idx >= daily.index[60]) & (exec_idx < daily.index[61])
    assert (base[day60].to_numpy() == other[day60].to_numpy()).all()
    after = exec_idx >= daily.index[61]
    assert (base[after].to_numpy() != other[after].to_numpy()).any()


def test_filter_blocks_trades_when_higher_trend_is_down():
    exec_df = make_df(2000, seed=4)
    daily = make_df(120, seed=5, freq="1D", drift=-0.01)   # Abwärtstrend
    free = run_backtest(exec_df)["stats"]["trades"]
    filtered = run_backtest(exec_df, filters=[daily])["stats"]["trades"]
    assert filtered < free


def test_entry_happens_at_next_candle_open_with_slippage():
    df = make_df(4000, seed=11)
    r = run_backtest(df)
    assert r["trades"]
    for t in r["trades"]:
        expected = df.loc[t["entry_time"], "open"] * (1 + CONFIG.SLIPPAGE_RATE)
        assert t["entry"] == pytest.approx(expected)
