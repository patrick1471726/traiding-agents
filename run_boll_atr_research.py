"""Forschung: Bollinger- und ATR-Stopp-Bremse gegen den Tages-Bot.
Start: python run_boll_atr_research.py btcusd_daily.csv

Daten werden vor dem 04.09.2026 abgeschnitten (Tresor und H-009 bleiben unberührt).

Vorab festgelegt (vor dem ersten Lauf), keine Parametersuche:
 A  Bollinger(20, 2 Sigma): halbieren, solange Schluss unter dem unteren Band
 B  ATR-Stopp: halbieren, solange Schluss < 22-Tage-Hoch - 3 x ATR(14)
Auswahl NUR nach Calmar im Training (bis 2020). Aufnahme der ausgewählten Idee,
wenn in der Prüfzeit (ab 2021) nach Kosten Rendite höher UND größter Rückgang
nicht schlechter UND Stresstest bestanden: auch bei doppelten Kosten und 1 Tag
Verzögerung; gepaarter Block-Bootstrap: in >= 90 % der Pfade höhere Rendite und
95-%-Rückgang nicht schlechter."""

import os
import sys

import numpy as np
import pandas as pd

from agents.brake_agents import make_brakes
from config import CONFIG
from core.bot import TradingBot
from core.bot_backtest import desired_exposures, run_bot_backtest
from core.research import HOLDOUT, TRAIN, metrics, slice_period
from core.stress import block_bootstrap_paths, summarize_paths

CUTOFF = pd.Timestamp("2026-09-04", tz="UTC")


def rsi14(close, n=14):
    """RSI nach Wilder, rein rückwärtsgerichtet."""
    delta = close.diff()
    up = delta.clip(lower=0).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    down = (-delta.clip(upper=0)).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    return 100 * up / (up + down)


class BollingerBrake:
    """halbieren, solange Schluss unter dem unteren Bollinger-Band (20 Tage, 2 Sigma)"""
    def multiplier_series(self, df):
        c = df["close"]
        low = c.rolling(20).mean() - 2 * c.rolling(20).std()
        return pd.Series(np.where(c < low, 0.5, 1.0), index=df.index)


class AtrStopBrake:
    """halbieren, solange Schluss unter (22-Tage-Hoch minus 3 x ATR14) liegt"""
    def multiplier_series(self, df):
        c, h, l = df["close"], df["high"], df["low"]
        tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
        atr = tr.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
        stop = c.rolling(22).max() - 3 * atr
        return pd.Series(np.where(c < stop, 0.5, 1.0), index=df.index)


def weekly(des):
    """des[t] nutzt Daten bis t-1: Montagswert gilt bis zum nächsten Montag."""
    return des.where(des.index.dayofweek == 0).ffill()


IDEAS = {"Bollinger-Bremse": (BollingerBrake, None),
         "ATR-Stopp-Bremse": (AtrStopBrake, None)}


def run(df, name=None, cost_mult=1, delay=0):
    cls, change = IDEAS.get(name, (None, None))
    cfg = CONFIG.__class__(**{**CONFIG.__dict__,
                              "FEE_RATE": CONFIG.FEE_RATE * cost_mult,
                              "SLIPPAGE_RATE": CONFIG.SLIPPAGE_RATE * cost_mult})
    brakes = make_brakes(CONFIG.BOT_BRAKES) + ([cls()] if cls else [])
    des = desired_exposures(df, TradingBot(brakes=brakes))
    start = des.first_valid_index()
    if change:
        des = change(des)
    des = des.shift(delay)
    res = run_bot_backtest(df, des, {"max_drawdown": 0.99}, cfg=cfg)
    killed = run_bot_backtest(df, des, cfg=cfg)["kill_day"]
    eq = res["equity"].loc[start:]
    return {"ret": eq.pct_change().dropna(), "trades": res["trades"],
            "fees": res["fees"], "kill": killed}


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
    df = pd.read_csv(sys.argv[1], index_col="time", parse_dates=True)
    df = df[df.index < CUTOFF]
    base = run(df)
    runs = {n: run(df, n) for n in IDEAS}
    out = [f"Daten {df.index[0].date()} bis {df.index[-1].date()}, f={CONFIG.BOT_MAX_EXPOSURE}, "
           "Kosten 0,3 % je Seite, Rückgang ohne Notbremse", ""]
    for name, r in [("Basis", base), *runs.items()]:
        out.append(f"{name:<15} Training {fmt(stats(r, TRAIN))} | Prüfzeit "
                   f"{fmt(stats(r, HOLDOUT))} | Orders {len(r['trades'])}")
    chosen = max(runs, key=lambda n: stats(runs[n], TRAIN)["calmar"])
    out += ["", f"Im Training ausgewählt: {chosen}", "", "--- Stresstest (alle, zur Information) ---"]
    verdict = {}
    for name in IDEAS:
        ok = [better(stats(runs[name], HOLDOUT), stats(base, HOLDOUT))]
        for label, kw in (("Kosten x2", {"cost_mult": 2}), ("1 Tag später", {"delay": 1})):
            v, b = run(df, name, **kw), run(df, **kw)
            ok.append(better(stats(v, HOLDOUT), stats(b, HOLDOUT)))
            out.append(f"{name:<15} {label:<12} {fmt(stats(v, HOLDOUT))}  (Basis {fmt(stats(b, HOLDOUT))})")
        share, dd_v, dd_b = bootstrap(runs[name], base)
        ok += [share >= 0.9, dd_v <= dd_b]
        out.append(f"{name:<15} Bootstrap    höhere Rendite in {share * 100:.0f} % der Pfade; "
                   f"95-%-Rückgang {dd_v * 100:.1f} % (Basis {dd_b * 100:.1f} %); "
                   f"Notbremse {'ja' if runs[name]['kill'] is not None else 'nie'}")
        verdict[name] = all(ok)
        out.append(f"{name:<15} Kriterien [Prüfzeit, Kosten x2, Verzögerung, Boot-Rendite, Boot-Rückgang]: {ok}")
    out += ["", f"ERGEBNIS: {chosen} {'AUFNEHMEN' if verdict[chosen] else 'nicht aufnehmen'}",
            "Mehrfachtest-Vorbehalt: 2 neue Ideen, dazu viele frühere Tests auf derselben Prüfzeit."]
    text = "\n".join(out) + "\n"
    print(text)
    os.makedirs("results", exist_ok=True)
    with open("results/boll_atr_research.txt", "w", encoding="utf-8") as fh:
        fh.write(text)


if __name__ == "__main__":
    main()
