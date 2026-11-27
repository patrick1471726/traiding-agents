
"""
AI MULTI-AGENT TRADING SYSTEM
Portfolio Management
Version 1.1
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from config import CONFIG


@dataclass
class Position:

    side: str

    entry: float

    quantity: float

    notional: float

    collateral: float

    entry_fee: float

    stop: float

    trail_distance: float

    highest: float

    lowest: float

    opened_at: datetime


class Portfolio:

    def __init__(self):

        self.initial_capital = CONFIG.START_CAPITAL

        self.cash = CONFIG.START_CAPITAL

        self.positions = []

        self.history = []

        self.daily_pnl = 0.0

        self.peak_equity = CONFIG.START_CAPITAL

        self.max_drawdown = 0.0

    def unrealized_pnl(self, prices):

        total = 0.0

        for position in self.positions:

            price = prices.get(position.side)

            if price is None:
                continue

            if position.side == "LONG":

                pnl = (
                    price - position.entry
                ) * position.quantity

            else:

                pnl = (
                    position.entry - price
                ) * position.quantity

            total += pnl

        return total

    def equity(self, prices):

        total = self.cash

        for position in self.positions:

            price = prices.get(position.side)

            if price is None:
                continue

            if position.side == "LONG":

                total += (
                    position.quantity * price
                )

            else:

                total += (
                    position.collateral
                    + (
                        position.entry - price
                    ) * position.quantity
                )

        return total

    def update_drawdown(self, prices):

        current_equity = self.equity(prices)

        self.peak_equity = max(
            self.peak_equity,
            current_equity
        )

        if self.peak_equity > 0:

            drawdown = (
                self.peak_equity - current_equity
            ) / self.peak_equity

            self.max_drawdown = max(
                self.max_drawdown,
                drawdown
            )

    def available_cash(self):

        return self.cash

    def open_positions(self):

        return len(self.positions)

    def add_position(self, position):

        if len(self.positions) >= CONFIG.MAX_OPEN_POSITIONS:

            print("[PORTFOLIO] Maximum positions reached.")

            return False

        self.positions.append(position)

        return True

    def close_position(self, position, pnl):

        if position not in self.positions:
            return False

        self.positions.remove(position)

        self.daily_pnl += pnl

        self.history.append({

            "side": position.side,

            "entry": position.entry,

            "quantity": position.quantity,

            "pnl": pnl,

            "closed_at": datetime.now().isoformat()

        })

        return True

    def report(self, prices):

        print("\n========== PORTFOLIO ==========")

        print(
            f"Startkapital: "
            f"{self.initial_capital:.2f} EUR"
        )

        print(
            f"Verfügbares Kapital: "
            f"{self.cash:.2f} EUR"
        )

        print(
            f"Gesamtvermögen: "
            f"{self.equity(prices):.2f} EUR"
        )

        print(
            f"Offener Gewinn/Verlust: "
            f"{self.unrealized_pnl(prices):.2f} EUR"
        )

        print(
            f"Offene Positionen: "
            f"{len(self.positions)}"
        )

        print(
            f"Geschlossene Trades: "
            f"{len(self.history)}"
        )

        print(
            f"Maximaler Drawdown: "
            f"{self.max_drawdown * 100:.2f}%"
        )

        print("================================")
