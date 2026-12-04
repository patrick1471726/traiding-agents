"""H-009 V-4: einmalige Kalibrierung der Zufallsstrategie VOR der Freigabe (Startverteilung c, Übergänge C).

Festlegung: forschung/hypothesen/H-009_vorwaertstest.md (Fassung 4), Abschnitt 5.2.
- Eingabe: Datei der H-003-Prüfung (Prüfsumme wird geprüft), Kerzen ab 04.12.2026 abgeschnitten (h003_stufe_a.load).
- Berechnet wird NUR das Trend-Signal u = TrendAgent(MEMBERS).exposure_series(df) und die Stufe k = round(8·u).
  Es wird keine Rendite, kein Kontowert und kein Sharpe berechnet.
- Ergebnis: ganzzahlige Zähler c (9) und C (9×9) und die SHA-256 aller 9 999 Zufallspfade für die Testlänge.
- Vorhandenes Ergebnis wird nicht überschrieben.

Start: BTC_FILE=<csv> python -m forschung.code.h009_kalibrierung
"""

import json
import os
import platform
import subprocess
import sys

import pandas as pd

from agents.trend_agent import MEMBERS, TrendAgent
from forschung.code import h003_stufe_a as H
from forschung.code import h009_zufall as Z

SHA_EINGABE = "74eff91f10ae8fcf7e1ff3a2bd5cf8c55986b5dee4163ddb2a42f1736d321209"
VON, BIS = "2012-04-24", "2026-12-03"           # einschließlich; erster Tag mit Zielanteil in H-003 bis letzte Kerze
PFADLAENGE = 1096                               # Kerzen 04.12.2026 … 03.12.2029 (Stufe der Kerze t−1 wirkt auf Tag t)
ZIEL = "forschung/ergebnisse/H-009/v4_kalibrierung.json"


def stufen(df):
    """Stufe k = 8·u je Kerze; Abbruch bei NaN oder nicht ganzzahligem Wert."""
    u = TrendAgent(MEMBERS).exposure_series(df)
    if len(MEMBERS) != 8:
        raise SystemExit("ABBRUCH: 8 Trend-Signale erwartet")
    k8 = u * 8
    if k8.isna().any() or ((k8 - k8.round()).abs() > 1e-9).any():
        raise SystemExit("ABBRUCH: Trend-Anteil nicht in Achteln")
    return k8.round().astype(int)


def zaehlen(k):
    """c[k] = Häufigkeit der Stufen; C[k][l] = Anzahl der Paare (Kerze d−1 → Kerze d) aufeinanderfolgender Zeilen."""
    c = [0] * Z.STUFEN
    C = [[0] * Z.STUFEN for _ in range(Z.STUFEN)]
    w = list(k)
    for x in w:
        c[x] += 1
    for a, b in zip(w[:-1], w[1:]):
        C[a][b] += 1
    return c, C


def kalibrieren(df):
    k_alle = stufen(df)
    t0, t1 = pd.Timestamp(VON, tz="UTC"), pd.Timestamp(BIS, tz="UTC")
    k = k_alle.loc[(k_alle.index >= t0) & (k_alle.index <= t1)]
    luecken = int((t1 - t0).days + 1 - len(k))
    c, C = zaehlen(k)
    return {"kerzen": len(k), "uebergaenge": len(k) - 1, "fehlende_kalendertage": luecken,
            "von": str(k.index[0].date()), "bis": str(k.index[-1].date()), "c": c, "C": C}


def main():
    if os.path.exists(ZIEL):
        sys.exit(f"ABBRUCH: {ZIEL} existiert (kein Überschreiben)")
    df, sha = H.load(os.environ["BTC_FILE"], SHA_EINGABE)
    erg = kalibrieren(df)
    alle = Z.pfade(erg["c"], erg["C"], PFADLAENGE)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    erg.update({"eingabe_sha256": sha, "code_commit": commit, "python": platform.python_version(),
                "seed": Z.SEED, "simulationen": Z.SIMULATIONEN, "pfadlaenge": PFADLAENGE,
                "pfade_sha256": Z.pfad_hash(alle),
                "hinweis": "nur Trend-Signal; keine Rendite, kein Kontowert, kein Sharpe berechnet"})
    os.makedirs(os.path.dirname(ZIEL), exist_ok=True)
    with open(ZIEL, "w") as f:
        json.dump(erg, f, indent=1)
    print(json.dumps({k: v for k, v in erg.items() if k != "C"}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
