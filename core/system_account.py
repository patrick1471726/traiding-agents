"""Ein Konto, Long und Short, Hebel 10, isolierte Margin, eine Position mit nachgezogenem Stop-Loss und Ziel (nur Simulation).
Trailing: Der Stop folgt dem besten Kurs im Abstand des Anfangs-Stops und bewegt sich nur in günstige Richtung.
Ab dem halben Abstand im Gewinn liegt er mindestens beim Einstieg plus Kostenpuffer.
Ein Stop garantiert den Preis nicht (Kurssprünge, Prüfung nur einmal pro Minute).
Kein Zeitlimit: Ausstieg über Stop, Ziel, Liquidation oder wenn das Signal klar in die Gegenrichtung dreht."""

from core import risk_gate as rg
from core.margin_account import MarginAccount

BREAKEVEN_AT = 0.5      # Anteil des Stop-Abstands im Gewinn, ab dem auf Einstieg + Kosten gezogen wird
COST_BUFFER = 0.007     # Gebühr + Preisabweichung für Ein- und Ausstieg, plus Leihgebühr


class SystemAccount(MarginAccount):
    def open_trade(self, side, gate, entry, stop, tp, when, max_hold_s, why=""):
        ev = self.open(side, gate.margin, entry, when)
        if not ev:
            return None
        self.pos.update({"stop": stop, "tp": tp, "deadline": 0.0, "max_hold_s": max_hold_s, "why": why})
        return ev

    def trail(self, price):
        """Besten Kurs merken und den Stop nachziehen (nie zurück)."""
        p = self.pos
        s = p["side"]
        if not p.get("trail_dist"):                          # Anfangsabstand einmal festhalten
            p["trail_dist"] = abs(p["entry"] - p["stop"]) / p["entry"]
        d = p["trail_dist"]
        p["best"] = max(p["best"], price) if s == 1 else min(p["best"], price)
        new = p["best"] * (1 - s * d)
        if s * (p["best"] / p["entry"] - 1) >= BREAKEVEN_AT * d:
            floor = p["entry"] * (1 + s * COST_BUFFER)
            new = max(new, floor) if s == 1 else min(new, floor)
        p["stop"] = max(p["stop"], new) if s == 1 else min(p["stop"], new)

    def signal_exit(self, score, threshold, price, when=""):
        """Schließen, wenn das Marktsignal die Einstiegsschwelle in der Gegenrichtung erreicht."""
        if not self.pos or self.pos["side"] * score > -threshold:
            return None
        return self.close(price, "SIGNAL", when)

    def check(self, price, now_ts, when=""):
        """Stop, Ziel und Liquidation mit dem aktuellen Kurs prüfen. Gibt Trade-Ereignis oder None."""
        p = self.pos
        if not p:
            return None
        s = p["side"]
        liq = self.liq_price()
        if (s == 1 and price <= liq) or (s == -1 and price >= liq):
            return self.close(liq, "LIQUIDATION", when)
        if (s == 1 and price <= p["stop"]) or (s == -1 and price >= p["stop"]):
            return self.close(price, "STOPP", when)
        if (s == 1 and price >= p["tp"]) or (s == -1 and price <= p["tp"]):
            return self.close(price, "ZIEL", when)
        self.trail(price)                                    # erst prüfen, dann für die nächste Runde nachziehen
        return None
