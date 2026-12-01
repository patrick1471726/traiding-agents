import numpy as np
import pandas as pd
import pytest

from agents.brake_agents import (DeepDrawdownAgent, ShockAgent, VolSpikeAgent,
                                 combined_series, make_brakes)
from core.bot import TradingBot
from core.bot_backtest import desired_exposures


def frame(closes):
    idx = pd.date_range("2020-01-01", periods=len(closes), freq="D")
    c = pd.Series(closes, index=idx, dtype=float)
    return pd.DataFrame({"open": c.shift(1).fillna(c), "high": c * 1.001,
                         "low": c * 0.999, "close": c, "volume": 1.0})


def crash_df():
    c = list(100 * np.exp(np.linspace(0, 1.5, 300)))
    c += [c[-1] * 0.85] + [c[-1] * 0.85 * 1.001 ** i for i in range(1, 60)]
    return frame(c)


def test_shock_triggers_for_hold_days_only():
    df = crash_df()
    m = ShockAgent().multiplier_series(df)
    assert m.iloc[299] == 1.0 and m.iloc[300] == 0.5
    assert m.iloc[304] == 0.5 and m.iloc[305] == 1.0


def test_vol_spike_and_drawdown_agents():
    rng = np.random.default_rng(0)
    calm = list(100 * np.exp(np.cumsum(rng.normal(0, 0.005, 200))))
    wild = list(calm[-1] * np.exp(np.cumsum(rng.normal(0, 0.08, 6))))
    df = frame(calm + wild)
    assert VolSpikeAgent().multiplier_series(df).iloc[-1] == 0.5
    assert VolSpikeAgent().multiplier_series(df).iloc[150] == 1.0
    down = frame(list(np.linspace(100, 50, 400)))
    assert DeepDrawdownAgent().multiplier_series(down).iloc[-1] == 0.5
    assert DeepDrawdownAgent().multiplier_series(down).iloc[40] == 1.0


@pytest.mark.parametrize("cls", [ShockAgent, VolSpikeAgent, DeepDrawdownAgent])
def test_brakes_causal_and_bounded(cls):
    df = crash_df()
    full = cls().multiplier_series(df)
    cut = cls().multiplier_series(df.iloc[:330])
    pd.testing.assert_series_equal(full.iloc[:330], cut, check_names=False)
    assert full.min() >= 0 and full.max() <= 1


def test_combined_never_increases():
    df = crash_df()
    comb = combined_series(make_brakes(["shock", "volspike", "drawdown"]), df)
    assert comb.max() <= 1.0 and (comb <= ShockAgent().multiplier_series(df)).all()
    assert (combined_series([], df) == 1.0).all()


def test_bot_with_brake_reduces_exposure_after_shock():
    df = crash_df()
    plain = TradingBot(window=None, brakes=[])
    braked = TradingBot(window=None, brakes=[ShockAgent()])
    a = plain.desired(df.iloc[:301])["exposure"]
    b = braked.desired(df.iloc[:301])["exposure"]
    assert b == pytest.approx(a * 0.5) and b < a


def test_fast_path_matches_stepwise_with_brakes():
    df = crash_df()
    bot = TradingBot(window=None, brakes=make_brakes(["shock", "volspike"]))
    fast = desired_exposures(df, bot)
    for i in (260, 301, 305, 330):
        assert fast.iloc[i] == pytest.approx(bot.desired(df.iloc[:i])["exposure"])
