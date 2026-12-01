"""
Forschung: Long/Short und Handelshäufigkeit (vektorisiert, Tageskerzen).
Positionen sind vorzeichenbehaftet: +f = Long, -f = Short (Anteil am Konto).
Short-Kosten: Leihgebühr/Finanzierung als Annahme (Tagessatz auf den Short-Wert).
"""

import numpy as np
import pandas as pd

from agents.trend_agent import MIN_HISTORY, TrendAgent
from agents.volatility_agent import VolatilityAgent
from core.research import COST_PER_SIDE


def signed_target(df, long_short, vol_target=0.5):
    """Zielposition (-1..1) je Tag aus Trend-Stimmen x Volatilitätsskalierung.
    Long-only: Stimmenanteil 0..1. Long/Short: 2*Anteil-1."""
    votes = TrendAgent().exposure_series(df)
    scale = VolatilityAgent(vol_target).scale_series(df)
    raw = (2 * votes - 1) if long_short else votes
    sig = raw * scale
    sig.iloc[:MIN_HISTORY] = np.nan
    return sig


def apply_band(target, band):
    """Position nur ändern, wenn die Zielabweichung >= band ist. band=0: täglich."""
    out = np.zeros(len(target))
    cur = 0.0
    for i, t in enumerate(target.to_numpy()):
        if np.isnan(t):
            out[i] = 0.0
            continue
        if band == 0 or abs(t - cur) >= band or (t == 0 and cur != 0):
            cur = t
        out[i] = cur
    return pd.Series(out, index=target.index)


def simulate_signed(df, target, f, band=0.05, cost=COST_PER_SIDE,
                    short_daily_cost=0.0002):
    """Tagesrenditen: Signal von t-1 wirkt ab Eröffnung t, Kosten je Umschichtung."""
    pos = apply_band(target, band).shift(1).fillna(0.0) * f
    day = df["open"].shift(-1) / df["open"] - 1.0
    turnover = pos.diff().abs()
    turnover.iloc[0] = abs(pos.iloc[0])
    carry = (-pos).clip(lower=0) * short_daily_cost
    ret = pos * day - turnover * cost - carry
    trades = int((turnover > 1e-12).sum())
    return ret.iloc[:-1], pos.iloc[:-1], trades
