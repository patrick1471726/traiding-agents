"""H-006 Stufe A: volatilitätsgesteuerter BTC-Anteil ohne Trendfilter, nach Prüfrahmen P2.
Spezifikation: forschung/hypothesen/H-006_spezifikation.md (vor dem Start festgelegt, unveränderlich).
Start: BTC_FILE=btcusd_1d.csv SHA256=<prüfsumme> OUT=forschung/ergebnisse/H-006 python -m forschung.code.h006_stufe_a

- Nur BTC/USD (vorhandene Datei). Keine anderen Werte, kein Datenabruf.
- Notbremse für diese Forschungsvariante aus (max_drawdown = 1,0). config.py, Live und Paper bleiben unverändert.
- Abbruch bei der ersten nicht bestandenen Hürde. Vorhandene Ergebnisse werden nicht überschrieben."""

import dataclasses
import json
import os
import subprocess
import sys
import time

import numpy as np
import pandas as pd

from agents.brake_agents import combined_series, make_brakes
from agents.trend_agent import MIN_HISTORY
from agents.volatility_agent import VolatilityAgent
from config import CONFIG
from core import significance as S
from core.bot import TradingBot
from core.bot_backtest import desired_exposures
from forschung.code import tagesbewertung as T
from forschung.code.h003_stufe_a import ERAS, constant_account, load, rets, run_bot, trial_sharpes

TARGET, WINDOW = 0.5, 20
RISK = {"max_drawdown": 1.0}                          # Notbremse aus (nur Forschung)
N_BOOT, BLOCK, N_RANDOM = 5000, 20, 1000
HOLM_M = 8
TRIALS = (36, 100)
NACHBARN = [("Ziel 0,4", 0.4, 20), ("Ziel 0,6", 0.6, 20), ("Fenster 10", 0.5, 10), ("Fenster 40", 0.5, 40)]
FIX = T.FESTER_ANTEIL
FIX_BAND = T.FESTER_ANTEIL_BAND


def desired_vol(df, target=TARGET, window=WINDOW, cfg=CONFIG, start=MIN_HISTORY):
    """w(t) = Volatilitätsfaktor x Bremse; Wert für Tag i aus Kerzen bis i-1 (wie core.bot_backtest)."""
    series = (VolatilityAgent(target, window).scale_series(df) * combined_series(make_brakes(cfg.BOT_BRAKES), df)).to_numpy()
    values = np.full(len(df), np.nan)
    values[start:] = series[start - 1:len(df) - 1]
    return pd.Series(values, index=df.index)


def run_variant(df, target=TARGET, window=WINDOW, cfg=CONFIG, delay=0):
    des = desired_vol(df, target, window, cfg)
    start = des.first_valid_index()
    if delay:
        des = des.shift(delay)
    return des, start, run_bot(df, des, cfg, RISK)


def holm_strict(pvals):
    full = list(pvals) + [1.0] * (HOLM_M - len(pvals))
    return T.holm(full)[:len(pvals)]


def entries_exits(exposure, start):
    e = exposure.loc[start:]
    on = e > 1e-9
    return int((on & ~on.shift(1, fill_value=False)).sum()), int((~on & on.shift(1, fill_value=False)).sum())


def describe(r, extra=None):
    s = T.summary(r)
    s["sharpe"] = T.sharpe(r)
    s["gesamtrendite"] = float((1 + r).prod() - 1)
    return dict(s, **(extra or {}))


