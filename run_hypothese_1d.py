"""Einmalige Prüfung der vorab festgelegten Hypothese H-1d nach docs/HYPOTHESE_1D.md (freigegeben, Option A).
  CANDLES_FILE=kerzen.csv.gz BIS="2026-12-04 05:30" DATENVERSION=39411ccdfaf56a90 PLAN_FILE=plan.json \
  STATE_FILE=opt_state_lauf2.json OUT=results/hypothese_1d python run_hypothese_1d.py

Ablauf (unveränderbar): H1 -> H2 -> H5 -> H4 -> H3 -> H6 -> H7 -> H8, Abbruch bei der ersten nicht bestandenen Hürde.
- Phase 1 (H1-H7) lädt nur Kerzen bis zum Ende des letzten Testfensters: Embargo und Tresor sind nicht im Speicher.
- Phase 2 (H8) nur, wenn H1-H7 bestanden sind: ein Blick in den Tresor, mit Buy-and-hold und zufälligen Long-Einstiegen
  als Vergleich (berichtet, ändern die Entscheidung von H8 nicht).
- Scheitert H1: sofort Abbruch, Status "nicht ausreichend bewertbar - H1 nicht bestanden", keine weiteren Rechnungen.
- Keine anderen Parameter, keine Optimierung, kein Bezug zu Live oder Paper. Vorhandene Ausgaben werden nie überschrieben.
"""

import json
import os
import subprocess
import sys
import time

import numpy as np
import pandas as pd

from core import hypothese_1d as H
from core import optimizer as O
from core.opt_store import assert_safe_out, atomic_json, data_fingerprint
from core.system_backtest import simulate
from core.walkforward import check_plan, make_plan

N_TRIALS_FRUEHER = 100 + 400 + 17       # Lauf 1, Lauf 2, Ursachenanalyse (Prüfplan, Abschnitt 5)
COST_RT, BORROW = 0.006, 0.0003


def load(bis=None):
    df = pd.read_csv(os.environ["CANDLES_FILE"], index_col=0, parse_dates=True)[["open", "high", "low", "close", "volume"]]
    if os.environ.get("BIS"):
        df = df.loc[:pd.Timestamp(os.environ["BIS"], tz="UTC")]
    return df


def buy_hold(df, w):
    """Ganzer Tresor gehalten, gleiche Positionsgröße wie die Variante (50 % des Kontos), gleiche Kosten inkl. Leihe."""
    o, c = df["open"].to_numpy(), df["close"].to_numpy()
    days = (w[1] - w[0]) / 96
    move = c[w[1] - 1] / o[w[0]] - 1
    cost = COST_RT + BORROW * days
    return {"bewegung": float(move), "kosten_preis": float(cost), "anteil": 0.5, "konto": float(0.5 * (move - cost)),
            "tage": round(days, 2)}


def random_long(prep, w, params, k, n=100):
    """Zufällige Long-Einstiege im Tresor: gleiche Zahl an Einstiegssignalen wie echte Trades, gleiche Regeln für Stop,
    Ziel, Haltedauer, Positionsgröße und Kosten (über simulate). Gibt die Summen je Zufallslauf."""
    out = []
    for s in range(n):
        rng = np.random.default_rng(10_000 + s)
        score = np.zeros(len(prep["score"]))
        score[rng.choice(np.arange(w[0], w[1] - 2), size=k, replace=False)] = 1.0
        p = dict(prep, score=score, bias=score, conflict=np.zeros_like(score))
        tr, _ = simulate(p, w[0], w[1], params)
        out.append((float(sum(t["pct"] for t in tr)), len(tr)))
    return out


