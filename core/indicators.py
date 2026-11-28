"""
Einfache Indikatoren, nur mit pandas (keine zusätzliche Bibliothek nötig).
Alle Funktionen verwenden nur Daten bis einschließlich der jeweiligen Kerze.
"""

import pandas as pd


def ema(series, period):
    """Exponentieller gleitender Durchschnitt."""
    return series.ewm(span=period, adjust=False, min_periods=period).mean()


def atr(df, period=14):
    """Average True Range (Wilder): durchschnittliche Schwankung pro Kerze."""
    prev_close = df["close"].shift(1)
    true_range = pd.concat(
        [
            df["high"] - df["low"],
            (df["high"] - prev_close).abs(),
            (df["low"] - prev_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    return true_range.ewm(
        alpha=1.0 / period, adjust=False, min_periods=period
    ).mean()


def donchian_high(df, period):
    """Höchster Hochkurs der VORHERIGEN `period` Kerzen (ohne aktuelle)."""
    return df["high"].rolling(period).max().shift(1)
