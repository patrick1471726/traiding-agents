"""Endlose Strategie-Optimierung (nur Rückprüfung, kein Handel). Siehe core/optimizer.py.
Fortsetzen: Der Stand liegt in OUT/opt_state.json; ein erneuter Start macht dort weiter."""
import json
import os
import time

import numpy as np

from config import CONFIG
from core.data import fetch_candles
from core.optimizer import (AW_VARIANTS, START_PARAMS, TW_VARIANTS, accept, breakdown, candidates, evaluate, hints_from,
                            make_prep, phase_blocks, prepare_ops, split_edges, tagged)
from core.quant import monte_carlo, trade_stats
from core.system_backtest import buy_hold, random_direction_test, simulate

OUT = os.environ.get("OUT", "results/opt")
N = int(os.environ.get("N_CANDLES", "70000"))
MAX_ITER = int(os.environ.get("MAX_ITER", "100"))
MAX_SECONDS = float(os.environ.get("MAX_SECONDS", "17000"))
MIN_TR = (int(os.environ.get("MIN_TRADES_TRAIN", "30")), int(os.environ.get("MIN_TRADES_VAL", "15")))
os.makedirs(OUT, exist_ok=True)
t0 = time.time()


def short(r):
    s, v = r["train"], r["val"]
    f = lambda d: {k: (round(d[k], 4) if isinstance(d.get(k), float) else d.get(k)) for k in
                   ("trades", "total_return", "profit_factor", "max_drawdown", "sharpe_per_trade", "win_rate", "expectancy") if k in d}
    return {"f_train": round(r["f_train"], 3), "f_val": round(r["f_val"], 3), "train": f(s), "val": f(v)}


