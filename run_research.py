"""
Strategie-Forschung auf der kompletten Bitcoin-Historie (Bitstamp BTC/USD,
Tageskerzen ab 2011). Start: python run_research.py
"""

import csv
import os

from core.data import fetch_candles
from core.data_history import fetch_history_daily
from core.research import (find_candidate, format_report, metrics,
                           ranked_by_train, run_grid, simulate, to_position)


def euro_cross_check(rows):
    """Gegenprobe: dieselben Top-3-Strategien auf Bitvavo BTC-EUR."""
    lines = ["\n--- Gegenprobe: Bitvavo BTC-EUR (Tageskerzen) ---"]
    try:
        eur = fetch_candles("BTC-EUR", "1d", 2000)
    except Exception as exc:                      # Gegenprobe ist optional
        return "\n".join(lines + [f"nicht möglich: {exc}"]) + "\n"
    lines.append(f"Daten: {eur.index[0].date()} bis {eur.index[-1].date()}, "
                 f"{len(eur)} Kerzen")
    day = (eur["open"].shift(-1) / eur["open"] - 1.0).iloc[:-1]
    bh = metrics(day)
    lines.append(f"Kaufen und Halten: {bh['cagr'] * 100:+.1f} %/J, "
                 f"Rückgang {bh['max_dd'] * 100:.0f} %, "
                 f"Calmar {bh['calmar']:.2f}")
    for r in ranked_by_train(rows)[:3]:
        fn = find_candidate(r["strategy"], r["sizing"])
        strat, _, held = simulate(eur, to_position(eur, fn(eur), r["sizing"]))
        m = metrics(strat, held)
        lines.append(f"{r['strategy']} {r['sizing']}: {m['cagr'] * 100:+.1f} %/J, "
                     f"Rückgang {m['max_dd'] * 100:.0f} %, "
                     f"Calmar {m['calmar']:.2f}, Trades {m['trades']}")
    return "\n".join(lines) + "\n"


def main():
    print("Lade Bitstamp BTC/USD (Tageskerzen) ...", flush=True)
    df = fetch_history_daily("btcusd", start="2011-08-01")
    print(f"{len(df)} Kerzen: {df.index[0].date()} bis {df.index[-1].date()}")

    rows = run_grid(df)
    text = format_report(df, rows) + euro_cross_check(rows)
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
