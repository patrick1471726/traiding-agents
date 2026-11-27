"""
Trailing-Stop-Agent (korrigierte Version)

Unterschiede zur alten Version:
- Der Trailing-Abstand ist FEST (position.trail_distance, wird beim Eröffnen
  einmal gesetzt). Vorher wurde er jede Kerze aus |entry - stop| neu berechnet,
  wodurch der Stop bei Break-even einfror.
- Optionale Break-even-Regel: Sobald der Kurs weit genug gelaufen ist, wird der
  Stop mindestens auf Einstieg + Gebührenpuffer gezogen.
- Der Stop bewegt sich nur in günstige Richtung.
- Kein print, sondern logging.

WICHTIG: Ein Stop garantiert keinen Gewinn. Bei Kurslücken wird zum
schlechteren Preis (Eröffnungskurs) ausgestiegen.
"""

import logging
import math

log = logging.getLogger(__name__)


class TrailingStopAgent:

    def __init__(self, breakeven_trigger=1.0, breakeven_buffer_pct=0.002):
        # breakeven_trigger: Vielfaches von trail_distance, ab dem der Stop
        # auf Break-even (plus Puffer für Gebühren/Slippage) gezogen wird.
        # None = Break-even-Regel aus.
        self.breakeven_trigger = breakeven_trigger
        self.breakeven_buffer_pct = breakeven_buffer_pct

    @staticmethod
    def _valid(candle):
        values = (candle.open, candle.high, candle.low, candle.close)
        if not all(isinstance(v, (int, float)) and math.isfinite(v) and v > 0
                   for v in values):
            return False
        return candle.high >= candle.low

    def update(self, position, candle):
        """Gibt den Ausstiegspreis zurück, wenn der Stop ausgelöst wurde,
        sonst None. Aktualisiert position.stop/highest/lowest."""

        if position.side not in ("LONG", "SHORT"):
            return None
        if not self._valid(candle):
            return None
        distance = position.trail_distance
        if not (isinstance(distance, (int, float)) and math.isfinite(distance)
                and distance > 0):
            raise ValueError("position.trail_distance muss > 0 sein")

        long = position.side == "LONG"

        # 1. Bestehenden Stop zuerst prüfen (konservativ, keine Annahme
        #    über die Reihenfolge von Hoch und Tief innerhalb der Kerze).
        if long and candle.low <= position.stop:
            log.info("LONG-Stop ausgelöst")
            return min(candle.open, position.stop)
        if not long and candle.high >= position.stop:
            log.info("SHORT-Stop ausgelöst")
            return max(candle.open, position.stop)

        # 2. Stop nachziehen
        buf = position.entry * self.breakeven_buffer_pct
        if long:
            position.highest = max(position.highest, candle.high)
            new_stop = position.highest - distance
            if (self.breakeven_trigger is not None and
                    position.highest - position.entry
                    >= self.breakeven_trigger * distance):
                new_stop = max(new_stop, position.entry + buf)
            position.stop = max(position.stop, new_stop)
        else:
            position.lowest = min(position.lowest, candle.low)
            new_stop = position.lowest + distance
            if (self.breakeven_trigger is not None and
                    position.entry - position.lowest
                    >= self.breakeven_trigger * distance):
                new_stop = min(new_stop, position.entry - buf)
            position.stop = min(position.stop, new_stop)

        return None
