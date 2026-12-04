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

TFNAMES = ("15m", "30m", "1h", "4h", "1d")
AGENTS = ("technical", "structure", "flow")


def prepare_ops(df15, chunk=20000):
    """Meinungswerte (-1..1) je Kerze, Agent und Zeiteinheit. Keine Parameter, keine Gewichte."""
    base = all_features(df15)
    frames = {"15m": base}
    for name, (rule, delta) in TFS.items():
        frames[name] = align_higher(all_features(resample_ohlcv(df15, rule)), df15.index, delta)
    sess = session_features(df15)
    n = len(df15)
    val = {(tf, a): np.zeros(n) for tf in TFNAMES for a in AGENTS}
    val[("15m", "sessions")] = np.zeros(n)
    fn = {"technical": ta_opinion, "structure": structure_opinion, "flow": flow_opinion}
    for lo in range(0, n, chunk):                      # stückweise: begrenzt den Speicherbedarf bei vielen Kerzen
        hi = min(n, lo + chunk)
        recs = {k: v.iloc[lo:hi].to_dict("records") for k, v in frames.items()}
        srec = sess.iloc[lo:hi].to_dict("records")
        for j in range(hi - lo):
            i = lo + j
            for tf in TFNAMES:
                r = recs[tf][j]
                for a in AGENTS:
                    val[(tf, a)][i] = fn[a](r).value
            val[("15m", "sessions")][i] = session_opinion(srec[j]).value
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
    "T_mit30": {"15m": 0.15, "30m": 0.15, "1h": 0.25, "4h": 0.225, "1d": 0.225},
    "T_nur30": {"15m": 0.0, "30m": 0.20, "1h": 0.30, "4h": 0.25, "1d": 0.25},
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


# =====================================================================================================================
# Walk-Forward-Optimierung (Schema 2): Bewertung über mehrere unabhängige Testfenster, Hürden H1-H8, Champion-Vergleich.
# Alles nur Rückprüfung. Nichts hier schreibt Dateien oder berührt den Live-/Paper-Betrieb.
# =====================================================================================================================

from core.significance import daily_pnl, dsr, paired_bootstrap, sharpe, sign_test   # noqa: E402
from core.walkforward import regimes                                                # noqa: E402

GATES = {
    "min_folds": 4,                 # weniger Testfenster: Ergebnis nicht ausreichend bewertbar
    "min_oos_trades": 60,           # H1: Test-Trades über alle Folds
    "min_fold_trades": 5,           # H1: Trades je Fold ...
    "min_fold_share": 2 / 3,        # H1: ... in mindestens diesem Anteil der Folds
    "tol_fitness": 0.1,             # H2: Mindestabstand der Bewertungszahl (Test) zum Champion
    "fold_win_share": 0.6,          # H2: Anteil der Folds, in denen der Herausforderer besser ist
    "cost_mults": (1.5, 2.0),       # H3: Kostenstress
    "delay": 1,                     # H3: Einstieg eine Kerze später
    "regime_min_trades": 10,        # H4: Phase nur bewerten, wenn beide so viele Trades haben
    "regime_tol": 0.02,             # H4: höchstens 2 % des Kontos schlechter je Phase
    "side_min_trades": 10,          # H5: Seite nur bewerten ab so vielen Trades
    "p_boot": 0.05,                 # H6: gepaarter Bootstrap, einseitig
    "dsr_min": 0.95,                # H6: Deflated Sharpe Ratio der Verbesserung
    "tresor_min_trades": 15,        # H8
    "tresor_p": 0.05,               # H8: Zufallstest (zufällige Richtung)
    "tresor_max_looks": 3,          # H8: Blicke in denselben Tresor
    "tresor_random_n": 100,
}

NUMERIC_KEYS = ("threshold", "max_conflict", "atr_mult", "rr", "max_hold", "bias_block", "cooldown")
# Parameter, die der Live-Betrieb (core/system_live.py) heute NICHT kennt; nur mit diesen Werten ist eine Version 1:1 live umsetzbar
LIVE_NEUTRAL = {"sides": "both", "bias_block": 0.1, "skip_hours": [], "skip_weekend": False, "cooldown": 0,
                "aw": "A_basis", "tw": "T_basis"}


