"""Welche Agenten tragen etwas bei? Walk-Forward je Agenten-Kombination (gleiche Regeln, gleiche Kerzen)."""
import json
import os
import time

from config import CONFIG
from core.data import fetch_candles
from core.decision_engine import AGENT_W
from core.quant import trade_stats
from core.system_backtest import buy_hold, prepare, walk_forward

out = os.environ.get("OUT", "results")
os.makedirs(out, exist_ok=True)
df = fetch_candles(CONFIG.MARKET, "15m", int(os.environ.get("N_CANDLES", "70000")), pause=0.12)
VARIANTS = {
    "alle": AGENT_W,
    "nur_technisch": {"technical": 1.0},
    "technisch_struktur": {"technical": 0.6, "structure": 0.4},
    "technisch_zeiten": {"technical": 0.8, "sessions": 0.2},
    "nur_struktur": {"structure": 1.0},
    "nur_volumen": {"flow": 1.0},
}
rows = {}
t0 = time.time()
for name, w in VARIANTS.items():
    prep = prepare(df, agent_w=w)
    oos, folds, edges = walk_forward(prep, 250 * 96, n_folds=4)
    st = trade_stats([t["pct"] for t in oos])
    rows[name] = {"stats": st, "folds_trades": [f["test"].get("trades", 0) for f in folds],
                  "params": [f["params"] for f in folds]}
    print(f"{name:20s} n={st.get('trades', 0):3d} ret={st.get('total_return', 0) * 100:6.1f}% "
          f"pf={st.get('profit_factor', 0):.2f} exp={st.get('expectancy', 0) * 100:+.2f}% dd={st.get('max_drawdown', 0) * 100:.1f}% "
          f"({time.time() - t0:.0f}s)", flush=True)
rows["halten_im_pruefzeitraum"] = buy_hold(df, int(edges[1]), len(df))
json.dump(rows, open(f"{out}/system_ablation.json", "w"), indent=1, default=str)
