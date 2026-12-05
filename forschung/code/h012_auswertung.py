"""H-012: Strategie A (unverändert) auf unberührten Bitstamp-Kryptowerten gegen festen Anteil 23 %. Ein Lauf.

Festlegung: forschung/hypothesen/H-012_strategie_a_altcoins.md (Fassung 1, Commit 1c85eae).
Start: H012_DIR=<ordner mit h012_meta.json und *_1d.csv> python -m forschung.code.h012_auswertung
"""

import dataclasses
import hashlib
import json
import math
import os

import numpy as np
import pandas as pd

from config import CONFIG
from forschung.code import h009_auswertung as AW
from forschung.code import h009_statistik as ST

START = pd.Timestamp("2022-01-01", tz="UTC")
ENDE = pd.Timestamp("2026-12-04", tz="UTC")
TAGE = 1799
VORLAUF_MIN = 250
MAX_FEHLEND = 0.02
MIN_VOL = 0.01
MIN_WERTE = 5
SEED_HAUPT = 2026120521
SEED_MITTEL = 2026120522
NIE = {"btc", "eth", "ltc", "xrp"}
ZIEL = os.path.join(os.path.dirname(__file__), "..", "ergebnisse", "H-012", "ergebnis.json")


def lade_ordner(ordner):
    meta = json.load(open(os.path.join(ordner, "h012_meta.json")))
    daten = {}
    for p, m in sorted(meta["dateien"].items()):
        if p[:-3] in NIE:
            raise SystemExit(f"ABBRUCH: gesperrter Wert {p}")
        pfad = os.path.join(ordner, f"{p}_1d.csv")
        if hashlib.sha256(open(pfad, "rb").read()).hexdigest() != m["sha256"]:
            raise SystemExit(f"ABBRUCH: Prüfsumme {p}")
        df = pd.read_csv(pfad, index_col=0, parse_dates=True)
        df.index = pd.to_datetime(df.index, utc=True)
        daten[p] = df[["open", "high", "low", "close", "volume"]].astype(float)
    return meta, daten


def pruefe(df):
    """Einschlussregeln aus Abschnitt 2. Gibt (eingeschlossen, grund) zurück. Nutzt keine Renditen des Prüfzeitraums."""
    df = df.loc[df.index <= ENDE]
    if (df[["open", "high", "low", "close"]] <= 0).any().any():
        return False, "nicht positive Kurse"
    vor = df.loc[df.index < START]
    if len(vor) < VORLAUF_MIN:
        return False, f"Vorlauf {len(vor)} < {VORLAUF_MIN}"
    lr = np.diff(np.log(vor["close"].to_numpy()))
    if np.std(lr, ddof=1) < MIN_VOL:
        return False, "Schwankung im Vorlauf < 1 % (Stablecoin o. ä.)"
    im = df.loc[(df.index >= START) & (df.index <= ENDE)]
    fehlend = 1 - len(im) / TAGE
    if fehlend > MAX_FEHLEND:
        return False, f"{fehlend:.1%} fehlende Tage"
    return True, ""


def kosten(cfg, faktor):
    return dataclasses.replace(cfg, FEE_RATE=cfg.FEE_RATE * faktor, SLIPPAGE_RATE=cfg.SLIPPAGE_RATE * faktor)


def je_wert(df, cfg=CONFIG, delay=0):
    df = df.loc[df.index <= ENDE]
    a = AW.konto(df, AW.ziel_a(df, cfg, delay), START, cfg)
    c = AW.fester_anteil(df, 0.23, 0.05, START, cfg)
    return a, c


def pool(reihen):
    idx = pd.date_range(START, ENDE, freq="D", tz="UTC")
    return pd.concat([r.reindex(idx).fillna(0.0) for r in reihen], axis=1).mean(axis=1)


