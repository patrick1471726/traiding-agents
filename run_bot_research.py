"""
Bot-Forschung: Wie groß darf der Bitcoin-Anteil (f) sein?
Start: python run_bot_research.py
"""

import json
import os

import pandas as pd

from config import CONFIG
from core.bot_backtest import (desired_exposures, format_bot_report,
                               period_metrics, run_bot_backtest)
from core.data import fetch_candles
from core.data_history import fetch_history_daily

F_VALUES = [0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50]
NATURAL = {"max_drawdown": 0.99}          # Notbremse praktisch aus
MAX_NATURAL_DD = 0.20                      # Auswahlkriterium (siehe Bericht)


def sweep(df):
    desired = desired_exposures(df)
    start = desired.first_valid_index()
    constant = desired.where(desired.isna(), 1.0)
    grid = []
    for f in F_VALUES:
        ov = {"max_exposure": f}
        trend = run_bot_backtest(df, desired, {**ov, **NATURAL})
        const = run_bot_backtest(df, constant, {**ov, **NATURAL})
        real = run_bot_backtest(df, desired, ov)
        grid.append({
            "f": f,
            "trend": period_metrics(trend["equity"].loc[start:]),
            "constant": period_metrics(const["equity"].loc[start:]),
            "real": real})
    return desired, grid


def recommend(grid):
    ok = [g for g in grid
          if all(g["trend"][p] and g["trend"][p]["max_dd"] <= MAX_NATURAL_DD
                 for p in ("gesamt", "Prüfung"))]
    return max((g["f"] for g in ok), default=None)


def eur_check(note_f):
    try:
        eur = fetch_candles("BTC-EUR", "1d", 2000)
    except Exception as exc:
        return f"\nGegenprobe EUR nicht möglich: {exc}\n"
    des = desired_exposures(eur)
    start = des.first_valid_index()
    out = [f"\n--- Gegenprobe Bitvavo BTC-EUR ({eur.index[0].date()} bis "
           f"{eur.index[-1].date()}) ---"]
    for f in (note_f or 0.2, 0.5):
        res = run_bot_backtest(eur, des, {"max_exposure": f,
                                          "max_drawdown": 0.99})
        m = period_metrics(res["equity"].loc[start:])["gesamt"]
        if m:
            out.append(f"f={f:.2f}: {m['cagr'] * 100:+.1f} %/J, "
                       f"Rückgang {m['max_dd'] * 100:.0f} %, "
                       f"Calmar {m['calmar']:.2f}")
    bh = (eur["open"].shift(-1) / eur["open"] - 1).dropna().loc[start:]
    eq = (1 + bh).cumprod()
    out.append(f"Kaufen und Halten (f=1): {(eq.iloc[-1] ** (365 / len(bh)) - 1) * 100:+.1f} %/J, "
               f"Rückgang {((1 - eq / eq.cummax()).max()) * 100:.0f} %")
    return "\n".join(out) + "\n"


def main():
    print("Lade Bitstamp BTC/USD ...", flush=True)
    df = fetch_history_daily("btcusd", start="2011-08-01")
    desired, grid = sweep(df)
    f = recommend(grid)
    note = (f"Empfehlung nach Kriterium 'Rückgang <= {MAX_NATURAL_DD * 100:.0f} %' "
            f"in Gesamtzeit UND Prüfzeit: f = {f}" if f else
            "Kein f erfüllt das Kriterium")
    text = format_bot_report(df, desired, grid, note) + eur_check(f)
    print("\n" + text)
    os.makedirs("results", exist_ok=True)
    with open("results/bot_research.txt", "w", encoding="utf-8") as fh:
        fh.write(text)
    with open("results/bot_sweep.json", "w", encoding="utf-8") as fh:
        json.dump([{"f": g["f"], "trend": g["trend"], "constant": g["constant"],
                    "trades": len(g["real"]["trades"]),
                    "fees": g["real"]["fees"],
                    "kill_day": str(g["real"]["kill_day"]),
                    "final": float(g["real"]["equity"].iloc[-1])}
                   for g in grid], fh, indent=1, default=str)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write("```\n" + text + "\n```\n")


if __name__ == "__main__":
    main()
