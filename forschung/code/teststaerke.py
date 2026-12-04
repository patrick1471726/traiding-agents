"""Teststärke für Sharpe-Unterschiede (nur künstliche Daten, keine Kurse, keine Strategie).

Frage: Wie groß muss der Sharpe-Vorsprung einer Strategie gegenüber einem Benchmark sein, damit ein einseitiger Test
zum Niveau 5 % ihn mit 80 % Wahrscheinlichkeit findet – abhängig von Jahren und Korrelation der beiden Renditen?

Näherung (Jobson-Korkie mit Memmel-Korrektur, normalverteilte i.i.d. Renditen, je Periode):
    Var(SR̂₁ − SR̂₂) ≈ [2 − 2ρ + ½(SR₁² + SR₂² − 2·SR₁·SR₂·ρ²)] / T
Echte Tagesrenditen sind schief, dick-schwänzig und abhängig: Die Näherung ist daher eher **optimistisch**; der
Bootstrap-Test des Projekts braucht eher größere Vorsprünge. Die Simulation prüft nur die Formel, nicht die Realität.
"""

from __future__ import annotations

import json
import math
import os
from statistics import NormalDist

import numpy as np

N = NormalDist()
TAGE_JAHR = 365


def se_diff(sr1, sr2, rho, t):
    """Standardfehler von SR̂₁ − SR̂₂ je Periode."""
    return math.sqrt((2 - 2 * rho + 0.5 * (sr1 ** 2 + sr2 ** 2 - 2 * sr1 * sr2 * rho ** 2)) / t)


def mindestvorsprung(jahre, rho, sr_benchmark_jahr=1.0, alpha=0.05, macht=0.80, perioden=TAGE_JAHR):
    """Kleinster jährlicher Sharpe-Vorsprung, der mit Teststärke `macht` nachweisbar ist (Fixpunkt in SR₁)."""
    t = int(round(jahre * perioden))
    z = N.inv_cdf(1 - alpha) + N.inv_cdf(macht)
    sr2 = sr_benchmark_jahr / math.sqrt(perioden)
    d = 0.0
    for _ in range(100):
        d = z * se_diff(sr2 + d, sr2, rho, t)
    return d * math.sqrt(perioden)


def simulation(jahre, rho, vorsprung_jahr, sr_benchmark_jahr=1.0, n=2000, seed=0, perioden=TAGE_JAHR):
    """Anteil der Läufe, in denen der z-Test mit der Formel den Vorsprung findet (Prüfung der Näherung)."""
    rng = np.random.default_rng(seed)
    t = int(round(jahre * perioden))
    s2 = sr_benchmark_jahr / math.sqrt(perioden)
    s1 = s2 + vorsprung_jahr / math.sqrt(perioden)
    z = N.inv_cdf(0.95)
    treffer = 0
    for _ in range(n):
        a = rng.standard_normal(t)
        b = rho * a + math.sqrt(1 - rho ** 2) * rng.standard_normal(t)
        x1, x2 = a + s1, b + s2
        r1, r2 = x1.mean() / x1.std(ddof=1), x2.mean() / x2.std(ddof=1)
        rh = np.corrcoef(x1, x2)[0, 1]
        treffer += (r1 - r2) / se_diff(r1, r2, rh, t) > z
    return treffer / n


def tabelle(jahre=(1, 3, 5, 10, 14), rhos=(0.0, 0.5, 0.7, 0.8, 0.9, 0.95), sr_b=1.0):
    return {f"{j}": {f"{r}": round(mindestvorsprung(j, r, sr_b), 3) for r in rhos} for j in jahre}


def main():
    ziel = os.path.join(os.path.dirname(__file__), "..", "ergebnisse", "teststaerke.json")
    out = {"annahmen": "einseitig 5 %, Teststärke 80 %, Benchmark-Sharpe 1,0 p. a., 365 Perioden/Jahr, "
                       "normalverteilt i.i.d. (optimistisch)",
           "mindestvorsprung_sharpe_jahr": tabelle(),
           "pruefung_simulation": {
               "3_jahre_rho_0.7": {"vorsprung": round(mindestvorsprung(3, 0.7), 3),
                                    "gefundene_macht": simulation(3, 0.7, mindestvorsprung(3, 0.7))},
               "10_jahre_rho_0.9": {"vorsprung": round(mindestvorsprung(10, 0.9), 3),
                                     "gefundene_macht": simulation(10, 0.9, mindestvorsprung(10, 0.9), seed=1)}}}
    with open(ziel, "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
