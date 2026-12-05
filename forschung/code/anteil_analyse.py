"""Entscheidungsanalyse: fester BTC-Anteil f unter Unsicherheit über die künftige Rendite. KEINE Marktdaten.

Annahmen (vorab, keine Schätzung aus Kursen): Tagesrenditen Student-t mit 4 Freiheitsgraden, auf die Jahresvolatilität
skaliert; Rest in Bargeld ohne Zins; tägliche Anpassung auf f (Band und Kosten vernachlässigt, siehe Bericht).
Szenarien: erwartete Überrendite μ p. a. ∈ MU, Volatilität σ p. a. ∈ SIGMA. Zielgrößen je f: log-Wachstum p. a.,
Wahrscheinlichkeit eines Rückgangs ≥ 30 % in 3 Jahren, 5-%-Quantil des Endvermögens. Auswahlregel: das f mit dem
kleinsten größten Bedauern (minimax regret) im log-Wachstum über alle Szenarien, unter der Nebenbedingung, dass die
Rückgangswahrscheinlichkeit im ungünstigsten Szenario mit μ ≥ 0 höchstens 50 % beträgt.

Start: python -m forschung.code.anteil_analyse
"""

import json
import os

import numpy as np

MU = (-0.10, 0.0, 0.10, 0.20, 0.40)
SIGMA = (0.50, 0.65, 0.80)
ANTEILE = tuple(round(x, 2) for x in np.arange(0.05, 1.0001, 0.05))
TAGE = 365 * 3
PFADE = 4000
DF_T = 4
SEED = 2026120531
DD_GRENZE = 0.30
MAX_P_DD = 0.50
ZIEL = os.path.join(os.path.dirname(__file__), "..", "ergebnisse", "anteil_analyse.json")


def tagesrenditen(mu, sigma, n_tage, pfade, rng):
    """Einfache Tagesrenditen mit Jahreserwartung ≈ mu und Jahresvolatilität sigma (t-verteilt, Varianz 1 skaliert)."""
    z = rng.standard_t(DF_T, size=(pfade, n_tage)) / np.sqrt(DF_T / (DF_T - 2))
    return mu / 365 + sigma / np.sqrt(365) * z


def kennzahlen(r_btc, f):
    r = np.maximum(f * r_btc, -0.99)
    w = np.cumprod(1 + r, axis=1)
    dd = 1 - (w / np.maximum.accumulate(w, axis=1)).min(axis=1)
    return {"log_wachstum": float(np.log1p(r).mean() * 365), "p_dd30": float((dd >= DD_GRENZE).mean()),
            "end_p05": float(np.quantile(w[:, -1], 0.05)), "end_median": float(np.median(w[:, -1]))}


def analyse(mu_werte=MU, sigma_werte=SIGMA, anteile=ANTEILE, n_tage=TAGE, pfade=PFADE, seed=SEED):
    tab = {}
    for s in sigma_werte:
        for m in mu_werte:
            r = tagesrenditen(m, s, n_tage, pfade, np.random.default_rng(seed))   # gleiche Zufallszahlen je Szenario
            tab[f"mu{m:+.2f}_sigma{s:.2f}"] = {"mu": m, "sigma": s, "je_anteil": {str(f): kennzahlen(r, f) for f in anteile}}
    # Bedauern: bestes log-Wachstum im Szenario minus log-Wachstum von f (bestes schließt f = 0 ein: Wachstum 0)
    bedauern = {}
    for f in anteile:
        b = []
        for sz in tab.values():
            werte = [v["log_wachstum"] for v in sz["je_anteil"].values()] + [0.0]
            b.append(max(werte) - sz["je_anteil"][str(f)]["log_wachstum"])
        bedauern[str(f)] = max(b)
    zulaessig = [f for f in anteile
                 if max(sz["je_anteil"][str(f)]["p_dd30"] for sz in tab.values() if sz["mu"] >= 0) <= MAX_P_DD]
    wahl = min(zulaessig, key=lambda f: bedauern[str(f)]) if zulaessig else None
    return {"annahmen": {"mu": list(mu_werte), "sigma": list(sigma_werte), "t_freiheitsgrade": DF_T, "tage": n_tage,
                         "pfade": pfade, "seed": seed, "dd_grenze": DD_GRENZE, "max_p_dd": MAX_P_DD},
            "szenarien": tab, "max_bedauern": bedauern, "zulaessig": zulaessig, "wahl": wahl}


def main():
    out = analyse()
    os.makedirs(os.path.dirname(ZIEL), exist_ok=True)
    json.dump(out, open(ZIEL, "w"), indent=1)
    print(json.dumps({"wahl": out["wahl"], "zulaessig": out["zulaessig"], "max_bedauern": out["max_bedauern"]}, indent=1))


if __name__ == "__main__":
    main()
