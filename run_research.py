"""
Strategie-Forschung auf der kompletten Bitcoin-Historie (Bitstamp BTC/USD,
Tageskerzen ab 2011). Start: python run_research.py
"""

import csv
import os

from core.data_history import fetch_history_daily
from core.research import format_report, run_grid


def main():
    print("Lade Bitstamp BTC/USD (Tageskerzen) ...", flush=True)
    df = fetch_history_daily("btcusd", start="2011-08-01")
    print(f"{len(df)} Kerzen: {df.index[0].date()} bis {df.index[-1].date()}")

    rows = run_grid(df)
    text = format_report(df, rows)
    print("\n" + text)

    os.makedirs("results", exist_ok=True)
    with open("results/research.txt", "w", encoding="utf-8") as f:
        f.write(text)
    with open("results/grid.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["strategy", "sizing", "period", "cagr", "max_dd",
                    "calmar", "sharpe", "total", "trades", "invested"])
        for r in rows:
            for period in ("2012-2016", "2017-2020", "2021-heute",
                           "train", "holdout", "all"):
                m = r[period]
                if m:
                    w.writerow([r["strategy"], r["sizing"], period,
                                m["cagr"], m["max_dd"], m["calmar"],
                                m["sharpe"], m["total"],
                                m.get("trades"), m.get("invested")])
    df.to_csv("results/btcusd_daily.csv")

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write("```\n" + text + "\n```\n")


if __name__ == "__main__":
    main()
