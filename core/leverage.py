"""Hebel-Rechnung: Was passiert mit 300 EUR in N Tagen bei Hebel L?
Zwei Modelle auf historischen Kursen (alle überlappenden Zeitfenster):
 1. Dauerposition (Long oder Short) mit Hebel L: Liquidation, wenn der Kurs gegen die Position
    um LIQ_SHARE/L zieht (Tagestiefs/-hochs zählen). LIQ_SHARE ist eine ANNAHME (Puffer der Börse).
 2. Bot-Renditen (Tagesrenditen der Strategie) mit Hebel L; totaler Verlust, wenn das Konto unter
    10 % des Starts fällt.
Kosten: Leihgebühr pro Tag auf den geliehenen Teil (ANNAHME), Liquidationsgebühr 2 % der Position.
"""

import numpy as np

LIQ_SHARE = 0.85
BORROW_PER_DAY = 0.0003
LIQ_FEE = 0.02
RUIN_LEVEL = 0.10


def window_outcomes_static(df, lev, days, side="long", start_capital=300.0):
    """Endwert je Fenster (Dauerposition mit Hebel). df: open/high/low/close, Tageskerzen."""
    close = df["close"].to_numpy(float)
    high, low = df["high"].to_numpy(float), df["low"].to_numpy(float)
    out, liq = [], []
    for i in range(0, len(close) - days):
        entry = close[i]
        seg_c = close[i + 1:i + days + 1]
        if side == "long":
            worst = low[i + 1:i + days + 1].min() / entry - 1
            ret = seg_c[-1] / entry - 1
        else:
            worst = -(high[i + 1:i + days + 1].max() / entry - 1)
            ret = -(seg_c[-1] / entry - 1)
        borrow = BORROW_PER_DAY * days * max(lev - 1, 0) if side == "long" else BORROW_PER_DAY * days * lev
        if worst <= -LIQ_SHARE / lev and lev > 1.0 or (lev == 1.0 and side == "short" and worst <= -LIQ_SHARE):
            end = start_capital * max(0.0, 1 - LIQ_SHARE - LIQ_FEE * lev)
            liq.append(True)
        else:
            end = start_capital * max(0.0, 1 + lev * ret - borrow - 0.003 * lev)
            liq.append(False)
        out.append(end)
    return np.array(out), np.array(liq)


def window_outcomes_returns(returns, lev, days, start_capital=300.0):
    """Endwert je Fenster, wenn die Tagesrenditen der Strategie mit `lev` multipliziert werden."""
    r = np.asarray(returns, float)
    out, ruin = [], []
    for i in range(0, len(r) - days):
        eq = start_capital
        dead = False
        for x in r[i:i + days]:
            eq *= 1 + lev * x - BORROW_PER_DAY * max(lev - 1, 0)
            if eq <= start_capital * RUIN_LEVEL:
                eq, dead = 0.0, True
                break
        out.append(eq)
        ruin.append(dead)
    return np.array(out), np.array(ruin)


def summarize(ends, flags, target=3000.0, start_capital=300.0):
    return {
        "p_total_loss": float(np.mean(flags)),
        "p_lost_half": float(np.mean(ends <= start_capital * 0.5)),
        "p_gain": float(np.mean(ends > start_capital)),
        "p_target": float(np.mean(ends >= target)),
        "median": float(np.median(ends)),
        "p5": float(np.percentile(ends, 5)),
        "p95": float(np.percentile(ends, 95)),
    }
