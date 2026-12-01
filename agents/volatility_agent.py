"""
Volatilitäts-Agent: verkleinert die Position, wenn der Markt wild schwankt.

Skalierung = Zielschwankung / gemessene Schwankung, höchstens 1.
Bei unbrauchbaren Daten (NaN, 0) ist die Skalierung 0 (lieber nicht investiert).
"""

import math

import pandas as pd


def realized_vol(df, window=20):
    """Jährlich hochgerechnete Schwankung der Tagesrenditen."""
    return df["close"].pct_change().rolling(window).std() * math.sqrt(365)


class VolatilityAgent:

    name = "Volatility Agent"

    def __init__(self, target_vol=0.5, window=20):
        if not (target_vol > 0 and math.isfinite(target_vol)):
            raise ValueError("target_vol muss > 0 sein")
        self.target_vol = target_vol
        self.window = window

    def scale_series(self, df):
        vol = realized_vol(df, self.window)
        scale = (self.target_vol / vol).clip(upper=1.0)
        return scale.where(vol > 0).fillna(0.0)

    def scale(self, df):
        return float(self.scale_series(df).iloc[-1])
