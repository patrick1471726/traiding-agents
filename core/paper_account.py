"""
Papierkonto (Spot, nur Long) mit Gebühren und Slippage.
Es wird nichts bei einer Börse gehandelt.
"""

import math


class PaperAccount:

    def __init__(self, cash, btc=0.0, fee=0.0025, slippage=0.0005):
        for label, v in (("cash", cash), ("btc", btc)):
            if not (isinstance(v, (int, float)) and math.isfinite(v) and v >= 0):
                raise ValueError(f"{label} muss >= 0 sein")
        for label, v in (("fee", fee), ("slippage", slippage)):
            if not (isinstance(v, (int, float)) and math.isfinite(v)
                    and 0 <= v < 0.1):
                raise ValueError(f"{label} unplausibel")
        self.cash = float(cash)
        self.btc = float(btc)
        self.fee = fee
        self.slippage = slippage
        self.fees_paid = 0.0
        self.trade_count = 0

    def equity(self, price):
        return self.cash + self.btc * price

    def exposure(self, price):
        eq = self.equity(price)
        return self.btc * price / eq if eq > 0 else 0.0

    def rebalance(self, target, price, now=None):
        """Bringt den Bitcoin-Anteil auf `target`. Gibt den Trade zurück."""
        if not (isinstance(price, (int, float)) and math.isfinite(price)
                and price > 0):
            raise ValueError("Ungültiger Preis")
        if not (0.0 <= target <= 1.0):
            raise ValueError("Zielquote muss zwischen 0 und 1 liegen")

        equity = self.equity(price)
        delta = target * equity - self.btc * price      # in Euro zum Mittelkurs

        if delta > 0:
            px = price * (1 + self.slippage)
            qty = min(delta / px, self.cash / (px * (1 + self.fee)))
            if qty <= 0:
                return None
            cost = qty * px
            fee = cost * self.fee
            self.cash -= cost + fee
            self.btc += qty
            side = "BUY"
        elif delta < 0:
            px = price * (1 - self.slippage)
            qty = min(-delta / px, self.btc)
            if qty <= 0:
                return None
            proceeds = qty * px
            fee = proceeds * self.fee
            self.cash += proceeds - fee
            self.btc -= qty
            if self.btc < 1e-12:
                self.btc = 0.0
            side = "SELL"
        else:
            return None

        self.cash = max(self.cash, 0.0)
        self.fees_paid += fee
        self.trade_count += 1
        return {"time": str(now) if now is not None else "", "side": side,
                "qty": qty, "price": px, "fee": fee, "value": qty * px}

    def to_dict(self):
        return {"cash": self.cash, "btc": self.btc,
                "fees_paid": self.fees_paid, "trade_count": self.trade_count}

    def load_dict(self, d):
        self.cash = float(d["cash"])
        self.btc = float(d["btc"])
        self.fees_paid = float(d.get("fees_paid", 0.0))
        self.trade_count = int(d.get("trade_count", 0))
        for v in (self.cash, self.btc):
            if not (math.isfinite(v) and v >= 0):
                raise ValueError("Ungültiger Kontostand im gespeicherten Zustand")
