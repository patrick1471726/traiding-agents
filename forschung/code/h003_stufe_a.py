"""H-003 Stufe A: Strategie A (unverändert) auf BTC/USD-Tageskerzen nach Prüfrahmen P2.
Start (nach Freigabe): BTC_FILE=btcusd_1d.csv SHA256=<prüfsumme> OUT=forschung/ergebnisse/H-003 \
    python -m forschung.code.h003_stufe_a

Grundlagen: forschung/PRUEFRAHMEN_P2.md, forschung/hypothesen/H-003_strategie_a.md und H-003_ergaenzung_1.md.
- Strategie: TradingBot und RiskAgent mit der Live-Konfiguration (config.CONFIG), Ausführung wie core/bot_backtest.py.
- Nur BTC/USD. ETH, LTC und XRP werden hier weder geladen noch erwähnt (Stufe B braucht eigene Freigabe).
- Abbruch bei der ersten nicht bestandenen Hürde. Vorhandene Ergebnisse werden nicht überschrieben."""

import dataclasses
import hashlib
import json
import math
import os
import subprocess
import sys
import time

import numpy as np
import pandas as pd

from config import CONFIG
from core import significance as S
from core.bot import TradingBot, make_risk_agent
from core.bot_backtest import desired_exposures
from core.paper_account import PaperAccount
from forschung.code import tagesbewertung as T

ENDE_EXKLUSIV = "2026-12-04"                         # letzte verwendete Kerze: 03.12.2026 (04.12. war nicht abgeschlossen)
ERAS = {"2012-2016": ("2012-01-01", "2016-12-31"), "2017-2020": ("2017-01-01", "2020-12-31"),
        "2021-2026": ("2021-01-01", "2026-12-03")}
N_BOOT, BLOCK, N_RANDOM = 5000, 20, 1000
HOLM_M = 6                                           # Hauptvergleiche des ganzen Plans (3 BTC + 3 Prüfmenge X)
TRIALS = (30, 100)                                   # DSR: dokumentierte Mindestzahl und vorsichtige Annahme
NACHBARN = [("Schwankungsziel 0,4", {"BOT_TARGET_VOL": 0.4}, {}), ("Schwankungsziel 0,6", {"BOT_TARGET_VOL": 0.6}, {}),
            ("Höchstanteil 0,4", {}, {"max_exposure": 0.4}), ("Höchstanteil 0,6", {}, {"max_exposure": 0.6})]


def load(path, sha=None):
    raw = open(path, "rb").read()
    got = hashlib.sha256(raw).hexdigest()
    if sha and got != sha:
        raise SystemExit(f"ABBRUCH: Prüfsumme {got} weicht von {sha} ab")
    df = pd.read_csv(path, index_col=0, parse_dates=True)[["open", "high", "low", "close", "volume"]]
    if df.index.tz is None:
        df.index = df.index.tz_localize("UTC")
    df = df.loc[df.index < pd.Timestamp(ENDE_EXKLUSIV, tz="UTC")]
    if df.index.duplicated().any() or not df.index.is_monotonic_increasing:
        raise SystemExit("ABBRUCH: Index nicht eindeutig oder nicht sortiert")
    return df, got


def run_bot(df, desired, cfg=CONFIG, risk_overrides=None):
    """Wie core.bot_backtest.run_bot_backtest (gleiche Reihenfolge, gleiche Klassen), zeichnet zusätzlich den
    Bitcoin-Anteil zum Tagesschluss auf. Gleichheit mit dem Original ist getestet."""
    bot = TradingBot(risk=make_risk_agent(cfg, **(risk_overrides or {})), cfg=cfg)
    acc = PaperAccount(cfg.START_CAPITAL, fee=cfg.FEE_RATE, slippage=cfg.SLIPPAGE_RATE)
    eq, ex, trades, kill = [], [], 0, None
    op, cl = df["open"].to_numpy(), df["close"].to_numpy()
    for i in range(len(df)):
        if not math.isnan(desired.iloc[i]):
            out = bot.act(desired.iloc[i], float(op[i]), df.index[i].date(), df.index[i - 1].date(), acc, now=df.index[i])
            trades += out["trade"] is not None
            if out["decision"].kill_switch and kill is None:
                kill = df.index[i]
        eq.append(acc.equity(float(cl[i])))
        ex.append(acc.exposure(float(cl[i])))
    return {"equity": pd.Series(eq, index=df.index), "exposure": pd.Series(ex, index=df.index), "trades": trades,
            "kill_day": kill, "fees": acc.fees_paid}


