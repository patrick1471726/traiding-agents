"""Bringt der Vol-Rang-Bremsagent etwas? Start: python run_volrank_research.py
Optional HISTORY_CSV=pfad (gecachte Historie statt Abruf)."""

import os

import pandas as pd

from agents.brake_agents import VolRankAgent, make_brakes
from config import CONFIG
from core.bot import TradingBot
from core.bot_backtest import desired_exposures, period_metrics, run_bot_backtest
from core.data_history import fetch_history_daily

PCT = lambda x: f"{x * 100:5.1f}%"
RULE = ("Aufnahme-Regel: Calmar UND Rückgang besser als Basis in Gesamt- UND "
        "Prüfzeit, bei höchstens 15 % weniger Rendite.")


def load():
    p = os.environ.get("HISTORY_CSV")
    if p:
        return pd.read_csv(p, index_col=0, parse_dates=True)
    return fetch_history_daily("btcusd", start="2011-08-01")


def main():
    df = load()
    f = CONFIG.BOT_MAX_EXPOSURE
    out = [f"Vol-Rang-Bremse bei f={f:.2f}, Notbremse aus, Kosten 0,3 % je Seite", RULE, ""]
    variants = [("Basis", [], None)]
    for top in (0.8, 0.9, 0.95):
        for fac in (0.5, 0.7):
            variants.append((f"VolRank top={top} faktor={fac}", None, VolRankAgent(top=top, factor=fac)))
    base = None
    for label, names, agent in variants:
        brakes = make_brakes(names) if agent is None else [agent]
        bot = TradingBot(brakes=brakes)
        des = desired_exposures(df, bot)
        start = des.first_valid_index()
        res = run_bot_backtest(df, des, {"max_exposure": f, "max_drawdown": 0.99})
        m = period_metrics(res["equity"].loc[start:])
        g, p = m["gesamt"], m["Prüfung"]
        line = (f"{label:<30} gesamt {PCT(g['cagr'])}/J Rückgang {PCT(g['max_dd'])} Calmar {g['calmar']:.2f}"
                f" | Prüfzeit {PCT(p['cagr'])}/J Rückgang {PCT(p['max_dd'])} Calmar {p['calmar']:.2f}")
        if base is None:
            base = (g, p)
        else:
            ok = all(x["calmar"] > b["calmar"] and x["max_dd"] < b["max_dd"] and x["cagr"] >= 0.85 * b["cagr"]
                     for x, b in ((g, base[0]), (p, base[1])))
            line += " -> " + ("AUFNEHMEN" if ok else "nicht aufnehmen")
        out.append(line)
    text = "\n".join(out) + "\n"
    print(text)
    os.makedirs("results", exist_ok=True)
    open("results/volrank_research.txt", "w", encoding="utf-8").write(text)


if __name__ == "__main__":
    main()
