"""Walk-Forward-Aufteilung für die Optimierung (nur Rückprüfung).

Aufbau auf der Zeitachse (Grenzen nach Kalender, damit sie bei neuen Daten stabil bleiben):

    |Einarbeitung| ... Training k (rollierend) |Embargo| Test k | ... |Embargo| TRESOR (neueste Daten) |

- Testfenster liegen auf einem festen Kalenderraster (ANKER + k * test_tage). Neue Daten erzeugen neue Folds,
  bestehende Grenzen verschieben sich nicht.
- Embargo: Lücke zwischen Training und Test sowie zwischen letztem Test und Tresor, mindestens so lang wie die
  längste mögliche Haltedauer eines Trades. Kein Trade und kein Trainingsergebnis reicht in das Testfenster.
- Tresor: die neuesten Daten. Keine Iteration sieht sie; nur die Endprüfung eines Herausforderers (Hürde H8).
- Marktphasen werden nur aus Daten bestimmt, die zum jeweiligen Zeitpunkt bekannt waren (Vortageswerte).
"""

from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd

ANKER = pd.Timestamp("2015-01-05", tz="UTC")       # fester Rasterbeginn (Montag), nie ändern
BARS_PER_DAY = 96


@dataclass(frozen=True)
class Fold:
    nr: int
    train: tuple          # (start, ende) als Kerzen-Index, ende exklusiv
    test: tuple
    test_von: str
    test_bis: str

    def to_dict(self):
        return asdict(self)


@dataclass(frozen=True)
class Plan:
    folds: tuple
    tresor: tuple          # (start, ende) Kerzen-Index
    tresor_von: str
    tresor_bis: str
    embargo_bars: int
    warmup_bars: int

    def to_dict(self):
        return {"folds": [f.to_dict() for f in self.folds], "tresor": list(self.tresor),
                "tresor_von": self.tresor_von, "tresor_bis": self.tresor_bis,
                "embargo_bars": self.embargo_bars, "warmup_bars": self.warmup_bars}


def _idx(index, ts):
    return int(index.searchsorted(ts, side="left"))


def make_plan(index, warmup_bars=250 * BARS_PER_DAY, train_days=180, test_days=30, tresor_days=90,
              embargo_bars=2 * 480, min_test_share=0.8):
    """Erzeugt Folds und Tresor für einen Kerzen-Index (aufsteigend, UTC).
    embargo_bars sollte >= größte mögliche Haltedauer (max_hold) sein."""
    if len(index) == 0:
        raise ValueError("keine Kerzen")
    first_ok = index[min(warmup_bars, len(index) - 1)]      # ab hier sind alle Kennzahlen eingearbeitet
    end_ts = index[-1] + (index[-1] - index[-2] if len(index) > 1 else pd.Timedelta(minutes=15))
    step = pd.Timedelta(days=test_days)
    embargo = pd.Timedelta(minutes=15 * embargo_bars)
    # Tresor: beginnt auf dem Raster, mindestens tresor_days lang
    k_tr = int(np.floor((end_ts - pd.Timedelta(days=tresor_days) - ANKER) / step))
    tresor_start = ANKER + k_tr * step
    ts_i = _idx(index, tresor_start)
    folds = []
    k = int(np.ceil((first_ok + pd.Timedelta(days=train_days) + embargo - ANKER) / step))
    while True:
        t0 = ANKER + k * step
        t1 = t0 + step
        if t1 > tresor_start - embargo:
            break
        c, d = _idx(index, t0), _idx(index, t1)
        # Embargo in KERZEN abzählen (nicht in Kalenderzeit): bei Datenlücken wird es zeitlich länger, nie kürzer
        b = c - embargo_bars
        if b <= 0:
            k += 1
            continue
        a = _idx(index, index[b] - pd.Timedelta(days=train_days))
        if ts_i - d < embargo_bars:                         # Abstand zum Tresor ebenfalls in Kerzen
            break
        expected = test_days * BARS_PER_DAY
        if a >= warmup_bars and d - c >= min_test_share * expected and b - a >= min_test_share * train_days * BARS_PER_DAY:
            folds.append(Fold(len(folds) + 1, (a, b), (c, d), str(index[c]), str(index[d - 1])))
        k += 1
    return Plan(tuple(folds), (ts_i, len(index)), str(index[min(ts_i, len(index) - 1)]), str(index[-1]),
                embargo_bars, warmup_bars)


def check_plan(plan, n):
    """Harte Prüfung gegen Überlappung und Leakage. Wirft AssertionError."""
    for f in plan.folds:
        a, b = f.train
        c, d = f.test
        assert plan.warmup_bars <= a < b <= c < d <= n, f
        assert c - b >= plan.embargo_bars, ("Embargo Training/Test verletzt", f)
        assert plan.tresor[0] - d >= plan.embargo_bars, ("Embargo vor dem Tresor verletzt", f)
    for f, g in zip(plan.folds, plan.folds[1:]):
        assert f.test[1] <= g.test[0], ("Testfenster überlappen", f, g)
    return True


# ---------------- Marktphasen ----------------

def regimes(df, trend_days=30, trend_th=0.10, vol_days=30):
    """Phase je Kerze aus Tagesschlusskursen bis zum VORTAG: Trend (auf/ab/seit) x Schwankung (hoch/niedrig).
    Rein rückwärtsgerichtet; dient der Auswertung (Hürde H4)."""
    daily = df["close"].resample("1D", label="left", closed="left").last().dropna()
    ret = daily.pct_change(trend_days)
    vol = daily.pct_change().rolling(vol_days).std()
    ref = vol.expanding(min_periods=vol_days).median()
    trend = np.where(ret > trend_th, "auf", np.where(ret < -trend_th, "ab", "seit"))
    level = np.where(vol > ref, "hoch", "niedrig")
    lab = pd.Series([f"{t}/{v}" for t, v in zip(trend, level)], index=daily.index)
    lab[ret.isna() | ref.isna()] = "unbekannt"
    lab = lab.shift(1).fillna("unbekannt")                 # erst am Folgetag bekannt
    day_of_bar = df.index.floor("D")
    return pd.Series(lab.reindex(day_of_bar).fillna("unbekannt").to_numpy(), index=df.index)