def constant_account(df, start, quote, cfg=CONFIG, band=None):
    """Benchmark ohne Timing: fester Anteil `quote` ab Eröffnung `start`; nachgekauft/verkauft nur, wenn der Anteil zur
    Eröffnung mehr als das Band der Strategie abweicht. quote=1: Buy-and-hold (einmal kaufen)."""
    band = cfg.BOT_REBALANCE_BAND if band is None else band
    acc = PaperAccount(cfg.START_CAPITAL, fee=cfg.FEE_RATE, slippage=cfg.SLIPPAGE_RATE)
    eq, trades = [], 0
    op, cl = df["open"].to_numpy(), df["close"].to_numpy()
    k0 = df.index.get_loc(start)
    for i in range(len(df)):
        if i >= k0 and (i == k0 or abs(acc.exposure(float(op[i])) - quote) > band):
            trades += acc.rebalance(quote, float(op[i]), df.index[i]) is not None
        eq.append(acc.equity(float(cl[i])))
    return pd.Series(eq, index=df.index), trades


def rets(equity, start):
    return equity.loc[start:].pct_change().dropna()


def strategy(df, cfg=CONFIG, risk_overrides=None, delay=0):
    des = desired_exposures(df, TradingBot(cfg=cfg))
    start = des.first_valid_index()
    if delay:
        des = des.shift(delay)
    res = run_bot(df, des, cfg, risk_overrides)
    return des, start, res


def stats(r, equity=None):
    s = T.summary(r)
    s["sharpe"] = T.sharpe(r)
    return s


def holm_strict(pvals):
    """Holm über alle HOLM_M Hauptvergleiche; die noch fehlenden (Stufe B) zählen als p=1 (strengste Annahme)."""
    full = list(pvals) + [1.0] * (HOLM_M - len(pvals))
    return T.holm(full)[:len(pvals)]


def random_timing(df, des, start, cfg, n, seed=0):
    vals = des.loc[start:].to_numpy()
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        d2 = des.copy()
        d2.loc[start:] = np.roll(vals, int(rng.integers(30, len(vals) - 30)))
        out.append(T.sharpe(rets(run_bot(df, d2, cfg)["equity"], start)))
    return out


def trial_sharpes(df, start):
    """Per-Tag-Sharpe der 30 Kandidaten, aus denen Strategie A entworfen wurde (core/research.py), im Prüfzeitraum."""
    from core.research import candidate_grid, simulate, to_position
    srs = []
    for name, sizing, fn in candidate_grid():
        x, _, _ = simulate(df, to_position(df, fn(df), sizing))
        srs.append(S.sharpe(x.loc[start:].to_numpy()))
    return srs


