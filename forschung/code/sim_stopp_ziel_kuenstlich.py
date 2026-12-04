"""Plausibilitätsprüfung (nur künstliche Kurse): Erzeugen Stopp und Ziel allein einen Vorteil?

Theorie (Optional-Stopping-Satz): Ist der Kurs ohne Drift ein Martingal, hat jede Ausstiegsregel mit beschränkter
Haltedauer den Erwartungswert null vor Kosten – Stopp und Ziel ändern nur die *Form* der Verteilung (Trefferquote,
Gewinn/Verlust-Verhältnis), nicht den Erwartungswert. Nach Kosten ist er negativ, und zwar umso stärker, je enger
Stopp und Ziel sind (mehr Trades). Mit positiver Drift profitiert ein Long nur von der Drift, und enge Ausstiege
schneiden ihn davon ab.

Das Skript prüft genau das mit dem Simulator. Es ist keine Aussage über Bitcoin: Die Kurse sind erfunden
(geometrische Brownsche Bewegung, Tagesvolatilität 3,5 %, Drift 0 oder 0,1 % je Tag), die Kosten die Projektannahme.
"""

from __future__ import annotations

import json
import math
import os

import numpy as np
import pandas as pd

from forschung.sim.multipos import Kosten, Limits, Order, Simulator

STOPPS = (0.01, 0.02, 0.04, 0.08, 0.12)
ZIELE_R = (None, 1.0, 2.0, 3.0)


def kurse(tage, drift, vol, seed, je_tag=24, teil=60):
    """Kerzen mit je_tag Kerzen pro Tag; Hoch/Tief aus `teil` Teilschritten je Kerze."""
    rng = np.random.default_rng(seed)
    n, m = tage * je_tag, je_tag * teil
    schritte = rng.normal(drift / m - 0.5 * vol * vol / m, vol / math.sqrt(m), (n, teil))
    log = np.cumsum(schritte.ravel()).reshape(n, teil)
    vorher = np.r_[0.0, log[:-1, -1]]
    o, c = 100 * np.exp(vorher), 100 * np.exp(log[:, -1])
    h = np.maximum(o, 100 * np.exp(log.max(axis=1)))
    lo = np.minimum(o, 100 * np.exp(log.min(axis=1)))
    idx = pd.date_range("2040-01-01", periods=n, freq=f"{24 // je_tag}h", tz="UTC")
    return pd.DataFrame({"open": o, "high": h, "low": lo, "close": c}, index=idx)


def lauf(df, stop, ziel_r, seite, kosten, max_kerzen):
    def strat(k):
        if k["positionen"]:
            return []
        s = seite if seite else (1 if (k["t"] * 2654435761) % 7 < 4 else -1)
        return [Order(f"{k['t']}", s, 0.01, stop, ziel=None if ziel_r is None else stop * ziel_r,
                      max_kerzen=max_kerzen)]
    lim = Limits(max_positionen=1, max_risiko_trade=0.01, max_risiko_offen=0.02, max_brutto_hebel=3,
                 kill_drawdown=0.99, tagesverlust=0.99)
    e = Simulator(300, kosten, lim).lauf(df, strat)
    return [(t["R"], t["grund"] == "STOPP_MEHRDEUTIG") for t in e.trades], \
        float(e.konto.iloc[-1])


def zusammenfassen(ergebnisse):
    r = np.array([x for lst, _ in ergebnisse for x, _m in lst])
    mehr = np.array([m for lst, _ in ergebnisse for _x, m in lst])
    return {"trades": int(len(r)), "mittel_R": round(float(r.mean()), 4),
            "se_R": round(float(r.std(ddof=1) / math.sqrt(len(r))), 4),
            "trefferquote": round(float((r > 0).mean()), 3), "mehrdeutig": round(float(mehr.mean()), 3),
            "endwert_median": round(float(np.median([w for _l, w in ergebnisse])), 1)}


FAELLE = (("ohne Drift, vor Kosten, zufällige Seite", 0.0, 0, Kosten(0, 0, 0.005)),
          ("ohne Drift, nach Kosten, zufällige Seite", 0.0, 0, Kosten()),
          ("Drift 0,1 %/Tag, nach Kosten, nur Long", 0.001, 1, Kosten()))


def main(tage=1000, pfade=6, vol=0.035):
    out = {"hinweis": "künstliche Kurse (GBM, Tagesvolatilität 3,5 %), keine Aussage über Bitcoin. Risiko 1 % je "
                      "Trade, Ergebnis in R (Vielfache des Risikos), höchstens 60 Tage Haltedauer, Stundenkerzen.",
           "stundenkerzen": {}, "vergleich_tageskerzen": {}}
    for name, drift, seite, kosten in FAELLE:
        zeilen = {}
        for stop in STOPPS:
            for zr in ZIELE_R:
                rs = [lauf(kurse(tage, drift, vol, 100 + p), stop, zr, seite, kosten, 60 * 24) for p in range(pfade)]
                zeilen[f"SL {stop:.0%} / TP {'-' if zr is None else f'{zr:g}R'}"] = zusammenfassen(rs)
        out["stundenkerzen"][name] = zeilen
    name, drift, seite, kosten = FAELLE[0]
    for stop in (0.01, 0.02, 0.04):
        rs = [lauf(kurse(tage, drift, vol, 100 + p, je_tag=1, teil=1440), stop, 1.0, seite, kosten, 60)
              for p in range(pfade)]
        out["vergleich_tageskerzen"][f"SL {stop:.0%} / TP 1R, vor Kosten"] = zusammenfassen(rs)
    ziel = os.path.join(os.path.dirname(__file__), "..", "ergebnisse", "sim_stopp_ziel_kuenstlich.json")
    with open(ziel, "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    return out


if __name__ == "__main__":
    o = main()
    for teil in ("stundenkerzen", "vergleich_tageskerzen"):
        print("==", teil)
        for fall, z in o[teil].items():
            if isinstance(next(iter(z.values())), dict):
                print(fall)
                for k, v in z.items():
                    print(f"  {k:22s} {v}")
            else:
                print(f"  {fall:30s} {z}")
