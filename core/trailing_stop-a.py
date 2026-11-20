
"""
AI MULTI-AGENT TRADING SYSTEM
Trailing Stop Loss Agent
Long & Short Support
"""

from dataclasses import dataclass


@dataclass
class Candle:

    open: float
    high: float
    low: float
    close: float


class TrailingStopAgent:

    def update(self, position, candle):

        if position.side not in ("LONG", "SHORT"):
            return None

        if candle.low <= 0 or candle.high <= 0:
            return None

        if candle.high < candle.low:
            return None

        if candle.open <= 0:
            return None

        # 1. Zuerst den bereits bestehenden Stop prüfen.
        # So vermeiden wir eine optimistische Annahme
        # über die Reihenfolge von Hoch und Tief.

        if position.side == "LONG":

            if candle.low <= position.stop:

                exit_price = min(
                    candle.open,
                    position.stop
                )

                print("[TRAILING STOP] LONG ausgelöst!")

                return exit_price

        else:

            if candle.high >= position.stop:

                exit_price = max(
                    candle.open,
                    position.stop
                )

                print("[TRAILING STOP] SHORT ausgelöst!")

                return exit_price

        # 2. Stop anhand der günstigen Kursbewegung anpassen.

        stop_distance = abs(
            position.entry - position.stop
        )

        if stop_distance <= 0:
            return None

        if position.side == "LONG":

            position.highest = max(
                position.highest,
                candle.high
            )

            new_stop = (
                position.highest - stop_distance
            )

            # Stop darf niemals sinken.

            position.stop = max(
                position.stop,
                new_stop
            )

        elif position.side == "SHORT":

            position.lowest = min(
                position.lowest,
                candle.low
            )

            new_stop = (
                position.lowest + stop_distance
            )

            # Stop darf niemals steigen.

            position.stop = min(
                position.stop,
                new_stop
            )

        print(
            f"[TRAILING STOP] {position.side} "
            f"Neuer Stop: {position.stop:.4f}"
        )

        return None
