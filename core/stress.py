"""
Stresstests: Wie schlecht kann es werden, wenn die Zukunft anders aussieht
als die Vergangenheit?
"""

import numpy as np


def block_bootstrap_paths(returns, n_paths=2000, horizon=1095, block=20,
                          seed=0):
    """Zufällige Zukunftspfade aus Blöcken historischer Tagesrenditen.
    Blöcke erhalten kurzfristige Zusammenhänge (Serien guter/schlechter Tage)."""
    r = np.asarray(returns, dtype=float)
    r = r[np.isfinite(r)]
    if len(r) < block * 2:
        raise ValueError("Zu wenig Renditen")
    rng = np.random.default_rng(seed)
    n_blocks = -(-horizon // block)
    starts = rng.integers(0, len(r) - block, size=(n_paths, n_blocks))
    idx = (starts[:, :, None] + np.arange(block)).reshape(n_paths, -1)
    return r[idx[:, :horizon]]


def summarize_paths(paths, kill_drawdown=None):
    """Kennzahlen je Pfad: größter Rückgang, Endwert. Mit Notbremse:
    Nach Erreichen der Grenze bleibt das Konto stehen (Gap-Risiko ignoriert)."""
    equity = np.cumprod(1.0 + paths, axis=1)
    peak = np.maximum.accumulate(np.concatenate(
        [np.ones((len(paths), 1)), equity], axis=1), axis=1)[:, 1:]
    dd = 1.0 - equity / peak
    killed = np.zeros(len(paths), dtype=bool)
    final = equity[:, -1].copy()
    max_dd = dd.max(axis=1)
    if kill_drawdown is not None:
        hit = dd >= kill_drawdown
        killed = hit.any(axis=1)
        first = np.where(killed, hit.argmax(axis=1), 0)
        final = np.where(killed, equity[np.arange(len(paths)), first], final)
        max_dd = np.where(killed, dd[np.arange(len(paths)), first], max_dd)
    return {"final": final, "max_dd": max_dd, "killed": killed}


def percentile_table(values, qs=(5, 25, 50, 75, 95)):
    return {q: float(np.percentile(values, q)) for q in qs}
