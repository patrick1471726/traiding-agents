"""Rückprüfung des Gesamtsystems (Agenten -> Decision Engine -> Risk Gate -> Papier-Ausführung) auf 15-Minuten-Kerzen.
Höhere Zeiteinheiten (1h, 4h, 1d) werden aus denselben Kerzen gebildet und erst nach ihrem Schluss verwendet (kein Look-ahead).
Einstieg zum Eröffnungskurs der NÄCHSTEN Kerze; Stop und Ziel mit Hoch/Tief; bei beidem in einer Kerze zählt der Stop."""

import itertools

import numpy as np
import pandas as pd

from agents.opinion import flow_opinion, structure_opinion, ta_opinion
from core import risk_gate as rg
from core.decision_engine import combine
from core.quant import monte_carlo, trade_stats
from core.ta import all_features, align_higher, resample_ohlcv, session_features, session_opinion

TFS = {"30m": ("30min", pd.Timedelta(minutes=30)), "1h": ("1h", pd.Timedelta(hours=1)), "4h": ("4h", pd.Timedelta(hours=4)), "1d": ("1D", pd.Timedelta(days=1))}


def prepare(df15, agent_w=None):
    """Berechnet je Zeitschritt Score, Bias, Konflikt und Schwankung. Unabhängig von den Parametern."""
    base = all_features(df15)
    sess = session_features(df15)
    frames = {"15m": base}
    for name, (rule, delta) in TFS.items():
        f = all_features(resample_ohlcv(df15, rule))
        frames[name] = align_higher(f, df15.index, delta)
    recs = {k: v.to_dict("records") for k, v in frames.items()}
    srec = sess.to_dict("records")
    n = len(df15)
    score, bias, conflict = np.zeros(n), np.zeros(n), np.zeros(n)
    atr = {"1h": frames["1h"]["atr_pct"].to_numpy(), "4h": frames["4h"]["atr_pct"].to_numpy()}
    for i in range(n):
        ops = []
        for tf in ("15m", "30m", "1h", "4h", "1d"):
            r = recs[tf][i]
            ops += [(tf, ta_opinion(r)), (tf, structure_opinion(r)), (tf, flow_opinion(r))]
        ops.append(("15m", session_opinion(srec[i])))
        d = combine(ops, threshold=0.0, max_conflict=9.0, agent_w=agent_w)
        score[i], bias[i], conflict[i] = d.score, d.bias, d.conflict
    return {"df": df15, "score": score, "bias": bias, "conflict": conflict, "atr": atr,
            "hour": df15.index.hour.to_numpy(), "dow": df15.index.dayofweek.to_numpy()}


