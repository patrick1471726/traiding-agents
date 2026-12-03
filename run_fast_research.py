"""Standard-Trend gegen schnellen Trend. Start: python run_fast_research.py"""

import os

from agents.trend_agent import FAST_MEMBERS, TrendAgent
from config import CONFIG
from core.bot import TradingBot
from core.bot_backtest import desired_exposures, period_metrics, run_bot_backtest
from core.data_history import fetch_history_daily

PCT = lambda x: f"{x * 100:5.1f}%"


def main():
    df = fetch_history_daily("btcusd", start="2011-08-01")
    out = [f"Standard-Trend (8 Regeln) gegen schneller Trend (7 Regeln), "
           f"f={CONFIG.BOT_MAX_EXPOSURE:.2f}, Kauf-/Verkaufsgrenze 5 %, Notbremse aus\n"]
    for label, trend in (("Standard", None), ("Schnell", TrendAgent(FAST_MEMBERS))):
        bot = TradingBot(trend=trend)
        des = desired_exposures(df, bot)
        start = des.first_valid_index()
        res = run_bot_backtest(df, des, {"max_exposure": CONFIG.BOT_MAX_EXPOSURE,
                                         "max_drawdown": 0.99})
        m = period_metrics(res["equity"].loc[start:])
        g, p = m["gesamt"], m["Prüfung"]
        out.append(f"{label:<9} gesamt {PCT(g['cagr'])}/J Rückgang {PCT(g['max_dd'])} "
                   f"Calmar {g['calmar']:.2f} | Prüfzeit {PCT(p['cagr'])}/J "
                   f"Rückgang {PCT(p['max_dd'])} Calmar {p['calmar']:.2f} | "
                   f"Trades {len(res['trades'])}, Gebühren {res['fees']:.0f} EUR")
        last = des.iloc[-1]
        out.append(f"          heutiger Wunschanteil (nach Rohvotum x Vola x Bremse): {last:.2f}")
    text = "\n".join(out) + "\n"
    print(text)
    os.makedirs("results", exist_ok=True)
    open("results/fast_research.txt", "w", encoding="utf-8").write(text)


if __name__ == "__main__":
    main()
