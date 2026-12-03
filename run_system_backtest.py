"""Rückprüfung Gesamtsystem auf Bitvavo 15-Minuten-Kerzen: Walk-Forward, Zufallsvergleich, Monte Carlo."""
import json
import os
import sys
import time

from config import CONFIG
from core.data import fetch_candles
from core.quant import monte_carlo, trade_stats
from core.system_backtest import GRID, buy_hold, prepare, random_direction_test, simulate, walk_forward

N = int(os.environ.get("N_CANDLES", "70000"))
out = os.environ.get("OUT", "results")
os.makedirs(out, exist_ok=True)
t0 = time.time()
df = fetch_candles(CONFIG.MARKET, "15m", N, pause=0.12)
print(f"Kerzen: {len(df)} von {df.index[0]} bis {df.index[-1]} ({time.time() - t0:.0f}s)", flush=True)
prep = prepare(df)
print(f"Vorbereitung fertig ({time.time() - t0:.0f}s)", flush=True)
warm = 250 * 96
res = {"kerzen": len(df), "von": str(df.index[0]), "bis": str(df.index[-1])}
oos, folds, edges = walk_forward(prep, warm, n_folds=4)
res["folds"] = folds
res["oos"] = trade_stats([t["pct"] for t in oos])
res["oos_mc"] = monte_carlo([t["pct"] for t in oos])
res["oos_halten"] = buy_hold(df, int(edges[1]), len(df))
res["oos_von"] = str(df.index[int(edges[1])])
if folds:
    last = folds[-1]["params"]
    res["zufallstest_letzter_fold"] = random_direction_test(prep, int(edges[-2]), len(df), last, n=60)
# Referenz: feste, vorsichtige Parameter auf dem ganzen Prüfzeitraum
ref = {"threshold": 0.3, "max_conflict": 0.5, "atr_mult": 2.0, "rr": 3.0, "atr_tf": "1h", "max_hold": 96}
t, eq = simulate(prep, int(edges[1]), len(df), ref)
res["referenz"] = {"params": ref, "stats": trade_stats([x["pct"] for x in t]), "endkonto": eq}
json.dump(res, open(f"{out}/system_backtest.json", "w"), indent=1, default=str)
print(json.dumps(res, indent=1, default=str))
