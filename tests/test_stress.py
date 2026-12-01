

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
