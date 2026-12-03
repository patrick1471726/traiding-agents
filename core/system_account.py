"""Ein Konto, Long und Short, Hebel 10, isolierte Margin, eine Position mit festem Stop-Loss und Ziel (nur Simulation)."""

from core import risk_gate as rg
from core.margin_account import MarginAccount


class SystemAccount(MarginAccount):
    def open_trade(self, side, gate, entry, stop, tp, when, max_hold_s, why=""):
        ev = self.open(side, gate.margin, entry, when)
        if not ev:
            return None
        self.pos.update({"stop": stop, "tp": tp, "deadline": 0.0, "max_hold_s": max_hold_s, "why": why})
        return ev

    def check(self, price, now_ts, when=""):
        """Stop, Ziel, Zeitlimit und Liquidation mit dem aktuellen Kurs prüfen. Gibt Trade-Ereignis oder None."""
        p = self.pos
        if not p:
            return None
        s = p["side"]
        if not p.get("deadline"):
            p["deadline"] = now_ts + p["max_hold_s"]
        liq = self.liq_price()
        if (s == 1 and price <= liq) or (s == -1 and price >= liq):
            return self.close(liq, "LIQUIDATION", when)
        if (s == 1 and price <= p["stop"]) or (s == -1 and price >= p["stop"]):
            return self.close(price, "STOPP", when)
        if (s == 1 and price >= p["tp"]) or (s == -1 and price <= p["tp"]):
            return self.close(price, "ZIEL", when)
        if now_ts >= p["deadline"]:
            return self.close(price, "ZEIT", when)
        return None
