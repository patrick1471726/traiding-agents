"""
Zusätzliche Bremsen-Agenten. Jeder liefert pro Tag einen Faktor zwischen 0 und 1,
der den Anteil nur VERKLEINERN kann. Alle rechnen rein rückwärtsgerichtet
(Tag t nutzt nur Daten bis t), reine Zahlen, kein LLM.
"""

import numpy as np
import pandas as pd

from agents.volatility_agent import realized_vol


class ShockAgent:
    """Reagiert auf Kurseinbrüche: starker Tagesverlust oder Dreitagesverlust
    senkt den Anteil für ein paar Tage, auch wenn die Trendregeln noch
    langsam sind."""

    name = "Shock Agent"

    def __init__(self, day_drop=0.10, three_day_drop=0.15, hold_days=5,
                 factor=0.5):
        self.day_drop = day_drop
        self.three_day_drop = three_day_drop
        self.hold_days = hold_days
        self.factor = factor

    def multiplier_series(self, df):
        close = df["close"]
        shock = ((close.pct_change(1) <= -self.day_drop)
                 | (close.pct_change(3) <= -self.three_day_drop))
        active = shock.astype(float).rolling(self.hold_days, min_periods=1).max()
        return (1.0 - (1.0 - self.factor) * active.fillna(0.0)).clip(0, 1)


class VolSpikeAgent:
    """Kurzfristige Schwankung (5 Tage) viel höher als die langfristige
    (60 Tage): der Markt kippt in einen unruhigen Zustand."""

    name = "Vol Spike Agent"

    def __init__(self, ratio=2.0, short=5, long=60, factor=0.5):
        self.ratio, self.short, self.long, self.factor = ratio, short, long, factor

    def multiplier_series(self, df):
        short = realized_vol(df, self.short)
        long = realized_vol(df, self.long)
        spike = (short > self.ratio * long) & (long > 0)
        return pd.Series(np.where(spike, self.factor, 1.0), index=df.index)


class DeepDrawdownAgent:
    """Bärenmarkt-Filter: Kurs mehr als `depth` unter dem Hoch der letzten
    365 Tage. Dann wird der Anteil halbiert."""

    name = "Deep Drawdown Agent"

    def __init__(self, depth=0.40, window=365, factor=0.5):
        self.depth, self.window, self.factor = depth, window, factor

    def multiplier_series(self, df):
        high = df["close"].rolling(self.window, min_periods=30).max()
        deep = (1.0 - df["close"] / high) >= self.depth
        return pd.Series(np.where(deep, self.factor, 1.0), index=df.index)


class OverextensionAgent:
    """Überhitzungs-Filter: Kurs weit über dem 200-Tage-Durchschnitt
    (Blasen-Spitzen enden oft mit einem scharfen Rückgang). Dann wird der
    Anteil verkleinert. Rein rückwärtsgerichtet."""

    name = "Overextension Agent"

    def __init__(self, ratio=2.0, window=200, factor=0.5):
        self.ratio, self.window, self.factor = ratio, window, factor

    def multiplier_series(self, df):
        sma = df["close"].rolling(self.window, min_periods=self.window).mean()
        hot = df["close"] > self.ratio * sma
        return pd.Series(np.where(hot, self.factor, 1.0), index=df.index)


REGISTRY = {"shock": ShockAgent, "volspike": VolSpikeAgent,
            "drawdown": DeepDrawdownAgent, "overext": OverextensionAgent}


def make_brakes(names):
    return [REGISTRY[n]() for n in names]


def combined_series(brakes, df):
    out = pd.Series(1.0, index=df.index)
    for b in brakes:
        out = out * b.multiplier_series(df).reindex(df.index).fillna(1.0)
    return out.clip(0.0, 1.0)
