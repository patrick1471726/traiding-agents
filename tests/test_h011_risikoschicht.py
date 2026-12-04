"""H-011: nur künstliche Kurse. Prüft Festwerte, Einstieg nur bei Signalwechsel, Schließen bei Rückwechsel,
keinen Vorgriff und deterministischen Ablauf der ganzen Auswertung."""

import json

import numpy as np
import pandas as pd
import pytest

from forschung.code import h011_risikoschicht as H


def kurse(n=2400, seed=0):
    rng, mu = np.random.default_rng(seed), []
    while len(mu) < n:
        mu += [0.004] * 150 + [-0.006] * 60
    c = 20000 * np.exp(np.cumsum(np.array(mu[:n]) + rng.normal(0, 0.025, n)))
    o = np.r_[c[0], c[:-1]]
    idx = pd.date_range("2030-01-01", periods=n, freq="D", tz="UTC")
    return pd.DataFrame({"open": o, "high": np.maximum(o, c) * 1.01, "low": np.minimum(o, c) * 0.99, "close": c},
                        index=idx)


def test_festwerte():
    assert len(H.varianten()) == 81 and H.VERSUCHE == 118 and H.VORLAUF == 250
    assert max(H.HEBEL) <= 3 and min(H.STOPPS) >= 0.04 and len(H.MITGLIEDER) == 8


def test_pruefsumme_wird_verlangt(tmp_path):
    f = tmp_path / "x.csv"
    kurse(300).to_csv(f)
    with pytest.raises(SystemExit, match="Prüfsumme"):
        H.lade(str(f))


def test_einstieg_nur_bei_wechsel_und_schliessen_bei_rueckwechsel():
    z = np.zeros((6, 8), bool)
    z[2:, 0] = True
    z[4:, 0] = False
    z[:, 1] = True                     # von Anfang an 1, nie ein Wechsel: kein Einstieg
    s = H.strategie(z, [m for m, _ in H.MITGLIEDER], H.varianten()[0], start=2)
    assert s({"t": 1, "positionen": []}) == []
    o = s({"t": 2, "positionen": []})
    assert [x.id for x in o] == ["SMA50-2"]
    from forschung.sim.multipos import Position, Schliessen
    p = Position("SMA50-2", 1, 1, 100, 100, 95, None, None, None, 3, "SMA50")
    assert s({"t": 4, "positionen": [p]}) == [Schliessen("SMA50-2")]


def test_kein_vorgriff():
    df1 = kurse(900)
    df2 = df1.copy()
    df2.iloc[600:] *= 1.6
    v = H.varianten()[40]
    r1, _ = H.lauf(df1, H.signale(df1), v)
    r2, _ = H.lauf(df2, H.signale(df2), v)
    pd.testing.assert_series_equal(r1.iloc[:340], r2.iloc[:340])


def test_auswertung_deterministisch():
    df = kurse()
    e1 = H.auswerten(df)
    e2 = H.auswerten(df)
    assert json.dumps(e1, default=str) == json.dumps(e2, default=str)
    assert len(e1["varianten"]) == 81 and e1["walk_forward"]["folds"] >= 1
    assert e1["urteil"]["urteil"] in ("kein Kandidat", "Kandidat (nicht bestätigt)")
    assert all(0 <= z["mehrdeutig"] <= 1 for z in e1["varianten"])
