"""Long/Short und Handelshäufigkeit. Start: python run_short_research.py"""

import os

from core.data_history import fetch_history_daily
from core.research import ERAS, HOLDOUT, metrics, slice_period
from core.short_research import signed_target, simulate_signed

PERIODS = {**ERAS, "gesamt": ("1900-01-01", "2100-01-01"), "Prüfung": HOLDOUT}


def row(label, ret, pos, trades, start):
    r = ret.loc[start:]
    cells = []
    for name in ("gesamt", "2017-2020", "Prüfung"):
        m = metrics(slice_period(r, PERIODS[name]))
        cells.append(f"{name}: {m['cagr'] * 100:+6.1f}%/J Rückgang {m['max_dd'] * 100:3.0f}%"
                     if m else f"{name}: -")
    return f"{label:<30} " + " | ".join(cells) + f" | Trades {trades}"


def main():
    df = fetch_history_daily("btcusd", start="2011-08-01")
    out = ["Long-only gegen Long/Short, Kosten 0,3 % je Seite, Short-Finanzierung "
           "0,02 %/Tag (ca. 7 %/Jahr, ANNAHME)\n"]
    for f in (0.25, 0.5):
        out.append(f"--- Anteil f={f} ---")
        for ls in (False, True):
            tgt = signed_target(df, ls)
            start = tgt.first_valid_index()
            for band in (0.0, 0.05, 0.20):
                ret, pos, n = simulate_signed(df, tgt, f, band)
                name = ("Long/Short" if ls else "Long-only") + f" Band {band:.0%}"
                out.append(row(name, ret, pos, n, start))
        out.append("")
    # Short-Anteil allein: bringt Short im Abwärtstrend etwas?
    tgt = signed_target(df, True)
    start = tgt.first_valid_index()
    only_short = tgt.clip(upper=0)
    ret, pos, n = simulate_signed(df, only_short, 0.25, 0.05)
    out.append(row("NUR Short-Teil, f=0.25", ret, pos, n, start))
    text = "\n".join(out) + "\n"
    print(text)
    os.makedirs("results", exist_ok=True)
    open("results/short_research.txt", "w", encoding="utf-8").write(text)


if __name__ == "__main__":
    main()
