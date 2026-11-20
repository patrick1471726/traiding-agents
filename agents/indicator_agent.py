
"""
AI MULTI-AGENT TRADING SYSTEM
Advanced Technical Indicator Agent
Version 1.2

Analyzes trend, momentum, volatility and volume.
Paper trading research only.
"""

import pandas as pd
import numpy as np

from ta.trend import (
    EMAIndicator,
    SMAIndicator,
    MACD,
    ADXIndicator,
    CCIIndicator
)

from ta.momentum import (
    RSIIndicator,
    StochasticOscillator,
    WilliamsRIndicator,
    ROCIndicator
)

from ta.volatility import (
    AverageTrueRange,
    BollingerBands,
    DonchianChannel
)

from ta.volume import (
    OnBalanceVolumeIndicator,
    MFIIndicator,
    ChaikinMoneyFlowIndicator
)


class IndicatorAgent:

    def __init__(self):

        self.name = "Advanced Indicator Agent"

    def analyze(self, candles):

        if not isinstance(candles, pd.DataFrame):
            raise TypeError("Candles must be a pandas DataFrame")

        if len(candles) < 200:
            raise ValueError(
                "Mindestens 200 Kerzen werden benötigt."
            )

        df = candles.copy()

        df.columns = [
            str(column).lower()
            for column in df.columns
        ]

        required = [
            "open", "high", "low", "close", "volume"
        ]

        if not all(col in df.columns for col in required):
            raise ValueError("OHLCV columns missing")

        df = df[required].astype(float)

        if not np.isfinite(df.to_numpy()).all():
            raise ValueError("Invalid market data")

        if (df[["open", "high", "low", "close"]] <= 0).any().any():
            raise ValueError("Prices must be positive")

        if (df["volume"] < 0).any():
            raise ValueError("Volume cannot be negative")

        if (df["high"] < df["low"]).any():
            raise ValueError("Invalid candle high/low")

        if (df["high"] < df[["open", "close"]].max(axis=1)).any():
            raise ValueError("Invalid candle high")

        if (df["low"] > df[["open", "close"]].min(axis=1)).any():
            raise ValueError("Invalid candle low")

        close = df["close"]
        high = df["high"]
        low = df["low"]
        volume = df["volume"]

        result = {}

        # ==================================
        # 1. TREND INDICATORS
        # ==================================

        for period in [10, 20, 50, 100, 200]:

            result[f"sma_{period}"] = (
                SMAIndicator(close, period).sma_indicator().iloc[-1]
            )

            result[f"ema_{period}"] = (
                EMAIndicator(close, period).ema_indicator().iloc[-1]
            )

        macd = MACD(close)

        result["macd"] = macd.macd().iloc[-1]
        result["macd_signal"] = macd.macd_signal().iloc[-1]
        result["macd_histogram"] = macd.macd_diff().iloc[-1]

        adx = ADXIndicator(high, low, close)

        result["adx"] = adx.adx().iloc[-1]
        result["plus_di"] = adx.adx_pos().iloc[-1]
        result["minus_di"] = adx.adx_neg().iloc[-1]

        cci = CCIIndicator(high, low, close)

        result["cci"] = cci.cci().iloc[-1]

        # ==================================
        # 2. MOMENTUM INDICATORS
        # ==================================

        for period in [7, 14, 21]:

            result[f"rsi_{period}"] = (
                RSIIndicator(close, period)
                .rsi()
                .iloc[-1]
            )

        stochastic = StochasticOscillator(
            high, low, close
        )

        result["stochastic_k"] = (
            stochastic.stoch().iloc[-1]
        )

        result["stochastic_d"] = (
            stochastic.stoch_signal().iloc[-1]
        )

        result["williams_r"] = (
            WilliamsRIndicator(high, low, close)
            .williams_r()
            .iloc[-1]
        )

        result["roc_10"] = (
            ROCIndicator(close, 10)
            .roc()
            .iloc[-1]
        )

        # ==================================
        # 3. VOLATILITY INDICATORS
        # ==================================

        atr = AverageTrueRange(
            high, low, close
        )

        result["atr"] = atr.average_true_range().iloc[-1]

        result["atr_percent"] = (
            result["atr"] / close.iloc[-1] * 100
        )

        bollinger = BollingerBands(close)

        result["bollinger_high"] = (
            bollinger.bollinger_hband().iloc[-1]
        )

        result["bollinger_low"] = (
            bollinger.bollinger_lband().iloc[-1]
        )

        result["bollinger_width"] = (
            bollinger.bollinger_wband().iloc[-1]
        )

        result["bollinger_position"] = (
            bollinger.bollinger_pband().iloc[-1]
        )

        donchian = DonchianChannel(
            high, low, close
        )

        result["donchian_high"] = (
            donchian.donchian_channel_hband().iloc[-1]
        )

        result["donchian_low"] = (
            donchian.donchian_channel_lband().iloc[-1]
        )

        # ==================================
        # 4. VOLUME INDICATORS
        # ==================================

        result["obv"] = (
            OnBalanceVolumeIndicator(
                close, volume
            ).on_balance_volume().iloc[-1]
        )

        result["mfi"] = (
            MFIIndicator(
                high, low, close, volume
            ).money_flow_index().iloc[-1]
        )

        result["cmf"] = (
            ChaikinMoneyFlowIndicator(
                high, low, close, volume
            ).chaikin_money_flow().iloc[-1]
        )

        # ==================================
        # 5. PRICE STRUCTURE
        # ==================================

        result["price"] = close.iloc[-1]

        result["return_1"] = (
            close.pct_change(1).iloc[-1] * 100
        )

        result["return_5"] = (
            close.pct_change(5).iloc[-1] * 100
        )

        result["return_20"] = (
            close.pct_change(20).iloc[-1] * 100
        )

        result["distance_ema20"] = (
            (close.iloc[-1] / result["ema_20"] - 1) * 100
        )

        result["distance_ema50"] = (
            (close.iloc[-1] / result["ema_50"] - 1) * 100
        )

        # ==================================
        # 6. SIGNAL GROUPS
        # ==================================

        trend_score = 0

        if result["ema_20"] > result["ema_50"]:
            trend_score += 1

        if result["ema_50"] > result["ema_100"]:
            trend_score += 1

        if result["price"] > result["ema_200"]:
            trend_score += 1

        if result["plus_di"] > result["minus_di"]:
            trend_score += 1

        momentum_score = 0

        if result["rsi_14"] > 50:
            momentum_score += 1

        if result["macd_histogram"] > 0:
            momentum_score += 1

        if result["roc_10"] > 0:
            momentum_score += 1

        if result["stochastic_k"] > result["stochastic_d"]:
            momentum_score += 1

        volume_score = 0

        if result["mfi"] > 50:
            volume_score += 1

        if result["cmf"] > 0:
            volume_score += 1

        # ==================================
        # 7. AGENT SUMMARY
        # ==================================

        result["trend_score"] = trend_score
        result["momentum_score"] = momentum_score
        result["volume_score"] = volume_score

        result["trend_direction"] = (
            "BULLISH" if trend_score >= 3
            else "BEARISH" if trend_score <= 1
            else "NEUTRAL"
        )

        result["momentum_direction"] = (
            "BULLISH" if momentum_score >= 3
            else "BEARISH" if momentum_score <= 1
            else "NEUTRAL"
        )

        result["volume_direction"] = (
            "BULLISH" if volume_score == 2
            else "BEARISH" if volume_score == 0
            else "NEUTRAL"
        )

        result["overall_signal"] = (
            "BULLISH"
            if (
                trend_score >= 3
                and momentum_score >= 3
                and volume_score >= 1
            )
            else "BEARISH"
            if (
                trend_score <= 1
                and momentum_score <= 1
                and volume_score <= 1
            )
            else "NEUTRAL"
        )

        # Check all numerical values

        for key, value in result.items():

            if isinstance(value, (int, float, np.number)):

                if not np.isfinite(value):
                    raise ValueError(
                        f"Invalid indicator value: {key}"
                    )

                result[key] = float(value)

        print("\n[INDICATOR AGENT]")

        print("Trend:", result["trend_direction"])
        print("Momentum:", result["momentum_direction"])
        print("Volume:", result["volume_direction"])

        print("Overall:", result["overall_signal"])

        print("Indicators calculated:", len(result))

        return result
