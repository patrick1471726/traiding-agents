"""Ursachenanalyse System v1 (nur Auswertung, keine Optimierung, keine Strategieänderung).

Alles wird ausschließlich auf den Walk-Forward-TESTFENSTERN gerechnet. Der Tresor wird nicht benutzt.
Bausteine:
- Varianten-Abgleich: Gesamtsystem, "nur Agent X", "ohne Agent X", "nur Zeitebene Y", "ohne Zeitebene Y"
  (gleiche Regeln, Stop/Ziel, Risk Gate und Kosten wie live; nur die Gewichte der Decision Engine werden gesetzt).
- Signalqualität je Baustein (13 Meinungsreihen) ohne Handelsmechanik: Kursbewegung nach dem Signal (Einstieg zur
  nächsten Eröffnung) über 1 h / 4 h / 24 h, je Fold gemittelt, verglichen mit den Kosten einer Runde.
- Trade-Zuordnung im Gesamtsystem: Ergebnis der Trades, bei denen ein Baustein zustimmte / widersprach.
- Widersprüche: Konfliktmaß, Uneinigkeit zwischen Agenten und Zeitebenen.
Kosten: Gebühr 0,25 % + Slippage 0,05 % je Seite (+ Leihgebühr) wie im Backtest; brutto = vor diesen Kosten.
"""

import numpy as np
import pandas as pd

from core.decision_engine import AGENT_W, TF_W
from core.optimizer import START_PARAMS, make_prep
from core.risk_gate import COST_ONE_WAY
from core.system_backtest import simulate
from core.walkforward import regimes

AGENTS4 = ("technical", "structure", "flow", "sessions")
TFS4 = ("15m", "1h", "4h", "1d")
NAMES = {"technical": "Technik", "structure": "Struktur", "flow": "Flow", "sessions": "Handelszeiten"}
DEAD = 0.05                     # |Meinung| darunter gilt als neutral
ROUND_TRIP = 2 * COST_ONE_WAY   # 0,6 % Kursbewegung kostet eine Runde


# ---------------- Hilfen ----------------

def boot_ci(x, n=2000, seed=0):
    x = np.asarray(x, dtype=float)
    if len(x) < 5:
        return (float("nan"), float("nan")), float("nan")
    rng = np.random.default_rng(seed)
    means = x[rng.integers(0, len(x), size=(n, len(x)))].mean(axis=1)
    p_pos = float((np.sum(means - x.mean() >= x.mean()) + 1) / (n + 1))     # einseitig: Mittel > 0
    return (float(np.percentile(means, 5)), float(np.percentile(means, 95))), p_pos


def trade_table(trades):
    """Kennzahlen je Trade-Liste. Alle Werte in Anteilen des Kontos (pct) bzw. der Kursbewegung."""
    if not trades:
        return {"trades": 0}
    net = np.array([t["pct"] for t in trades])
    gross = np.array([t["anteil"] * t["bewegung"] for t in trades])
    cost = np.array([t["anteil"] * t["kosten"] for t in trades])
    move = np.array([t["bewegung"] for t in trades])
    ci, p = boot_ci(net)
    gci, gp = boot_ci(gross, seed=1)
    wins, losses = net[net > 0].sum(), -net[net < 0].sum()
    return {"trades": int(len(net)), "netto_je_trade": float(net.mean()), "netto_ci90": ci, "netto_p_pos": p,
            "brutto_je_trade": float(gross.mean()), "brutto_ci90": gci, "brutto_p_pos": gp,
            "kosten_je_trade": float(cost.mean()), "netto_summe": float(net.sum()), "brutto_summe": float(gross.sum()),
            "kosten_summe": float(cost.sum()), "profitfaktor": float(wins / losses) if losses > 0 else float("inf"),
            "treffer_netto": float((net > 0).mean()), "treffer_brutto": float((move > 0).mean()),
            "bewegung_je_trade": float(move.mean()), "kosten_bewegung": float(np.mean([t["kosten"] for t in trades])),
            "kosten_anteil_an_brutto_gewinnen": float(cost.sum() / gross[gross > 0].sum()) if (gross > 0).any() else None}


def split_sides(trades):
    return {"long": trade_table([t for t in trades if t["seite"] == 1]),
            "short": trade_table([t for t in trades if t["seite"] == -1])}


# ---------------- Varianten ----------------

def run_on_tests(prep, plan, params):
    out = []
    for f in plan.folds:
        tr, _ = simulate(prep, f.test[0], f.test[1], params)
        for t in tr:
            t["fold"] = f.nr
        out += tr
    return out


