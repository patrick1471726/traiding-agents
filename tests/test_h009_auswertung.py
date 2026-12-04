"""H-009 Auswertung: nur künstliche Kurse. Prüft Zuordnung, Gleichheit mit A, keinen Vorgriff, Hürdenreihenfolge."""

import json
import os

import numpy as np
import pandas as pd
import pytest

from forschung.code import h009_auswertung as AW
from forschung.code import h009_zufall as Z
from forschung.code import tagesbewertung as T

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def kurse(seed=1, von="2025-06-01", bis="2029-12-04", drift=0.0008, vol=0.03):
    idx = pd.date_range(von, bis, freq="D", tz="UTC")
    rng = np.random.default_rng(seed)
    r = rng.standard_t(4, len(idx)) * vol / np.sqrt(2) + drift
    close = 20000 * np.exp(np.cumsum(r))
    op = np.r_[close[0], close[:-1]]
    hi = np.maximum(op, close) * (1 + np.abs(rng.normal(0, 0.01, len(idx))))
    lo = np.minimum(op, close) * (1 - np.abs(rng.normal(0, 0.01, len(idx))))
    return pd.DataFrame({"open": op, "high": hi, "low": lo, "close": close, "volume": 1.0}, index=idx)


def regime(seed=0, up=0.008, down=-0.02, lu=150, ld=50, vol=0.015):
    """Künstliche Auf- und Abwärtsphasen (Trend-Strategie im Vorteil), nur für Codepfade."""
    idx = pd.date_range("2025-06-01", "2029-12-04", freq="D", tz="UTC")
    rng, mu = np.random.default_rng(seed), []
    while len(mu) < len(idx):
        mu += [up] * lu + [down] * ld
    c = 20000 * np.exp(np.cumsum(np.array(mu[:len(idx)]) + rng.normal(0, vol, len(idx))))
    o = np.r_[c[0], c[:-1]]
    return pd.DataFrame({"open": o, "high": np.maximum(o, c) * 1.005, "low": np.minimum(o, c) * 0.995, "close": c,
                         "volume": 1.0}, index=idx)


KAL = {"c": [1, 1, 1, 1, 1, 1, 1, 1, 1], "C": [[(20 if i == j else 1) for j in range(9)] for i in range(9)],
       "seed": Z.SEED, "simulationen": Z.SIMULATIONEN, "pfadlaenge": AW.TAGE, "pfade_sha256": "x"}


def test_festwerte():
    assert str(AW.START.date()) == "2026-12-05" and str(AW.ENDE.date()) == "2029-12-04"
    assert (AW.ENDE - AW.START).days + 1 == AW.TAGE == 1096
    assert AW.MAX_FEHLEND == 21 and AW.MAX_FEHLEND <= 0.02 * AW.TAGE < AW.MAX_FEHLEND + 1 and AW.MIN_ORDERS == 30
    assert T.FESTER_ANTEIL == 0.23 and T.FESTER_ANTEIL_BAND == 0.05
    assert str(AW.PFAD_ANFANG.date()) == "2026-12-04"


def test_zufallsstrategie_mit_a_eigenem_pfad_ergibt_a():
    """Ersetzt man den Zufallspfad durch die Stufen von A, entsteht exakt Strategie A: gleiche Regeln, gleiche Kosten."""
    df = AW.zuschnitt(kurse())
    u, v, b = AW.bestandteile(df)
    k_a = (u * 8).round().astype(int)
    pfad = k_a.loc[k_a.index >= AW.PFAD_ANFANG].tolist()[:AW.TAGE]
    a = AW.konto(df, AW.ziel_a(df))
    z = AW.konto(df, AW.ziel_aus_stufen(df, AW.stufen_aus_pfad(df, pfad), v, b))
    assert a["orders"] >= 1 and a["orders"] == z["orders"]
    pd.testing.assert_series_equal(a["r"], z["r"])


def test_konto_beginnt_in_bar_und_zaehlt_ab_start():
    df = AW.zuschnitt(kurse())
    a = AW.konto(df, AW.ziel_a(df))
    assert a["r"].index[0] == AW.START and a["r"].index[-1] == AW.ENDE and len(a["r"]) == AW.TAGE
    des = AW.ab_start(AW.ziel_a(df))
    assert des[des.index < AW.START].isna().all()


def test_kein_vorgriff():
    """Änderungen der Kurse ab Tag X ändern keine Rendite vor Tag X (A, Zufallsstrategie, Benchmarks)."""
    df1 = AW.zuschnitt(kurse())
    df2 = df1.copy()
    x = pd.Timestamp("2027-06-01", tz="UTC")
    df2.loc[df2.index >= x, ["open", "high", "low", "close"]] *= 1.7
    p = Z.pfade(KAL["c"], KAL["C"], AW.TAGE, n=1)[0]
    for f in (lambda d: AW.konto(d, AW.ziel_a(d))["r"],
              lambda d: AW.konto(d, AW.ziel_aus_stufen(d, AW.stufen_aus_pfad(d, p), *AW.bestandteile(d)[1:]))["r"],
              lambda d: AW.fester_anteil(d, 0.23, 0.05)["r"]):
        r1, r2 = f(df1), f(df2)
        vor = r1.index < x
        pd.testing.assert_series_equal(r1[vor], r2[vor])


