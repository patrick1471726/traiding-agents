"""
AI MULTI-AGENT TRADING SYSTEM
Execution Agent
Paper Trading Only
"""

import math
from datetime import datetime, timezone

from config import CONFIG
from core.portfolio import Position
from core.risk import RiskManager


class ExecutionAgent:

    def __init__(self, portfolio):

        self.portfolio = portfolio

        self.risk = RiskManager(
            CONFIG.START_CAPITAL,
            CONFIG.MAX_DAILY_LOSS_PERCENT,
            CONFIG.MAX_DRAWDOWN_PERCENT,
            CONFIG.MAX_OPEN_POSITIONS
        )

    def open_position(self, side, price, atr, now=None):
        """
        side:  "LONG" oder "SHORT"
        price: aktueller Kurs
        atr:   aktueller ATR-Wert (bestimmt Stop-Abstand und Positionsgröße)
        now:   Zeitpunkt (nur für Backtests; sonst die aktuelle Zeit)
        """

        # Safety checks

        if not CONFIG.PAPER_TRADING:
            raise RuntimeError("Paper trading is disabled.")

        if CONFIG.LIVE_TRADING:
            raise RuntimeError("Live trading is not supported.")

        if side not in ("LONG", "SHORT"):
            return False

        if not (isinstance(price, (int, float)) and math.isfinite(price)
                and price > 0):
            return False

        if not (isinstance(atr, (int, float)) and math.isfinite(atr)
                and atr > 0):
            return False

        if side == "LONG" and not CONFIG.ALLOW_LONG:
            return False

        if side == "SHORT" and not CONFIG.ALLOW_SHORT:
            return False

        if len(self.portfolio.positions) >= CONFIG.MAX_OPEN_POSITIONS:
            print("[EXECUTION] Maximum positions reached.")
            return False

        # Risikomodul (Tagesverlust, Drawdown-Notbremse)

        now = now or datetime.now(timezone.utc)

        equity = self.portfolio.equity({
            "LONG": price,
            "SHORT": price
        })

        self.risk.update(equity, now.date())

        allowed, reason = self.risk.allow_new_trade(
            len(self.portfolio.positions)
        )

        if not allowed:
            print(f"[EXECUTION] Trade blockiert: {reason}")
            return False

        # Simulated market execution

        if side == "LONG":

            entry_price = (
                price * (1 + CONFIG.SLIPPAGE_RATE)
            )

        else:

            entry_price = (
                price * (1 - CONFIG.SLIPPAGE_RATE)
            )

        # Stop-Abstand aus dem ATR

        stop_distance = CONFIG.ATR_STOP_MULTIPLIER * atr

        if side == "LONG":

            stop = entry_price - stop_distance

            if stop <= 0:
                return False

        else:

            stop = entry_price + stop_distance

        # Positionsgröße: Verlust am Stop (inklusive Gebühren für
        # Kauf und Verkauf) soll dem Risikobudget entsprechen.

        risk_amount = equity * CONFIG.RISK_PER_TRADE_PERCENT

        loss_per_unit = (
            stop_distance
            + entry_price * 2 * CONFIG.FEE_RATE
        )

        quantity = risk_amount / loss_per_unit

        notional = quantity * entry_price

        notional_limit = equity * CONFIG.MAX_POSITION_PERCENT

        cash_limit = (
            self.portfolio.available_cash()
            / (1 + CONFIG.FEE_RATE)
        )

        notional = min(notional, notional_limit, cash_limit)

        if notional < CONFIG.MIN_ORDER_EUR:
            print("[EXECUTION] Order zu klein.")
            return False

        quantity = notional / entry_price

        actual_notional = quantity * entry_price

        entry_fee = (
            actual_notional * CONFIG.FEE_RATE
        )

        # Reserve capital

        required_cash = (
            actual_notional + entry_fee
        )

        if side == "LONG":

            collateral = 0.0

        else:

            collateral = actual_notional

        if required_cash > self.portfolio.cash:
            print("[EXECUTION] Insufficient cash.")
            return False

        self.portfolio.cash -= required_cash

        # Create position

        position = Position(

            side=side,

            entry=entry_price,

            quantity=quantity,

            notional=actual_notional,

            collateral=collateral,

            entry_fee=entry_fee,

            stop=stop,

            trail_distance=stop_distance,

            highest=entry_price,

            lowest=entry_price,

            opened_at=now

        )

        if not self.portfolio.add_position(position):

            self.portfolio.cash += required_cash

            return False

        print("\n[EXECUTION] POSITION OPENED")

        print(f"Direction: {side}")

        print(f"Entry: {entry_price:.4f} EUR")

        print(f"Position: {actual_notional:.2f} EUR")

        print(f"Quantity: {quantity:.6f}")

        print(f"Initial stop: {stop:.4f}")

        print(f"Entry fee: {entry_fee:.4f} EUR")

        return True

    def close_position(self, position, price, reason="MANUAL"):

        if position not in self.portfolio.positions:
            return False

        if price <= 0:
            return False

        # Simulate slippage

        if position.side == "LONG":

            exit_price = (
                price * (1 - CONFIG.SLIPPAGE_RATE)
            )

            gross_pnl = (
                exit_price - position.entry
            ) * position.quantity

        else:

            exit_price = (
                price * (1 + CONFIG.SLIPPAGE_RATE)
            )

            gross_pnl = (
                position.entry - exit_price
            ) * position.quantity

        exit_fee = (
            exit_price
            * position.quantity
            * CONFIG.FEE_RATE
        )

        net_pnl = (
            gross_pnl
            - position.entry_fee
            - exit_fee
        )

        # Settle position

        if position.side == "LONG":

            self.portfolio.cash += (
                exit_price * position.quantity
                - exit_fee
            )

        else:

            self.portfolio.cash += (
                position.collateral
                + gross_pnl
                - exit_fee
            )

        self.portfolio.close_position(
            position,
            net_pnl
        )

        print("\n[EXECUTION] POSITION CLOSED")

        print(f"Direction: {position.side}")

        print(f"Exit: {exit_price:.4f} EUR")

        print(f"Net P/L: {net_pnl:.4f} EUR")

        print(f"Reason: {reason}")

        return True
