"""Quant- und Risikokennzahlen (nur numpy/pandas, deterministisch). Reine Werkzeuge, keine Aussage über eine Strategie.

Enthält: Kennzahlen aus Kontoverlauf und Trades, Kelly mit Schätzunsicherheit, erwartetes log-Wachstum, VaR/CVaR
(historisch, normal, Cornish-Fisher), GARCH(1,1) per Maximum Likelihood, Volatilitätsziel, Risk Parity, Markowitz
(Minimum-Varianz und Mittelwert-Varianz, nur Long), Ruinwahrscheinlichkeit per Block-Bootstrap, Liquidationsabstand.
"""

from __future__ import annotations

import math
from statistics import NormalDist

import numpy as np
import pandas as pd

N = NormalDist()


# ---------------- Kennzahlen ----------------
def kennzahlen(konto: pd.Series, trades: list | None = None, perioden: int = 365) -> dict:
    """Kontoverlauf je Periode → Rendite, geometrisches Wachstum, Sharpe, Sortino, Rückgang; Trades → PF, Trefferquote."""
    w = np.asarray(konto, float)
    if len(w) < 2 or w[0] <= 0:
        raise ValueError("mindestens zwei positive Kontowerte nötig")
    r = w[1:] / w[:-1] - 1
    lr = np.log(np.maximum(w[1:], 1e-300) / np.maximum(w[:-1], 1e-300))
    sd = r.std(ddof=1) if len(r) > 1 else 0.0
    unten = np.sqrt(np.mean(np.minimum(r, 0) ** 2))
    dd = (w / np.maximum.accumulate(w) - 1).min()
    jahre = len(r) / perioden
    out = {"perioden": len(r), "gesamtrendite": float(w[-1] / w[0] - 1),
           "cagr": float((w[-1] / w[0]) ** (1 / jahre) - 1) if w[-1] > 0 else -1.0,
           "log_wachstum_jahr": float(lr.mean() * perioden),
           "vol_jahr": float(sd * math.sqrt(perioden)),
           "sharpe": float(r.mean() / sd * math.sqrt(perioden)) if sd > 0 else 0.0,
           "sortino": float(r.mean() / unten * math.sqrt(perioden)) if unten > 0 else 0.0,
           "max_rueckgang": float(-dd)}
    out["calmar"] = out["cagr"] / out["max_rueckgang"] if out["max_rueckgang"] > 0 else float("inf")
    if trades is not None:
        e = np.array([t["ergebnis"] for t in trades], float)
        g, v = e[e > 0].sum(), -e[e < 0].sum()
        out.update({"trades": len(e), "trefferquote": float((e > 0).mean()) if len(e) else 0.0,
                    "profitfaktor": float(g / v) if v > 0 else (float("inf") if g > 0 else 0.0),
                    "mittel_je_trade": float(e.mean()) if len(e) else 0.0})
    return out


# ---------------- Kelly und Wachstum ----------------
def kelly_anteil(mu: float, var: float, zins: float = 0.0) -> float:
    """Kontinuierliches Kelly: f* = (μ − r)/σ². Optimal nur bei *bekanntem* μ und σ²."""
    if var <= 0:
        raise ValueError("Varianz muss positiv sein")
    return (mu - zins) / var


def kelly_vorsichtig(r, anteil: float = 0.5, z: float = 1.645, f_max: float = 1.0) -> dict:
    """Kelly mit Schätzunsicherheit: μ durch die untere einseitige Grenze (μ̂ − z·SE) ersetzt, dann Bruchteil.
    Liefert 0, wenn der Vorteil statistisch nicht von null unterscheidbar ist."""
    x = np.asarray(r, float)
    mu, var = x.mean(), x.var(ddof=1)
    se = math.sqrt(var / len(x))
    mu_unten = mu - z * se
    f = max(0.0, min(f_max, anteil * mu_unten / var)) if var > 0 else 0.0
    return {"mu": float(mu), "se": float(se), "mu_unten": float(mu_unten), "kelly_voll": float(mu / var),
            "f": float(f)}


def log_wachstum(f: float, mu: float, var: float, zins: float = 0.0) -> float:
    """Näherung des erwarteten log-Wachstums je Periode: r + f(μ−r) − f²σ²/2."""
    return zins + f * (mu - zins) - 0.5 * f * f * var


