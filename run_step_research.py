"""Wirkung von Notbremse und Kauf-/Verkaufsgrenze. Start: python run_step_research.py"""

import os

import numpy as np

from config import CONFIG
from core.bot_backtest import desired_exposures, period_metrics, run_bot_backtest
from core.data_history import fetch_history_daily
from core.stress import block_bootstrap_paths, summarize_paths

PCT = lambda x: f"{x * 100:5.1f}%"


def main():
    df = fetch_history_daily("btcusd", start="2011-08-01")
    des = desired_exposures(df)                       # alle Daten bis gestern
    start = des.first_valid_index()
    f = CONFIG.BOT_MAX_EXPOSURE
    out = [f"Anteil f={f:.2f}, Kaufgrenze {CONFIG.BOT_MAX_BUY_STEP:.0%}, "
           "Kosten 0,3 % je Seite\n",
           "--- Notbremse x Verkaufsgrenze (echte Läufe mit Notbremse) ---"]
    for kill in (0.10, 0.20, 0.30, 0.99):
        for sell in (None, 0.05):
            res = run_bot_backtest(df, des, {"max_exposure": f,
                                             "max_drawdown": kill,
                                             "max_sell_step": sell})
            eq = res["equity"].loc[start:]
            m = period_metrics(eq)
            a = m["gesamt"]
            kd = res["kill_day"]
            out.append(
                f"Bremse {('aus' if kill > 0.9 else f'{kill:.0%}'):>4}, "
                f"Verkauf {('frei' if sell is None else f'{sell:.0%}'):>4}: "
                f"Endwert {eq.iloc[-1]:8.0f} EUR | gesamt {PCT(a['cagr'])}/J "
                f"Rückgang {PCT(a['max_dd'])} | Notbremse "
                f"{'nie' if kd is None else kd.date()} | Trades {len(res['trades'])}")
    out.append("\n--- Wie oft löst die Notbremse in 3 Jahren aus? (Zufallszukünfte) ---")
    base = run_bot_backtest(df, des, {"max_exposure": f, "max_drawdown": 0.99})
    r = base["equity"].loc[start:].pct_change().dropna().to_numpy()
    paths = block_bootstrap_paths(r, 2000, 1095, 20)
    for kill in (0.10, 0.20, 0.30):
        s = summarize_paths(paths, kill)
        out.append(f"Notbremse {kill:.0%}: löst in {np.mean(s['killed']) * 100:.0f} % "
                   f"der Pfade aus; Verlust im Schnitt der ausgelösten "
                   f"{np.mean(s['max_dd'][s['killed']]) * 100 if s['killed'].any() else 0:.0f} %")
    text = "\n".join(out) + "\n"
    print(text)
    os.makedirs("results", exist_ok=True)
    open("results/step_research.txt", "w", encoding="utf-8").write(text)


if __name__ == "__main__":
    main()
