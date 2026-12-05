"""H-011 Entwicklungsstudie (Fassung 2, eingefroren): 8 Trendsignale als eigene Positionen mit Stopp, Ziel, Risiko je
Trade und Hebel ≤ 3 auf verbrauchten BTC-Tagesdaten. Ergebnis höchstens „Kandidat“, nie „bestätigt“.

Aufruf (einmal): BTC_FILE=<pfad zu btcusd_1d.csv> python -m forschung.code.h011_risikoschicht
"""

from __future__ import annotations

import hashlib
import itertools
import json
import math
import os

import numpy as np
import pandas as pd

from core import research as RS
from core import significance as SIG
from forschung.code import h009_auswertung as AW
from forschung.sim import risiko as R
from forschung.sim import walkforward_suche as W
from forschung.sim.multipos import Kosten, Limits, Order, Schliessen, Simulator

SHA = "74eff91f10ae8fcf7e1ff3a2bd5cf8c55986b5dee4163ddb2a42f1736d321209"
VORLAUF = 250
STOPPS = (0.04, 0.08, 0.12)
ZIELE = (None, 2.0, 3.0)
RISIKEN = (0.005, 0.01, 0.02)
HEBEL = (1.0, 2.0, 3.0)
FUNDING_TAG = 0.0003
VERSUCHE = 37 + 81
MAX_DD = 0.30
SEED_RUIN = 2026120601
ZIEL = os.path.join(os.path.dirname(__file__), "..", "ergebnisse", "H-011", "ergebnis.json")

MITGLIEDER = (
    ("SMA50", lambda d: RS.sma_trend(d, 50)), ("SMA100", lambda d: RS.sma_trend(d, 100)),
    ("SMA150", lambda d: RS.sma_trend(d, 150)), ("SMA200", lambda d: RS.sma_trend(d, 200)),
    ("EMA20/100", lambda d: RS.ema_cross(d, 20, 100)), ("EMA50/200", lambda d: RS.ema_cross(d, 50, 200)),
    ("Donchian50/25", lambda d: RS.donchian(d, 50, 25)), ("Donchian100/50", lambda d: RS.donchian(d, 100, 50)),
)


def varianten():
    return [dict(stop=s, ziel=z, risiko=r, hebel=h) for s, z, r, h in itertools.product(STOPPS, ZIELE, RISIKEN, HEBEL)]


def name(v):
    tp = "-" if v["ziel"] is None else format(v["ziel"], "g") + "R"
    return f"SL{v['stop']:.0%}/TP{tp}/r{v['risiko']:.1%}/L{v['hebel']:g}"


def lade(pfad):
    roh = open(pfad, "rb").read()
    if hashlib.sha256(roh).hexdigest() != SHA:
        raise SystemExit("Prüfsumme der BTC-Datei stimmt nicht")
    df = pd.read_csv(pfad, index_col=0, parse_dates=True)
    df.index = pd.to_datetime(df.index, utc=True)
    return df[["open", "high", "low", "close"]].astype(float)


def signale(df):
    return pd.DataFrame({n: f(df).astype(bool).to_numpy() for n, f in MITGLIEDER}, index=df.index)


def strategie(zust: np.ndarray, namen, v, start):
    def s(k):
        t = k["t"]
        if t < start - 1 or t < 1:
            return []
        offen = {p.gruppe: p.id for p in k["positionen"]}
        out = []
        for j, m in enumerate(namen):
            vor, jetzt = zust[t - 1, j], zust[t, j]
            if jetzt and not vor:
                out.append(Order(f"{m}-{t}", 1, v["risiko"], v["stop"],
                                 ziel=None if v["ziel"] is None else v["stop"] * v["ziel"], hebel=v["hebel"], gruppe=m))
            elif vor and not jetzt and m in offen:
                out.append(Schliessen(offen[m]))
        return out
    return s


