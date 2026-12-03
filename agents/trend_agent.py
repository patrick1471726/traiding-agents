"""
Trend-Agent: stimmt über mehrere Trendsignale ab (Ensemble).

Jedes Signal ist True/False ("Trend nach oben" ja/nein) nach dem Schluss der
letzten ABGESCHLOSSENEN Tageskerze. Der Anteil der Ja-Stimmen ist die
gewünschte Investitionsquote zwischen 0 und 1. Das Ensemble streut das Risiko,
dass ein einzelner Parameter nur zufällig gut war.

Fester Code, kein LLM.
"""

import pandas as pd

from core.research import donchian, ema_cross, sma_trend

MIN_HISTORY = 250

MEMBERS = (
    ("SMA(50)", lambda d: sma_trend(d, 50)),
    ("SMA(100)", lambda d: sma_trend(d, 100)),
    ("SMA(150)", lambda d: sma_trend(d, 150)),
    ("SMA(200)", lambda d: sma_trend(d, 200)),
    ("EMA(20/100)", lambda d: ema_cross(d, 20, 100)),
    ("EMA(50/200)", lambda d: ema_cross(d, 50, 200)),
    ("Donchian(50/25)", lambda d: donchian(d, 50, 25)),
    ("Donchian(100/50)", lambda d: donchian(d, 100, 50)),
)


# Schnelle Variante für das Demo-Konto: reagiert früher, ist aber anfälliger
# für Fehlsignale (mehr Trades, mehr Gebühren). Nur als Vergleich gedacht.
FAST_MEMBERS = (
    ("SMA(20)", lambda d: sma_trend(d, 20)),
    ("SMA(30)", lambda d: sma_trend(d, 30)),
    ("SMA(50)", lambda d: sma_trend(d, 50)),
    ("EMA(10/30)", lambda d: ema_cross(d, 10, 30)),
    ("EMA(20/50)", lambda d: ema_cross(d, 20, 50)),
    ("Donchian(20/10)", lambda d: donchian(d, 20, 10)),
    ("Donchian(30/15)", lambda d: donchian(d, 30, 15)),
)


class TrendAgent:

    name = "Trend Agent"

    def __init__(self, members=MEMBERS):
        self.members = tuple(members)

    def states(self, df):
        """Stimmen aller Mitglieder je Kerze (1.0 = Trend aufwärts)."""
        return pd.DataFrame(
            {name: fn(df).astype(float) for name, fn in self.members},
            index=df.index,
        )

    def exposure_series(self, df):
        return self.states(df).mean(axis=1)

    def decide(self, df):
        """Entscheidung nach dem Schluss der letzten Kerze von `df`."""
        if len(df) < MIN_HISTORY:
            raise ValueError(
                f"Mindestens {MIN_HISTORY} Tageskerzen nötig, "
                f"erhalten: {len(df)}")
        last = self.states(df).iloc[-1]
        return {
            "exposure": float(last.mean()),
            "votes": {name: bool(v) for name, v in last.items()},
            "asof": df.index[-1],
        }