def auswerten(daten, cfg=CONFIG, n_boot=ST.ZIEHUNGEN):
    einschluss = {p: pruefe(df) for p, df in daten.items()}
    werte = [p for p, (ok, _) in einschluss.items() if ok]
    out = {"start": str(START.date()), "ende": str(ENDE.date()),
           "ausgeschlossen": {p: g for p, (ok, g) in einschluss.items() if not ok}, "eingeschlossen": werte}
    if len(werte) < MIN_WERTE:
        out["urteil"] = "nicht ausreichend bewertbar"
        return out
    ra, rc, rb, tab = [], [], [], {}
    for p in werte:
        a, c = je_wert(daten[p], cfg)
        b = AW.fester_anteil(daten[p].loc[daten[p].index <= ENDE], 1.0, 1.0, START, cfg)
        ra.append(a["r"]); rc.append(c["r"]); rb.append(b["r"])
        tab[p] = {"A": AW.kennzahlen(a["r"]), "fest_23": AW.kennzahlen(c["r"]), "buy_and_hold": AW.kennzahlen(b["r"]),
                  "orders_A": int(a["orders"]), "notbremse_A": None if a["kill"] is None else str(a["kill"].date()),
                  "anteil_A_mittel": float(a["anteil"].mean())}
    pa, pc, pb = pool(ra), pool(rc), pool(rb)
    out["je_wert"] = tab
    out["werte_A_ueber_fest_23"] = sum(t["A"]["sharpe"] > t["fest_23"]["sharpe"] for t in tab.values())
    out["gepoolt"] = {"A": AW.kennzahlen(pa), "fest_23": AW.kennzahlen(pc), "buy_and_hold": AW.kennzahlen(pb)}
    out["je_jahr"] = {str(j): {"A": ST.sharpe(pa[pa.index.year == j]), "fest_23": ST.sharpe(pc[pc.index.year == j])}
                      for j in sorted(set(pa.index.year))}
    haupt = ST.sharpe_diff_test(pa.to_numpy(), pc.to_numpy(), SEED_HAUPT, n=n_boot)
    out["haupttest"] = haupt
    out["nettoerwartung_A"] = ST.mittelwert_test(pa.to_numpy(), SEED_MITTEL, n=n_boot)
    rob = {}
    for name, faktor, delay in (("Kosten x2", 2.0, 0), ("1 Tag später", 1.0, 1)):
        c2 = kosten(cfg, faktor)
        xa, xc = zip(*(je_wert(daten[p], c2, delay) for p in werte))
        sa, sc = ST.sharpe(pool([x["r"] for x in xa])), ST.sharpe(pool([x["r"] for x in xc]))
        rob[name] = {"sharpe_A": sa, "sharpe_fest_23": sc, "erfuellt": sa >= sc}
    out["robustheit"] = rob
    ok = haupt["p"] < 0.05 and all(v["erfuellt"] for v in rob.values())
    if ok:
        urteil = "bestanden (historisch, unabhängig)"
    elif haupt["wert"] > 0:
        urteil = "nicht bestanden (Richtung wie BTC, nicht signifikant)" if haupt["p"] >= 0.05 else "nicht bestanden (Robustheit)"
    else:
        urteil = "nicht bestanden"
    out["urteil"] = urteil
    return out


def main():
    ordner = os.environ.get("H012_DIR")
    if not ordner:
        raise SystemExit("H012_DIR fehlt")
    if os.path.exists(ZIEL):
        raise SystemExit("Ergebnis existiert bereits, kein zweiter Lauf")
    meta, daten = lade_ordner(ordner)
    out = auswerten(daten)
    out["daten"] = {"abgerufen_utc": meta["abgerufen_utc"], "dateien": meta["dateien"], "fehler": meta["fehler"]}
    os.makedirs(os.path.dirname(ZIEL), exist_ok=True)
    json.dump(out, open(ZIEL, "w"), indent=1, ensure_ascii=False, default=str)
    print(json.dumps({k: out.get(k) for k in ("eingeschlossen", "ausgeschlossen", "gepoolt", "haupttest", "robustheit",
                                              "werte_A_ueber_fest_23", "urteil")}, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
