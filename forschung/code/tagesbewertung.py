"""Prüfbausteine für Tagesstrategien (Prüfrahmen P2, siehe forschung/PRUEFRAHMEN_P2.md).

Konventionen (wie core/research.py):
- `state` ist das Signal nach dem Schluss von Tag t (nur Daten bis einschließlich t).
- Die Position wirkt ab der Eröffnung von Tag t+1+delay und wird bis zur Eröffnung des Folgetags gehalten.
- Kosten: je Seite `cost_side` auf den gehandelten Anteil; Short zusätzlich Leihgebühr je Tag auf |Position|.
Keine Daten werden hier geladen; alle Funktionen arbeiten auf übergebenen Reihen."""

import math

import numpy as np
import pandas as pd

DAYS = 365
FESTER_ANTEIL = 0.23        # Benchmark (c) in P2-3: fester Anteil, Band 5 Prozentpunkte, gleiche Kosten (ab 04.12.2026)
FESTER_ANTEIL_BAND = 0.05


def position(state, delay=0):
    """Signal (Tag t) -> gehaltene Position ab Eröffnung t+1+delay. Kein Look-ahead."""
    if delay < 0:
        raise ValueError("delay >= 0")
    return state.astype(float).shift(1 + delay).fillna(0.0)


def open_returns(df):
    """Rendite von Eröffnung t bis Eröffnung t+1 (letzter Tag entfällt)."""
    return (df["open"].shift(-1) / df["open"] - 1.0).iloc[:-1]


def net_returns(df, pos, cost_side=0.003, cost_mult=1.0, borrow_day=0.0003):
    """Tägliche Nettorendite: Position x Marktrendite - Umschlag x Kosten - Leihgebühr auf Short-Anteil."""
    if cost_mult < 1.0:
        raise ValueError("cost_mult >= 1 (Stresstest darf nur verschärfen)")
    r = open_returns(df)
    p = pos.reindex(r.index).fillna(0.0)
    turnover = p.diff().abs()
    turnover.iloc[0] = abs(p.iloc[0])
    borrow = borrow_day * (-p).clip(lower=0.0)
    return p * r - (turnover * cost_side + borrow) * cost_mult


def sharpe(x):
    x = np.asarray(x, float)
    sd = x.std(ddof=1) if len(x) > 1 else 0.0
    return float(x.mean() / sd * math.sqrt(DAYS)) if sd > 0 else 0.0


def summary(x, pos=None):
    x = pd.Series(x).dropna()
    eq = (1 + x).cumprod()
    years = len(x) / DAYS
    out = {"tage": int(len(x)), "sharpe": sharpe(x), "mittel_tag": float(x.mean()),
           "cagr": float(eq.iloc[-1] ** (1 / years) - 1) if len(x) and eq.iloc[-1] > 0 else -1.0,
           "max_dd": float((1 - eq / eq.cummax()).max()) if len(x) else 0.0}
    if pos is not None:
        p = pos.reindex(x.index).fillna(0.0)
        out["mittlere_quote"] = float(p.abs().mean())
        out["umschlag_jahr"] = float(p.diff().abs().sum() / max(years, 1e-9))
        out["einstiege"] = int(((p > 0) & (p.shift(1).fillna(0) <= 0)).sum())
    return out


def _blocks(n, block, rng):
    k = int(math.ceil(n / block))
    starts = rng.integers(0, n, size=k)
    return (starts[:, None] + np.arange(block)[None, :]).ravel()[:n] % n


def sharpe_diff_test(a, b, block=20, n=5000, seed=0):
    """Einseitig: ist Sharpe(a) > Sharpe(b)? Gepaarter Kreis-Blockbootstrap (Tage gemeinsam gezogen), zentriert.
    Gibt beobachtete Differenz, p-Wert und 90-%-Intervall."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.shape != b.shape or len(a) < 2 * block:
        raise ValueError("gleich lange Reihen mit genug Tagen nötig")
    rng = np.random.default_rng(seed)
    obs = sharpe(a) - sharpe(b)
    d = np.empty(n)
    for i in range(n):
        ix = _blocks(len(a), block, rng)
        d[i] = sharpe(a[ix]) - sharpe(b[ix])
    p = float((np.sum(d - obs >= obs) + 1) / (n + 1))
    return {"diff": obs, "p": p, "ci90": [float(np.percentile(d, 5)), float(np.percentile(d, 95))]}


def mean_test(x, block=20, n=5000, seed=0):
    """Einseitig: ist die mittlere Tagesrendite > 0? Kreis-Blockbootstrap, zentriert."""
    x = np.asarray(x, float)
    rng = np.random.default_rng(seed)
    obs = x.mean()
    m = np.array([x[_blocks(len(x), block, rng)].mean() for _ in range(n)])
    return {"mittel": float(obs), "p": float((np.sum(m - obs >= obs) + 1) / (n + 1))}


def exposure_matched(df, pos, cost_side=0.003):
    """Vergleich 'gleiche mittlere Quote, kein Timing': konstante Position = mittlere Position der Strategie, einmal
    gekauft. Trennt Timing-Können von bloßem Marktanteil."""
    r = open_returns(df)
    q = float(pos.reindex(r.index).fillna(0.0).mean())
    const = pd.Series(q, index=r.index)
    return net_returns(df, const, cost_side), q


def random_timing(df, pos, mask, n=1000, seed=0, cost_side=0.003, borrow_day=0.0003):
    """Zeitlich zyklisch verschobene Kopien derselben Positionsfolge (gleiche Quote, Haltedauer, Handelshäufigkeit,
    Kosten). p = Anteil der Verschiebungen mit mindestens gleichem Sharpe im Prüfzeitraum `mask`."""
    r = open_returns(df).to_numpy()
    p = pos.reindex(open_returns(df).index).fillna(0.0).to_numpy()
    m = np.asarray(mask, bool)

    def sr(q):
        t = np.abs(np.diff(q, prepend=0.0))
        x = q * r - t * cost_side - borrow_day * np.clip(-q, 0, None)
        return sharpe(x[m])

    actual = sr(p)
    rng = np.random.default_rng(seed)
    hits = sum(sr(np.roll(p, int(rng.integers(30, len(p) - 30)))) >= actual for _ in range(n))
    return {"sharpe": actual, "p": (hits + 1) / (n + 1)}


def holm(pvals):
    """Holm-Korrektur: angepasste p-Werte in der ursprünglichen Reihenfolge."""
    idx = np.argsort(pvals)
    m = len(pvals)
    adj, run = np.empty(m), 0.0
    for rank, i in enumerate(idx):
        run = max(run, (m - rank) * pvals[i])
        adj[i] = min(1.0, run)
    return adj.tolist()


def expected_max_sharpe(n_trials, sd_trials):
    """Erwartetes Maximum der (jährlichen) Sharpe-Werte von n_trials Versuchen ohne echten Vorteil (Bailey/López de
    Prado). Nutzt die vorhandene Umsetzung in core/significance.py."""
    from core.significance import expected_max_sharpe as emx
    return emx(n_trials, sd_trials ** 2)
