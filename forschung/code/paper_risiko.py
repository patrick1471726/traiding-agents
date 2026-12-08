"""Risikoprüfung der Paper-Konten (nur Lesen, nur Simulation, nur BTC). Ändert nichts am Betrieb.

Liest die Journale aus den Zustands-Branches, vergleicht jedes Konto mit BTC (Kaufen und Halten) und mit dem festen
23-%-BTC-Anteil über denselben Zeitraum und meldet Warnungen nach festen Schwellen (unten, vor der ersten Auswertung
festgelegt am 08.12.2026). Start: python -m forschung.code.paper_risiko
"""

import io
import json
import subprocess
import sys

import pandas as pd

KONTEN = {  # Name: (Branch, Datei, Zeitspalte, Kursspalte, Kontospalte)
    "Nachtbetrieb (system, Hebel 10)": ("origin/paper-state", "system/journal.csv", "zeit_utc", "kurs", "kontostand"),
    "Täglicher Lauf (short)": ("origin/paper-state-taeglich", "short/journal.csv", "date", "price", "equity"),
}
FESTER_ANTEIL = 0.23
WARN_RUECKGANG = 0.10        # Rückgang vom Höchststand des Kontos
WARN_VERLUST = 0.05          # Verlust seit Start
WARN_HINTER_BENCHMARK = 0.05  # Abstand zum festen 23-%-Anteil (Prozentpunkte)


def lade(branch, datei, git=None):
    git = git or (lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout)
    return pd.read_csv(io.StringIO(git("show", f"{branch}:{datei}")))


def pruefe(df, zeit, kurs, konto, anteil=FESTER_ANTEIL):
    df = df[[zeit, kurs, konto]].dropna()
    k, p = df[konto].astype(float).to_numpy(), df[kurs].astype(float).to_numpy()
    btc = p[-1] / p[0] - 1
    fest = (1 - anteil) + anteil * p / p[0]          # ohne Nachkaufen; für kurze Zeiträume ausreichend genau
    r = {"von": str(df[zeit].iloc[0]), "bis": str(df[zeit].iloc[-1]), "start": round(k[0], 2), "jetzt": round(k[-1], 2),
         "rendite": round(k[-1] / k[0] - 1, 4), "rueckgang_vom_hoch": round(1 - k[-1] / k.max(), 4),
         "max_rueckgang": round(float((1 - k / pd.Series(k).cummax().to_numpy()).max()), 4),
         "btc": round(btc, 4), "fest_23": round(fest[-1] - 1, 4)}
    w = []
    if r["rueckgang_vom_hoch"] >= WARN_RUECKGANG:
        w.append(f"Rückgang vom Höchststand {r['rueckgang_vom_hoch']:.1%} ≥ {WARN_RUECKGANG:.0%}")
    if -r["rendite"] >= WARN_VERLUST:
        w.append(f"Verlust seit Start {-r['rendite']:.1%} ≥ {WARN_VERLUST:.0%}")
    if r["fest_23"] - r["rendite"] >= WARN_HINTER_BENCHMARK:
        w.append(f"{r['fest_23'] - r['rendite']:.1%} hinter festem 23-%-Anteil")
    r["warnungen"] = w
    return r


def main():
    out = {name: pruefe(lade(b, d), z, p, k) for name, (b, d, z, p, k) in KONTEN.items()}
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return 1 if any(v["warnungen"] for v in out.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
