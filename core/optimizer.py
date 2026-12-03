"""Kontinuierliche Optimierung der bestehenden Strategie (nur Rückprüfung): eine Änderung je Durchlauf, Auswahl nur bei
Verbesserung auf Training UND unabhängiger Validierung, der Test-Abschnitt wird erst am Ende einmal angesehen.
Agentenmeinungen werden einmal je Kerze berechnet (unabhängig von den Gewichten); Gewichte wirken danach vektorisiert."""

import itertools

import numpy as np

from agents.opinion import flow_opinion, structure_opinion, ta_opinion
from core.decision_engine import AGENT_W, HIGHER, TF_W
from core.quant import trade_stats
from core.system_backtest import TFS, simulate
from core.ta import all_features, align_higher, resample_ohlcv, session_features, session_opinion

TFNAMES = ("15m", "1h", "4h", "1d")
AGENTS = ("technical", "structure", "flow")


def prepare_ops(df15):
    """Meinungswerte (-1..1) je Kerze, Agent und Zeiteinheit. Keine Parameter, keine Gewichte."""
    base = all_features(df15)
    frames = {"15m": base}
    for name, (rule, delta) in TFS.items():
        frames[name] = align_higher(all_features(resample_ohlcv(df15, rule)), df15.index, delta)
    recs = {k: v.to_dict("records") for k, v in frames.items()}
    srec = session_features(df15).to_dict("records")
    n = len(df15)
    val = {(tf, a): np.zeros(n) for tf in TFNAMES for a in AGENTS}
    val[("15m", "sessions")] = np.zeros(n)
    fn = {"technical": ta_opinion, "structure": structure_opinion, "flow": flow_opinion}
    for i in range(n):
        for tf in TFNAMES:
            r = recs[tf][i]
            for a in AGENTS:
                val[(tf, a)][i] = fn[a](r).value
        val[("15m", "sessions")][i] = session_opinion(srec[i]).value
    atr = {"1h": frames["1h"]["atr_pct"].to_numpy(), "4h": frames["4h"]["atr_pct"].to_numpy()}
    return {"df": df15, "val": val, "atr": atr, "hour": df15.index.hour.to_numpy(), "dow": df15.index.dayofweek.to_numpy()}


def make_prep(ops, agent_w=None, tf_w=None):
    """Gleiche Rechnung wie combine() (Gewichte, Bias, Konflikt), aber für alle Kerzen auf einmal."""
    aw, tw = agent_w or AGENT_W, tf_w or TF_W
    n = len(ops["df"])
    num = den = bnum = bden = pos = neg = np.zeros(n)
    for (tf, a), v in ops["val"].items():
        w = aw.get(a, 0.0) * tw.get(tf, 0.0)
        if w <= 0:
            continue
        num = num + w * v
        den = den + w
        if tf in HIGHER:
            bnum = bnum + w * v
            bden = bden + w
        pos = pos + w * (v > 0.02)
        neg = neg + w * (v < -0.02)
    with np.errstate(divide="ignore", invalid="ignore"):
        score = np.where(den > 0, num / den, 0.0)
        bias = np.where(bden > 0, bnum / bden, 0.0)
    conflict = np.minimum(pos, neg) / np.maximum(pos + neg, 1e-9)
    return {"df": ops["df"], "score": score, "bias": bias, "conflict": conflict, "atr": ops["atr"],
            "hour": ops["hour"], "dow": ops["dow"]}


def fitness(trades, min_trades):
    """Ein Wert aus Ertrag je Risiko (t-Wert), Drawdown-Strafe und Profit Factor. Zu wenige Trades: unbrauchbar."""
    st = trade_stats([t["pct"] for t in trades])
    n = st.get("trades", 0)
    if n < min_trades:
        return -9.0, st
    x = np.array([t["pct"] for t in trades])
    sd = x.std(ddof=1)
    tstat = x.mean() / sd * np.sqrt(n) if sd > 0 else 0.0
    pf = min(st["profit_factor"], 3.0)
    f = tstat - 4.0 * max(0.0, -st["max_drawdown"] - 0.10) + 0.3 * (pf - 1.0)
    return float(f), st


