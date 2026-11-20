
"""
AI MULTI-AGENT TRADING SYSTEM
Market Analyst Agent
Version 1.1
"""

from dataclasses import dataclass
from statistics import mean


@dataclass
class MarketAnalysis:

    trend: str

    short_average: float

    long_average: float

    momentum: float

    confidence: float

    message: str


class MarketAnalystAgent:

    def __init__(self):

        self.short_period = 10

        self.long_period = 20

    def analyze(self, prices):

        if len(prices) < self.long_period:

            return MarketAnalysis(
                trend="INSUFFICIENT_DATA",
                short_average=0.0,
                long_average=0.0,
                momentum=0.0,
                confidence=0.0,
                message="Nicht genügend Kursdaten."
            )

        # Kursdaten überprüfen

        if any(
            not isinstance(p, (int, float))
            or p <= 0
            for p in prices
        ):

            raise ValueError("Ungültige Kursdaten.")

        # Gleitende Durchschnitte

        short_average = mean(
            prices[-self.short_period:]
        )

        long_average = mean(
            prices[-self.long_period:]
        )

        # Momentum berechnen

        momentum = (
            (prices[-1] / prices[-5]) - 1
        ) * 100

        # Trend erkennen

        if short_average > long_average:

            trend = "UPTREND"

        elif short_average < long_average:

            trend = "DOWNTREND"

        else:

            trend = "SIDEWAYS"

        # Stärke der Abweichung

        difference = abs(
            short_average - long_average
        ) / long_average

        confidence = min(
            difference * 1000,
            100
        )

        message = (
            f"Trend: {trend} | "
            f"Momentum: {momentum:.2f}% | "
            f"Confidence: {confidence:.2f}%"
        )

        result = MarketAnalysis(

            trend=trend,

            short_average=short_average,

            long_average=long_average,

            momentum=momentum,

            confidence=confidence,

            message=message
        )

        print("\n[MARKET ANALYST]")

        print(result.message)

        return result
