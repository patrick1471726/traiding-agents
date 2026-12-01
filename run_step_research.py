"""Wirkung der Kaufschritt-Grenze. Start: python run_step_research.py"""

import os

from config import CONFIG
from core.bot_backtest import desired_exposures, period_metrics, run_bot_backtest
from core.data_history import fetch_history_daily

PCT = lambda x: f"{x * 100:5.1f}%"


def main():
    df = fetch_history_daily("btcusd", start="2011-08-01")
    des = desired_exposures(df)
    start = des.first_valid_index()
    f = CONFIG.BOT_MAX_EXPOSURE
    out = [f"Kaufschritt-Grenze, Anteil f={f:.2f}, Kosten 0,3 % je Seite\n"]
    for step in (None, 0.10, 0.05, 0.025):
        res = run_bot_backtest(df, des, {"max_exposure": f, "max_buy_step": step,
                                         "max_drawdown": 0.99})
        m = period_metrics(res["equity"].loc[start:])
        a, b = m["gesamt"], m["Prüfung"]
        out.append(f"Schritt {('ohne' if step is None else f'{step:.1%}'):>6}: "
                   f"gesamt {PCT(a['cagr'])}/J Rückgang {PCT(a['max_dd'])} | "
                   f"Prüfzeit {PCT(b['cagr'])}/J Rückgang {PCT(b['max_dd'])} | "
                   f"Trades {len(res['trades'])}, Gebühren {res['fees']:.0f} EUR")
    text = "\n".join(out) + "\n"
    print(text)
    os.makedirs("results", exist_ok=True)
    open("results/step_research.txt", "w", encoding="utf-8").write(text)


if __name__ == "__main__":
    main()
