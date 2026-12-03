"""Stunden-Beobachter: schreibt stündlich Kurs, Trend und Warnsignale mit.
Er handelt NICHT. Ziel: nach einigen Wochen prüfen, ob seine Warnungen dem
Tagesbot etwas bringen. Start: python run_observer.py"""

import csv
import datetime as dt
import os

import numpy as np

from core.data import fetch_candles

FIELDS = ["zeit_utc", "kurs", "aenderung_24h_pct", "aenderung_7d_pct",
          "vola_24h_ann_pct", "trend_kurz", "trend_lang", "warnung"]


def analyse(df):
    """df: Stundenkerzen (Spalte close), älteste zuerst. Gibt eine Zeile zurück."""
    c = df["close"].astype(float)
    if len(c) < 200:
        raise ValueError("zu wenig Stundendaten")
    last = float(c.iloc[-1])
    ch24 = last / float(c.iloc[-25]) - 1
    ch7d = last / float(c.iloc[-169]) - 1 if len(c) >= 169 else float("nan")
    r = np.log(c).diff().dropna()
    vola24 = float(r.iloc[-24:].std() * np.sqrt(24 * 365))
    vola_long = float(r.iloc[-168:].std() * np.sqrt(24 * 365)) if len(r) >= 168 else vola24
    kurz = "auf" if last > c.rolling(24).mean().iloc[-1] > c.rolling(72).mean().iloc[-1] else (
        "ab" if last < c.rolling(24).mean().iloc[-1] < c.rolling(72).mean().iloc[-1] else "seitwärts")
    lang = "auf" if c.rolling(72).mean().iloc[-1] > c.rolling(168).mean().iloc[-1] else "ab"
    warn = []
    if ch24 <= -0.08:
        warn.append("Absturz 24h")
    if vola24 > 2 * vola_long and vola24 > 0.8:
        warn.append("Schwankung springt")
    return {"kurs": round(last, 2), "aenderung_24h_pct": round(ch24 * 100, 2),
            "aenderung_7d_pct": round(ch7d * 100, 2), "vola_24h_ann_pct": round(vola24 * 100, 1),
            "trend_kurz": kurz, "trend_lang": lang, "warnung": "+".join(warn)}


def append_row(path, row, now):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    new = not os.path.exists(path)
    row = {"zeit_utc": now.strftime("%Y-%m-%d %H:00"), **row}
    if not new:
        with open(path, encoding="utf-8") as f:
            if any(l.startswith(row["zeit_utc"]) for l in f):
                return False
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS)
        if new:
            w.writeheader()
        w.writerow(row)
    return True


def main():
    paper = os.environ.get("PAPER_DIR", "paper")
    df = fetch_candles("BTC-EUR", "1h", 400)
    row = analyse(df)
    now = dt.datetime.now(dt.timezone.utc)
    append_row(os.path.join(paper, "beobachter", "stunden.csv"), row, now)
    print(row)


if __name__ == "__main__":
    main()
