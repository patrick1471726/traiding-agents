"""H-009: Auswertung des Vorwärtstests (V-1 bis V-6) und beschreibender 12-Monats-Zwischenstand.

Festlegung: forschung/hypothesen/H-009_vorwaertstest.md (Fassung 4). Vor der Freigabe geschrieben und nur mit
künstlichen Daten getestet (tests/test_h009_auswertung.py). Nach der Freigabe wird nichts mehr geändert.

Start der Endauswertung (frühestens 06.12.2029, aus einem Worktree des Freigabe-Commits):
    BTC_FILE=<csv> python -m forschung.code.h009_auswertung
Die Datei muss die Kerze 04.12.2029 enthalten, sonst Abbruch. Ein vorhandenes Ergebnis wird nicht überschrieben.
"""

import dataclasses
import hashlib
import json
import os
import subprocess
import sys

import numpy as np
import pandas as pd

from agents.brake_agents import combined_series
from config import CONFIG
from core.bot import TradingBot
from core.bot_backtest import desired_exposures
from forschung.code import h003_stufe_a as H
from forschung.code import h009_statistik as ST
from forschung.code import h009_zufall as Z
from forschung.code import tagesbewertung as T

START = pd.Timestamp("2026-12-05", tz="UTC")
ENDE = pd.Timestamp("2029-12-04", tz="UTC")          # letzte Kerze des Prüfzeitraums (einschließlich)
PFAD_ANFANG = pd.Timestamp("2026-12-04", tz="UTC")   # Kerze, deren Stufe auf den ersten Tag wirkt
TAGE = 1096
MAX_FEHLEND = 21                                     # ≤ 2 % von 1 096 Tagen (21,92)
MIN_ORDERS = 30
KALIBRIERUNG = "forschung/ergebnisse/H-009/v4_kalibrierung.json"
ZIEL = "forschung/ergebnisse/H-009/vorwaertstest.json"
STRESS = (("Kosten x1,5", 1.5, 0), ("Kosten x2", 2.0, 0), ("1 Tag später", 1.0, 1))
DSR_NUR_BERICHT = (2, 38)


# ---------------------------------------------------------------- Bausteine


def zuschnitt(df, start=START, ende=ENDE):
    """Kerzen bis einschließlich `ende`; mindestens eine Kerze vor `start` (Kontostand vor Beginn)."""
    df = df.loc[df.index <= ende]
    if not (df.index < start).any():
        raise ValueError("keine Kerze vor Beginn")
    return df


def bestandteile(df, cfg=CONFIG):
    """Trend-Anteil u, Schwankungsfaktor v und Bremse b je Kerze (Schluss der Kerze, nur rückwärts gerechnet)."""
    bot = TradingBot(cfg=cfg)
    return (bot.trend.exposure_series(df), bot.volatility.scale_series(df), combined_series(bot.brakes, df))


def ab_start(des, start=START):
    des = des.copy()
    des[des.index < start] = np.nan
    return des


def ziel_a(df, cfg=CONFIG, delay=0):
    """Zielanteil von Strategie A wie in H-003 (core.bot_backtest.desired_exposures), optional verzögert."""
    des = desired_exposures(df, TradingBot(cfg=cfg))
    return des.shift(delay) if delay else des


def ziel_aus_stufen(df, stufe_je_kerze, v, b):
    """Zielanteil an Zeile i = (Stufe der Kerze i−1)/8 × v[i−1] × b[i−1], gleiche Rechenreihenfolge wie für A."""
    k = pd.Series(stufe_je_kerze, index=df.index, dtype=float) / 8.0
    roh = (k * v) * b
    return roh.shift(1)


def stufen_aus_pfad(df, pfad, anfang=PFAD_ANFANG):
    """Pfad-Index = Kalendertage seit `anfang` (Kerze 04.12.2026 → Index 0). Vor `anfang`: NaN (wird verworfen).
    Fehlt eine Kerze, gilt für den Folgetag die Stufe der letzten vorhandenen Kerze, wie bei A."""
    off = np.asarray((df.index - anfang).days)
    out = np.full(len(df), np.nan)
    gut = (off >= 0) & (off < len(pfad))
    out[gut] = np.asarray(pfad)[off[gut]]
    return out


def konto(df, des, start=START, cfg=CONFIG):
    """Konto ab der letzten Kerze vor `start` (300 in bar), Ausführung wie H-003 (run_bot).
    Tagesrenditen R_t = E_t/E_{t−1} − 1 mit E zum Schluss der Kerze, t ab `start`."""
    i0 = int(np.searchsorted(df.index, start)) - 1
    d = df.iloc[i0:]
    res = H.run_bot(d, ab_start(des, start).iloc[i0:], cfg)
    eq = res["equity"]
    r = (eq / eq.shift(1) - 1).loc[eq.index >= start]
    return {"r": r, "orders": res["trades"], "kill": res["kill_day"], "anteil": res["exposure"].loc[eq.index >= start]}


