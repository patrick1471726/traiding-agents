"""H-009: feste, reproduzierbare Prüfverfahren für V-2, V-3, V-4, V-6 und Teil F (nur Rechnung, kein Datenzugriff).

Festlegung: forschung/hypothesen/H-009_vorwaertstest.md (Fassung 4), Abschnitt 7, und
H-009_ergaenzung_funding.md (Fassung 5), Abschnitt 6.

- Zufallsquelle aller Bootstrap-Ziehungen: Python random.Random(seed), nur die Methode random(). Für sie sichert die
  Python-Dokumentation dieselbe Folge über Versionen zu. Blockstart = int(random() · n). NumPy dient nur zum Rechnen.
- Kreis-Blockbootstrap (Politis/Romano): je Ziehung ceil(n/Block) Startpunkte, Blöcke laufen über das Ende zurück an
  den Anfang, auf n Tage gekürzt.
- p-Werte: p = (Treffer + 1) ÷ (Ziehungen + 1), Treffer nach der zentrierten Regel der jeweiligen Funktion.
- Monte-Carlo-Intervall: Clopper-Pearson für Treffer/Ziehungen. Es entscheidet NICHT, es kennzeichnet nur „grenznah“.
"""

import math
import random

import numpy as np

from core import significance as S
from forschung.code import tagesbewertung as T

ZIEHUNGEN = 9999
BLOCK = 20
BLOCK_F1 = 30
ALPHA = 0.05
MC_NIVEAU = 0.99
SEEDS = {"V-2": 2026120502, "V-3a": 2026120503, "V-3c": 2026120504, "F1": 2026120510}
PSR_SCHWELLE = 0.95
MAX_UNGUELTIG_F1 = 499           # mehr als 5 % von 9 999 ungültigen Ziehungen → „nicht auswertbar“


