"""Walk-Forward-Suche mit Sperrzone (Embargo) und Kausalitätsprüfung (nur Werkzeug, keine Strategieaussage).

Je Fold: Auswahl der besten Kandidaten-Parameter nur auf dem Trainingsfenster, Bewertung auf dem folgenden Testfenster.
Zwischen Training und Test liegt eine Sperrzone von `embargo` Perioden (≥ längste Haltedauer bzw. Signal-Gedächtnis,
damit kein Trainingsergebnis in den Test reicht). Die Testfenster überlappen nicht; ihre Renditen ergeben zusammen die
Out-of-Sample-Reihe.

Die Renditefunktion `renditen(df, params) -> pd.Series` wird einmal auf allen Daten gerechnet und dann geschnitten.
Das ist nur zulässig, wenn sie **kausal** ist (Rendite in t hängt nur von Daten bis t−1 bzw. bis zur Entscheidung
ab). `pruefe_kausal` testet das, indem es die Zukunft verändert.

Die bestehende Aufteilung in `core/walkforward.py` (15-Minuten-Raster, Tresor) bleibt unverändert; dieses Modul ist
das allgemeine Gerüst für Tages- und Stundendaten der Forschung.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Sequence

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Fold:
    nr: int
    train: tuple   # (start, ende) Positionsindex, ende exklusiv
    test: tuple


def folds(n: int, train: int, test: int, embargo: int, start: int = 0, verankert: bool = False) -> list[Fold]:
    if min(train, test) <= 0 or embargo < 0:
        raise ValueError("train, test > 0 und embargo ≥ 0")
    out, c = [], start + train + embargo
    while c + test <= n:
        b = c - embargo
        a = start if verankert else b - train
        out.append(Fold(len(out) + 1, (a, b), (c, c + test)))
        c += test
    return out


def sharpe(r) -> float:
    x = np.asarray(r, float)
    sd = x.std(ddof=1) if len(x) > 1 else 0.0
    return float(x.mean() / sd) if sd > 0 else 0.0


def suche(df: pd.DataFrame, kandidaten: Sequence, renditen: Callable, train: int, test: int, embargo: int,
          start: int = 0, verankert: bool = False, guete: Callable = sharpe) -> dict:
    alle = [renditen(df, p).reindex(df.index).fillna(0.0).to_numpy(float) for p in kandidaten]
    M = np.vstack(alle)
    oos, wahl, is_beste = [], [], []
    for f in folds(len(df), train, test, embargo, start, verankert):
        a, b = f.train
        c, d = f.test
        werte = [guete(M[j, a:b]) for j in range(len(kandidaten))]
        j = int(np.argmax(werte))
        wahl.append(j)
        is_beste.append(werte[j])
        oos.append(pd.Series(M[j, c:d], index=df.index[c:d]))
    if not oos:
        raise ValueError("zu wenige Daten für einen Fold")
    reihe = pd.concat(oos)
    return {"oos": reihe, "wahl": wahl, "is_guete_mittel": float(np.mean(is_beste)),
            "oos_guete": float(guete(reihe.to_numpy())), "folds": len(wahl), "kandidaten": len(kandidaten)}


def pruefe_kausal(renditen: Callable, df: pd.DataFrame, params, ab: int, faktor: float = 1.5) -> bool:
    """True, wenn eine Änderung der Kurse ab Position `ab` keine Rendite vor `ab` verändert."""
    df2 = df.copy()
    spalten = [s for s in ("open", "high", "low", "close") if s in df2]
    df2.iloc[ab:, [df2.columns.get_loc(s) for s in spalten]] *= faktor
    r1 = renditen(df, params).iloc[:ab]
    r2 = renditen(df2, params).iloc[:ab]
    return bool(np.allclose(r1.fillna(0).to_numpy(), r2.fillna(0).to_numpy(), equal_nan=True))


def erwartetes_maximum_sharpe(n_versuche: int, var_sr: float) -> float:
    """Erwartetes Maximum von n unabhängigen Sharpe-Schätzern ohne Effekt (Bailey/López de Prado)."""
    from statistics import NormalDist
    if n_versuche < 2:
        return 0.0
    g, N = 0.5772156649, NormalDist()
    return math.sqrt(var_sr) * ((1 - g) * N.inv_cdf(1 - 1 / n_versuche) + g * N.inv_cdf(1 - 1 / (n_versuche * math.e)))
