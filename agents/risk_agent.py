"""
Risiko-Agent: normaler Code mit festen Regeln, kein LLM, hat das letzte Wort.

Er bekommt die gewünschte Investitionsquote der anderen Agents und gibt die
erlaubte Zielquote zurück. Regeln (in dieser Reihenfolge):

1. Ungültige Eingaben (NaN, negativ, ...)            -> Position halten
2. Kursdaten zu alt                                   -> Position halten
3. Notbremse: Verlust vom Höchststand >= Grenze       -> alles verkaufen, gesperrt
   (bleibt gesperrt, bis reset_kill_switch() von Hand aufgerufen wird)
4. Zielquote = Wunsch x Claude-Bremse x Höchstquote   (Bremse nur 0..1)
5. Eigenkapital gestern -> heute um >= Tagesverlust    -> keine Käufe
6. Kleine Änderungen (unter dem Band) oder Orders unter
   dem Mindestbetrag werden nicht ausgeführt (spart Gebühren)
"""

import math
from dataclasses import dataclass, field


@dataclass
class RiskDecision:
    target: float
    trade: bool
    reasons: list = field(default_factory=list)
    kill_switch: bool = False


class RiskAgent:

    name = "Risk Agent"

    def __init__(self, max_exposure, max_drawdown, max_daily_loss,
                 rebalance_band, min_order_eur, max_data_age_days=2,
                 max_buy_step=None, max_sell_step=None):
        for label, v in (("max_exposure", max_exposure),
                         ("max_drawdown", max_drawdown),
                         ("max_daily_loss", max_daily_loss),
                         ("rebalance_band", rebalance_band),
                         ("min_order_eur", min_order_eur)):
            if not (isinstance(v, (int, float)) and math.isfinite(v) and v > 0):
                raise ValueError(f"{label} muss > 0 sein")
        if max_exposure > 1:
            raise ValueError("max_exposure darf höchstens 1 sein")

        if max_buy_step is not None and not (
                isinstance(max_buy_step, (int, float))
                and 0 < max_buy_step <= 1):
            raise ValueError("max_buy_step muss zwischen 0 und 1 liegen")
        if max_sell_step is not None and not (
                isinstance(max_sell_step, (int, float))
                and 0 < max_sell_step <= 1):
            raise ValueError("max_sell_step muss zwischen 0 und 1 liegen")
        self.max_sell_step = max_sell_step
        self.max_buy_step = max_buy_step
        self.max_exposure = max_exposure
        self.max_drawdown = max_drawdown
        self.max_daily_loss = max_daily_loss
        self.rebalance_band = rebalance_band
        self.min_order_eur = min_order_eur
        self.max_data_age_days = max_data_age_days

        self.peak_equity = None
        self.last_equity = None
        self.kill_switch = False
        self.kill_reason = ""

    # ---------- Zustand speichern ----------

    def to_dict(self):
        return {"peak_equity": self.peak_equity,
                "last_equity": self.last_equity,
                "kill_switch": self.kill_switch,
                "kill_reason": self.kill_reason}

    def load_dict(self, d):
        self.peak_equity = d.get("peak_equity")
        self.last_equity = d.get("last_equity")
        self.kill_switch = bool(d.get("kill_switch", False))
        self.kill_reason = str(d.get("kill_reason", ""))

    def reset_kill_switch(self, equity):
        """Nur von Hand, nachdem die Ursache geprüft wurde."""
        self.kill_switch = False
        self.kill_reason = ""
        self.peak_equity = equity

    # ---------- Entscheidung ----------

    @staticmethod
    def _ok(x, lo, hi):
        return isinstance(x, (int, float)) and math.isfinite(x) and lo <= x <= hi

    def review(self, desired, equity, current_exposure, today, data_date,
               llm_multiplier=1.0):
        hold = lambda why: RiskDecision(
            target=current_exposure if self._ok(current_exposure, 0, 1) else 0.0,
            trade=False, reasons=[why], kill_switch=self.kill_switch)

        # 1. Eingaben
        if not (self._ok(desired, 0.0, 1.0)
                and self._ok(current_exposure, 0.0, 1.0 + 1e-9)
                and self._ok(llm_multiplier, 0.0, 1.0)
                and self._ok(equity, 0.0, float("inf")) and equity > 0):
            return hold("Ungültige Eingaben: Position wird gehalten")

        # 2. Datenalter
        if (today - data_date).days > self.max_data_age_days:
            return hold("Kursdaten zu alt: Position wird gehalten")

        # 3. Höchststand und Notbremse
        self.peak_equity = max(self.peak_equity or equity, equity)
        drawdown = (self.peak_equity - equity) / self.peak_equity
        if drawdown >= self.max_drawdown and not self.kill_switch:
            self.kill_switch = True
            self.kill_reason = (f"Verlust vom Höchststand {drawdown * 100:.1f} % "
                                f">= {self.max_drawdown * 100:.1f} %")

        previous_equity = self.last_equity
        self.last_equity = equity

        reasons = []
        if self.kill_switch:
            target = 0.0
            reasons.append(f"Notbremse aktiv: {self.kill_reason}")
        else:
            # 4. Zielquote
            target = min(desired * llm_multiplier * self.max_exposure,
                         self.max_exposure)
            if llm_multiplier < 1.0:
                reasons.append(f"Claude-Bremse x{llm_multiplier:g}")

            # 4b. Kaufschritt begrenzen (Verkäufe nie: Ausstieg muss schnell gehen)
            if (self.max_buy_step is not None
                    and target - current_exposure > self.max_buy_step):
                target = current_exposure + self.max_buy_step
                reasons.append(f"Kauf auf {self.max_buy_step:.0%} des Kontos begrenzt")

            # 4c. Verkaufsschritt begrenzen (die Notbremse verkauft immer alles)
            if (self.max_sell_step is not None
                    and current_exposure - target > self.max_sell_step):
                target = current_exposure - self.max_sell_step
                reasons.append(f"Verkauf auf {self.max_sell_step:.0%} des Kontos begrenzt")

            # 5. Tagesverlust: keine Käufe
            if previous_equity and previous_equity > 0:
                day_loss = (previous_equity - equity) / previous_equity
                if day_loss >= self.max_daily_loss and target > current_exposure:
                    target = current_exposure
                    reasons.append(
                        f"Tagesverlust {day_loss * 100:.1f} %: keine Käufe")

        # 6. Band und Mindestbetrag
        delta = target - current_exposure
        order_value = abs(delta) * equity
        exiting = target == 0.0 and current_exposure > 0.0
        if exiting:
            trade = current_exposure * equity >= self.min_order_eur
            if not trade:
                reasons.append("Restbetrag unter Mindestorder: nicht verkauft")
        else:
            trade = (abs(delta) >= self.rebalance_band - 1e-9
                     and order_value >= self.min_order_eur)
            if not trade:
                reasons.append("Änderung zu klein: Position wird gehalten")
        if trade and not reasons:
            reasons.append("Ziel angepasst")
        return RiskDecision(target=target, trade=trade, reasons=reasons,
                            kill_switch=self.kill_switch)