def fester_anteil(df, quote, band, start=START, cfg=CONFIG):
    i0 = int(np.searchsorted(df.index, start)) - 1
    d = df.iloc[i0:]
    eq, orders = H.constant_account(d, d.index[1], quote, cfg, band=band)
    return {"r": (eq / eq.shift(1) - 1).loc[eq.index >= start], "orders": orders}


def kennzahlen(r):
    s = T.summary(r)
    return {"tage": int(len(r)), "nettorendite": float((1 + r).prod() - 1), "sharpe": T.sharpe(r),
            "max_rueckgang": s["max_dd"], "mittel": float(r.mean())}


def je_jahr(r):
    return {str(j): kennzahlen(x) for j, x in r.groupby(r.index.year) if len(x) > 1}


def zufallsstrategien(df, pfade, v, b, start=START, cfg=CONFIG):
    """Sharpe, Orderzahl und mittlerer Anteil je Zufallsstrategie (gleiches Konto, gleiche Kosten, gleiche Regeln)."""
    sh, orders, anteil = [], [], []
    for p in pfade:
        k = konto(df, ziel_aus_stufen(df, stufen_aus_pfad(df, p), v, b), start, cfg)
        sh.append(T.sharpe(k["r"]))
        orders.append(k["orders"])
        anteil.append(float(k["anteil"].mean()))
    return sh, orders, anteil


def lade_kalibrierung(pfad=KALIBRIERUNG):
    k = json.load(open(pfad))
    if k["seed"] != Z.SEED or k["simulationen"] != Z.SIMULATIONEN or k["pfadlaenge"] != TAGE:
        raise SystemExit("ABBRUCH: Kalibrierung passt nicht zur Festlegung")
    return k


# ---------------------------------------------------------------- Endauswertung


def auswerten(df, kal, start=START, ende=ENDE, n_zufall=Z.SIMULATIONEN, n_boot=ST.ZIEHUNGEN, cfg=CONFIG,
              dsr_bericht=True):
    """V-1 … V-6 in fester Reihenfolge, Abbruch bei der ersten nicht bestandenen Hürde.
    n_zufall und n_boot sind nur für Tests mit künstlichen Daten veränderbar; die Endauswertung nutzt die Festwerte."""
    alle = Z.pfade(kal["c"], kal["C"], TAGE, n=n_zufall)        # feste Eingaben zuerst prüfen
    pfad_sha = Z.pfad_hash(alle)
    if n_zufall == Z.SIMULATIONEN and pfad_sha != kal["pfade_sha256"]:
        raise SystemExit("ABBRUCH: Zufallspfade weichen von der festgelegten Prüfsumme ab")
    df = zuschnitt(df, start, ende)
    res = {"start": str(start.date()), "ende": str(ende.date()), "huerden": [], "bericht": {}}

    def huerde(name, ok, detail):
        res["huerden"].append({"huerde": name, "bestanden": bool(ok), **detail})
        return ok

    def fertig(status):
        res["status"] = status
        return res

    A = konto(df, ziel_a(df, cfg), start, cfg)
    r = A["r"]
    bh = fester_anteil(df, 1.0, 1.0, start, cfg)
    c = fester_anteil(df, T.FESTER_ANTEIL, T.FESTER_ANTEIL_BAND, start, cfg)
    res["bericht"].update({"A": dict(kennzahlen(r), orders=A["orders"], mittlerer_anteil=float(A["anteil"].mean()),
                                     notbremse=str(A["kill"]) if A["kill"] is not None else "nie"),
                           "a_buy_and_hold": kennzahlen(bh["r"]), "c_fest_23": kennzahlen(c["r"]),
                           "b_quote_0_230823_nur_bericht": kennzahlen(fester_anteil(df, 0.230823, 0.05, start, cfg)["r"]),
                           "je_jahr": {"A": je_jahr(r), "a": je_jahr(bh["r"]), "c": je_jahr(c["r"])}})
    u, v, b = bestandteile(df, cfg)
    d_ = konto(df, (u.shift(1)), start, cfg)
    res["bericht"]["d_trendfilter_nur_bericht"] = dict(kennzahlen(d_["r"]), orders=d_["orders"])

    vorhanden = int(((df.index >= start) & (df.index <= ende)).sum())
    fehlend = TAGE - vorhanden
    if not huerde("V-1", fehlend <= MAX_FEHLEND and A["orders"] >= MIN_ORDERS,
                  {"fehlende_tage": fehlend, "orders": A["orders"], "nötig": "≤ 21 fehlende Tage, ≥ 30 Orders"}):
        return fertig("nicht ausreichend bewertbar")

    if not (r.index.equals(bh["r"].index) and r.index.equals(c["r"].index)):
        raise SystemExit("ABBRUCH: Renditereihen nicht deckungsgleich")
    t2 = ST.mittelwert_test(r.to_numpy(), ST.SEEDS["V-2"], n_boot)
    t3a = ST.sharpe_diff_test(r.to_numpy(), bh["r"].to_numpy(), ST.SEEDS["V-3a"], n_boot)
    t3c = ST.sharpe_diff_test(r.to_numpy(), c["r"].to_numpy(), ST.SEEDS["V-3c"], n_boot)
    h = ST.holm_mit_grenzen([t2, t3a, t3c])
    if not huerde("V-2", h[0]["bestanden"], {"test": t2, "holm": h[0]}):
        return fertig("nicht bestätigt – V-2 nicht bestanden")
    if not huerde("V-3", h[1]["bestanden"] and h[2]["bestanden"],
                  {"gegen_a": {"test": t3a, "holm": h[1]}, "gegen_c": {"test": t3c, "holm": h[2]},
                   "grenznah": h[1]["grenznah"] or h[2]["grenznah"]}):
        return fertig("nicht bestätigt – V-3 nicht bestanden")

    sh, orders, anteil = zufallsstrategien(df, alle, v, b, start, cfg)
    t4 = ST.monte_carlo_p(T.sharpe(r), sh)
    e4 = ST.einzel_mit_grenze(t4)
    if not huerde("V-4", e4["bestanden"], {"test": t4, "entscheidung": e4, "pfade_sha256": pfad_sha,
                                            "zufall_sharpe_median": float(np.median(sh)),
                                            "zufall_sharpe_q95": float(np.quantile(sh, 0.95)),
                                            "zufall_orders_mittel": float(np.mean(orders)),
                                            "zufall_anteil_mittel": float(np.mean(anteil))}):
        return fertig("nicht bestätigt – V-4 nicht bestanden")

    zeilen, ok = [], True
    for name, mult, delay in STRESS:
        cfg2 = dataclasses.replace(cfg, FEE_RATE=cfg.FEE_RATE * mult, SLIPPAGE_RATE=cfg.SLIPPAGE_RATE * mult)
        x = konto(df, ziel_a(df, cfg2, delay), start, cfg2)["r"]
        y = fester_anteil(df, 1.0, 1.0, start, cfg2)["r"]
        gut = x.mean() > 0 and T.sharpe(x) >= T.sharpe(y)
        ok &= bool(gut)
        zeilen.append({"test": name, "mittel": float(x.mean()), "sharpe": T.sharpe(x), "sharpe_bh": T.sharpe(y),
                       "bestanden": bool(gut)})
    if not huerde("V-5", ok, {"zeilen": zeilen}):
        return fertig("nicht bestätigt – V-5 nicht bestanden")

    psr = ST.psr0(r.to_numpy())
    det = {"psr0": psr, "nötig": "≥ 0,95"}
    if dsr_bericht:
        srs = H.trial_sharpes(df, start)
        from core import significance as S
        det["nur_bericht_dsr"] = {str(n): S.dsr(r.to_numpy(), n, srs) for n in DSR_NUR_BERICHT}
    if not huerde("V-6", psr >= ST.PSR_SCHWELLE, det):
        return fertig("nicht bestätigt – V-6 nicht bestanden")
    return fertig("bestätigt auf neuen Daten")