def simulate(prep, start, end, params, start_capital=300.0, flip_seed=None, cost_mult=1.0, delay=0):
    """params: threshold, max_conflict, atr_mult, rr, atr_tf, max_hold. Gibt (Trades, Endkonto).
    Stresstests (nur Rückprüfung): cost_mult vervielfacht Gebühr, Slippage und Leihgebühr im Ergebnis (die Entscheidung des
    Risk Gate bleibt wie live); delay verschiebt den Einstieg um so viele Kerzen nach hinten. Standardwerte = unverändert."""
    if cost_mult < 1.0 or delay < 0:
        raise ValueError("Stresstest darf nur verschärfen (cost_mult >= 1, delay >= 0)")
    df = prep["df"]
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    times = df.index
    th, mc, am, rr_t, tf, hold = (params[k] for k in ("threshold", "max_conflict", "atr_mult", "rr", "atr_tf", "max_hold"))
    rng = np.random.default_rng(flip_seed) if flip_seed is not None else None
    eq, peak, consec, last_loss_i = start_capital, start_capital, 0, -10**9
    day, day_eq = None, eq
    trades, i = [], start
    while i < end - 2 - delay:
        d = times[i].date()
        if d != day:
            day, day_eq = d, eq
        s, b, cf, a = prep["score"][i], prep["bias"][i], prep["conflict"][i], prep["atr"][tf][i]
        ok = abs(s) >= th and cf <= mc and not (b * s < 0 and abs(b) >= params.get("bias_block", 0.1)) and a == a and a > 0
        if ok and "hour" in prep:
            if prep["hour"][i] in params.get("skip_hours", ()) or (params.get("skip_weekend") and prep["dow"][i] >= 5):
                ok = False
        if not ok:
            i += 1
            continue
        side = 1 if s > 0 else -1
        if params.get("sides", "both") == "long" and side < 0 or params.get("sides", "both") == "short" and side > 0:
            i += 1
            continue
        if rng is not None and rng.random() < 0.5:
            side = -side
        e0 = i + 1 + delay                                   # Einstiegskerze
        entry = o[e0]
        stop = entry * (1 - side * am * a)
        tp = entry * (1 + side * rr_t * am * a)
        g = rg.evaluate(side, entry, stop, tp, eq, day_eq, peak, consec,
                        minutes_since_loss=(i - last_loss_i) * 15, hold_days=hold / 96)
        if not g.approved:
            i += 1
            continue
        exit_px, j, why = c[min(e0 + hold, end - 1)], min(e0 + hold, end - 1), "Zeit"
        for k in range(e0, min(e0 + hold, end - 1) + 1):
            hit_stop = (l[k] <= stop) if side == 1 else (h[k] >= stop)
            hit_tp = (h[k] >= tp) if side == 1 else (l[k] <= tp)
            if hit_stop:
                exit_px, j, why = (min(o[k], stop) if side == 1 else max(o[k], stop)), k, "Stop"
                break
            if hit_tp:
                exit_px, j, why = tp, k, "Ziel"
                break
        move = side * (exit_px / entry - 1)
        cost = (2 * rg.COST_ONE_WAY + 0.0003 * ((j - i) / 96)) * cost_mult
        pnl_eur = g.notional * (move - cost)
        pnl_eur = max(pnl_eur, -g.margin)                    # isolierte Margin: Verlust höchstens die Margin
        pct = pnl_eur / eq
        eq += pnl_eur
        peak = max(peak, eq)
        consec = consec + 1 if pnl_eur < 0 else 0
        if pnl_eur < 0:
            last_loss_i = j
        trades.append({"zeit": str(times[e0]), "aus": str(times[j]), "i_ein": int(e0), "i_aus": int(j), "seite": side,
                       "bewegung": float(move), "kosten": float(cost), "anteil": float(g.notional / (eq - pnl_eur)), "grund": why, "pct": pct, "eur": pnl_eur,
                       "rr": g.reward_risk, "bars": j - i})
        if eq < peak * (1 - rg.MAX_DRAWDOWN):
            break
        i = j + 1 + int(params.get("cooldown", 0))
    return trades, eq


GRID = {"threshold": [0.2, 0.3, 0.4], "max_conflict": [0.5], "atr_mult": [1.5, 2.0, 3.0], "rr": [2.0, 3.0],
        "atr_tf": ["1h", "4h"], "max_hold": [96, 288], "sides": ["both", "long", "short"]}


def grid_params(grid=GRID):
    keys = list(grid)
    return [dict(zip(keys, v)) for v in itertools.product(*grid.values())]


def score_params(trades):
    st = trade_stats([t["pct"] for t in trades])
    n = st.get("trades", 0)
    if n < 15:
        return -9.0
    return st["expectancy"] / max(1e-9, np.std([t["pct"] for t in trades], ddof=1)) * np.sqrt(n)


def walk_forward(prep, warmup, n_folds=4, grid=GRID):
    n = len(prep["df"])
    edges = np.linspace(warmup, n, n_folds + 2).astype(int)
    oos, folds = [], []
    for k in range(n_folds):
        tr_end, te_end = edges[k + 1], edges[k + 2]
        best, best_s = None, -1e9
        for p in grid_params(grid):
            t, _ = simulate(prep, warmup, tr_end, p)
            s = score_params(t)
            if s > best_s:
                best, best_s = p, s
        t, _ = simulate(prep, tr_end, te_end, best)
        folds.append({"fold": k + 1, "train_score": best_s, "params": best,
                      "test": trade_stats([x["pct"] for x in t]), "test_start": str(prep["df"].index[tr_end]),
                      "test_end": str(prep["df"].index[te_end - 1])})
        oos += t
    return oos, folds, edges


def random_direction_test(prep, start, end, params, n=100):
    """Gleiche Einstiegszeitpunkte, aber zufällige Richtung. Wie oft schlägt der Zufall das System?"""
    real, _ = simulate(prep, start, end, params)
    real_ret = sum(t["pct"] for t in real)
    rets = []
    for s in range(n):
        t, _ = simulate(prep, start, end, params, flip_seed=s)
        rets.append(sum(x["pct"] for x in t))
    return {"real": real_ret, "random_mean": float(np.mean(rets)), "p_value": float(np.mean(np.array(rets) >= real_ret)),
            "trades": len(real)}


def buy_hold(df, start, end):
    return float(df["close"].iloc[end - 1] / df["open"].iloc[start] - 1)
