"""H-009 Teil F: Auswertung F1 (erst nach dem committeten H-009-Hauptbericht; eigene Studie, eigene Familie).

Festlegung: forschung/hypothesen/H-009_ergaenzung_funding.md (Fassung 5), Abschnitt 6. Vor der Freigabe geschrieben und
nur mit künstlichen Daten getestet (tests/test_funding_auswertung.py). Kein Netzwerk, kein Bezug zu Bot, Paper oder Live.
"""

import numpy as np
import pandas as pd

from forschung.code import funding_berechnung as B
from forschung.code import h009_statistik as ST
from forschung.code import tagesbewertung as T

ENDE = pd.Timestamp("2029-12-04")
MIN_ERHOEHT, MIN_EPISODEN, MIN_TAGE, MIN_ABDECKUNG = 60, 3, 300, 0.90
VERSATZ_MIN = 60


def stichprobe(tw, kurse, ende=ENDE):
    """Paare (r_t, Zustand_t): r_t = Eröffnung t → Eröffnung t+1 (Bitstamp), Zustand aus F_{t−30} … F_{t−1}.
    Nur Tage mit Zustand und Rendite, bis einschließlich `ende`."""
    z = B.zustand(B.signal(tw["F"]))
    r = T.open_returns(kurse)
    r.index = pd.DatetimeIndex(r.index).tz_localize(None).normalize() if r.index.tz is not None else r.index
    df = pd.DataFrame({"r": r}).join(pd.DataFrame({"z": z}), how="inner")
    df = df[(df.index <= ende) & df["z"].notna() & df["r"].notna()]
    return df


def abdeckung(tw):
    erwartet = (24 / tw["intervall"].astype(float)).sum()
    return float(tw["n"].sum() / erwartet) if erwartet > 0 else 0.0


def verschiebung(r, z, d_hat):
    """Nur Bericht: Anteil der zyklischen Versätze 60 … N−60 des Zustands mit D ≤ D̂ (deterministisch, ohne Zufall)."""
    n = len(r)
    werte = []
    for k in range(VERSATZ_MIN, n - VERSATZ_MIN + 1):
        zz = np.roll(z, k)
        if zz.any() and not zz.all():
            werte.append(float(r[zz].mean() - r[~zz].mean()))
    return {"versaetze": len(werte), "anteil_kleiner_gleich": float(np.mean([w <= d_hat for w in werte])) if werte else None}


def f1_auswerten(tw, kurse, ende=ENDE, n=ST.ZIEHUNGEN):
    df = stichprobe(tw, kurse, ende)
    erh = (df["z"] == "erhoeht").to_numpy()
    eps = B.episoden(df["z"])
    bed = {"tage_erhoeht": int(erh.sum()), "episoden": len(eps), "tage_mit_zustand": int(len(df)),
           "abdeckung": abdeckung(tw)}
    res = {"bedingungen": bed, "nur_bericht": {}}
    if (bed["tage_erhoeht"] < MIN_ERHOEHT or bed["episoden"] < MIN_EPISODEN or bed["tage_mit_zustand"] < MIN_TAGE
            or bed["abdeckung"] < MIN_ABDECKUNG):
        res["ergebnis"] = "nicht auswertbar"
        return res
    r = df["r"].to_numpy()
    t = ST.gruppen_diff_test(r, erh, ST.SEEDS["F1"], n=n)
    res["test"] = t
    if t["p"] is None:
        res["ergebnis"] = "nicht auswertbar"
        return res
    e = ST.einzel_mit_grenze(t)
    res["entscheidung"] = e
    res["ergebnis"] = "Zusammenhang nachgewiesen" if e["bestanden"] else "nicht nachgewiesen"
    neg = df["z"] == "negativ"
    res["nur_bericht"] = {
        "block60": ST.gruppen_diff_test(r, erh, ST.SEEDS["F1"] + 1, n=n, block=60),
        "verschiebung": verschiebung(r, erh, t["wert"]),
        "mittel_negativ": float(df.loc[neg, "r"].mean()) if neg.any() else None,
        "tage_negativ": int(neg.sum()),
    }
    return res
