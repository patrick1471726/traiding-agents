"""
Risikomodul: feste Regeln, kein LLM, hat immer das letzte Wort.

Regeln:
1. Tagesverlustlimit: Verlust seit Tagesbeginn (Eigenkapital-basiert, also
   inklusive offener Positionen) >= Limit -> keine neuen Trades bis zum
   nächsten Tag (UTC).
2. Drawdown-Notbremse: Eigenkapital fällt um >= Limit unter sein Hoch
   -> keine neuen Trades. Bleibt gesperrt, bis reset_kill_switch() von Hand
   aufgerufen wird.
3. Maximale Zahl offener Positionen.
4. Ungültige Werte (NaN, <= 0) -> Sperre (im Zweifel nicht handeln).
"""

import math
from datetime import date


class RiskManager:

    def __init__(self, start_capital, max_daily_loss_pct,
                 max_drawdown_pct, max_open_positions):
        for name, v in (("start_capital", start_capital),
                        ("max_daily_loss_pct", max_daily_loss_pct),
                        ("max_drawdown_pct", max_drawdown_pct)):
            if not (isinstance(v, (int, float)) and math.isfinite(v) and v > 0):
                raise ValueError(f"{name} muss > 0 sein")
        if max_open_positions < 1:
            raise ValueError("max_open_positions muss >= 1 sein")

        self.max_daily_loss_pct = max_daily_loss_pct
        self.max_drawdown_pct = max_drawdown_pct
        self.max_open_positions = max_open_positions

        self.peak_equity = float(start_capital)
        self.day = None
        self.day_start_equity = float(start_capital)
        self.equity = float(start_capital)
        self.kill_switch = False
        self.kill_reason = ""
        self.invalid_data = False

    def update(self, equity, today):
        """Mit aktuellem Eigenkapital und dem heutigen Datum aufrufen."""
        if not (isinstance(equity, (int, float)) and math.isfinite(equity)
                and equity >= 0) or not isinstance(today, date):
            self.invalid_data = True
            return
        self.invalid_data = False

        if self.day != today:
            self.day = today
            self.day_start_equity = float(equity)

        self.equity = float(equity)
        self.peak_equity = max(self.peak_equity, self.equity)

        drawdown = (self.peak_equity - self.equity) / self.peak_equity
        if drawdown >= self.max_drawdown_pct and not self.kill_switch:
            self.kill_switch = True
            self.kill_reason = (
                f"Drawdown {drawdown * 100:.1f} % >= "
                f"{self.max_drawdown_pct * 100:.1f} %"
            )

    def daily_loss(self):
        return max(0.0, self.day_start_equity - self.equity)

    def allow_new_trade(self, open_positions):
        """Gibt (erlaubt, Grund) zurück."""
        if self.invalid_data:
            return False, "Ungültige Daten, kein Handel"
        if self.kill_switch:
            return False, f"Notbremse aktiv: {self.kill_reason}"
        limit = self.day_start_equity * self.max_daily_loss_pct
        if self.daily_loss() >= limit:
            return False, "Tagesverlustlimit erreicht"
        if open_positions >= self.max_open_positions:
            return False, "Maximale Anzahl Positionen erreicht"
        return True, "OK"

    def reset_kill_switch(self):
        """Nur von Hand aufrufen, nachdem du die Ursache geprüft hast."""
        self.kill_switch = False
        self.kill_reason = ""
        self.peak_equity = self.equity