def log_wachstum_empirisch(r, f: float) -> float:
    """Exakt aus Stichprobe: mittleres log(1 + f·r). −inf, wenn ein Verlust das Konto auslöscht."""
    x = 1 + f * np.asarray(r, float)
    return float(np.mean(np.log(x))) if (x > 0).all() else float("-inf")


# ---------------- VaR / CVaR ----------------
def var_cvar(r, alpha: float = 0.95, methode: str = "historisch") -> dict:
    """Verlust als positive Zahl. 'historisch', 'normal' oder 'cornish_fisher' (Schiefe und Wölbung)."""
    x = np.asarray(r, float)
    mu, sd = x.mean(), x.std(ddof=1)
    if methode == "historisch":
        q = np.quantile(x, 1 - alpha)
        return {"var": float(-q), "cvar": float(-x[x <= q].mean())}
    z = N.inv_cdf(1 - alpha)
    if methode == "normal":
        return {"var": float(-(mu + z * sd)), "cvar": float(-(mu - sd * N.pdf(z) / (1 - alpha)))}
    if methode == "cornish_fisher":
        s = ((x - mu) ** 3).mean() / sd ** 3
        k = ((x - mu) ** 4).mean() / sd ** 4 - 3
        zc = z + (z * z - 1) * s / 6 + (z ** 3 - 3 * z) * k / 24 - (2 * z ** 3 - 5 * z) * s * s / 36
        return {"var": float(-(mu + zc * sd)), "cvar": None}
    raise ValueError("unbekannte Methode")


