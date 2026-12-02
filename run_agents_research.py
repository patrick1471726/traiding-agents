"""Bringen die zusätzlichen Bremsen-Agenten etwas? Start: python run_agents_research.py"""

import os

from agents.brake_agents import make_brakes
from config import CONFIG
from core.bot import TradingBot
from core.bot_backtest import desired_exposures, period_metrics, run_bot_backtest
from core.data_history import fetch_history_daily

PCT = lambda x: f"{x * 100:5.1f}%"
VARIANTS = [("keine Bremse (Basis)", []), ("Shock", ["shock"]),
            ("VolSpike", ["volspike"]), ("Drawdown", ["drawdown"]),
            ("Overextension", ["overext"]),
            ("Shock+Overext", ["shock", "overext"]),
            ("alle vier", ["shock", "volspike", "drawdown", "overext"])]
RULE = ("Aufnahme-Regel: Calmar (Rendite/Rückgang) UND Rückgang besser als Basis "
        "in Gesamt- UND Prüfzeit, bei höchstens 15 % weniger Rendite.")


def main():
    df = fetch_history_daily("btcusd", start="2011-08-01")
    f = CONFIG.BOT_MAX_EXPOSURE
    out = [f"Bremsen-Agenten bei f={f:.2f}, Notbremse aus (reine Strategie), "
           "Kosten 0,3 % je Seite", RULE, ""]
    base = None
    verdicts = []
    for label, names in VARIANTS:
        bot = TradingBot(brakes=make_brakes(names))
        des = desired_exposures(df, bot)
        start = des.first_valid_index()
        res = run_bot_backtest(df, des, {"max_exposure": f, "max_drawdown": 0.99})
        m = period_metrics(res["equity"].loc[start:])
        g, p = m["gesamt"], m["Prüfung"]
        out.append(f"{label:<22} gesamt {PCT(g['cagr'])}/J Rückgang {PCT(g['max_dd'])} "
                   f"Calmar {g['calmar']:.2f} | Prüfzeit {PCT(p['cagr'])}/J "
                   f"Rückgang {PCT(p['max_dd'])} Calmar {p['calmar']:.2f} | "
                   f"Trades {len(res['trades'])}")
        if base is None:
            base = (g, p)
            continue
        ok = all(x["calmar"] > b["calmar"] and x["max_dd"] < b["max_dd"]
                 and x["cagr"] >= 0.85 * b["cagr"]
                 for x, b in ((g, base[0]), (p, base[1])))
        verdicts.append((label, ok))
    out.append("")
    for label, ok in verdicts:
        out.append(f"{label}: {'AUFNEHMEN' if ok else 'nicht aufnehmen'}")
    text = "\n".join(out) + "\n"
    print(text)
    os.makedirs("results", exist_ok=True)
    open("results/agents_research.txt", "w", encoding="utf-8").write(text)


if __name__ == "__main__":
    main()
