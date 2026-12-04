"""Ursachenanalyse System v1 (nur Auswertung). Start:
  CANDLES_FILE=kerzen.csv.gz BIS="2026-12-04 05:30" PLAN_FILE=plan.json OUT=results/analyse_v1 python run_analyse_v1.py

- BIS schneidet die Kerzen am Ende des Optimierungslaufs ab; DATENVERSION (Prüfsumme) muss übereinstimmen,
  damit es exakt dieselben Daten sind.
- PLAN_FILE (plan.json des Optimierungslaufs): Die Testfenster müssen identisch sein.
- Nur Testfenster; der Tresor wird nicht verwendet. Keine Optimierung, keine Änderung an Strategie oder Paper-Betrieb.
"""

import json
import os
import sys
import time

import pandas as pd

from core import analyse_v1 as A
from core.opt_store import assert_safe_out, atomic_json, data_fingerprint
from core.optimizer import START_PARAMS, make_prep, prepare_ops
from core.walkforward import check_plan, make_plan


def main():
    t0 = time.time()
    out = os.environ.get("OUT", "results/analyse_v1")
    assert_safe_out(out)
    os.makedirs(out, exist_ok=True)
    df = pd.read_csv(os.environ["CANDLES_FILE"], index_col=0, parse_dates=True)[["open", "high", "low", "close", "volume"]]
    if os.environ.get("BIS"):
        df = df.loc[:pd.Timestamp(os.environ["BIS"], tz="UTC")]
    fp = data_fingerprint(df)
    want = os.environ.get("DATENVERSION")
    print(f"Kerzen {len(df)} {df.index[0]} bis {df.index[-1]}, Datenversion {fp}", flush=True)
    if want and fp != want:
        sys.exit(f"ABBRUCH: Datenversion {fp} weicht von {want} ab (nicht dieselben Daten)")
    plan = make_plan(df.index)
    check_plan(plan, len(df))
    if os.environ.get("PLAN_FILE"):
        ref = json.load(open(os.environ["PLAN_FILE"]))
        same = [(f["test_von"], f["test_bis"]) for f in ref["folds"]] == [(f.test_von, f.test_bis) for f in plan.folds]
        if not same or ref["tresor_von"] != plan.tresor_von:
            sys.exit("ABBRUCH: Testfenster weichen vom Optimierungslauf ab")
    print(f"{len(plan.folds)} Testfenster, Tresor ab {plan.tresor_von} (nicht verwendet)", flush=True)

    ops = prepare_ops(df)
    print(f"Meinungen berechnet ({time.time() - t0:.0f}s)", flush=True)
    rows = A.variant_table(ops, plan)
    base = rows[0]["_trades"]
    prep = make_prep(ops)
    res = {
        "daten": {"von": str(df.index[0]), "bis": str(df.index[-1]), "kerzen": len(df), "datenversion": fp},
        "plan": {"folds": len(plan.folds), "erstes_test": plan.folds[0].test_von, "letztes_test": plan.folds[-1].test_bis,
                 "tresor_von": plan.tresor_von, "test_kerzen": int(sum(f.test[1] - f.test[0] for f in plan.folds))},
        "parameter": START_PARAMS,
        "kosten": {"je_seite": A.COST_ONE_WAY, "runde": A.ROUND_TRIP, "leihgebuehr_tag": 0.0003},
        "varianten": [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows],
        "signalqualitaet": A.signal_quality(ops, plan),
        "zuordnung": A.attribution(ops, base),
        "zustimmung_anzahl": A.agreement_buckets(ops, base),
        "konflikt": A.bucket_by(prep, base, "conflict", [0, 0.1, 0.25, 0.5001], "Konflikt"),
        "staerke": A.bucket_by(prep, base, "score", [0.2, 0.25, 0.3, 0.4, 1.01], "|Score|"),
        "bias": A.bucket_by(prep, base, "bias", [-1.01, -0.1, 0.1, 1.01], "Bias in Trade-Richtung"),
        "widersprueche": A.disagreement(ops, plan),
        "phasen": A.phases(df, base),
        "ausgewertete_varianten": len(rows),
        "hinweis": "Nur Testfenster. Tresor unberührt. Reine Auswertung; keine Parameter wurden gewählt oder geändert.",
    }
    for r in res["varianten"]:
        r["kostenfaktor_bis_null"] = A.break_even(r["gesamt"])
    atomic_json(out, "analyse.json", res)
    print(f"fertig ({time.time() - t0:.0f}s) -> {out}/analyse.json", flush=True)


if __name__ == "__main__":
    main()
