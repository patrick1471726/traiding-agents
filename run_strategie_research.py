"""Forschung: MACD-, ATR-Stopp- und Volumen-Bremse gegen die bestehende Strategie.
Start: python run_strategie_research.py [btcusd_daily.csv]

Vorab festgelegt (vor dem ersten Lauf): Standardparameter, Faktor 0,5, keine
Parametersuche. Auswahl NUR nach Calmar im Training (bis 2020); nur die
ausgewählte Idee darf übernommen werden. Aufnahme, wenn in der Prüfzeit (ab
2021) nach Kosten Rendite höher UND größter Rückgang nicht schlechter UND
Stresstest bestanden: (a) gilt auch bei doppelten Kosten und 1 Tag Verzögerung,
(b) gepaarter Block-Bootstrap der Prüfzeit: Variante in >= 90 % der Pfade mit
höherer Rendite, 95-%-Rückgang nicht schlechter."""

import os
import sys

import numpy as np
import pandas as pd

from agents.brake_agents import make_brakes
from config import CONFIG
from core.bot import TradingBot
from core.bot_backtest import desired_exposures, run_bot_backtest
from core.data_history import fetch_history_daily
from core.indicators import atr, ema
from core.research import HOLDOUT, TRAIN, metrics, slice_period
from core.stress import block_bootstrap_paths, summarize_paths

FACTOR = 0.5


def _brake(active, index):
    return pd.Series(np.where(active, FACTOR, 1.0), index=index)


class MacdBrake:
    """MACD(12,26) unter seiner Signallinie (9)."""

    def multiplier_series(self, df):
        macd = ema(df["close"], 12) - ema(df["close"], 26)
        return _brake(macd < macd.ewm(span=9, adjust=False).mean(), df.index)


class AtrStopBrake:
    """Chandelier-Stopp: Schluss unter Hoch(22) - 3 x ATR(22)."""

    def multiplier_series(self, df):
        stop = df["high"].rolling(22).max() - 3 * atr(df, 22)
        return _brake(df["close"] < stop, df.index)


class VolumeBrake:
    """Verlusttag mit Volumen > 2 x Mittel der 20 Vortage; wirkt 5 Tage."""

    def multiplier_series(self, df):
        avg = df["volume"].rolling(20).mean().shift(1)
        hit = (df["close"].pct_change() < 0) & (df["volume"] > 2 * avg)
        active = hit.astype(float).rolling(5, min_periods=1).max() > 0
        return _brake(active, df.index)


IDEAS = {"MACD-Bremse": MacdBrake, "ATR-Stopp": AtrStopBrake,
         "Volumen-Bremse": VolumeBrake}


def run(df, extra=None, cost_mult=1, delay=0):
    cfg = CONFIG.__class__(**{**CONFIG.__dict__,
                              "FEE_RATE": CONFIG.FEE_RATE * cost_mult,
                              "SLIPPAGE_RATE": CONFIG.SLIPPAGE_RATE * cost_mult})
    brakes = make_brakes(CONFIG.BOT_BRAKES) + ([extra] if extra else [])
    des = desired_exposures(df, TradingBot(brakes=brakes))
    start = des.first_valid_index()
    res = run_bot_backtest(df, des.shift(delay), {"max_drawdown": 0.99}, cfg=cfg)
    killed = run_bot_backtest(df, des.shift(delay), cfg=cfg)["kill_day"]
    eq = res["equity"].loc[start:]
    return {"ret": eq.pct_change().dropna(), "trades": res["trades"], "kill": killed}


def stats(r, period):
    return metrics(slice_period(r["ret"], period))


def fmt(m):
    return (f"{m['cagr'] * 100:5.1f}%/J Rückgang {m['max_dd'] * 100:4.1f}% "
            f"Calmar {m['calmar']:.2f}")


def better(v, b):
    return v["cagr"] > b["cagr"] and v["max_dd"] <= b["max_dd"]


def bootstrap(v, b, n=5000):
    a = slice_period(v["ret"], HOLDOUT).to_numpy()
    c = slice_period(b["ret"], HOLDOUT).to_numpy()
    # gleicher seed und gleiche Länge -> identische Blöcke (gepaart)
    pa, pc = (block_bootstrap_paths(x, n, len(x), 20, seed=0) for x in (a, c))
    sa, sc = summarize_paths(pa), summarize_paths(pc)
    return (float(np.mean(sa["final"] > sc["final"])),
            float(np.percentile(sa["max_dd"], 95)),
            float(np.percentile(sc["max_dd"], 95)))


def main():
    if len(sys.argv) > 1:
        df = pd.read_csv(sys.argv[1], index_col="time", parse_dates=True)
    else:
        df = fetch_history_daily("btcusd", start="2011-08-01")
    base = run(df)
    runs = {name: run(df, cls()) for name, cls in IDEAS.items()}
    out = [f"Daten {df.index[0].date()} bis {df.index[-1].date()}, f={CONFIG.BOT_MAX_EXPOSURE}, "
           "Kosten 0,3 % je Seite, Rückgang ohne Notbremse", ""]
    for name, r in [("Basis (bestehend)", base), *runs.items()]:
        out.append(f"{name:<18} Training {fmt(stats(r, TRAIN))} | Prüfzeit "
                   f"{fmt(stats(r, HOLDOUT))} | Orders {len(r['trades'])}")
    chosen = max(runs, key=lambda n: stats(runs[n], TRAIN)["calmar"])
    out += ["", f"Im Training ausgewählt: {chosen}", "", "--- Stresstest (alle, nur zur Information) ---"]
    verdict = {}
    for name, cls in IDEAS.items():
        ok = [better(stats(runs[name], HOLDOUT), stats(base, HOLDOUT))]
        for label, kw in (("Kosten x2", {"cost_mult": 2}), ("1 Tag später", {"delay": 1})):
            v, b = run(df, cls(), **kw), run(df, **kw)
            ok.append(better(stats(v, HOLDOUT), stats(b, HOLDOUT)))
            out.append(f"{name:<15} {label:<12} {fmt(stats(v, HOLDOUT))}  (Basis {fmt(stats(b, HOLDOUT))})")
        share, dd_v, dd_b = bootstrap(runs[name], base)
        ok += [share >= 0.9, dd_v <= dd_b]
        out.append(f"{name:<15} Bootstrap    höhere Rendite in {share * 100:.0f} % der Pfade; "
                   f"95-%-Rückgang {dd_v * 100:.1f} % (Basis {dd_b * 100:.1f} %); "
                   f"Notbremse {'ja' if runs[name]['kill'] is not None else 'nie'}")
        verdict[name] = all(ok)
        out.append(f"{name:<15} Kriterien [Prüfzeit, Kosten x2, Verzögerung, Bootstrap-Rendite, Bootstrap-Rückgang]: {ok}")
    out += ["", f"ERGEBNIS: {chosen} {'AUFNEHMEN' if verdict[chosen] else 'nicht aufnehmen'}",
            "Mehrfachtest-Vorbehalt: 3 neue Ideen, dazu viele frühere Tests auf derselben Prüfzeit."]
    text = "\n".join(out) + "\n"
    print(text)
    os.makedirs("results", exist_ok=True)
    with open("results/strategie_research.txt", "w", encoding="utf-8") as fh:
        fh.write(text)


if __name__ == "__main__":
    main()