def phase_blocks(trades, edges):
    """Ergebnis je Marktphase (Zeitblock): Summe der Trade-Anteile. Zählt, in wie vielen Phasen die Strategie positiv ist."""
    out = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        x = [t["pct"] for t in trades if lo <= t["idx"] < hi]
        out.append(float(sum(x)))
    return out


def split_edges(n, warmup, train=0.5, val=0.25):
    u = n - warmup
    a, b = warmup + int(u * train), warmup + int(u * (train + val))
    return warmup, a, b, n


def tagged(trades, df):
    idx = {str(t): i for i, t in enumerate(df.index)}
    for t in trades:
        t["idx"] = idx.get(t["zeit"], 0)
    return trades


def breakdown(trades, df, prep):
    """Schwachstellen: Ergebnis nach Richtung, Ausstiegsgrund, Marktphase (Bias) und Tageszeit."""
    def agg(sel):
        x = [t["pct"] for t in sel]
        return {"n": len(x), "summe": round(float(sum(x)), 4), "mittel": round(float(np.mean(x)), 5) if x else 0.0}
    out = {"long": agg([t for t in trades if t["seite"] == 1]), "short": agg([t for t in trades if t["seite"] == -1])}
    for why in ("Stop", "Ziel", "Zeit"):
        out["ausstieg_" + why] = agg([t for t in trades if t["grund"] == why])
    for name, cond in (("bias_bullisch", lambda i: prep["bias"][i] > 0.1), ("bias_baerisch", lambda i: prep["bias"][i] < -0.1),
                       ("bias_neutral", lambda i: abs(prep["bias"][i]) <= 0.1)):
        out[name] = agg([t for t in trades if cond(max(t["idx"] - 1, 0))])
    for name, hrs in (("nacht_0_7", range(0, 8)), ("tag_8_15", range(8, 16)), ("abend_16_23", range(16, 24))):
        out[name] = agg([t for t in trades if int(t["zeit"][11:13]) in hrs])
    out["wochenende"] = agg([t for t in trades if df.index[max(t["idx"] - 1, 0)].dayofweek >= 5])
    return out


AW_VARIANTS = {
    "A_basis": None,
    "A_struktur_stark": {"technical": 0.20, "structure": 0.55, "flow": 0.10, "sessions": 0.08},
    "A_ohne_zeiten": {"technical": 0.45, "structure": 0.35, "flow": 0.10, "sessions": 0.0},
    "A_nur_struktur_flow": {"technical": 0.0, "structure": 0.70, "flow": 0.20, "sessions": 0.0},
    "A_technik_schwach": {"technical": 0.15, "structure": 0.45, "flow": 0.15, "sessions": 0.05},
    "A_flow_stark": {"technical": 0.30, "structure": 0.30, "flow": 0.30, "sessions": 0.05},
}
TW_VARIANTS = {
    "T_basis": None,
    "T_langsam": {"15m": 0.05, "1h": 0.25, "4h": 0.35, "1d": 0.35},
    "T_schnell": {"15m": 0.35, "1h": 0.35, "4h": 0.20, "1d": 0.10},
    "T_nur_hoch": {"15m": 0.0, "1h": 0.30, "4h": 0.35, "1d": 0.35},
}

START_PARAMS = {"threshold": 0.2, "max_conflict": 0.5, "atr_mult": 2.0, "rr": 3.0, "atr_tf": "1h", "max_hold": 96,
                "sides": "both", "bias_block": 0.1, "skip_hours": [], "skip_weekend": False, "cooldown": 0,
                "aw": "A_basis", "tw": "T_basis"}

