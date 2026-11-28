"""
Backtest mit echten Bitvavo-Daten (nur Lesen, kein Schlüssel nötig).

Start:  python run_backtest.py --days 730
Ergebnis: Ausgabe im Log, results/summary.txt und results/trades_<zeitrahmen>.csv
"""

import argparse
import csv
import math
import os

from config import CONFIG
from core.backtest import format_report, run_backtest
from core.data import INTERVAL_MS, fetch_candles

# Ausführungs-Zeitrahmen -> Zeitrahmen für den Trendfilter
SETUPS = {
    "1h": ["4h", "1d"],
    "4h": ["1d"],
    "1d": [],
}
WARMUP = 120      # zusätzliche Kerzen für die Indikatoren


def candles_needed(days, interval):
    return math.ceil(days * 86_400_000 / INTERVAL_MS[interval]) + WARMUP


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", type=int, default=730)
    args = parser.parse_args()
    if not 60 <= args.days <= 2000:
        parser.error("--days muss zwischen 60 und 2000 liegen")

    cache = {}

    def get(interval):
        if interval not in cache:
            print(f"Lade {CONFIG.MARKET} {interval} ...", flush=True)
            cache[interval] = fetch_candles(
                CONFIG.MARKET, interval, candles_needed(args.days, interval)
            )
        return cache[interval]

    os.makedirs("results", exist_ok=True)
    reports = [
        f"Markt: {CONFIG.MARKET}, Zeitraum: {args.days} Tage, "
        f"Startkapital: {CONFIG.START_CAPITAL:.0f} EUR, "
        f"Gebühr: {CONFIG.FEE_RATE * 100:.2f} % pro Order\n"
        "Hinweis: Vergangene Ergebnisse sagen nichts über die Zukunft.\n"
    ]

    for interval, filter_intervals in SETUPS.items():
        df = get(interval)
        filters = [get(f) for f in filter_intervals]
        result = run_backtest(df, filters=filters)

        name = f"{interval}" + (
            f" (Filter: {', '.join(filter_intervals)})" if filter_intervals
            else " (ohne Filter)"
        )
        reports.append(format_report(name, result))

        with open(f"results/trades_{interval}.csv", "w", newline="") as f:
            writer = csv.DictWriter(
                f, fieldnames=["entry_time", "exit_time", "entry",
                               "exit", "pnl", "reason"])
            writer.writeheader()
            writer.writerows(result["trades"])

    text = "\n".join(reports)
    print("\n" + text)
    with open("results/summary.txt", "w", encoding="utf-8") as f:
        f.write(text)

    summary_file = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_file:
        with open(summary_file, "a", encoding="utf-8") as f:
            f.write("```\n" + text + "\n```\n")


if __name__ == "__main__":
    main()
