"""Hebel-Rechnung auf historischen Kursen. Start: python run_leverage_research.py"""

import os

from config import CONFIG
from core.bot_backtest import desired_exposures, run_bot_backtest
from core.data_history import fetch_history_daily
from core.leverage import summarize, window_outcomes_returns, window_outcomes_static

DAYS = 90
LEVS = (1, 2, 3, 5)
P = lambda x: f"{x * 100:5.1f}%"
E = lambda x: f"{x:8.0f}"


def table(title, rows):
    out = [title, f"{'Hebel':<6}{'Totalverl.':>11}{'<=150 EUR':>11}{'im Plus':>9}{'>=3000':>8}{'Median':>9}{'5 % Fall':>10}{'95 % Fall':>11}"]
    for lev, s in rows:
        out.append(f"{lev:<6}{P(s['p_total_loss']):>11}{P(s['p_lost_half']):>11}{P(s['p_gain']):>9}{P(s['p_target']):>8}{E(s['median']):>9}{E(s['p5']):>10}{E(s['p95']):>11}")
    return "\n".join(out) + "\n"


def main():
    df = fetch_history_daily("btcusd", start="2011-08-01")
    d = df[df.index >= "2015-01-01"]            # ab 2015, wenn Bitcoin handelbar groß genug war
    txt = [f"Start 300 EUR, Dauer {DAYS} Tage, alle überlappenden Fenster, Daten {d.index[0].date()} bis {d.index[-1].date()}",
           "Annahmen: Liquidation bei Gegenbewegung von 85 %/Hebel, Leihgebühr 0,03 %/Tag, Liquidationsgebühr 2 %, Handelskosten 0,3 % je Seite.\n"]
    for side in ("long", "short"):
        rows = []
        for lev in LEVS:
            ends, flags = window_outcomes_static(d, lev, DAYS, side)
            rows.append((lev, summarize(ends, flags)))
        txt.append(table(f"A. Dauerposition {side.upper()} (Kaufen und halten) ab 2015", rows))
    des = desired_exposures(df)
    start = des.first_valid_index()
    res = run_bot_backtest(df, des, {"max_exposure": CONFIG.BOT_MAX_EXPOSURE})
    r = res["equity"].loc[start:].pct_change().dropna()
    r = r[r.index >= "2015-01-01"]
    rows = []
    for lev in LEVS:
        ends, flags = window_outcomes_returns(r.to_numpy(), lev, DAYS)
        rows.append((lev, summarize(ends, flags)))
    txt.append(table("B. Unsere Bot-Strategie (Long, 50 % Anteil) mit Hebel auf den Renditen", rows))
    text = "\n".join(txt)
    print(text)
    os.makedirs("results", exist_ok=True)
    open("results/leverage_research.txt", "w", encoding="utf-8").write(text)


if __name__ == "__main__":
    main()