def live_faehig(params):
    return all(params.get(k, v) == v for k, v in LIVE_NEUTRAL.items())


def change_key(change):
    """Eindeutiger Schlüssel einer Änderung (für 'schon geprüft')."""
    return "|".join(f"{k}={v!r}" for k, v in sorted(change.items()))


class Evaluator:
    """Rechnet Parameter auf den Fenstern eines Walk-Forward-Plans. Ergebnisse je (Parameter, Variante) werden gemerkt."""

    def __init__(self, ops, plan):
        self.ops, self.plan, self.df = ops, plan, ops["df"]
        self._preps, self._memo = {}, {}
        self.regime = regimes(self.df).to_numpy()

    def prep(self, params):
        key = (params.get("aw", "A_basis"), params.get("tw", "T_basis"))
        if key not in self._preps:
            self._preps[key] = make_prep(self.ops, AW_VARIANTS[key[0]], TW_VARIANTS[key[1]])
        return self._preps[key]

    def run(self, params, window, cost_mult=1.0, delay=0):
        k = (json_key(params), tuple(window), cost_mult, delay)
        if k not in self._memo:
            tr, _ = simulate(self.prep(params), window[0], window[1], params, cost_mult=cost_mult, delay=delay)
            for t in tr:
                t["phase"] = str(self.regime[max(t["i_ein"] - 1, 0)])
            self._memo[k] = tr
        return self._memo[k]

    def folds(self, params, cost_mult=1.0, delay=0):
        return {"train": [self.run(params, f.train, cost_mult, delay) for f in self.plan.folds],
                "test": [self.run(params, f.test, cost_mult, delay) for f in self.plan.folds]}

    def test_windows(self):
        return [f.test for f in self.plan.folds]


def json_key(params):
    import json
    return json.dumps(params, sort_keys=True, default=str)


def _flat(lists):
    return [t for x in lists for t in x]


def _sum(trades):
    return float(sum(t["pct"] for t in trades))


def _fit(trades):
    return fitness(trades, 2)


def _brief(st):
    keys = ("trades", "total_return", "profit_factor", "max_drawdown", "sharpe_per_trade", "win_rate", "expectancy")
    return {k: (round(st[k], 5) if isinstance(st.get(k), float) else st.get(k)) for k in keys if k in st}


def base_eval(E, params):
    """Grundbewertung auf allen Folds: Training (IS) und Test (OOS), Long/Short-Aufteilung, Phasen, Tagesreihe."""
    f = E.folds(params)
    test, train = _flat(f["test"]), _flat(f["train"])
    fit_oos, st_oos = _fit(test)
    fit_is, st_is = _fit(train)
    daily = daily_pnl(test, E.df.index, E.test_windows())
    sides = {}
    for name, sd in (("long", 1), ("short", -1)):
        x = [t for t in test if t["seite"] == sd]
        sides[name] = {"anteil_im_system": _brief(trade_stats([t["pct"] for t in x]))}
    phases = {}
    for t in test:
        phases.setdefault(t["phase"], []).append(t["pct"])
    return {"params": params, "fit_oos": fit_oos, "fit_is": fit_is, "oos": _brief(st_oos), "is": _brief(st_is),
            "folds": [{"nr": fo.nr, "test_trades": len(te), "test_summe": round(_sum(te), 5),
                       "train_trades": len(tr), "train_summe": round(_sum(tr), 5)}
                      for fo, te, tr in zip(E.plan.folds, f["test"], f["train"])],
            "seiten": sides, "phasen": {k: {"n": len(v), "summe": round(float(sum(v)), 5)} for k, v in sorted(phases.items())},
            "daily": daily, "sr_oos": sharpe(daily.to_numpy()), "_test": test, "_train": train}


def separate_sides(E, params):
    """Long und Short als getrennte Läufe (nur eine Seite erlaubt), Testfenster."""
    out = {}
    for name in ("long", "short"):
        p = dict(params, sides=name)
        x = _flat(E.folds(p)["test"])
        out[name] = _brief(trade_stats([t["pct"] for t in x]))
    return out


