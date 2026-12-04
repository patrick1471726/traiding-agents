"""A7: Tatsächliches Niveau und Teststärke der Bootstrap-Tests aus h009_statistik bei dicken Rändern und
Volatilitäts-Clustern (nur künstliche Daten).

Modell: gemeinsamer GARCH(1,1)-Varianzprozess h_t (ω, α = 0,10, β = 0,85), Innovationen t-verteilt mit 4 Freiheitsgraden
(auf Varianz 1 normiert), zwei Reihen mit Korrelation ρ der Innovationen. Unter der Nullhypothese haben beide Reihen
denselben Mittelwert und dieselbe Varianz, also denselben Sharpe. 1096 Tage wie im H-009-Zeitraum.

Die Ziehungszahl je Test ist hier aus Rechenzeitgründen 499 statt 9 999; das ändert die Größe des Tests unter
Austauschbarkeit nicht wesentlich (p-Werte auf dem Raster 1/500), nur die Monte-Carlo-Genauigkeit.
"""

from __future__ import annotations

import json
import math
import os

import numpy as np

from forschung.code import h009_statistik as ST

TAGE = 1096


def pfad_paar(rng, mu_a, mu_b, rho, vol_tag=0.02, tage=TAGE, df_t=4, alpha=0.10, beta=0.85):
    omega = vol_tag ** 2 * (1 - alpha - beta)
    skal = math.sqrt((df_t - 2) / df_t)
    z1 = rng.standard_t(df_t, tage) * skal
    z2 = rho * z1 + math.sqrt(1 - rho ** 2) * rng.standard_t(df_t, tage) * skal
    h, a, b = vol_tag ** 2, np.empty(tage), np.empty(tage)
    for t in range(tage):
        s = math.sqrt(h)
        a[t], b[t] = mu_a + s * z1[t], mu_b + s * z2[t]
        h = omega + alpha * (s * z1[t]) ** 2 + beta * h
    return a, b


def ablehnquote(laeufe, mu_a, mu_b, rho, seed, ziehungen=499, alpha_niveau=0.05):
    rng = np.random.default_rng(seed)
    p_sharpe, p_mittel = [], []
    for i in range(laeufe):
        a, b = pfad_paar(rng, mu_a, mu_b, rho)
        p_sharpe.append(ST.sharpe_diff_test(a, b, seed=seed + i, n=ziehungen)["p"])
        p_mittel.append(ST.mittelwert_test(a, seed=seed + 10_000 + i, n=ziehungen)["p"])
    return {"sharpe_diff": float(np.mean(np.array(p_sharpe) < alpha_niveau)),
            "mittelwert": float(np.mean(np.array(p_mittel) < alpha_niveau)), "laeufe": laeufe}


def main(laeufe=400):
    vol = 0.02
    mu0 = 1.0 / math.sqrt(365) * vol           # Sharpe 1,0 p. a.
    vorsprung = 0.911                          # Mindestvorsprung aus der Formel für 3 Jahre, ρ = 0,8
    n1 = ablehnquote(laeufe, mu0, mu0, 0.8, seed=1)
    n2 = ablehnquote(laeufe, 0.0, 0.0, 0.8, seed=2)
    alt = ablehnquote(laeufe, mu0 + vorsprung / math.sqrt(365) * vol, mu0, 0.8, seed=3)
    out = {"modell": "GARCH(1,1) α 0,10 β 0,85, t(4), 1096 Tage, ρ 0,8, Block 20, 499 Ziehungen, 400 Läufe je Zeile",
           "niveau_sharpe_diff_bei_gleichem_sharpe_1": n1["sharpe_diff"],
           "niveau_sharpe_diff_bei_gleichem_sharpe_0": n2["sharpe_diff"],
           "niveau_mittelwerttest_bei_mittel_0": n2["mittelwert"],
           "teststaerke_mittelwerttest_bei_sharpe_1": n1["mittelwert"],
           f"teststaerke_sharpe_diff_bei_vorsprung_{vorsprung}": alt["sharpe_diff"],
           "standardfehler_einer_quote_um_5_prozent": round(math.sqrt(0.05 * 0.95 / laeufe), 4)}
    ziel = os.path.join(os.path.dirname(__file__), "..", "ergebnisse", "niveau_bootstrap.json")
    with open(ziel, "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
