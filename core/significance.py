"""Statistische Prüfungen für die Optimierung (nur Standardbibliothek und numpy, deterministisch über seed).

- daily_pnl: Trade-Ergebnisse auf Kalendertage (Ausstiegstag), Tage ohne Trade = 0.
- paired_bootstrap: gepaarter Block-Bootstrap der täglichen Differenz Herausforderer - Champion.
- psr / dsr: Probabilistic und Deflated Sharpe Ratio nach Bailey & López de Prado (2012, 2014). Die DSR erhöht die
  Messlatte mit der Zahl aller bisherigen Versuche (Mehrfachtest-Korrektur).
- sign_test: einseitiger Vorzeichentest über die Folds.
"""

import math
from statistics import NormalDist

import numpy as np
import pandas as pd

_N = NormalDist()
EULER_GAMMA = 0.5772156649015329


def daily_pnl(trades, index, windows):
    """Tagessummen der Trade-Ergebnisse (Anteil am Konto) über alle Fenster [(start, ende), ...] (Kerzen-Index).
    Tage ohne Trade zählen mit 0, damit Herausforderer und Champion auf denselben Tagen verglichen werden."""
    days = []
    for a, b in windows:
        if b > a:
            days.append(pd.date_range(index[a].floor("D"), index[b - 1].floor("D"), freq="D"))
    if not days:
        return pd.Series(dtype=float)
    all_days = days[0].append(days[1:]) if len(days) > 1 else days[0]
    s = pd.Series(0.0, index=all_days.unique())
    for t in trades:
        d = pd.Timestamp(t["aus"]).floor("D")
        if d in s.index:
            s[d] += t["pct"]
    return s


def paired_bootstrap(diff, n=2000, block=5, seed=0):
    """Einseitiger p-Wert für 'mittlere Differenz > 0' per Block-Bootstrap (zentriert unter der Nullhypothese).
    Gibt dict mit p, mittel, ci_lo, ci_hi (90 %)."""
    x = np.asarray(diff, dtype=float)
    m = len(x)
    if m < 2 * block or not np.isfinite(x).all():
        return {"p": 1.0, "mittel": float(x.mean()) if m else 0.0, "ci_lo": float("nan"), "ci_hi": float("nan"), "n": m}
    rng = np.random.default_rng(seed)
    nb = -(-m // block)
    starts = rng.integers(0, m - block + 1, size=(n, nb))
    idx = (starts[:, :, None] + np.arange(block)).reshape(n, -1)[:, :m]
    means = x[idx].mean(axis=1)
    obs = x.mean()
    centered = means - obs                         # Verteilung unter H0 (Mittel 0)
    p = float((np.sum(centered >= obs) + 1) / (n + 1))
    return {"p": p, "mittel": float(obs), "ci_lo": float(np.percentile(means, 5)),
            "ci_hi": float(np.percentile(means, 95)), "n": m}


def sharpe(x):
    x = np.asarray(x, dtype=float)
    if len(x) < 2:
        return 0.0
    sd = x.std(ddof=1)
    return float(x.mean() / sd) if sd > 0 else 0.0


def psr(x, sr_star=0.0):
    """Wahrscheinlichkeit, dass die wahre Sharpe Ratio (je Beobachtung) über sr_star liegt."""
    x = np.asarray(x, dtype=float)
    n = len(x)
    if n < 10:
        return 0.0
    sd = x.std(ddof=1)
    if sd <= 0:
        return 0.0
    sr = x.mean() / sd
    z = (x - x.mean()) / x.std(ddof=0) if x.std(ddof=0) > 0 else np.zeros(n)
    skew, kurt = float((z ** 3).mean()), float((z ** 4).mean())
    denom = 1 - skew * sr + (kurt - 1) / 4 * sr ** 2
    if denom <= 0:
        return 0.0
    return float(_N.cdf((sr - sr_star) * math.sqrt(n - 1) / math.sqrt(denom)))


def expected_max_sharpe(n_trials, var_sr):
    """Erwartete höchste Sharpe Ratio unter n_trials Versuchen ohne echten Vorteil (Varianz der Schätzungen var_sr)."""
    if n_trials < 2 or not (var_sr > 0):
        return 0.0
    return float(math.sqrt(var_sr) * ((1 - EULER_GAMMA) * _N.inv_cdf(1 - 1 / n_trials)
                                      + EULER_GAMMA * _N.inv_cdf(1 - 1 / (n_trials * math.e))))


def dsr(x, n_trials, trial_srs):
    """Deflated Sharpe Ratio: PSR gegen die erwartete Höchst-Sharpe aller bisherigen Versuche."""
    srs = np.asarray([s for s in trial_srs if s == s], dtype=float)
    var = float(srs.var(ddof=1)) if len(srs) > 1 else 0.0
    star = expected_max_sharpe(n_trials, var)
    return {"dsr": psr(x, star), "sr_star": star, "sr": sharpe(x), "versuche": int(n_trials)}


def sign_test(k, n):
    """Einseitiger p-Wert: mindestens k von n Folds besser, wenn beide gleich gut wären (p=0.5)."""
    if n == 0:
        return 1.0
    return float(sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n)
