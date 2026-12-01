"""
Stresstests für den Bot. Start: python run_stress.py
Prüft: höhere Kosten, Verzögerung, Parameter-Empfindlichkeit und
Zufallszukünfte (Block-Bootstrap) für den Anteil aus der Konfiguration.
"""

import os

import numpy as np

from agents.volatility_agent import VolatilityAgent
from config import CONFIG
from core.bot import TradingBot
from core.bot_backtest import desired_exposures, period_metrics, run_bot_backtest
from core.data_history import fetch_history_daily
from core.stress import (block_bootstrap_paths, percentile_table,
                         summarize_paths)

PCT = lambda x: f"{x * 100:5.1f}%"


def line(label, res, start):
    m = period_metrics(res["equity"].loc[start:])
    a, b = m["gesamt"], m["Prüfung"]
    return (f"{label:<34} gesamt {PCT(a['cagr'])}/J, Rückgang {PCT(a['max_dd'])}"
            f" | Prüfzeit {PCT(b['cagr'])}/J, Rückgang {PCT(b['max_dd'])}"
            f" | Notbremse {'ja' if res['kill_day'] is not None else 'nie'}")


def main():
    df = fetch_history_daily("btcusd", start="2011-08-01")
    f = CONFIG.BOT_MAX_EXPOSURE
    out = [f"Stresstests für Anteil f={f:.2f}, Notbremse {CONFIG.BOT_MAX_DRAWDOWN:.0%}",
           f"Daten {df.index[0].date()} bis {df.index[-1].date()}\n"]
    des = desired_exposures(df)
    start = des.first_valid_index()
    ov = {"max_exposure": f}

    out.append("--- A. Kosten und Verzögerung ---")
    out.append(line("Basis", run_bot_backtest(df, des, ov), start))
    for mult in (2, 3):
        cfg = CONFIG.__class__(**{**CONFIG.__dict__,
                                  "FEE_RATE": CONFIG.FEE_RATE * mult,
                                  "SLIPPAGE_RATE": CONFIG.SLIPPAGE_RATE * mult})
        out.append(line(f"Kosten x{mult} (Gebühr+Slippage)",
                        run_bot_backtest(df, des, ov, cfg=cfg), start))
    out.append(line("Signal 1 Tag später ausgeführt",
                    run_bot_backtest(df, des.shift(1), ov), start))

    out.append("\n--- B. Empfindlichkeit der Einstellungen ---")
    for band in (0.02, 0.10):
        out.append(line(f"Band {band:.0%}", run_bot_backtest(
            df, des, {**ov, "rebalance_band": band}), start))
    for tv in (0.35, 0.70):
        bot = TradingBot(volatility=VolatilityAgent(tv))
        d2 = desired_exposures(df, bot)
        out.append(line(f"Zielvolatilität {tv:.0%}",
                        run_bot_backtest(df, d2, ov), start))

    out.append("\n--- C. Zufallszukünfte (Block-Bootstrap, 3 Jahre, 2000 Pfade) ---")
    base = run_bot_backtest(df, des, {**ov, "max_drawdown": 0.99})
    r = base["equity"].loc[start:].pct_change().dropna()
    paths = block_bootstrap_paths(r.to_numpy(), 2000, 1095, 20)
    for label, kill in (("ohne Notbremse", None),
                        (f"mit Notbremse {CONFIG.BOT_MAX_DRAWDOWN:.0%}",
                         CONFIG.BOT_MAX_DRAWDOWN)):
        s = summarize_paths(paths, kill)
        dd = percentile_table(s["max_dd"], (50, 90, 95, 99))
        fin = percentile_table(s["final"] - 1.0, (5, 25, 50, 75, 95))
        out.append(f"{label}: größter Rückgang Median {PCT(dd[50])}, "
                   f"90 % der Fälle unter {PCT(dd[90])}, 99 % unter {PCT(dd[99])}")
        out.append(f"   Ergebnis nach 3 Jahren: schlechte 5 % {PCT(fin[5])}, "
                   f"Median {PCT(fin[50])}, gute 5 % {PCT(fin[95])}; "
                   f"Verlust in {np.mean(s['final'] < 1) * 100:.0f} % der Pfade; "
                   f"Notbremse in {np.mean(s['killed']) * 100:.0f} %")
    text = "\n".join(out) + "\n"
    print(text)
    os.makedirs("results", exist_ok=True)
    with open("results/stress.txt", "w", encoding="utf-8") as fh:
        fh.write(text)


if __name__ == "__main__":
    main()
