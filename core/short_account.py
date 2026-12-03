"""Papierkonto mit Long UND Short (nur Simulation). Position `units` ist
vorzeichenbehaftet (negativ = Short). Short-Finanzierung wird täglich auf den
Short-Wert berechnet (ANNAHME 0,02 %/Tag). Bei Bitvavo (Spot) ist Short NICHT möglich."""

import math

FUNDING_PER_DAY = 0.0002


class ShortAccount:
    def __init__(self, cash, fee=0.0025, slippage=0.0005):
        self.cash, self.units = float(cash), 0.0
        self.fee, self.slippage = fee, slippage
        self.fees_paid = self.funding_paid = 0.0
        self.trade_count = 0

    def equity(self, price):
        return self.cash + self.units * price

    def position(self, price):
        eq = self.equity(price)
        return self.units * price / eq if eq > 0 else 0.0

    def charge_funding(self, price, days=1):
        if self.units < 0:
            cost = -self.units * price * FUNDING_PER_DAY * days
            self.cash -= cost
            self.funding_paid += cost

    def rebalance(self, target, price, now=""):
        """Zielposition in Anteilen am Konto (-1..1). Gibt den Trade zurück."""
        if not (isinstance(price, (int, float)) and math.isfinite(price) and price > 0):
            raise ValueError("Ungültiger Preis")
        if not -1.0 <= target <= 1.0:
            raise ValueError("Zielposition muss zwischen -1 und 1 liegen")
        eq = self.equity(price)
        delta_eur = target * eq - self.units * price
        if abs(delta_eur) < 1e-9:
            return None
        buy = delta_eur > 0
        px = price * (1 + self.slippage) if buy else price * (1 - self.slippage)
        qty = abs(delta_eur) / price          # Menge zum Mittelkurs, Abweichung kostet nur Geld
        value = qty * px
        fee = value * self.fee
        if buy:
            self.cash -= value + fee
            self.units += qty
        else:
            self.cash += value - fee
            self.units -= qty
        self.fees_paid += fee
        self.trade_count += 1
        return {"time": str(now), "side": "BUY" if buy else "SELL", "qty": qty,
                "price": px, "fee": fee, "value": value}

    def to_dict(self):
        return {"cash": self.cash, "units": self.units, "fees_paid": self.fees_paid,
                "funding_paid": self.funding_paid, "trade_count": self.trade_count}

    def load_dict(self, d):
        self.cash, self.units = float(d["cash"]), float(d["units"])
        self.fees_paid, self.funding_paid = float(d["fees_paid"]), float(d["funding_paid"])
        self.trade_count = int(d["trade_count"])
