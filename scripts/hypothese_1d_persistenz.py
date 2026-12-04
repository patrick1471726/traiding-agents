"""Ergebnisfreie Kennzahlen des 1d-Signals (keine Renditen, keine Trades). Regel VOR der Rechnung festgelegt:
max_hold = Median-Dauer zusammenhängender Long-Signal-Phasen (1d-Score >= 0.2 und Konflikt <= 0.5), auf ganze Tage gerundet.
Daten: nur bis zum Ende des letzten Testfensters (2026-08-04 23:45). Embargo und Tresor werden nicht geladen."""
import json, sys
import numpy as np, pandas as pd
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.decision_engine import AGENT_W
from core.ta import all_features, resample_ohlcv, align_higher
from agents.opinion import ta_opinion, structure_opinion, flow_opinion

df = pd.read_csv(os.environ["CANDLES_FILE"], index_col=0, parse_dates=True)[["open","high","low","close","volume"]]
df = df.loc[:pd.Timestamp("2026-08-04 23:45", tz="UTC")]
d1 = align_higher(all_features(resample_ohlcv(df, "1D")), df.index, pd.Timedelta(days=1))
h1 = align_higher(all_features(resample_ohlcv(df, "1h")), df.index, pd.Timedelta(hours=1))
h4 = align_higher(all_features(resample_ohlcv(df, "4h")), df.index, pd.Timedelta(hours=4))
# Meinung nur einmal je Tag rechnen (Wert ist innerhalb eines Tages konstant)
day = df.index.floor("1D")
first = ~pd.Series(day).duplicated().to_numpy()
recs = d1[first].to_dict("records")
w = {"technical": AGENT_W["technical"], "structure": AGENT_W["structure"], "flow": AGENT_W["flow"]}
fn = {"technical": ta_opinion, "structure": structure_opinion, "flow": flow_opinion}
sc, cf = [], []
for r in recs:
    v = {a: fn[a](r).value for a in fn}
    num = sum(w[a] * v[a] for a in v); den = sum(w.values())
    pos = sum(w[a] for a in v if v[a] > 0.02); neg = sum(w[a] for a in v if v[a] < -0.02)
    sc.append(num / den); cf.append(min(pos, neg) / max(pos + neg, 1e-9))
days = pd.DataFrame({"score": sc, "conflict": cf}, index=day[first])
chk = days.loc["2015-01-01":]
# Konstanz innerhalb eines Tages prüfen (stichprobenhaft an 15m-Werten)
assert (d1.loc[df.index[first][100]:].groupby(day[day >= df.index[first][100]])["close"].nunique().max() == 1)
warm = days.index[0] + pd.Timedelta(days=250)
z = days.loc[warm:]
on = (z["score"] >= 0.2) & (z["conflict"] <= 0.5)
runs, n = [], 0
for x in on.to_numpy():
    if x: n += 1
    elif n: runs.append(n); n = 0
if n: runs.append(n)
runs = np.array(runs)
off = (~on).sum()
out = {"zeitraum": [str(z.index[0].date()), str(z.index[-1].date())], "tage": int(len(z)), "tage_long_signal": int(on.sum()),
       "anteil_long": round(float(on.mean()), 3), "phasen": int(len(runs)),
       "dauer_tage": {"median": float(np.median(runs)), "mittel": round(float(runs.mean()), 2), "p25": float(np.percentile(runs, 25)),
                      "p75": float(np.percentile(runs, 75)), "max": int(runs.max()), "anteil_1_tag": round(float((runs == 1).mean()), 3)},
       "short_signal_anteil": round(float(((z["score"] <= -0.2) & (z["conflict"] <= 0.5)).mean()), 3),
       "atr_pct_median": {"1h": round(float(h1["atr_pct"].loc[warm:].median()), 5), "4h": round(float(h4["atr_pct"].loc[warm:].median()), 5),
                          "1d": round(float(d1["atr_pct"].loc[warm:].median()), 5)},
       "regel_max_hold_tage": int(round(float(np.median(runs))))}
print(json.dumps(out, indent=1))
json.dump(out, open(os.environ.get("OUT_JSON", "persistenz.json"), "w"), indent=1)

# Signal-Tage je Testfenster (ergebnisfrei: nur ob das Signal an ist, keine Kurse danach)
plan = json.load(open(os.environ["PLAN_FILE"]))
per = []
for f in plan["folds"]:
    a, b = pd.Timestamp(f["test_von"]), pd.Timestamp(f["test_bis"])
    per.append(int(on.loc[a.floor("1D"):b.floor("1D")].sum()))
per = np.array(per)
print("Long-Signal-Tage je Testfenster:", per.tolist())
print({"fenster_0_tage": int((per == 0).sum()), "fenster_ab_5_tage": int((per >= 5).sum()), "fenster": len(per),
       "h1_noetig_fenster_mit_5_trades": int(np.ceil(2 / 3 * len(per)))})
