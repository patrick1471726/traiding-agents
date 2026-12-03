"""Kennzahlen für Strategien (deterministisch): Sharpe, Sortino, Maximum Drawdown, Profit Factor, Win Rate, Erwartungswert,
Monte-Carlo über Trade-Reihenfolgen."""

import numpy as np


def trade_stats(pnl_pct, periods_per_year=365):
    """pnl_pct: Ergebnis je Trade in Anteilen des Kontos (z. B. 0.01 = +1 %)."""
    x = np.asarray(pnl_pct, dtype=float)
    n = len(x)
    if n == 0:
        return {"trades": 0}
    wins, losses = x[x > 0], x[x < 0]
    eq = np.cumprod(1 + x)
    dd = (eq / np.maximum.accumulate(eq) - 1).min()
    sd, dsd = x.std(ddof=1) if n > 1 else 0.0, (np.sqrt((np.minimum(x, 0) ** 2).mean()) if n else 0.0)
    return {"trades": n, "win_rate": float((x > 0).mean()), "expectancy": float(x.mean()),
            "profit_factor": float(wins.sum() / -losses.sum()) if losses.sum() < 0 else float("inf"),
            "sharpe_per_trade": float(x.mean() / sd) if sd > 0 else 0.0,
            "sortino_per_trade": float(x.mean() / dsd) if dsd > 0 else 0.0,
            "max_drawdown": float(dd), "total_return": float(eq[-1] - 1)}


def monte_carlo(pnl_pct, n_paths=2000, seed=0):
    """Mischt die Reihenfolge der Trades: wie breit streuen Endstand und Rückgang?"""
    x = np.asarray(pnl_pct, dtype=float)
    if len(x) < 5:
        return {}
    rng = np.random.default_rng(seed)
    ends, dds = [], []
    for _ in range(n_paths):
        p = rng.choice(x, size=len(x), replace=True)
        eq = np.cumprod(1 + p)
        ends.append(eq[-1] - 1)
        dds.append((eq / np.maximum.accumulate(eq) - 1).min())
    q = lambda a, k: float(np.percentile(a, k))
    return {"end_p5": q(ends, 5), "end_p50": q(ends, 50), "end_p95": q(ends, 95),
            "dd_p50": q(dds, 50), "dd_p95": q(dds, 5), "prob_loss": float(np.mean(np.array(ends) < 0))}