CHOICES = {
    "threshold": [0.10, 0.15, 0.25, 0.30, 0.35, 0.40, 0.50],
    "max_conflict": [0.2, 0.3, 0.4, 0.6, 0.8],
    "atr_mult": [1.0, 1.5, 2.5, 3.0, 4.0],
    "rr": [1.5, 2.0, 2.5, 3.5, 4.0, 5.0],
    "atr_tf": ["4h"],
    "max_hold": [24, 48, 192, 288, 480],
    "sides": ["long", "short"],
    "bias_block": [0.0, 0.05, 0.2, 0.3],
    "skip_hours": [list(range(0, 6)), list(range(22, 24)) + [0, 1, 2], list(range(0, 8))],
    "skip_weekend": [True],
    "cooldown": [4, 8, 16, 32, 96],
    "aw": [k for k in AW_VARIANTS if k != "A_basis"],
    "tw": [k for k in TW_VARIANTS if k != "T_basis"],
}


def candidates(best, tried, hints=()):
    """Alle Einzeländerungen gegenüber der besten Version, die dort noch nicht geprüft wurden. Hinweise aus der Analyse zuerst."""
    out = []
    for key, opts in CHOICES.items():
        for v in opts:
            if best.get(key) == v:
                continue
            c = (key, repr(v))
            if c in tried:
                continue
            out.append((key, v))
    pri = {k: i for i, k in enumerate(hints)}
    out.sort(key=lambda kv: pri.get(kv[0], 99))
    return out


def hints_from(bd):
    """Aus der Aufschlüsselung der besten Version ableiten, wo die Verluste liegen."""
    h = []
    if bd["long"]["n"] and bd["short"]["n"]:
        h.append("sides")
    if bd["ausstieg_Zeit"]["summe"] < 0:
        h.append("max_hold")
    if bd["ausstieg_Stop"]["n"] > 1.5 * max(1, bd["ausstieg_Ziel"]["n"]):
        h += ["atr_mult", "rr"]
    if bd["wochenende"]["summe"] < 0:
        h.append("skip_weekend")
    if bd["nacht_0_7"]["summe"] < 0:
        h.append("skip_hours")
    if bd["bias_neutral"]["summe"] < 0 or bd["bias_baerisch"]["summe"] < 0 or bd["bias_bullisch"]["summe"] < 0:
        h += ["bias_block", "threshold", "max_conflict"]
    h += ["aw", "tw", "cooldown"]
    return h


def evaluate(preps, params, edges, min_tr):
    """Training und Validierung mit denselben Parametern. preps: {(aw,tw): prep}."""
    prep = preps[(params["aw"], params["tw"])]
    w, a, b, _ = edges
    ttr, _ = simulate(prep, w, a, params)
    vtr, _ = simulate(prep, a, b, params)
    ttr, vtr = tagged(ttr, prep["df"]), tagged(vtr, prep["df"])
    ft, st = fitness(ttr, min_tr[0])
    fv, sv = fitness(vtr, min_tr[1])
    return {"f_train": ft, "f_val": fv, "train": st, "val": sv, "t_trades": ttr, "v_trades": vtr}


def accept(new, best, tol=0.1):
    """Nur behalten, wenn Validierung klar besser ist, Training nicht schlechter wird und Phasen nicht verloren gehen."""
    if new["f_train"] <= -9 or new["f_val"] <= -9:
        return False, "zu wenige Trades (Ergebnis nicht aussagekräftig)"
    if new["f_val"] <= best["f_val"] + tol or new["f_train"] < best["f_train"] - tol:
        return False, "Validierung nicht klar besser oder Training schlechter"
    if new["val"].get("max_drawdown", 0) < -0.20:
        return False, "Drawdown auf Validierung über 20 %"
    if new["phasen_pos"] < best["phasen_pos"]:
        return False, "weniger Marktphasen im Plus"
    return True, "Training und Validierung besser, Phasen nicht schlechter"