def main():
    t0 = time.time()
    out = os.environ.get("OUT", "forschung/ergebnisse/H-003")
    target = os.path.join(out, "stufe_a.json")
    if os.path.exists(target):
        sys.exit(f"ABBRUCH: {target} existiert. Ergebnisse werden nicht überschrieben.")
    os.makedirs(out, exist_ok=True)
    df, sha = load(os.environ["BTC_FILE"], os.environ.get("SHA256"))
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    res = {"hypothese": "H-003 Stufe A", "commit": commit, "daten": {"datei_sha256": sha, "kerzen": len(df),
           "von": str(df.index[0].date()), "bis": str(df.index[-1].date()), "paar": "BTC/USD Bitstamp"},
           "konfiguration": {k: getattr(CONFIG, k) for k in ("BOT_MAX_EXPOSURE", "BOT_TARGET_VOL", "BOT_MAX_DRAWDOWN",
                             "BOT_REBALANCE_BAND", "BOT_MAX_BUY_STEP", "BOT_MAX_SELL_STEP", "BOT_BRAKES", "FEE_RATE",
                             "SLIPPAGE_RATE", "START_CAPITAL", "MIN_ORDER_EUR", "MAX_DAILY_LOSS_PERCENT")},
           "huerden": [], "versuche_auf_diesen_daten": None}
    order = ["P2-1", "P2-2", "P2-3", "P2-4", "P2-5", "P2-6", "P2-7", "P2-8"]

    def finish(status):
        done = {h["huerde"] for h in res["huerden"]}
        res["nicht_berechnet"] = [h for h in order if h not in done]
        res["status"] = status
        res["dauer_s"] = round(time.time() - t0)
        json.dump(res, open(target, "w"), indent=1, ensure_ascii=False, default=str)
        print(json.dumps({"status": status, "huerden": [(h["huerde"], h["ok"]) for h in res["huerden"]]}, ensure_ascii=False))
        return 0

    def gate(name, ok, detail):
        res["huerden"].append({"huerde": name, "ok": bool(ok), "detail": detail})
        return ok

    des, start, A = strategy(df)
    r = rets(A["equity"], start)
    q = float(A["exposure"].loc[start:].mean())
    bh_eq, _ = constant_account(df, start, 1.0, band=1.0)
    qe_eq, q_trades = constant_account(df, start, q)
    bh, qb = rets(bh_eq, start), rets(qe_eq, start)
    res["beschreibung"] = {"start": str(start.date()), "strategie": dict(stats(r), trades=A["trades"],
                           gebuehren=A["fees"], mittlere_quote=q, notbremse=str(A["kill_day"]) if A["kill_day"] else "nie",
                           endkapital=float(A["equity"].iloc[-1])),
                           "buy_and_hold": stats(bh), "gleiche_quote": dict(stats(qb), quote=q, trades=q_trades)}

    years = len(r) / 365
    if not gate("P2-1", years >= 3 and A["trades"] >= 30, f"{years:.1f} Jahre, {A['trades']} Positionswechsel "
                "(nötig ≥ 3 Jahre und ≥ 30)"):
        return finish("nicht ausreichend bewertbar – P2-1 nicht bestanden")

    p_mean = T.mean_test(r.to_numpy(), block=BLOCK, n=N_BOOT, seed=1)
    p_bh = T.sharpe_diff_test(r.to_numpy(), bh.to_numpy(), block=BLOCK, n=N_BOOT, seed=2)
    p_q = T.sharpe_diff_test(r.to_numpy(), qb.to_numpy(), block=BLOCK, n=N_BOOT, seed=3)
    adj = holm_strict([p_mean["p"], p_bh["p"], p_q["p"]])
    res["hauptvergleiche"] = {"mittelwert": p_mean, "gegen_buy_and_hold": p_bh, "gegen_gleiche_quote": p_q,
                              "holm_streng": {"mittelwert": adj[0], "buy_and_hold": adj[1], "gleiche_quote": adj[2],
                                              "hinweis": f"Holm über {HOLM_M} Vergleiche, fehlende Stufe-B-Werte als p=1"}}
    if not gate("P2-2", adj[0] < 0.05, f"mittlere Tagesrendite {p_mean['mittel']:+.5f}, p={p_mean['p']:.4f}, "
                f"Holm-korrigiert {adj[0]:.4f} (nötig < 0,05)"):
        return finish("verworfen – P2-2 nicht bestanden")
    if not gate("P2-3", adj[1] < 0.05 and adj[2] < 0.05,
                f"Sharpe {T.sharpe(r):.3f} vs Buy-and-hold {T.sharpe(bh):.3f}: p={p_bh['p']:.4f}, Holm {adj[1]:.4f}; "
                f"vs gleiche Quote ({q:.2f}) {T.sharpe(qb):.3f}: p={p_q['p']:.4f}, Holm {adj[2]:.4f} (nötig < 0,05)"):
        return finish("verworfen – P2-3 nicht bestanden")

    rand = random_timing(df, des, start, CONFIG, N_RANDOM)
    p_rt = (sum(x >= T.sharpe(r) for x in rand) + 1) / (N_RANDOM + 1)
    res["zufallstiming"] = {"n": N_RANDOM, "mittel": float(np.mean(rand)), "p": p_rt}
    if not gate("P2-4", p_rt < 0.05, f"Sharpe {T.sharpe(r):.3f}, Zufall im Mittel {np.mean(rand):.3f}, p={p_rt:.4f}"):
        return finish("verworfen – P2-4 nicht bestanden")

    rows, ok = [], True
    for label, mult, delay in (("Kosten x1,5", 1.5, 0), ("Kosten x2", 2.0, 0), ("1 Tag später", 1.0, 1)):
        cfg = dataclasses.replace(CONFIG, FEE_RATE=CONFIG.FEE_RATE * mult, SLIPPAGE_RATE=CONFIG.SLIPPAGE_RATE * mult)
        _, _, X = strategy(df, cfg, delay=delay)
        x = rets(X["equity"], start)
        b = rets(constant_account(df, start, 1.0, cfg, band=1.0)[0], start)
        good = x.mean() > 0 and T.sharpe(x) >= T.sharpe(b)
        ok &= good
        rows.append({"test": label, "mittel": float(x.mean()), "sharpe": T.sharpe(x), "sharpe_bh": T.sharpe(b), "ok": bool(good)})
    res["stress"] = rows
    if not gate("P2-5", ok, "; ".join(f"{z['test']}: Mittel {z['mittel']:+.5f}, Sharpe {z['sharpe']:.3f} vs B&H "
                                         f"{z['sharpe_bh']:.3f}" for z in rows)):
        return finish("verworfen – P2-5 nicht bestanden")

    rows, ok = [], True
    for era, (a, b) in ERAS.items():
        xa, xb = r.loc[a:b], bh.loc[a:b]
        good = T.sharpe(xa) >= T.sharpe(xb) - 0.5
        ok &= good
        rows.append({"phase": era, "tage": len(xa), "sharpe": T.sharpe(xa), "sharpe_bh": T.sharpe(xb),
                     "cagr": T.summary(xa)["cagr"], "cagr_bh": T.summary(xb)["cagr"], "max_dd": T.summary(xa)["max_dd"],
                     "max_dd_bh": T.summary(xb)["max_dd"], "ok": bool(good)})
    res["phasen"] = rows
    if not gate("P2-6", ok, "; ".join(f"{z['phase']}: {z['sharpe']:.3f} vs B&H {z['sharpe_bh']:.3f}" for z in rows)):
        return finish("verworfen – P2-6 nicht bestanden")

    srs = trial_sharpes(df, start)
    d = {n: S.dsr(r.to_numpy(), n, srs) for n in TRIALS}
    res["dsr"] = {str(n): v for n, v in d.items()}
    worst = min(v["dsr"] for v in d.values())
    if not gate("P2-7", worst >= 0.95, "; ".join(f"{n} Versuche: DSR {v['dsr']:.3f}" for n, v in d.items()) + " (nötig ≥ 0,95)"):
        return finish("verworfen – P2-7 nicht bestanden")

    rows, ok = [], True
    for label, cfg_kw, risk in NACHBARN:
        cfg = dataclasses.replace(CONFIG, **cfg_kw)
        _, st, N = strategy(df, cfg, risk)
        x = rets(N["equity"], start)
        qn = float(N["exposure"].loc[start:].mean())
        qx = rets(constant_account(df, start, qn, cfg)[0], start)
        pm = T.mean_test(x.to_numpy(), block=BLOCK, n=N_BOOT, seed=1)["p"]
        pb = T.sharpe_diff_test(x.to_numpy(), bh.to_numpy(), block=BLOCK, n=N_BOOT, seed=2)["p"]
        pq = T.sharpe_diff_test(x.to_numpy(), qx.to_numpy(), block=BLOCK, n=N_BOOT, seed=3)["p"]
        good = max(pm, pb, pq) < 0.05
        ok &= good
        rows.append({"nachbar": label, "sharpe": T.sharpe(x), "p_mittel": pm, "p_bh": pb, "p_quote": pq, "ok": bool(good)})
    res["nachbarn"] = rows
    res["versuche_auf_diesen_daten"] = "Strategie A + 4 Nachbarn in H-003; dazu ≥ 30 Entwurfskandidaten (core/research.py)"
    if not gate("P2-8", ok, "; ".join(f"{z['nachbar']}: p {z['p_mittel']:.3f}/{z['p_bh']:.3f}/{z['p_quote']:.3f}" for z in rows)):
        return finish("verworfen – P2-8 nicht bestanden")
    return finish("Stufe A bestanden – Stufe B (Prüfmenge X) braucht eigene Freigabe")


if __name__ == "__main__":
    sys.exit(main())
