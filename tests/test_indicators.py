import numpy as np
import pandas as pd
import pytest

from core.indicators import atr, donchian_high, ema


def frame(highs, lows, closes):
    idx = pd.date_range("2024-01-01", periods=len(closes), freq="1h", tz="UTC")
    return pd.DataFrame({"open": closes, "high": highs, "low": lows,
                         "close": closes, "volume": 1.0}, index=idx)


def test_ema_of_constant_is_constant():
    s = pd.Series([5.0] * 30)
    assert ema(s, 10).dropna().iloc[-1] == pytest.approx(5.0)


def test_ema_needs_warmup():
    assert ema(pd.Series(range(1, 30), dtype=float), 10).iloc[:9].isna().all()


def test_atr_constant_range():
    n = 40
    df = frame([11.0] * n, [9.0] * n, [10.0] * n)
    assert atr(df, 14).iloc[-1] == pytest.approx(2.0)


def test_atr_includes_gap():
    # Kurslücke: Vortag-Schluss 10, neue Kerze komplett bei 20..21
    n = 30
    highs, lows, closes = [11.0] * n, [9.0] * n, [10.0] * n
    highs[-1], lows[-1], closes[-1] = 21.0, 20.0, 20.5
    df = frame(highs, lows, closes)
    assert atr(df, 14).iloc[-1] > atr(df.iloc[:-1], 14).iloc[-1] + 0.5


def test_donchian_excludes_current_candle():
    highs = [1, 2, 3, 4, 5, 100]
    df = frame(highs, [0] * 6, [1] * 6)
    d = donchian_high(df, 3)
    assert d.iloc[5] == 5          # nicht 100
    assert np.isnan(d.iloc[2])
