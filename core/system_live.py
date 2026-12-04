"""Live-Entscheidung des Gesamtsystems aus Kerzen: Agenten -> Decision Engine -> Strategie (Stop/Ziel) -> Risk Gate."""

import json
import os

import numpy as np

from agents.opinion import flow_opinion, sentiment_opinion, structure_opinion, ta_opinion
from core import risk_gate as rg
from core.decision_engine import TF_W_LIVE, combine
from core.ta import all_features, resample_ohlcv, session_features, session_opinion

PARAMS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "system_params.json")
DEFAULT_PARAMS = {"threshold": 0.2, "max_conflict": 0.5, "atr_mult": 2.0, "rr": 3.0, "atr_tf": "1h", "max_hold": 96}


def load_params(path=PARAMS_FILE):
    p = dict(DEFAULT_PARAMS)
    if os.path.exists(path):
        p.update(json.load(open(path, encoding="utf-8")))
    return p


def _last(feat):
    r = feat.iloc[-1].to_dict()
    return r if not any(isinstance(v, float) and np.isnan(v) for k, v in r.items() if k in ("ema50", "adx", "atr")) else r


def analyse(df15, df1d, fear_greed=None, headlines=(), df1m=None):
    """Gibt (Meinungen, Schwankung je Zeiteinheit). Alle Kerzen müssen abgeschlossen sein."""
    f15 = all_features(df15)
    f1h, f4h = all_features(resample_ohlcv(df15, "1h")), all_features(resample_ohlcv(df15, "4h"))
    f1d = all_features(df1d)
    f30 = all_features(resample_ohlcv(df15, "30min"))
    sess = session_features(df15).iloc[-1].to_dict()
    ops = []
    frames = [("15m", f15), ("30m", f30), ("1h", f1h), ("4h", f4h), ("1d", f1d)]
    if df1m is not None and len(df1m) >= 300:                    # 1m und 5m: nur live, aus abgeschlossenen Minutenkerzen
        frames += [("1m", all_features(df1m)), ("5m", all_features(resample_ohlcv(df1m, "5min")))]
    for tf, f in frames:
        r = _last(f)
        ops += [(tf, ta_opinion(r)), (tf, structure_opinion(r)), (tf, flow_opinion(r))]
    ops.append(("15m", session_opinion(sess)))
    ops.append(("1h", sentiment_opinion(fear_greed, headlines)))
    atr = {"1h": float(f1h["atr_pct"].iloc[-1]), "4h": float(f4h["atr_pct"].iloc[-1])}
    return ops, atr


def plan_trade(ops, atr, price, params, equity, day_start_equity, peak, consec, minutes_since_loss, open_positions=0,
               halted=False):
    """Gibt (Decision, Stop, Ziel, GateResult|None). Ohne Entscheidung ist Gate None."""
    d = combine(ops, params["threshold"], params["max_conflict"], tf_w=TF_W_LIVE)
    if not d.direction:
        return d, None, None, None
    a = atr.get(params["atr_tf"], 0.0)
    if not a or a != a:
        d.no_trade, d.direction = "Schwankung unbekannt", 0
        return d, None, None, None
    side = d.direction
    stop = price * (1 - side * params["atr_mult"] * a)
    tp = price * (1 + side * params["rr"] * params["atr_mult"] * a)
    g = rg.evaluate(side, price, stop, tp, equity, day_start_equity, peak, consec, minutes_since_loss,
                    open_positions=open_positions, halted=halted, hold_days=params["max_hold"] / 96)
    if not g.approved:
        d.no_trade, d.direction = "Risk Gate: " + "; ".join(g.reasons), 0
    return d, stop, tp, g