def variants():
    """(Name, Agentengewichte, Zeitebenengewichte). Gewichte nicht genannter Bausteine = 0."""
    base_a = {k: AGENT_W.get(k, 0.0) for k in AGENTS4}
    base_t = {k: TF_W.get(k, 0.0) for k in TFS4}
    out = [("Gesamtsystem (live)", base_a, base_t)]
    for a in AGENTS4:
        out.append((f"nur {NAMES[a]}", {k: (1.0 if k == a else 0.0) for k in AGENTS4}, base_t))
    for a in AGENTS4:
        out.append((f"ohne {NAMES[a]}", {k: (0.0 if k == a else v) for k, v in base_a.items()}, base_t))
    for tf in TFS4:
        out.append((f"nur {tf}", base_a, {k: (1.0 if k == tf else 0.0) for k in TFS4}))
    for tf in TFS4:
        out.append((f"ohne {tf}", base_a, {k: (0.0 if k == tf else v) for k, v in base_t.items()}))
    return out


def variant_table(ops, plan, params=START_PARAMS):
    rows = []
    for name, aw, tw in variants():
        prep = make_prep(ops, aw, tw)
        tr = run_on_tests(prep, plan, params)
        folds = {}
        for t in tr:
            folds[t["fold"]] = folds.get(t["fold"], 0.0) + t["pct"]
        pos = sum(1 for f in plan.folds if folds.get(f.nr, 0.0) > 0)
        traded = sum(1 for f in plan.folds if f.nr in folds)
        rows.append({"variante": name, "gesamt": trade_table(tr), "seiten": split_sides(tr),
                     "folds_positiv": pos, "folds_mit_trades": traded,
                     "ausstieg": {w: trade_table([t for t in tr if t["grund"] == w]) for w in ("Stop", "Ziel", "Zeit")},
                     "_trades": tr})
    return rows


# ---------------- Signalqualität ohne Handelsmechanik ----------------

def forward_moves(df, h):
    """Kursbewegung von der nächsten Eröffnung (i+1) bis zur Eröffnung i+1+h."""
    o = df["open"].to_numpy()
    fwd = np.full(len(o), np.nan)
    fwd[:-1 - h] = o[1 + h:] / o[1:-h] - 1
    return fwd


def signal_quality(ops, plan, horizons=(4, 16, 96)):
    """Je Baustein und Horizont: mittlere Bewegung in Signalrichtung (Long und Short getrennt), Trefferquote und
    Rangkorrelation, je Fold berechnet und über die Folds gemittelt (Folds sind zeitlich getrennt; t-Wert über Folds)."""
    df = ops["df"]
    series = dict(ops["val"])
    combined = make_prep(ops)
    series[("alle", "Score")] = combined["score"]
    res = []
    for h in horizons:
        fwd = forward_moves(df, h)
        for key, v in series.items():
            per = {"long": [], "short": [], "ic": [], "treffer_long": [], "treffer_short": [], "n_long": 0, "n_short": 0}
            for f in plan.folds:
                a, b = f.test[0], f.test[1] - 1 - h                    # Bewegung endet im selben Testfenster
                vv, ff = v[a:b], fwd[a:b]
                ok = np.isfinite(ff) & np.isfinite(vv)
                vv, ff = vv[ok], ff[ok]
                lo, sh = vv >= DEAD, vv <= -DEAD
                if lo.sum() >= 20:
                    per["long"].append(ff[lo].mean())
                    per["treffer_long"].append((ff[lo] > 0).mean())
                    per["n_long"] += int(lo.sum())
                if sh.sum() >= 20:
                    per["short"].append(-ff[sh].mean())
                    per["treffer_short"].append((ff[sh] < 0).mean())
                    per["n_short"] += int(sh.sum())
                if len(vv) > 50 and vv.std() > 0:
                    per["ic"].append(pd.Series(vv).rank().corr(pd.Series(ff).rank()))

            def m_t(x):
                x = np.asarray(x, dtype=float)
                if len(x) < 5:
                    return None, None
                return float(x.mean()), float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))) if x.std(ddof=1) > 0 else 0.0
            ml, tl = m_t(per["long"])
            ms, ts = m_t(per["short"])
            mi, ti = m_t(per["ic"])
            res.append({"zeitebene": key[0], "agent": key[1], "horizont_kerzen": h,
                        "long_bewegung": ml, "long_t": tl, "long_treffer": float(np.mean(per["treffer_long"])) if per["treffer_long"] else None,
                        "long_signale": per["n_long"], "long_folds": len(per["long"]),
                        "short_bewegung": ms, "short_t": ts, "short_treffer": float(np.mean(per["treffer_short"])) if per["treffer_short"] else None,
                        "short_signale": per["n_short"], "short_folds": len(per["short"]),
                        "ic": mi, "ic_t": ti, "ic_folds": len(per["ic"])})
    return res


