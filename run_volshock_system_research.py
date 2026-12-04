"""Forschung: Schwankungsschock-Bremse für System v1 (rein numerisch). Keine neuen Einstiege, wenn die Schwankung der
letzten 24 h mehr als k-mal so hoch ist wie die der letzten 30 Tage. Nur Rückprüfung, ändert nichts am Live-System.
Start: CANDLES_FILE=<candles_15m.csv.gz> python run_volshock_system_research.py"""

import os

import numpy as np
import pandas as pd

from core.quant import trade_stats
from core.system_backtest import prepare, simulate
from core.system_live import load_params

KS = (1.25, 1.5, 2.0, 2.5)
N_RANDOM = 200
RULE = ("Aufnahme-Regel (vorab festgelegt): Rendite UND maximaler Rückgang besser als ohne Bremse in Gesamt- UND "
        "Prüfzeit, und in beiden Zeiträumen besser als 95 % gleich großer Zufallssperren (Blöcke von 24 h).")


def blocked_mask(close, k):
    r = close.pct_change()
    short, long = r.rolling(96).std(), r.rolling(96 * 30).std()      # nur Vergangenheit bis Kerze i
    return (short > k * long).to_numpy()


def run(prep, a, b, mask, params):
    p = dict(prep)
    p["score"] = np.where(mask, 0.0, prep["score"])
    trades, eq = simulate(p, a, b, params)
    st = trade_stats([t["pct"] for t in trades])
    return {"n": len(trades), "ret": eq / 300.0 - 1, "dd": st.get("max_drawdown", 0.0)}


def main():
    df = pd.read_csv(os.environ["CANDLES_FILE"], index_col=0, parse_dates=True)
    prep, params = prepare(df), load_params()
    warm, n = 250 * 96, len(df)
    test = int(df.index.searchsorted(pd.Timestamp("2026-04-08", tz=df.index.tz)))
    periods = (("Gesamt", warm), ("Pruefzeit", test))
    out = [f"Schwankungsschock-Bremse, System v1, {len(df)} 15m-Kerzen {df.index[0]} bis {df.index[-1]}",
           f"Parameter wie live: {params}", f"Gesamt ab {df.index[warm].date()}, Prüfzeit ab {df.index[test].date()}",
           RULE, ""]
    none = np.zeros(n, bool)
    base = {name: run(prep, a, n, none, params) for name, a in periods}
    for name, _ in periods:
        m = base[name]
        out.append(f"ohne Bremse  {name:<9} Trades {m['n']:3d} Rendite {m['ret']:+7.1%} Rückgang {m['dd']:+7.1%}")
    rng = np.random.default_rng(1)
    for k in KS:
        mask, ok = blocked_mask(df["close"], k), True
        for name, a in periods:
            m, b = run(prep, a, n, mask, params), base[name]
            seg, blocks = mask[a:], (n - a) // 96
            share = int(round(seg.mean() * blocks))
            rand = []
            for _ in range(N_RANDOM):
                rm = np.zeros(n, bool)
                for s in rng.choice(blocks, share, replace=False):
                    rm[a + s * 96:a + (s + 1) * 96] = True
                rand.append(run(prep, a, n, rm, params)["ret"])
            beaten = float(np.mean(np.array(rand) < m["ret"]))
            good = m["ret"] > b["ret"] and abs(m["dd"]) < abs(b["dd"]) and beaten >= 0.95
            ok = ok and good
            out.append(f"k={k:<4}       {name:<9} Trades {m['n']:3d} Rendite {m['ret']:+7.1%} Rückgang {m['dd']:+7.1%} "
                       f"gesperrt {seg.mean():5.1%} der Zeit, besser als {beaten:4.0%} Zufall")
        out.append(f"k={k}: {'AUFNEHMEN' if ok else 'nicht aufnehmen'}")
    text = "\n".join(out) + "\n"
    print(text)
    os.makedirs("results", exist_ok=True)
    open("results/volshock_system_research.txt", "w", encoding="utf-8").write(text)


if __name__ == "__main__":
    main()
