"""Hebel-Konto (nur Simulation): isolierte Margin-Position mit Hebel 10.
Höchstens eine Position. Verlust je Trade ist durch die hinterlegte Margin begrenzt.
Annahmen: Liquidation bei Gegenbewegung von LIQ_SHARE/Hebel, Leihgebühr pro Tag auf die Position,
Handelsgebühr + Preisabweichung auf die Positionsgröße (wie beim Spot-Konto)."""

LEVERAGE = 10
LIQ_SHARE = 0.85
BORROW_PER_DAY = 0.0003
FEE = 0.0025
SLIP = 0.0005


class MarginAccount:
    def __init__(self, cash, leverage=LEVERAGE):
        self.cash = float(cash)          # freies Geld
        self.lev = leverage
        self.pos = None                  # dict: side, qty, entry, margin, best, opened
        self.fees_paid = self.borrow_paid = 0.0
        self.closed_trades = 0

    def equity(self, price):
        if not self.pos:
            return self.cash
        p = self.pos
        pnl = p["side"] * p["qty"] * (price - p["entry"])
        return self.cash + p["margin"] + pnl

    def liq_price(self):
        p = self.pos
        return p["entry"] * (1 - p["side"] * LIQ_SHARE / self.lev)

    def open(self, side, margin, price, when=""):
        if self.pos or side not in (1, -1) or margin <= 0 or margin > self.cash or price <= 0:
            return None
        px = price * (1 + SLIP * side)
        notional = margin * self.lev
        fee = notional * FEE
        if margin + fee > self.cash:
            return None
        qty = notional / px
        self.cash -= margin + fee
        self.fees_paid += fee
        self.pos = {"side": side, "qty": qty, "entry": px, "margin": margin, "best": px, "opened": str(when)}
        return {"action": "OPEN", "side": "LONG" if side == 1 else "SHORT", "price": px,
                "notional": notional, "margin": margin, "fee": fee, "pnl": 0.0, "when": str(when)}

    def charge_borrow(self, days):
        if self.pos and days > 0:
            p = self.pos
            cost = p["qty"] * p["entry"] * BORROW_PER_DAY * days
            self.cash -= min(cost, max(self.cash, 0))
            self.borrow_paid += cost

    def close(self, price, why, when=""):
        if not self.pos:
            return None
        p = self.pos
        px = price * (1 - SLIP * p["side"])
        pnl = p["side"] * p["qty"] * (px - p["entry"])
        fee = p["qty"] * px * FEE
        liquidated = why == "LIQUIDATION"
        back = 0.0 if liquidated else max(0.0, p["margin"] + pnl - fee)
        self.cash += back
        self.fees_paid += 0.0 if liquidated else fee
        self.pos = None
        self.closed_trades += 1
        net = (back - p["margin"]) if not liquidated else -p["margin"]
        return {"action": "CLOSE", "side": "LONG" if p["side"] == 1 else "SHORT", "price": px,
                "notional": p["qty"] * px, "margin": p["margin"], "fee": 0.0 if liquidated else fee,
                "pnl": net, "why": why, "when": str(when)}

    def to_dict(self):
        return {"cash": self.cash, "pos": self.pos, "fees_paid": self.fees_paid,
                "borrow_paid": self.borrow_paid, "closed_trades": self.closed_trades, "lev": self.lev}

    def load_dict(self, d):
        self.cash, self.pos, self.lev = float(d["cash"]), d["pos"], d.get("lev", LEVERAGE)
        self.fees_paid, self.borrow_paid = float(d["fees_paid"]), float(d["borrow_paid"])
        self.closed_trades = int(d["closed_trades"])