def limits(v):
    return Limits(max_positionen=8, max_risiko_trade=v["risiko"], max_risiko_offen=8 * v["risiko"] + 1e-12,
                  max_brutto_hebel=3.0, max_hebel_position=3.0, kill_drawdown=0.30, tagesverlust=0.05)


def lauf(df, sig, v, start=VORLAUF):
    funding = pd.Series(FUNDING_TAG if v["hebel"] > 1 else 0.0, index=df.index)
    e = Simulator(300.0, Kosten(), limits(v)).lauf(df, strategie(sig.to_numpy(), list(sig.columns), v, start), funding)
    konto = e.konto.iloc[start - 1:]
    r = (konto / konto.shift(1) - 1).iloc[1:]
    k = R.kennzahlen(konto, e.trades)
    mehr = sum(t["grund"] == "STOPP_MEHRDEUTIG" for t in e.trades)
    kill = [x for x in e.ereignisse if x["ereignis"] == "NOTABSCHALTUNG"]
    k.update({"mehrdeutig": mehr / len(e.trades) if e.trades else 0.0,
              "liquidationen": sum(t["grund"] == "LIQUIDATION" for t in e.trades),
              "risiko_offen_mittel": float(e.risiko_offen.iloc[start:].mean()),
              "risiko_offen_max": float(e.risiko_offen.iloc[start:].max()),
              "brutto_exposure_mittel": float(e.netto_exposure.iloc[start:].abs().mean()),
              "ablehnungen": len(e.ablehnungen), "gebuehren": e.gebuehren, "funding": e.funding,
              "notabschaltung": str(df.index[kill[0]["kerze"]].date()) if kill else None,
              "gruende": pd.Series([t["grund"] for t in e.trades]).value_counts().to_dict() if e.trades else {}})
    return r, k


def log_wachstum(r):
    x = np.log1p(np.asarray(r, float))
    return float(x.mean() * 365)


def max_dd(r):
    w = np.cumprod(1 + np.asarray(r, float))
    return float(1 - (w / np.maximum.accumulate(w)).min()) if len(w) else 0.0


def guete(x):
    return float(np.mean(np.log1p(x))) if max_dd(x) <= MAX_DD else -np.inf


def benchmarks(df, start):
    fa = AW.fester_anteil(df, 0.23, 0.05, start=df.index[start])["r"]
    c = df["close"].iloc[start:]
    bh = c / c.shift(1) - 1
    bh.iloc[0] = c.iloc[0] / df["open"].iloc[start] * (1 - 0.003) - 1
    return fa, bh