def main():
    t0 = time.time()
    out = os.environ.get("OUT", "forschung/ergebnisse/H-006")
    target = os.path.join(out, "stufe_a.json")
    if os.path.exists(target):
        sys.exit(f"ABBRUCH: {target} existiert. Ergebnisse werden nicht überschrieben.")
    os.makedirs(out, exist_ok=True)
    df, sha = load(os.environ["BTC_FILE"], os.environ.get("SHA256"))
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    res = {"hypothese": "H-006 Stufe A", "commit": commit, "spezifikation": "forschung/hypothesen/H-006_spezifikation.md",
           "daten": {"datei_sha256": sha, "kerzen": len(df), "von": str(df.index[0].date()), "bis": str(df.index[-1].date())},
           "parameter": {"ziel": TARGET, "fenster": WINDOW, "hoechstanteil": CONFIG.BOT_MAX_EXPOSURE, "risiko": RISK,
                         "band": CONFIG.BOT_REBALANCE_BAND, "fest": FIX, "fest_band": FIX_BAND}, "huerden": []}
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

    des, start, V = run_variant(df)
    r = rets(V["equity"], start)
    q = float(V["exposure"].loc[start:].mean())
    bh = rets(constant_account(df, start, 1.0, band=1.0)[0], start)
    qe, q_tr = constant_account(df, start, q)
    fe, f_tr = constant_account(df, start, FIX, band=FIX_BAND)
    qb, fb = rets(qe, start), rets(fe, start)
    a_des = desired_exposures(df, TradingBot())
    A = run_bot(df, a_des)
    ra = rets(A["equity"], start)
    ein, aus = entries_exits(V["exposure"], start)
    res["beschreibung"] = {
        "start": str(start.date()),
        "h006": describe(r, {"orders": V["trades"], "einstiege": ein, "ausstiege": aus, "gebuehren": V["fees"],
                             "mittlere_quote": q, "min_quote": float(V["exposure"].loc[start:].min()),
                             "max_quote": float(V["exposure"].loc[start:].max()), "notbremse": str(V["kill_day"] or "nie"),
                             "endkapital": float(V["equity"].iloc[-1])}),
        "a_buy_and_hold": describe(bh, {"orders": 1}),
        "b_gleiche_quote": describe(qb, {"quote": q, "orders": q_tr}),
        "c_fest_23": describe(fb, {"quote": FIX, "orders": f_tr}),
        "d_strategie_a": describe(ra, {"orders": A["trades"]})}

    years = len(r) / 365
    if not gate("P2-1", years >= 3 and V["trades"] >= 30, f"{years:.1f} Jahre, {V['trades']} Orders (nötig ≥ 3 Jahre, ≥ 30)"):
        return finish("nicht ausreichend bewertbar – P2-1 nicht bestanden")

    x = r.to_numpy()
    pm = T.mean_test(x, block=BLOCK, n=N_BOOT, seed=1)
    pa = T.sharpe_diff_test(x, bh.to_numpy(), block=BLOCK, n=N_BOOT, seed=2)
    pb = T.sharpe_diff_test(x, qb.to_numpy(), block=BLOCK, n=N_BOOT, seed=3)
    pc = T.sharpe_diff_test(x, fb.to_numpy(), block=BLOCK, n=N_BOOT, seed=4)
    pd_ = T.sharpe_diff_test(x, ra.to_numpy(), block=BLOCK, n=N_BOOT, seed=5)
    adj = holm_strict([pm["p"], pa["p"], pb["p"], pc["p"]])
    res["vergleiche"] = {"mittelwert": pm, "a_buy_and_hold": pa, "b_gleiche_quote": pb, "c_fest_23": pc,
                         "d_strategie_a_nur_bericht": pd_,
                         "holm_streng": {"mittelwert": adj[0], "a": adj[1], "b": adj[2], "c": adj[3],
                                         "hinweis": f"Holm über {HOLM_M}, fehlende Stufe-B-Werte als p=1"}}
    if not gate("P2-2", adj[0] < 0.05, f"Mittel {pm['mittel']:+.5f}/Tag, p={pm['p']:.4f}, Holm {adj[0]:.4f}"):
        return finish("verworfen – P2-2 nicht bestanden")
    sr = T.sharpe(r)
    if not gate("P2-3", max(adj[1:]) < 0.05,
                f"Sharpe {sr:.3f}: vs (a) {T.sharpe(bh):.3f} p={pa['p']:.4f} Holm {adj[1]:.4f}; vs (b, {q:.2f}) "
                f"{T.sharpe(qb):.3f} p={pb['p']:.4f} Holm {adj[2]:.4f}; vs (c, 23 %) {T.sharpe(fb):.3f} p={pc['p']:.4f} "
                f"Holm {adj[3]:.4f}"):
        return finish("verworfen – P2-3 nicht bestanden")

    vals = des.loc[start:].to_numpy()
    rng = np.random.default_rng(0)
    rand = []
    for _ in range(N_RANDOM):
        d2 = des.copy()
        d2.loc[start:] = np.roll(vals, int(rng.integers(30, len(vals) - 30)))
        rand.append(T.sharpe(rets(run_bot(df, d2, CONFIG, RISK)["equity"], start)))
    p_rt = (sum(v >= sr for v in rand) + 1) / (N_RANDOM + 1)
    res["zufallstiming"] = {"n": N_RANDOM, "mittel": float(np.mean(rand)), "p": p_rt}
    if not gate("P2-4", p_rt < 0.05, f"Sharpe {sr:.3f}, Zufall im Mittel {np.mean(rand):.3f}, p={p_rt:.4f}"):
        return finish("verworfen – P2-4 nicht bestanden")

    rows, ok = [], True
    for label, mult, delay in (("Kosten x1,5", 1.5, 0), ("Kosten x2", 2.0, 0), ("1 Tag später", 1.0, 1)):
        cfg = dataclasses.replace(CONFIG, FEE_RATE=CONFIG.FEE_RATE * mult, SLIPPAGE_RATE=CONFIG.SLIPPAGE_RATE * mult)
        xs = rets(run_variant(df, cfg=cfg, delay=delay)[2]["equity"], start)
        b = rets(constant_account(df, start, 1.0, cfg, band=1.0)[0], start)
        c = rets(constant_account(df, start, FIX, cfg, band=FIX_BAND)[0], start)
        good = xs.mean() > 0 and T.sharpe(xs) >= T.sharpe(b) and T.sharpe(xs) >= T.sharpe(c)
        ok &= good
        rows.append({"test": label, "mittel": float(xs.mean()), "sharpe": T.sharpe(xs), "sharpe_a": T.sharpe(b),
                     "sharpe_c": T.sharpe(c), "ok": bool(good)})
    res["stress"] = rows
    if not gate("P2-5", ok, "; ".join(f"{z['test']}: {z['sharpe']:.3f} vs (a) {z['sharpe_a']:.3f}, (c) {z['sharpe_c']:.3f}"
                                         for z in rows)):
        return finish("verworfen – P2-5 nicht bestanden")

    rows, ok = [], True
    for era, (a, b) in ERAS.items():
        good = T.sharpe(r.loc[a:b]) >= T.sharpe(bh.loc[a:b]) - 0.5
        ok &= good
        rows.append({"phase": era, "sharpe": T.sharpe(r.loc[a:b]), "sharpe_a": T.sharpe(bh.loc[a:b]),
                     "max_dd": T.summary(r.loc[a:b])["max_dd"], "max_dd_a": T.summary(bh.loc[a:b])["max_dd"], "ok": bool(good)})
    res["phasen"] = rows
    if not gate("P2-6", ok, "; ".join(f"{z['phase']}: {z['sharpe']:.3f} vs (a) {z['sharpe_a']:.3f}" for z in rows)):
        return finish("verworfen – P2-6 nicht bestanden")

    srs = trial_sharpes(df, start)
    d = {n: S.dsr(x, n, srs) for n in TRIALS}
    res["dsr"] = {str(n): v for n, v in d.items()}
    if not gate("P2-7", min(v["dsr"] for v in d.values()) >= 0.95,
                "; ".join(f"{n} Versuche: DSR {v['dsr']:.3f}" for n, v in d.items())):
        return finish("verworfen – P2-7 nicht bestanden")

    rows, ok = [], True
    for label, tg, win in NACHBARN:
        _, _, N = run_variant(df, tg, win)
        xn = rets(N["equity"], start)
        qn = float(N["exposure"].loc[start:].mean())
        qx = rets(constant_account(df, start, qn)[0], start)
        ps = [T.mean_test(xn.to_numpy(), block=BLOCK, n=N_BOOT, seed=1)["p"]] + [
            T.sharpe_diff_test(xn.to_numpy(), y.to_numpy(), block=BLOCK, n=N_BOOT, seed=s)["p"]
            for s, y in ((2, bh), (3, qx), (4, fb))]
        good = max(ps) < 0.05
        ok &= good
        rows.append({"nachbar": label, "sharpe": T.sharpe(xn), "p": ps, "ok": bool(good)})
    res["nachbarn"] = rows
    if not gate("P2-8", ok, "; ".join(f"{z['nachbar']}: max p {max(z['p']):.3f}" for z in rows)):
        return finish("verworfen – P2-8 nicht bestanden")
    return finish("vorläufig – Stufe A bestanden; Stufe B braucht eigene Freigabe")


if __name__ == "__main__":
    sys.exit(main())