def gate(name, ok, detail, status=None):
    return {"huerde": name, "ok": bool(ok), "detail": detail, **({"status": status} if status else {})}


def h1_data(ev, g=GATES):
    n = ev["oos"].get("trades", 0)
    folds = ev["folds"]
    good = sum(1 for f in folds if f["test_trades"] >= g["min_fold_trades"])
    ok = n >= g["min_oos_trades"] and good >= g["min_fold_share"] * len(folds)
    return gate("H1 Datenmenge", ok, f"{n} Test-Trades (nötig {g['min_oos_trades']}), {good}/{len(folds)} Folds mit "
                f">= {g['min_fold_trades']} Trades", None if ok else "nicht ausreichend bewertbar")


def h2_champion(ev, ch, g=GATES):
    diff = [(a["test_summe"], b["test_summe"]) for a, b in zip(ev["folds"], ch["folds"]) if a["test_summe"] != b["test_summe"]]
    wins = sum(1 for a, b in diff if a > b)
    share = wins / len(diff) if diff else 0.0
    is_up = ev["fit_is"] > ch["fit_is"]
    oos_up = ev["fit_oos"] > ch["fit_oos"] + g["tol_fitness"]
    ok = is_up and oos_up and share >= g["fold_win_share"]
    return gate("H2 besser als Champion", ok,
                f"Test-Bewertung {ev['fit_oos']:.3f} vs {ch['fit_oos']:.3f} (nötig +{g['tol_fitness']}); "
                f"Training {ev['fit_is']:.3f} vs {ch['fit_is']:.3f}; besser in {wins}/{len(diff)} unterschiedlichen Folds "
                f"(nötig {g['fold_win_share']:.0%}, Vorzeichentest p={sign_test(wins, len(diff)):.3f})")


def h3_costs(E, ev_params, ch_params, g=GATES):
    rows, ok = [], True
    for label, cm, dl in [(f"Kosten x{c:g}", c, 0) for c in g["cost_mults"]] + [(f"Einstieg +{g['delay']} Kerze", 1.0, g["delay"])]:
        a = _sum(_flat(E.folds(ev_params, cm, dl)["test"]))
        b = _sum(_flat(E.folds(ch_params, cm, dl)["test"]))
        good = a >= b and a >= 0
        ok &= good
        rows.append(f"{label}: {a:+.2%} vs Champion {b:+.2%}{'' if good else ' (nicht erfüllt)'}")
    return gate("H3 Kosten und Verzögerung", ok, "; ".join(rows))


def h4_phases(ev, ch, g=GATES):
    bad, checked = [], 0
    for ph, a in ev["phasen"].items():
        b = ch["phasen"].get(ph)
        if ph == "unbekannt" or not b or a["n"] < g["regime_min_trades"] or b["n"] < g["regime_min_trades"]:
            continue
        checked += 1
        if a["summe"] < b["summe"] - g["regime_tol"]:
            bad.append(f"{ph}: {a['summe']:+.2%} vs {b['summe']:+.2%}")
    return gate("H4 Marktphasen", not bad, (f"{checked} Phasen geprüft" + (": schlechter in " + "; ".join(bad) if bad else ", keine deutlich schlechter")))


def h5_sides(ev, params, g=GATES):
    """Jede eingeschaltete Seite für sich nach Kosten mindestens bei null. Gibt (gate, abzuschaltende Seiten)."""
    enabled = {"both": ("long", "short"), "long": ("long",), "short": ("short",)}[params.get("sides", "both")]
    bad, notes = [], []
    for sd in enabled:
        st = ev["seiten"][sd]["anteil_im_system"]
        n = st.get("trades", 0)
        if n < g["side_min_trades"]:
            notes.append(f"{sd}: nur {n} Trades (nicht bewertbar)")
            continue
        if st["expectancy"] < 0:
            bad.append(sd)
            notes.append(f"{sd}: Erwartung {st['expectancy']:+.4%} je Trade (negativ)")
        else:
            notes.append(f"{sd}: Erwartung {st['expectancy']:+.4%} je Trade")
    return gate("H5 Long/Short getrennt", not bad, "; ".join(notes)), bad