# ---------------- Zuordnung im Gesamtsystem ----------------

def attribution(ops, trades):
    """Für jeden Trade des Gesamtsystems: Stimmte Baustein (Zeitebene, Agent) bei Signalgabe zu, widersprach er oder
    war er neutral? Ergebnis der Trades je Gruppe (netto), Long und Short getrennt."""
    out = []
    for (tf, ag), v in ops["val"].items():
        groups = {"zustimmung": [], "widerspruch": [], "neutral": []}
        for t in trades:
            s = t["i_ein"] - 1
            x = v[s] * t["seite"]
            g = "zustimmung" if x >= DEAD else ("widerspruch" if x <= -DEAD else "neutral")
            groups[g].append(t)
        row = {"zeitebene": tf, "agent": ag}
        for g, tr in groups.items():
            row[g] = {"gesamt": trade_table(tr), **split_sides(tr)}
        out.append(row)
    return out


def agreement_buckets(ops, trades):
    """Wie viele der 13 Bausteine stimmten dem Trade zu? Ergebnis je Anzahl."""
    keys = list(ops["val"])
    buckets = {}
    for t in trades:
        s = t["i_ein"] - 1
        k = sum(1 for key in keys if ops["val"][key][s] * t["seite"] >= DEAD)
        w = sum(1 for key in keys if ops["val"][key][s] * t["seite"] <= -DEAD)
        label = f"{k} dafür / {w} dagegen"
        b = "0-4 dafür" if k <= 4 else ("5-6 dafür" if k <= 6 else ("7-8 dafür" if k <= 8 else "9+ dafür"))
        buckets.setdefault(b, []).append(t)
        t["_zust"] = label
    return {b: {"gesamt": trade_table(tr), **split_sides(tr)} for b, tr in sorted(buckets.items())}


def bucket_by(prep, trades, key, edges, label):
    out = {}
    for t in trades:
        v = prep[key][t["i_ein"] - 1]
        x = abs(v) if key == "score" else (v * t["seite"] if key == "bias" else v)     # Bias relativ zur Trade-Richtung
        for lo, hi in zip(edges[:-1], edges[1:]):
            if lo <= x < hi:
                out.setdefault(f"{label} {lo:g}-{hi:g}", []).append(t)
                break
    return {b: {"gesamt": trade_table(tr), **split_sides(tr)} for b, tr in out.items()}


def disagreement(ops, plan):
    """Wie oft widersprechen sich Agenten (gleiche Zeitebene) und Zeitebenen (gleicher Agent) auf den Testfenstern?
    Anteil der Kerzen, auf denen beide eine Meinung haben und diese entgegengesetzt ist."""
    idx = np.concatenate([np.arange(f.test[0], f.test[1]) for f in plan.folds])
    val = ops["val"]

    def rate(a, b):
        x, y = val[a][idx], val[b][idx]
        both = (np.abs(x) >= DEAD) & (np.abs(y) >= DEAD)
        return float(((np.sign(x) != np.sign(y)) & both).sum() / max(both.sum(), 1)), float(both.mean())
    agents = {}
    for tf in TFS4:
        for a1, a2 in (("technical", "structure"), ("technical", "flow"), ("structure", "flow")):
            agents[f"{tf}: {NAMES[a1]} vs {NAMES[a2]}"] = rate((tf, a1), (tf, a2))
    tfs = {}
    for ag in ("technical", "structure", "flow"):
        for t1, t2 in (("15m", "1d"), ("15m", "1h"), ("1h", "4h"), ("4h", "1d")):
            tfs[f"{NAMES[ag]}: {t1} vs {t2}"] = rate((t1, ag), (t2, ag))
    return {"agenten": agents, "zeitebenen": tfs}


def phases(df, trades):
    reg = regimes(df).to_numpy()
    out = {}
    for t in trades:
        out.setdefault(str(reg[t["i_ein"] - 1]), []).append(t)
    return {k: {"gesamt": trade_table(v), **split_sides(v)} for k, v in sorted(out.items())}


def break_even(tab):
    """Kostenfaktor, bei dem das Ergebnis null wäre (1 = heutige Kosten). <= 0: schon vor Kosten negativ."""
    g, c = tab.get("brutto_je_trade"), tab.get("kosten_je_trade")
    if g is None or not c:
        return None
    return float(g / c)