def bloecke(n, block, rng):
    k = -(-n // block)
    ix = []
    for _ in range(k):
        s = int(rng.random() * n)
        ix.extend((s + j) % n for j in range(block))
    return np.asarray(ix[:n], dtype=np.int64)


def sharpe(x):
    """Identisch zu tagesbewertung.sharpe: Mittel ÷ Standardabweichung (ddof 1) × √365."""
    return T.sharpe(x)


def mittelwert_test(x, seed, n=ZIEHUNGEN, block=BLOCK):
    """V-2, einseitig H1: Erwartung > 0. Treffer = #{m* − m̂ ≥ m̂}."""
    x = np.asarray(x, float)
    rng = random.Random(seed)
    obs = float(x.mean())
    treffer = 0
    for _ in range(n):
        m = float(x[bloecke(len(x), block, rng)].mean())
        treffer += (m - obs) >= obs
    return {"wert": obs, "treffer": int(treffer), "ziehungen": n, "p": (treffer + 1) / (n + 1), "seed": seed,
            "block": block}


def sharpe_diff_test(a, b, seed, n=ZIEHUNGEN, block=BLOCK):
    """V-3, einseitig H1: Sharpe(a) > Sharpe(b). Gepaart (gleiche Tage für a und b). Treffer = #{d* − d̂ ≥ d̂}."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.shape != b.shape or len(a) < 2 * block:
        raise ValueError("gleich lange Reihen mit genug Tagen nötig")
    rng = random.Random(seed)
    obs = sharpe(a) - sharpe(b)
    treffer = 0
    for _ in range(n):
        ix = bloecke(len(a), block, rng)
        treffer += (sharpe(a[ix]) - sharpe(b[ix]) - obs) >= obs
    return {"wert": obs, "treffer": int(treffer), "ziehungen": n, "p": (treffer + 1) / (n + 1), "seed": seed,
            "block": block}


def gruppen_diff_test(r, erhoeht, seed, n=ZIEHUNGEN, block=BLOCK_F1, max_ungueltig=MAX_UNGUELTIG_F1):
    """Teil F1, einseitig H1: D = Mittel(r | erhöht) − Mittel(r | nicht erhöht) < 0. Paare (r_t, Zustand_t) werden
    gemeinsam gezogen. Ziehungen ohne einen der beiden Zustände sind ungültig; es wird aus demselben Zufallsstrom
    weitergezogen, bis n gültige vorliegen. Mehr als max_ungueltig ungültige → nicht auswertbar (p = None).
    Treffer = #{D* − D̂ ≤ D̂}."""
    r, z = np.asarray(r, float), np.asarray(erhoeht, bool)
    if r.shape != z.shape or z.all() or not z.any():
        raise ValueError("beide Zustände und gleich lange Reihen nötig")
    obs = float(r[z].mean() - r[~z].mean())
    rng = random.Random(seed)
    treffer = gueltig = ungueltig = 0
    werte = []
    while gueltig < n:
        ix = bloecke(len(r), block, rng)
        rz, zz = r[ix], z[ix]
        if zz.all() or not zz.any():
            ungueltig += 1
            if ungueltig > max_ungueltig:
                return {"wert": obs, "treffer": None, "ziehungen": gueltig, "ungueltig": ungueltig, "p": None,
                        "seed": seed, "block": block}
            continue
        gueltig += 1
        d = float(rz[zz].mean() - rz[~zz].mean())
        werte.append(d)
        treffer += (d - obs) <= obs
    return {"wert": obs, "treffer": int(treffer), "ziehungen": n, "ungueltig": ungueltig, "p": (treffer + 1) / (n + 1),
            "seed": seed, "block": block, "intervall90": [float(np.quantile(werte, 0.05)), float(np.quantile(werte, 0.95))]}


def monte_carlo_p(sharpe_a, sharpe_zufall):
    """V-4: Treffer = #{Sharpe(Zufall_j) ≥ Sharpe(A)} (Gleichstand gegen A), p = (Treffer + 1) ÷ (M + 1)."""
    treffer = sum(1 for s in sharpe_zufall if s >= sharpe_a)
    m = len(sharpe_zufall)
    return {"treffer": treffer, "ziehungen": m, "p": (treffer + 1) / (m + 1)}


def _binom_cdf(k, n, p):
    """P(X ≤ k) für X ~ Bin(n, p), über Logarithmen summiert."""
    if k < 0:
        return 0.0
    if k >= n:
        return 1.0
    if p <= 0:
        return 1.0
    if p >= 1:
        return 0.0
    lp, lq = math.log(p), math.log1p(-p)
    lg = math.lgamma(n + 1)
    terme = [lg - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * lp + (n - i) * lq for i in range(k + 1)]
    mx = max(terme)
    return min(1.0, math.exp(mx) * math.fsum(math.exp(t - mx) for t in terme))


def mc_intervall(treffer, n, niveau=MC_NIVEAU):
    """Clopper-Pearson-Intervall für den Grenzwert Treffer/n (unendlich viele Ziehungen)."""
    a = (1 - niveau) / 2

    def suche(f):
        lo, hi = 0.0, 1.0
        for _ in range(100):
            mid = (lo + hi) / 2
            if f(mid):
                hi = mid
            else:
                lo = mid
        return (lo + hi) / 2

    unten = 0.0 if treffer == 0 else suche(lambda p: 1 - _binom_cdf(treffer - 1, n, p) >= a)
    oben = 1.0 if treffer == n else suche(lambda p: _binom_cdf(treffer, n, p) <= a)
    return [unten, oben]


def holm(pvals):
    return T.holm(list(pvals))


def holm_mit_grenzen(tests, alpha=ALPHA, niveau=MC_NIVEAU):
    """Holm über die p-Werte der Tests (Liste von Ergebnissen mit 'p', 'treffer', 'ziehungen').
    Entscheidung allein über die festen p-Werte. Zusätzlich: Entscheidung, wenn alle Roh-p am unteren bzw. oberen Rand
    ihres Monte-Carlo-Intervalls lägen (Holm ist in jedem Roh-p monoton). Weicht eine davon ab: grenznah."""
    p = [t["p"] for t in tests]
    adj = holm(p)
    iv = [mc_intervall(t["treffer"], t["ziehungen"], niveau) for t in tests]
    adj_lo, adj_hi = holm([x[0] for x in iv]), holm([x[1] for x in iv])
    out = []
    for i in range(len(tests)):
        ok = adj[i] < alpha
        out.append({"p": p[i], "p_holm": adj[i], "bestanden": ok, "mc_intervall": iv[i],
                    "grenznah": (adj_lo[i] < alpha) != ok or (adj_hi[i] < alpha) != ok})
    return out


def einzel_mit_grenze(test, alpha=ALPHA, niveau=MC_NIVEAU):
    """Ein Test ohne Holm (V-4, F1): Entscheidung p < alpha; grenznah, wenn das MC-Intervall alpha enthält."""
    iv = mc_intervall(test["treffer"], test["ziehungen"], niveau)
    return {"p": test["p"], "bestanden": test["p"] < alpha, "mc_intervall": iv, "grenznah": iv[0] < alpha <= iv[1]}


def psr0(x):
    """V-6: PSR gegen 0 (= DSR mit N = 1), Tagesrenditen, Schiefe und Wölbung berücksichtigt."""
    return S.psr(np.asarray(x, float), 0.0)