def h6_stats(ev, ch, trial_srs_diff, n_trials, g=GATES):
    a, b = ev["daily"].align(ch["daily"], fill_value=0.0)
    diff = (a - b).to_numpy()
    bs = paired_bootstrap(diff, seed=n_trials)
    d = dsr(diff, n_trials, trial_srs_diff)
    ok = bs["p"] < g["p_boot"] and d["dsr"] >= g["dsr_min"]
    return gate("H6 Statistik", ok, f"Bootstrap p={bs['p']:.4f} (nötig < {g['p_boot']}), DSR {d['dsr']:.3f} "
                f"(nötig >= {g['dsr_min']}, Sharpe/Tag der Verbesserung {d['sr']:.3f} gegen Messlatte {d['sr_star']:.3f} "
                f"bei {n_trials} Versuchen)"), {"bootstrap": bs, "dsr": d, "sr_diff": sharpe(diff)}


def neighbours(champ, change):
    """Nachbarwerte der geänderten Zahl-Parameter (für das Plateau). Kategorische Werte haben keine Nachbarn."""
    out = []
    for k, v in change.items():
        if k not in NUMERIC_KEYS:
            continue
        vals = sorted(set(CHOICES.get(k, [])) | {START_PARAMS[k], champ[k], v})
        i = vals.index(v)
        for j in (i - 1, i + 1):
            if 0 <= j < len(vals) and vals[j] != champ[k]:
                out.append(dict(champ, **dict(change, **{k: vals[j]})))
    return out


def h7_plateau(E, champ, change, ch_ev):
    nb = neighbours(champ, change)
    if not nb:
        return gate("H7 Robustheit (Nachbarn)", True, "nur kategorische Änderung: keine Nachbarwerte, nicht anwendbar")
    rows, ok = [], True
    for p in nb:
        f = base_eval(E, p)["fit_oos"]
        good = f >= ch_ev["fit_oos"]
        ok &= good
        diff = {k: p[k] for k in change if p[k] != change[k]}
        rows.append(f"{diff}: {f:.3f}{'' if good else ' (schlechter als Champion)'}")
    return gate("H7 Robustheit (Nachbarn)", ok, f"Champion {ch_ev['fit_oos']:.3f}; " + "; ".join(rows))


def h8_tresor(E, cand, champ, g=GATES):
    from core.system_backtest import random_direction_test
    w = E.plan.tresor
    a, b = E.run(cand, w), E.run(champ, w)
    if len(a) < g["tresor_min_trades"]:
        return gate("H8 Tresor", False, f"nur {len(a)} Trades im Tresor (nötig {g['tresor_min_trades']})",
                    "nicht ausreichend bewertbar"), {}
    rt = random_direction_test(E.prep(cand), w[0], w[1], cand, n=g["tresor_random_n"])
    sa, sb = _sum(a), _sum(b)
    ok = sa >= sb and sa >= 0 and rt["p_value"] <= g["tresor_p"]
    return gate("H8 Tresor", ok, f"{len(a)} Trades, Ergebnis {sa:+.2%} vs Champion {sb:+.2%}, Zufallstest p={rt['p_value']:.3f} "
                f"(nötig <= {g['tresor_p']})"), {"tresor": _brief(trade_stats([t['pct'] for t in a])),
                                                 "tresor_champion": _brief(trade_stats([t['pct'] for t in b])), "zufallstest": rt}


def absolute_check(ev, trial_srs_abs, n_trials, g=GATES):
    """'belastbar' heißt zusätzlich: signifikant besser als gar nicht zu handeln (nach Mehrfachtest-Korrektur)."""
    x = ev["daily"].to_numpy()
    bs = paired_bootstrap(x, seed=n_trials + 1)
    d = dsr(x, n_trials, trial_srs_abs)
    ok = bs["p"] < g["p_boot"] and d["dsr"] >= g["dsr_min"] and ev["oos"].get("total_return", -1) > 0
    return {"ok": bool(ok), "bootstrap_p": bs["p"], "dsr": d["dsr"], "sr_star": d["sr_star"]}