def main():
    t0 = time.time()
    out = os.environ.get("OUT", "results/hypothese_1d")
    assert_safe_out(out)
    if os.path.exists(out) and os.listdir(out):
        sys.exit(f"ABBRUCH: {out} existiert schon. Vorhandene Ergebnisse werden nicht überschrieben.")
    os.makedirs(out, exist_ok=True)

    full = load()
    fp = data_fingerprint(full)
    if fp != os.environ.get("DATENVERSION", fp):
        sys.exit(f"ABBRUCH: Datenversion {fp} weicht ab")
    plan = make_plan(full.index)
    check_plan(plan, len(full))
    ref = json.load(open(os.environ["PLAN_FILE"]))
    if [(f["test_von"], f["test_bis"]) for f in ref["folds"]] != [(f.test_von, f.test_bis) for f in plan.folds] \
            or ref["tresor_von"] != plan.tresor_von:
        sys.exit("ABBRUCH: Testfenster weichen vom Prüfplan ab")
    cut = plan.folds[-1].test[1]                         # Ende des letzten Testfensters (exklusiv)
    assert cut <= plan.tresor[0] - plan.embargo_bars
    df = full.iloc[:cut]
    del full                                             # Phase 1 ohne Embargo- und Tresorkerzen
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    res = {"hypothese": H.HYPOTHESE, "aenderung_gegen_champion": H.AENDERUNG, "champion": O.START_PARAMS,
           "commit": commit, "datenversion": fp, "folds": len(plan.folds), "tresor_von": plan.tresor_von,
           "phase1_kerzen_bis": str(df.index[-1]), "huerden": [], "nicht_berechnet": [], "tresor_geoeffnet": False,
           "kosten": {"runde": COST_RT, "leihgebuehr_tag": BORROW, "hinweis": "in jedem Trade enthalten (simulate) "
                      "und in der Gewinn/Verlust-Prüfung des Risk Gate für 3 Tage berücksichtigt"}}
    order = ["H1", "H2", "H5", "H4", "H3", "H6", "H7", "H8"]

    def stop(reason_status):
        done = {g["huerde"][:2] for g in res["huerden"]}
        res["nicht_berechnet"] = [h for h in order if h not in done]
        res["status"] = reason_status
        res["dauer_s"] = round(time.time() - t0)
        atomic_json(out, "ergebnis.json", res)
        print(json.dumps({k: res[k] for k in ("status", "huerden", "nicht_berechnet", "tresor_geoeffnet")}, indent=1,
                         ensure_ascii=False))
        return 0

    print(f"Phase 1: Kerzen bis {df.index[-1]} ({len(df)}), Tresor ab {plan.tresor_von} nicht geladen", flush=True)
    ops = O.prepare_ops(df)
    E = H.HypEvaluator(ops, plan)
    cand, champ = H.HYPOTHESE, dict(O.START_PARAMS)

    # H1: nur Trade-Zahlen der Testfenster
    tests = [E.run(cand, f.test) for f in plan.folds]
    ev1 = {"oos": {"trades": sum(len(t) for t in tests)}, "folds": [{"test_trades": len(t)} for t in tests]}
    g = O.h1_data(ev1)
    res["huerden"].append(g)
    res["h1_trades_je_fenster"] = [len(t) for t in tests]
    if not g["ok"]:
        return stop("nicht ausreichend bewertbar – H1 nicht bestanden")

    ev, ch = O.base_eval(E, cand), O.base_eval(E, champ)
    for name, fn in (("H2", lambda: O.h2_champion(ev, ch)), ("H5", lambda: O.h5_sides(ev, cand)[0]),
                     ("H4", lambda: O.h4_phases(ev, ch)), ("H3", lambda: O.h3_costs(E, cand, champ))):
        g = fn()
        res["huerden"].append(g)
        if not g["ok"]:
            return stop(f"verworfen – {name} nicht bestanden")
    st = json.load(open(os.environ["STATE_FILE"]))
    srs = st["trial_srs_diff"]
    g, stat = O.h6_stats(ev, ch, srs, N_TRIALS_FRUEHER + 1)
    res["huerden"].append(g)
    res["statistik"] = stat
    if not g["ok"]:
        return stop("verworfen – H6 nicht bestanden")
    g = O.h7_plateau(E, champ, H.AENDERUNG, ch)
    res["huerden"].append(g)
    if not g["ok"]:
        return stop("verworfen – H7 nicht bestanden")

    # Phase 2: ein Blick in den Tresor
    full = load()
    assert data_fingerprint(full) == fp
    ops2 = O.prepare_ops(full)
    for k in ops["val"]:                                  # Phase-1-Werte bleiben gleich (keine Zukunftsdaten)
        np.testing.assert_array_equal(ops2["val"][k][:cut], ops["val"][k])
    E2 = H.HypEvaluator(ops2, plan)
    res["tresor_geoeffnet"] = True
    atomic_json(out, "tresor_blick.json", {"zeit": pd.Timestamp.now(tz="UTC").isoformat(), "hypothese": H.HYPOTHESE})
    g, extra = O.h8_tresor(E2, cand, champ)
    res["huerden"].append(g)
    res["tresor"] = extra
    w = plan.tresor
    real = E2.run(cand, w)
    rs = sum(t["pct"] for t in real)
    rl = random_long(E2.prep(cand), w, cand, max(len(real), 1))
    sums = np.array([s for s, _ in rl])
    res["vergleich_tresor"] = {
        "hinweis": "Vergleichsgrößen werden berichtet; die Entscheidung von H8 bleibt wie im Prüfplan.",
        "variante": {"trades": len(real), "summe_konto": rs},
        "buy_and_hold": buy_hold(full, w),
        "zufaellige_long_einstiege": {"laeufe": len(rl), "mittel_konto": float(sums.mean()),
                                      "mittel_trades": float(np.mean([n for _, n in rl])),
                                      "anteil_zufall_mindestens_so_gut": float((sums >= rs).mean())}}
    if not g["ok"]:
        return stop("verworfen – H8 nicht bestanden")
    a = O.absolute_check(ev, st["trial_srs_abs"], N_TRIALS_FRUEHER + 1)
    res["absolut"] = a
    return stop("alle Hürden bestanden – " + ("belastbar" if a.get("ok") else "Forschungs-Champion"))


if __name__ == "__main__":
    sys.exit(main())