def auswerten(df, start=VORLAUF):
    sig = signale(df)
    vs = varianten()
    reihen, tab = [], []
    for v in vs:
        r, k = lauf(df, sig, v, start)
        reihen.append(r)
        tab.append({"variante": name(v), **v, **k, "log_wachstum": log_wachstum(r), "max_dd_r": max_dd(r),
                    "bewertbar": k["mehrdeutig"] < 0.05})
    fa, bh = benchmarks(df, start)
    idx = reihen[0].index
    fa = fa.reindex(idx).fillna(0.0)
    bh = bh.reindex(idx).fillna(0.0)
    zul = [i for i, z in enumerate(tab) if z["bewertbar"] and z["max_dd_r"] <= MAX_DD]
    beste = max(zul, key=lambda i: tab[i]["log_wachstum"]) if zul else None
    lg_fa = log_wachstum(fa)
    out = {"daten_sha256": SHA, "von": str(idx[0].date()), "bis": str(idx[-1].date()), "tage": len(idx),
           "benchmarks": {"fest_23": {"log_wachstum": lg_fa, "max_dd": max_dd(fa), "sharpe": SIG.sharpe(fa) * math.sqrt(365)},
                          "buy_and_hold": {"log_wachstum": log_wachstum(bh), "max_dd": max_dd(bh),
                                           "sharpe": SIG.sharpe(bh) * math.sqrt(365)},
                          "strategie_a_referenz_h003": {"sharpe": 1.55, "max_dd": 0.221, "cagr": 0.310}},
           "varianten": tab, "zulaessig": len(zul)}
    for z, r in zip(tab, reihen):
        z["sharpe"] = SIG.sharpe(r) * math.sqrt(365)
    wf = W.suche(pd.DataFrame(index=idx), list(range(len(vs))), lambda _d, i: reihen[i], train=1461, test=365,
                 embargo=200, guete=guete)
    oos = wf["oos"]
    out["walk_forward"] = {"folds": wf["folds"], "gewaehlt": [tab[i]["variante"] for i in wf["wahl"]],
                           "oos_log_wachstum": log_wachstum(oos), "oos_max_dd": max_dd(oos),
                           "fest_23_gleiche_tage_log_wachstum": log_wachstum(fa.reindex(oos.index)),
                           "oos_von": str(oos.index[0].date()), "oos_bis": str(oos.index[-1].date())}
    urteil = {"beste": None, "bedingungen": {}, "urteil": "kein Kandidat"}
    if beste is not None:
        rb = reihen[beste]
        b = tab[beste]
        d = SIG.dsr(rb.to_numpy(), VERSUCHE, [SIG.sharpe(r) for r in reihen])
        nachbarn = []
        for j, z in enumerate(tab):
            schritte = sum(z[k] != b[k] for k in ("stop", "ziel", "risiko", "hebel"))
            if schritte == 1:
                gitter = {"stop": STOPPS, "ziel": ZIELE, "risiko": RISIKEN, "hebel": HEBEL}
                k = next(k for k in gitter if z[k] != b[k])
                if abs(gitter[k].index(z[k]) - gitter[k].index(b[k])) == 1:
                    nachbarn.append({"variante": z["variante"], "log_wachstum": z["log_wachstum"],
                                     "ueber_fest_23": z["log_wachstum"] > lg_fa})
        bed = {"beste_ueber_fest_23": b["log_wachstum"] > lg_fa,
               "walk_forward_ueber_fest_23": out["walk_forward"]["oos_log_wachstum"]
               > out["walk_forward"]["fest_23_gleiche_tage_log_wachstum"],
               "dsr_mind_0_95": d["dsr"] >= 0.95,
               "alle_nachbarn_ueber_fest_23": all(n["ueber_fest_23"] for n in nachbarn) and len(nachbarn) > 0}
        urteil = {"beste": b["variante"], "dsr": d, "nachbarn": nachbarn, "bedingungen": bed,
                  "var_cvar_99_historisch": R.var_cvar(rb, 0.99, "historisch"),
                  "var_99_cornish_fisher": R.var_cvar(rb, 0.99, "cornish_fisher")["var"],
                  "ruin_50_3_jahre": R.ruin_wahrscheinlichkeit(rb, 1.0, 0.5, 1095, 2000, 20, SEED_RUIN),
                  "ruin_50_3_jahre_fest_23": R.ruin_wahrscheinlichkeit(fa, 1.0, 0.5, 1095, 2000, 20, SEED_RUIN),
                  "kelly_vorsichtig_differenz_zu_fest_23": R.kelly_vorsichtig((rb - fa).to_numpy()),
                  "urteil": "Kandidat (nicht bestätigt)" if all(bed.values()) else "kein Kandidat"}
    out["urteil"] = urteil
    return out


def main():
    pfad = os.environ.get("BTC_FILE")
    if not pfad:
        raise SystemExit("BTC_FILE fehlt")
    out = auswerten(lade(pfad))
    os.makedirs(os.path.dirname(ZIEL), exist_ok=True)
    with open(ZIEL, "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False, default=str)
    print(json.dumps({k: out[k] for k in ("von", "bis", "benchmarks", "walk_forward", "zulaessig")}, indent=1,
                     ensure_ascii=False, default=str))
    print(json.dumps(out["urteil"], indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