# ---------------- GARCH(1,1) ----------------
def _nelder_mead(f, x0, schritte=4000, tol=1e-10):
    n = len(x0)
    simplex = [np.asarray(x0, float)]
    for i in range(n):
        y = np.array(x0, float)
        y[i] = y[i] + (0.25 if y[i] == 0 else 0.25 * abs(y[i]) + 0.05)
        simplex.append(y)
    werte = [f(s) for s in simplex]
    for _ in range(schritte):
        ordnung = np.argsort(werte)
        simplex = [simplex[i] for i in ordnung]
        werte = [werte[i] for i in ordnung]
        if abs(werte[-1] - werte[0]) < tol:
            break
        mitte = np.mean(simplex[:-1], axis=0)
        xr = mitte + (mitte - simplex[-1])
        fr = f(xr)
        if fr < werte[0]:
            xe = mitte + 2 * (mitte - simplex[-1])
            fe = f(xe)
            simplex[-1], werte[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < werte[-2]:
            simplex[-1], werte[-1] = xr, fr
        else:
            xc = mitte + 0.5 * (simplex[-1] - mitte)
            fc = f(xc)
            if fc < werte[-1]:
                simplex[-1], werte[-1] = xc, fc
            else:
                simplex = [simplex[0] + 0.5 * (s - simplex[0]) for s in simplex]
                werte = [f(s) for s in simplex]
    i = int(np.argmin(werte))
    return simplex[i], werte[i]


def _garch_varianzen(e, omega, alpha, beta):
    h = np.empty(len(e))
    h[0] = e.var()
    for t in range(1, len(e)):
        h[t] = omega + alpha * e[t - 1] ** 2 + beta * h[t - 1]
    return h


def garch11(r) -> dict:
    """GARCH(1,1) mit Normalverteilung, Maximum Likelihood. Parameter über Transformation zulässig gehalten
    (ω > 0, α, β ≥ 0, α + β < 1). Liefert auch die Prognose der Varianz für die nächste Periode."""
    x = np.asarray(r, float)
    e = x - x.mean()
    v = e.var()

    def entpacke(th):
        omega = v * math.exp(th[0])
        a = 1 / (1 + math.exp(-th[1]))
        b = 1 / (1 + math.exp(-th[2]))
        alpha, beta = a * 0.999, b * (0.999 - a * 0.999)       # α + β < 0,999
        return omega, alpha, beta

    def nll(th):
        omega, alpha, beta = entpacke(th)
        h = _garch_varianzen(e, omega, alpha, beta)
        return 0.5 * np.sum(np.log(2 * np.pi * h) + e * e / h)

    th, wert = _nelder_mead(nll, [math.log(0.05), -2.0, 2.0])
    omega, alpha, beta = entpacke(th)
    h = _garch_varianzen(e, omega, alpha, beta)
    prognose = omega + alpha * e[-1] ** 2 + beta * h[-1]
    return {"omega": omega, "alpha": alpha, "beta": beta, "persistenz": alpha + beta,
            "langfrist_var": omega / (1 - alpha - beta), "prognose_var": float(prognose), "nll": float(wert),
            "bedingte_var": h}


# ---------------- Gewichtung ----------------
def vol_ziel_gewicht(sigma_prognose: float, ziel: float, max_gewicht: float = 1.0) -> float:
    """Anteil so, dass die erwartete Schwankung dem Ziel entspricht; nach oben begrenzt (keine Hebelexplosion)."""
    if sigma_prognose <= 0:
        return 0.0
    return float(min(max_gewicht, ziel / sigma_prognose))


def risk_parity(cov, schritte: int = 10000, tol: float = 1e-12) -> np.ndarray:
    """Gleiche Risikobeiträge w_i(Σw)_i (nur Long, Summe 1), Fixpunkt-Iteration."""
    S = np.asarray(cov, float)
    n = len(S)
    w = np.ones(n) / n
    for _ in range(schritte):
        mrc = S @ w
        neu = 1 / mrc
        neu = neu / neu.sum()
        w2 = 0.5 * w + 0.5 * neu
        if np.max(np.abs(w2 - w)) < tol:
            w = w2
            break
        w = w2
    return w


def markowitz(mu, cov, risikoaversion: float | None = None, schritte: int = 20000) -> np.ndarray:
    """Nur Long, Summe 1. risikoaversion=None → Minimum-Varianz; sonst max μᵀw − λ/2·wᵀΣw.
    Projizierter Gradient auf das Simplex."""
    S = np.asarray(cov, float)
    m = np.zeros(len(S)) if risikoaversion is None else np.asarray(mu, float)
    lam = 1.0 if risikoaversion is None else float(risikoaversion)
    w = np.ones(len(S)) / len(S)
    lr = 1.0 / (lam * np.linalg.eigvalsh(S).max())
    for _ in range(schritte):
        g = m - lam * S @ w
        w_neu = _simplex(w + lr * g)
        if np.max(np.abs(w_neu - w)) < 1e-13:
            return w_neu
        w = w_neu
    return w


def _simplex(v):
    u = np.sort(v)[::-1]
    css = np.cumsum(u)
    rho = np.nonzero(u * np.arange(1, len(v) + 1) > (css - 1))[0][-1]
    theta = (css[rho] - 1) / (rho + 1.0)
    return np.maximum(v - theta, 0)


# ---------------- Ruin und Liquidation ----------------
def ruin_wahrscheinlichkeit(r, f: float, schwelle: float = 0.5, horizont: int = 365, pfade: int = 2000,
                            block: int = 20, seed: int = 0) -> dict:
    """Anteil der Block-Bootstrap-Pfade, deren Kontowert mit Anteil f (Hebel, falls > 1) je Periode irgendwann
    unter schwelle × Start fällt. Kosten müssen in r schon enthalten sein."""
    x = np.asarray(r, float)
    n = len(x)
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, n, size=(pfade, -(-horizont // block)))
    idx = (starts[:, :, None] + np.arange(block)) % n
    p = x[idx.reshape(pfade, -1)[:, :horizont]]
    faktoren = np.maximum(1 + f * p, 0.0)
    w = np.cumprod(faktoren, axis=1)
    ruin = (w.min(axis=1) <= schwelle)
    return {"ruin": float(ruin.mean()), "median_end": float(np.median(w[:, -1])),
            "p5_end": float(np.percentile(w[:, -1], 5))}


def liquidationsabstand(hebel: float, wartungsmarge: float = 0.005) -> float:
    """Ungünstige Kursbewegung (Anteil), ab der eine isolierte Position ohne Gebühren liquidiert wird (Long)."""
    if hebel < 1:
        raise ValueError("Hebel ≥ 1")
    return (1 / hebel - wartungsmarge) / (1 - wartungsmarge)