# ---------------------------------------------------------------- 12-Monats-Zwischenstand (nur beschreibend)


def zwischenstand(df, bis, start=START, cfg=CONFIG):
    """Nur Abdeckung, Nettorendite, Sharpe und größter Rückgang von A, (a), (c). Keine Tests, keine Funding-Zustände."""
    df = zuschnitt(df, start, bis)
    A = konto(df, ziel_a(df, cfg), start, cfg)
    return {"bis": str(bis.date()), "kerzen": int((df.index >= start).sum()),
            "kalendertage": int((bis - start).days + 1), "A": kennzahlen(A["r"]),
            "a": kennzahlen(fester_anteil(df, 1.0, 1.0, start, cfg)["r"]),
            "c": kennzahlen(fester_anteil(df, T.FESTER_ANTEIL, T.FESTER_ANTEIL_BAND, start, cfg)["r"])}


def main():
    if os.path.exists(ZIEL):
        sys.exit(f"ABBRUCH: {ZIEL} existiert (kein Überschreiben)")
    pfad = os.environ["BTC_FILE"]
    roh = open(pfad, "rb").read()
    df = pd.read_csv(pfad, index_col=0, parse_dates=True)[["open", "high", "low", "close", "volume"]]
    if df.index.tz is None:
        df.index = df.index.tz_localize("UTC")
    if df.index.duplicated().any() or not df.index.is_monotonic_increasing:
        sys.exit("ABBRUCH: Index nicht eindeutig oder nicht sortiert")
    if df.index.max() < ENDE:
        sys.exit("ABBRUCH: Kerze 04.12.2029 fehlt (Prüfzeitraum nicht abgeschlossen)")
    res = auswerten(df, lade_kalibrierung())
    res["datei_sha256"] = hashlib.sha256(roh).hexdigest()
    res["code_commit"] = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    os.makedirs(os.path.dirname(ZIEL), exist_ok=True)
    json.dump(res, open(ZIEL, "w"), indent=1, ensure_ascii=False, default=str)
    print(json.dumps({"status": res["status"], "huerden": [(x["huerde"], x["bestanden"]) for x in res["huerden"]]},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
