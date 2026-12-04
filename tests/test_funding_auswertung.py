"""Teil F1: Auswertung nur mit künstlichen Funding-Werten und künstlichen Kursen."""

import numpy as np
import pandas as pd

from forschung.code import funding_auswertung as FA
from forschung.code import funding_berechnung as B
from forschung.code import h009_statistik as ST

BEGINN = "2026-12-05"


def tw_aus(F, beginn=BEGINN):
    idx = pd.date_range(beginn, periods=len(F), freq="D").strftime("%Y-%m-%d")
    return pd.DataFrame({"F": F, "n": [3] * len(F), "intervall": [8] * len(F),
                         "vollstaendig": [True] * len(F)}, index=idx)


def kurse_aus(r, beginn=BEGINN):
    idx = pd.date_range(beginn, periods=len(r) + 1, freq="D", tz="UTC")
    op = 50000 * np.cumprod(np.r_[1.0, 1 + np.asarray(r)])
    return pd.DataFrame({"open": op, "high": op, "low": op, "close": op, "volume": 1.0}, index=idx)


def episoden_F(n=900, laenge=60, abstand=200, hoch=0.0012, normal=0.0003):
    F = np.full(n, normal)
    for s in range(100, n - laenge, abstand):
        F[s:s + laenge] = hoch
    return F


def test_festwerte():
    assert (FA.MIN_ERHOEHT, FA.MIN_EPISODEN, FA.MIN_TAGE, FA.MIN_ABDECKUNG) == (60, 3, 300, 0.90)
    assert str(FA.ENDE.date()) == "2029-12-04" and ST.SEEDS["F1"] == 2026120510 and ST.BLOCK_F1 == 30


def test_paarung_zustand_vor_rendite():
    """Zustand_t nutzt F bis t−1; r_t = Eröffnung t → t+1. Ein Funding-Sprung an Tag d wirkt frühestens auf d+1."""
    F = np.full(120, 0.0003)
    F[60:] = 0.003
    df = FA.stichprobe(tw_aus(F), kurse_aus(np.full(120, 0.001)))
    d = pd.Timestamp(BEGINN) + pd.Timedelta(days=60)
    assert df.loc[d, "z"] == "normal"
    assert (df.loc[df.index > d + pd.Timedelta(days=20), "z"] == "erhoeht").all()
    assert df.index[0] == pd.Timestamp(BEGINN) + pd.Timedelta(days=30)          # erst ab dem 31. Beobachtungstag
    assert np.allclose(df["r"], 0.001)


def test_zu_wenig_erhoehte_tage_nicht_auswertbar():
    F = np.full(500, 0.0003)
    F[200:240] = 0.002
    e = FA.f1_auswerten(tw_aus(F), kurse_aus(np.zeros(500)), n=99)
    assert e["ergebnis"] == "nicht auswertbar" and "test" not in e


def test_abdeckung_unter_90_prozent_nicht_auswertbar():
    tw = tw_aus(episoden_F())
    tw.iloc[::5, tw.columns.get_loc("n")] = 0                    # 20 % der Tage ohne Abrechnung
    e = FA.f1_auswerten(tw, kurse_aus(np.zeros(900)), n=99)
    assert e["bedingungen"]["abdeckung"] < 0.9 and e["ergebnis"] == "nicht auswertbar"


def test_auswertung_mit_eingebautem_effekt_deterministisch():
    F = episoden_F()
    tw = tw_aus(F)
    z = B.zustand(B.signal(tw["F"]))
    rng = np.random.default_rng(1)
    r = rng.normal(0.001, 0.02, 900)
    erh = (z.reindex(pd.to_datetime(tw.index)) == "erhoeht").to_numpy()
    r[erh] -= 0.01
    e1 = FA.f1_auswerten(tw, kurse_aus(r), n=199)
    e2 = FA.f1_auswerten(tw, kurse_aus(r), n=199)
    assert e1 == e2
    assert e1["bedingungen"]["episoden"] >= 3 and e1["ergebnis"] == "Zusammenhang nachgewiesen"
    assert e1["test"]["wert"] < 0 and e1["test"]["seed"] == 2026120510 and e1["test"]["block"] == 30
    assert e1["nur_bericht"]["block60"]["block"] == 60


def test_ohne_effekt_meist_nicht_nachgewiesen():
    tw = tw_aus(episoden_F())
    r = np.random.default_rng(9).normal(0.0, 0.02, 900)
    e = FA.f1_auswerten(tw, kurse_aus(r), n=199)
    assert e["ergebnis"] in ("nicht nachgewiesen", "Zusammenhang nachgewiesen")
    assert e["entscheidung"]["bestanden"] == (e["test"]["p"] < 0.05)


def test_verschiebung_ohne_zufall():
    r = np.random.default_rng(2).normal(0, 0.01, 400)
    z = np.zeros(400, bool)
    z[50:120] = True
    a = FA.verschiebung(r, z, -0.001)
    assert a == FA.verschiebung(r, z, -0.001) and a["versaetze"] == 400 - 2 * 60 + 1