def main():
    if os.environ.get("CANDLES_FILE"):
        import pandas as pd
        df = pd.read_csv(os.environ["CANDLES_FILE"], index_col=0, parse_dates=True)
    else:
        df = fetch_candles(CONFIG.MARKET, "15m", N, pause=0.12)
    print(f"Kerzen {len(df)} {df.index[0]} bis {df.index[-1]} ({time.time() - t0:.0f}s)", flush=True)
    ops = prepare_ops(df)
    print(f"Meinungen berechnet ({time.time() - t0:.0f}s)", flush=True)
    preps = {(a, t): make_prep(ops, AW_VARIANTS[a], TW_VARIANTS[t]) for a in AW_VARIANTS for t in TW_VARIANTS}
    edges = split_edges(len(df), 250 * 96)
    pe = np.linspace(edges[0], edges[2], 7).astype(int)          # 6 Marktphasen über Training und Validierung

    def full(params):
        r = evaluate(preps, params, edges, MIN_TR)
        r["phasen"] = phase_blocks(r["t_trades"] + r["v_trades"], pe)
        r["phasen_pos"] = int(sum(1 for x in r["phasen"] if x > 0))
        return r

    sp = os.path.join(OUT, "opt_state.json")
    if os.path.exists(sp):
        S = json.load(open(sp))
        print(f"Fortsetzung bei Durchlauf {S['iter']}", flush=True)
    else:
        S = {"iter": 0, "best_params": START_PARAMS, "tried": [], "history": [], "data": {"von": str(df.index[0]), "bis": str(df.index[-1])}}
    best_p = S["best_params"]
    best = full(best_p)
    if S["iter"] == 0:
        bd = breakdown(best["t_trades"] + best["v_trades"], df, preps[(best_p["aw"], best_p["tw"])])
        S["start"] = {"params": best_p, **short(best), "aufschluesselung": bd}
        print("Start:", json.dumps(S["start"]["train"]), json.dumps(S["start"]["val"]), flush=True)
    tried = {tuple(x) for x in S["tried"]}
    log = open(os.path.join(OUT, "iterations.jsonl"), "a")
    while S["iter"] < MAX_ITER and time.time() - t0 < MAX_SECONDS:
        bd = breakdown(best["t_trades"] + best["v_trades"], df, preps[(best_p["aw"], best_p["tw"])])
        cands = candidates(best_p, tried, hints_from(bd))
        if not cands:
            print("Keine ungeprüften Einzeländerungen mehr.", flush=True)
            break
        key, v = cands[0]
        tried.add((key, repr(v)))
        S["iter"] += 1
        cand = dict(best_p, **{key: v})
        r = full(cand)
        ok, why = accept(r, best)
        sides = {}
        for sd in ("long", "short"):
            q = full(dict(cand, sides=sd))
            sides[sd] = {"train": short(q)["train"], "val": short(q)["val"]}
        rec = {"iteration": S["iter"], "aenderung": {key: v}, "ergebnis": short(r), "beste_vorher": short(best),
               "phasen_plus": r["phasen_pos"], "long_getrennt": sides["long"], "short_getrennt": sides["short"],
               "entscheidung": "behalten" if ok else "verworfen", "begruendung": why, "hinweise": hints_from(bd)[:4]}
        log.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")
        log.flush()
        S["history"].append({k: rec[k] for k in ("iteration", "aenderung", "entscheidung", "begruendung")} |
                            {"f_val": rec["ergebnis"]["f_val"], "f_train": rec["ergebnis"]["f_train"]})
        if ok:
            best_p, best = cand, r
            tried = set()                                  # neue beste Version: alles wieder offen
        S["best_params"], S["tried"] = best_p, [list(x) for x in tried]
        json.dump(S, open(sp, "w"), indent=1, default=str)
        print(f"#{S['iter']:3d} {key}={v!s:.30} -> {rec['entscheidung']} f_val {rec['ergebnis']['f_val']} (beste {rec['beste_vorher']['f_val']}) "
              f"({time.time() - t0:.0f}s)", flush=True)
    # Endbewertung: Test-Abschnitt wird hier zum ersten und einzigen Mal angesehen
    w, a, b, n = edges
    res = {"iterationen": S["iter"], "beste_parameter": best_p, "start_parameter": START_PARAMS, "aufteilung": {
        "training": [str(df.index[w]), str(df.index[a - 1])], "validierung": [str(df.index[a]), str(df.index[b - 1])],
        "test": [str(df.index[b]), str(df.index[n - 1])]}}
    for name, p in (("start", START_PARAMS), ("beste", best_p)):
        prep = preps[(p["aw"], p["tw"])]
        tr, eq = simulate(prep, b, n, p)
        res["test_" + name] = {"stats": trade_stats([t["pct"] for t in tr]), "endkonto": eq,
                               "mc": monte_carlo([t["pct"] for t in tr]) if tr else {},
                               "long": trade_stats([t["pct"] for t in tr if t["seite"] == 1]),
                               "short": trade_stats([t["pct"] for t in tr if t["seite"] == -1])}
    res["test_halten"] = buy_hold(df, b, n)
    res["zufallstest_test"] = random_direction_test(preps[(best_p["aw"], best_p["tw"])], b, n, best_p, n=60)
    json.dump(res, open(os.path.join(OUT, "ergebnis.json"), "w"), indent=1, default=str)
    json.dump({k: v for k, v in best_p.items()}, open(os.path.join(OUT, "beste_version.json"), "w"), indent=1)
    write_report(S, res)
    print(json.dumps(res, indent=1, default=str)[:3000])


def write_report(S, res):
    L = ["# Optimierung: Bericht", "", f"Durchläufe: {S['iter']}. Zeitraum: {S['data']['von']} bis {S['data']['bis']}.", "",
         f"Aufteilung: Training {res['aufteilung']['training']}, Validierung {res['aufteilung']['validierung']}, Test {res['aufteilung']['test']} (Test erst am Ende ausgewertet).", "",
         "## Beste Version", "```", json.dumps(res["beste_parameter"], ensure_ascii=False), "```", "",
         "## Test (ungesehene Daten)", ""]
    for nme in ("start", "beste"):
        st = res["test_" + nme]["stats"]
        L.append(f"- {nme}: Trades {st.get('trades', 0)}, Rendite {st.get('total_return', 0):+.1%}, Profit Factor {st.get('profit_factor', 0):.2f}, "
                 f"Max-Drawdown {st.get('max_drawdown', 0):.1%}, Sharpe/Trade {st.get('sharpe_per_trade', 0):.2f}, Trefferquote {st.get('win_rate', 0):.0%}")
    L += [f"- Bitcoin halten im Testzeitraum: {res['test_halten']:+.1%}", "", "## Alle Durchläufe", "", "| # | Änderung | Entscheidung | f_Training | f_Validierung | Begründung |", "|---|---|---|---|---|---|"]
    for h in S["history"]:
        L.append(f"| {h['iteration']} | {h['aenderung']} | {h['entscheidung']} | {h['f_train']} | {h['f_val']} | {h['begruendung']} |")
    open(os.path.join(OUT, "REPORT.md"), "w").write("\n".join(L))


if __name__ == "__main__":
    main()
