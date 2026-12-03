"""Risk Gate: der EINZIGE Weg zu einer Order. Jeder Trade wird unabhängig geprüft, das Veto gilt immer.
Positionsgröße kommt aus dem Stop-Abstand und dem Risikobudget, nicht aus der Margin. Kein Martingale."""

from dataclasses import dataclass, field

LEVERAGE_MAX = 10
MARGIN_SHARE = 0.05            # höchstens 5 % des aktuellen Kontostands als Margin
RISK_PER_TRADE = 0.05          # höchstens 5 % des Kontos Verlust je Trade (Stop erreicht, inkl. Kosten); Vorgabe des Nutzers
DAILY_LOSS_LIMIT = 0.05        # ab 5 % Tagesverlust keine neuen Trades
MAX_DRAWDOWN = 0.30            # Notfallabschaltung
COOLDOWN_AFTER = 3             # Verluste in Folge
COOLDOWN_MIN = 60
COST_ONE_WAY = 0.0030          # Gebühr 0,25 % + Preisabweichung 0,05 % je Seite (Bitvavo-Annahme)
MIN_REWARD_RISK = 1.3          # Gewinn/Verlust nach Kosten
LIQ_FRACTION = 0.85            # Liquidation bei 85 % von 1/Hebel


@dataclass
class GateResult:
    approved: bool
    margin: float = 0.0
    leverage: int = 0
    notional: float = 0.0
    risk_eur: float = 0.0
    reward_risk: float = 0.0
    reasons: list = field(default_factory=list)


def evaluate(side, entry, stop, take_profit, equity, day_start_equity, peak_equity, consec_losses,
             minutes_since_loss=1e9, leverage=LEVERAGE_MAX, halted=False, open_positions=0, borrow_per_day=0.0003,
             hold_days=0.25):
    """Prüft einen Trade und berechnet die erlaubte Größe. side: +1 Long, -1 Short."""
    r = []
    if halted:
        return GateResult(False, reasons=["Handel gestoppt (technischer Fehler oder Notabschaltung)"])
    if open_positions >= 1:
        return GateResult(False, reasons=["es ist schon eine Position offen"])
    if equity <= 1.0:
        return GateResult(False, reasons=["Konto leer"])
    if equity < peak_equity * (1 - MAX_DRAWDOWN):
        return GateResult(False, reasons=[f"Notbremse: Rückgang vom Höchststand über {MAX_DRAWDOWN:.0%}"])
    if equity < day_start_equity * (1 - DAILY_LOSS_LIMIT):
        return GateResult(False, reasons=[f"Tagesverlustlimit {DAILY_LOSS_LIMIT:.0%} erreicht"])
    if consec_losses >= COOLDOWN_AFTER and minutes_since_loss < COOLDOWN_MIN:
        return GateResult(False, reasons=[f"Pause nach {consec_losses} Verlusten in Folge"])
    if stop is None or stop <= 0:
        return GateResult(False, reasons=["Stop-Loss fehlt (Pflicht)"])
    if side not in (1, -1) or entry <= 0:
        return GateResult(False, reasons=["ungültige Order"])
    if (side == 1 and not stop < entry) or (side == -1 and not stop > entry):
        return GateResult(False, reasons=["Stop liegt auf der falschen Seite"])
    lev = max(1, min(int(leverage), LEVERAGE_MAX))
    stop_dist = abs(entry - stop) / entry
    liq_dist = LIQ_FRACTION / lev
    if stop_dist >= liq_dist * 0.8:
        return GateResult(False, reasons=[f"Stop ({stop_dist:.2%}) zu nah an der Liquidation ({liq_dist:.2%})"])
    tp_dist = abs(take_profit - entry) / entry if take_profit else 0.0
    cost = 2 * COST_ONE_WAY + borrow_per_day * hold_days
    gain, loss = tp_dist - cost, stop_dist + cost
    rr = gain / loss if loss > 0 else 0.0
    if gain <= 0 or rr < MIN_REWARD_RISK:
        return GateResult(False, reward_risk=rr, reasons=[
            f"Gewinn/Verlust nach Kosten zu schlecht ({rr:.2f}, nötig {MIN_REWARD_RISK}); Kosten je Runde {cost:.2%}"])
    shrink = 1.0 if consec_losses < 2 else max(0.25, 1.0 / (2 ** (consec_losses - 1)))     # nie größer nach Verlusten; Untergrenze 25 %, sonst bliebe das Konto nach vielen Verlusten für immer unter der Mindestgröße
    risk_eur = equity * RISK_PER_TRADE * shrink
    notional = min(risk_eur / loss, equity * MARGIN_SHARE * lev * shrink)
    margin = notional / lev
    if margin < 1.0:
        return GateResult(False, reasons=["Position unter der Mindestgröße"])
    return GateResult(True, margin, lev, notional, notional * loss, rr, r + [
        f"Stop {stop_dist:.2%}, Ziel {tp_dist:.2%}, Gewinn/Verlust nach Kosten {rr:.2f}",
        f"Risiko {notional * loss:.2f} € = {notional * loss / equity:.2%} des Kontos, Margin {margin:.2f} €"])
