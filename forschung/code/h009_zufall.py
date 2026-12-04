"""H-009 V-4: reproduzierbare Zufallspfade des Trend-Anteils (9 Stufen 0/8 … 8/8) und p-Wert.

Festlegung: forschung/hypothesen/H-009_vorwaertstest.md (Fassung 4), Abschnitt 5. Nur Rechnung, kein Datenzugriff.
- Zufallsquelle: Python random.Random(SEED). Laut Python-Dokumentation liefert random() bei gleichem Startwert über
  Python-Versionen dieselbe Folge (Abschnitt „Notes on Reproducibility“). NumPy wird bewusst nicht verwendet.
- Ziehung aus ganzzahligen Zählern: m = int(x · Summe), gewählt wird die erste Stufe mit kumulierter Zahl > m.
- Jeder Schritt verbraucht genau eine Zufallszahl, auch bei einer Zeile ohne Beobachtung (dort bleibt die Stufe gleich).
"""

import hashlib
import random

SEED = 20261205
SIMULATIONEN = 9999          # Grund: geringe Monte-Carlo-Streuung (±0,0022 bei p = 0,05), nicht ein „exaktes“ Niveau
STUFEN = 9


def _ziehe(x, zaehler):
    summe = sum(zaehler)
    m = int(x * summe)
    kum = 0
    for k, c in enumerate(zaehler):
        kum += c
        if kum > m:
            return k
    raise ValueError("leere Zählerzeile")


def pfade(start, uebergang, laenge, n=SIMULATIONEN, seed=SEED):
    """start: 9 ganzzahlige Häufigkeiten; uebergang: 9×9 ganzzahlige Übergangszahlen; laenge: Kerzen je Pfad.
    Reihenfolge: Simulation 1 … n; je Simulation 1 Zahl für den Start, dann laenge−1 Zahlen für Übergänge."""
    if len(start) != STUFEN or len(uebergang) != STUFEN or any(len(z) != STUFEN for z in uebergang):
        raise ValueError("9 Stufen erwartet")
    if any(c < 0 or c != int(c) for z in [start, *uebergang] for c in z):
        raise ValueError("nur ganzzahlige, nicht negative Zähler")
    rng = random.Random(seed)
    alle = []
    for _ in range(n):
        k = _ziehe(rng.random(), start)
        p = [k]
        for _ in range(laenge - 1):
            x = rng.random()
            if sum(uebergang[k]) > 0:
                k = _ziehe(x, uebergang[k])
            p.append(k)
        alle.append(p)
    return alle


def pfad_hash(alle):
    return hashlib.sha256(bytes(k for p in alle for k in p)).hexdigest()


def p_wert(sharpe_a, sharpe_zufall):
    """Einseitig: Anteil der Zufallsstrategien mit mindestens gleichem Sharpe (Gleichstand zählt gegen A)."""
    treffer = sum(1 for s in sharpe_zufall if s >= sharpe_a)
    return (treffer + 1) / (len(sharpe_zufall) + 1)