def test_stufen_aus_pfad_kalenderbezug_und_luecke():
    df = AW.zuschnitt(kurse()).drop(pd.Timestamp("2026-12-10", tz="UTC"))
    s = pd.Series(AW.stufen_aus_pfad(df, list(range(9)) * 200), index=df.index)
    assert s[pd.Timestamp("2026-12-04", tz="UTC")] == 0 and s[pd.Timestamp("2026-12-11", tz="UTC")] == 7
    assert np.isnan(s[pd.Timestamp("2026-12-03", tz="UTC")])


def test_auswertung_laeuft_deterministisch_und_in_reihenfolge():
    df = kurse(seed=3, drift=0.002)
    e1 = AW.auswerten(df, KAL, n_zufall=19, n_boot=99, dsr_bericht=False)
    e2 = AW.auswerten(df, KAL, n_zufall=19, n_boot=99, dsr_bericht=False)
    assert json.dumps(e1, default=str) == json.dumps(e2, default=str)
    namen = [h["huerde"] for h in e1["huerden"]]
    assert namen == ["V-1", "V-2", "V-3", "V-4", "V-5", "V-6"][:len(namen)]
    assert all(h["bestanden"] for h in e1["huerden"][:-1])
    if not e1["huerden"][-1]["bestanden"]:
        assert e1["status"].startswith("nicht")
    assert "d_trendfilter_nur_bericht" in e1["bericht"] and "b_quote_0_230823_nur_bericht" in e1["bericht"]


def test_v1_zu_viele_fehlende_tage():
    df = kurse()
    weg = pd.date_range("2027-03-01", periods=22, freq="2D", tz="UTC")
    e = AW.auswerten(df.drop(weg), KAL, n_zufall=5, n_boot=19, dsr_bericht=False)
    assert e["status"] == "nicht ausreichend bewertbar" and e["huerden"][0]["fehlende_tage"] == 22


def test_pfad_pruefsumme_wird_verlangt(monkeypatch):
    """Bei der festgelegten Simulationszahl bricht die Auswertung ab, wenn die Pfade nicht zur Prüfsumme passen."""
    monkeypatch.setattr(Z, "SIMULATIONEN", 3)
    with pytest.raises(SystemExit, match="Prüfsumme"):
        AW.auswerten(kurse(), KAL, n_zufall=3, n_boot=19, dsr_bericht=False)


def test_kalibrierung_vor_freigabe_festgeschrieben():
    k = AW.lade_kalibrierung(os.path.join(WURZEL, AW.KALIBRIERUNG))
    assert k["eingabe_sha256"].startswith("74eff91f") and k["von"] == "2012-04-24" and k["bis"] == "2026-12-03"
    assert sum(k["c"]) == k["kerzen"] == 5337 and sum(map(sum, k["C"])) == k["uebergaenge"] == 5336
    assert Z.pfad_hash(Z.pfade(k["c"], k["C"], AW.TAGE)) == k["pfade_sha256"]


def test_main_verweigert_unvollstaendige_daten(tmp_path, monkeypatch):
    f = tmp_path / "k.csv"
    kurse(bis="2028-01-01").to_csv(f)
    monkeypatch.setenv("BTC_FILE", str(f))
    monkeypatch.setattr(AW, "ZIEL", str(tmp_path / "out.json"))
    with pytest.raises(SystemExit, match="04.12.2029"):
        AW.main()


def test_zwischenstand_ohne_tests():
    df = kurse(bis="2027-12-04")
    z = AW.zwischenstand(df, pd.Timestamp("2027-12-04", tz="UTC"))
    assert set(z) == {"bis", "kerzen", "kalendertage", "A", "a", "c"}
    assert all(set(z[k]) == {"tage", "nettorendite", "sharpe", "max_rueckgang", "mittel"} for k in ("A", "a", "c"))
    assert "funding" not in json.dumps(z).lower()


def test_alle_huerden_in_reihenfolge_erreichbar(monkeypatch):
    """V-2/V-3 werden hier künstlich als bestanden gesetzt, damit V-4 bis V-6 auf künstlichen Kursen durchlaufen."""
    from forschung.code import h009_statistik as ST
    fest = {"wert": 1.0, "treffer": 0, "ziehungen": 99, "p": 0.01, "seed": 0, "block": 20}
    monkeypatch.setattr(ST, "mittelwert_test", lambda *a, **k: dict(fest))
    monkeypatch.setattr(ST, "sharpe_diff_test", lambda *a, **k: dict(fest))
    monkeypatch.setattr(ST, "monte_carlo_p", lambda *a, **k: {"treffer": 0, "ziehungen": 19, "p": 0.05 / 2})
    e = AW.auswerten(regime(0), KAL, n_zufall=19, n_boot=99, dsr_bericht=True)
    assert [h["huerde"] for h in e["huerden"]] == ["V-1", "V-2", "V-3", "V-4", "V-5", "V-6"]
    assert [z["test"] for z in e["huerden"][4]["zeilen"]] == ["Kosten x1,5", "Kosten x2", "1 Tag später"]
    v6 = e["huerden"][5]
    assert v6["bestanden"] == (v6["psr0"] >= 0.95) and set(v6["nur_bericht_dsr"]) == {"2", "38"}
    assert e["status"] in ("bestätigt auf neuen Daten", "nicht bestätigt – V-6 nicht bestanden")
    assert e["huerden"][3]["zufall_orders_mittel"] > 0
