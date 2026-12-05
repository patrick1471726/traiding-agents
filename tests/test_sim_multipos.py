"""Multi-Positions-Simulator: nur künstliche Kurse. Prüft Größe aus Risiko, pessimistische Kerzenlogik, Liquidation,
Limits, Notabschaltung, Duplikat- und Ausfallschutz, Funding und fehlenden Vorgriff."""

import numpy as np
import pandas as pd
import pytest

from forschung.sim import risiko as R
from forschung.sim.multipos import Kosten, Limits, Order, Schliessen, Simulator

OHNE = Kosten(gebuehr=0.0, slippage=0.0, wartungsmarge=0.005)


def kerzen(zeilen, freq="D", start="2030-01-01"):
    idx = pd.date_range(start, periods=len(zeilen), freq=freq, tz="UTC")
    return pd.DataFrame(zeilen, columns=["open", "high", "low", "close"], index=idx, dtype=float)


def flach(n, p=100.0):
    return [(p, p, p, p)] * n


def einmal(*orders, bei=0):
    def s(k):
        return list(orders) if k["t"] == bei else []
    return s


def test_stopp_verlust_entspricht_risiko():
    df = kerzen(flach(2) + [(100, 100, 90, 92)] + flach(2, 92))
    for kosten in (OHNE, Kosten()):
        e = Simulator(300, kosten).lauf(df, einmal(Order("a", 1, 0.01, 0.05)))
        t = e.trades[0]
        assert t["grund"] == "STOPP"
        assert t["ergebnis"] == pytest.approx(-3.0, rel=1e-9)        # 1 % von 300, inklusive Kosten
        assert t["R"] == pytest.approx(-1.0) and t["risiko_betrag"] == pytest.approx(3.0)
        assert e.konto.iloc[-1] == pytest.approx(297.0)


def test_stopp_und_ziel_in_einer_kerze_stopp_zaehlt():
    df = kerzen(flach(2) + [(100, 120, 90, 110)] + flach(1, 110))
    e = Simulator(300, OHNE).lauf(df, einmal(Order("a", 1, 0.01, 0.05, ziel=0.1)))
    assert e.trades[0]["grund"] == "STOPP_MEHRDEUTIG"


def test_ziel_erreicht():
    df = kerzen(flach(2) + [(100, 112, 99, 111)] + flach(1, 111))
    e = Simulator(300, OHNE).lauf(df, einmal(Order("a", 1, 0.01, 0.05, ziel=0.1)))
    assert e.trades[0]["grund"] == "ZIEL" and e.trades[0]["ergebnis"] == pytest.approx(6.0)


def test_kursluecke_ueber_stopp_ausfuehrung_zur_eroeffnung():
    df = kerzen(flach(2) + [(85, 86, 84, 85)] + flach(1, 85))
    e = Simulator(300, OHNE).lauf(df, einmal(Order("a", 1, 0.01, 0.05)))
    assert e.trades[0]["grund"] == "STOPP_LUECKE" and e.trades[0]["ergebnis"] == pytest.approx(-9.0)


def test_luecke_durch_liquidation_verliert_ganze_margin():
    df = kerzen(flach(2) + [(80, 80, 80, 80)] + flach(1, 80))
    e = Simulator(300, OHNE, Limits(max_brutto_hebel=10)).lauf(df, einmal(Order("a", 1, 0.02, 0.05, hebel=10)))
    t = e.trades[0]
    menge = 0.02 * 300 / 5.0
    assert t["grund"] == "LIQUIDATION" and t["ergebnis"] == pytest.approx(-menge * 100 / 10)


def test_stopp_jenseits_liquidation_abgelehnt_und_hebelgrenze():
    df = kerzen(flach(4))
    e = Simulator(300, OHNE, Limits(max_brutto_hebel=10)).lauf(
        df, einmal(Order("a", 1, 0.01, 0.12, hebel=10), Order("b", 1, 0.01, 0.05, hebel=50)))
    gruende = {a["id"]: a["grund"] for a in e.ablehnungen}
    assert gruende == {"a": "STOPP_JENSEITS_LIQUIDATION", "b": "HEBEL_UEBER_LIMIT"}
    assert R.liquidationsabstand(10) < 0.12


def test_liquidationskurs_passt_zur_formel():
    df = kerzen(flach(3))
    sim = Simulator(300, OHNE, Limits(max_brutto_hebel=10))
    sim.lauf(df, einmal(Order("a", 1, 0.01, 0.05, hebel=5)))
    p = sim.pos[0]
    assert 1 - p.liquidation(0.005) / p.einstieg == pytest.approx(R.liquidationsabstand(5))


def test_risiko_unabhaengig_vom_hebel():
    df = kerzen(flach(3))
    s1, s5 = Simulator(300, OHNE), Simulator(300, OHNE)
    s1.lauf(df, einmal(Order("a", 1, 0.01, 0.05, hebel=1)))
    s5.lauf(df, einmal(Order("a", 1, 0.01, 0.05, hebel=5)))
    assert s1.pos[0].menge == pytest.approx(s5.pos[0].menge)
    assert s1.pos[0].margin == pytest.approx(5 * s5.pos[0].margin)


def test_duplikat_und_schnittstellenausfall():
    df = kerzen(flach(5))
    zweimal = lambda k: [Order("x", 1, 0.01, 0.05)] if k["t"] in (0, 1) else []
    e = Simulator(300, OHNE).lauf(df, zweimal)
    assert len(e.trades) == 0 and [a["grund"] for a in e.ablehnungen] == ["DUPLIKAT"]
    sim = Simulator(300, OHNE, ausfall=lambda t, o: t == 1)
    e = sim.lauf(df, einmal(Order("y", 1, 0.01, 0.05)))
    assert [a["grund"] for a in e.ablehnungen] == ["SCHNITTSTELLE_AUSGEFALLEN"] and not sim.pos


def test_parallele_long_und_short_positionen():
    df = kerzen(flach(2) + [(100, 104, 96, 100)] + flach(2))
    sim = Simulator(300, OHNE)
    e = sim.lauf(df, einmal(Order("l", 1, 0.01, 0.05, gruppe="trend"), Order("s", -1, 0.01, 0.05, gruppe="umkehr")))
    assert len(sim.pos) == 2 and e.netto_exposure.iloc[-1] == pytest.approx(0.0)
    assert e.risiko_offen.iloc[-1] == pytest.approx(0.02, rel=1e-6)


def test_limits_anzahl_und_offenes_risiko():
    df = kerzen(flach(3))
    orders = [Order(f"o{i}", 1, 0.02, 0.05, hebel=5) for i in range(5)]
    e = Simulator(300, OHNE, Limits(max_positionen=4, max_risiko_offen=0.06, max_brutto_hebel=10)).lauf(
        df, einmal(*orders))
    assert [a["grund"] for a in e.ablehnungen] == ["OFFENES_RISIKO_UEBER_LIMIT"] * 2
    e = Simulator(300, OHNE, Limits(max_positionen=2, max_risiko_offen=1, max_brutto_hebel=10)).lauf(
        df, einmal(*orders))
    assert [a["grund"] for a in e.ablehnungen] == ["ZU_VIELE_POSITIONEN"] * 3


def test_brutto_hebel_limit():
    df = kerzen(flach(3))
    e = Simulator(300, OHNE, Limits(max_brutto_hebel=1.0)).lauf(df, einmal(Order("a", 1, 0.02, 0.01)))
    assert e.ablehnungen[0]["grund"] == "BRUTTO_HEBEL_UEBER_LIMIT"


def test_notabschaltung_schliesst_alles_und_sperrt():
    zeilen = flach(2) + [(100, 100, 70, 70)] + flach(5, 70)
    df = kerzen(zeilen)
    lim = Limits(kill_drawdown=0.01, max_risiko_trade=0.02)
    immer = lambda k: [Order(f"o{k['t']}", 1, 0.02, 0.5)]
    e = Simulator(300, OHNE, lim).lauf(df, immer)
    assert any(x["ereignis"] == "NOTABSCHALTUNG" for x in e.ereignisse)
    assert e.offen_am_ende == 0 and all(t["bis"] <= 2 for t in e.trades)
    assert e.konto.iloc[3:].nunique() == 1


def test_tagesverlust_sperrt_bis_folgetag():
    zeilen = flach(2, 100) + [(100, 100, 98, 98)] + flach(25, 98)
    df = kerzen(zeilen, freq="h", start="2030-01-01 20:00")
    lim = Limits(tagesverlust=0.01, max_brutto_hebel=10, max_risiko_offen=1, max_positionen=50, kill_drawdown=0.9)
    immer = lambda k: [Order(f"o{k['t']}", 1, 0.02, 0.05, hebel=10)]
    e = Simulator(300, OHNE, lim).lauf(df, immer)
    sperren = [a for a in e.ablehnungen if a["grund"] == "TAGESVERLUST_SPERRE"]
    assert e.ereignisse[0]["ereignis"] == "TAGESVERLUST_SPERRE"
    assert sperren and all(df.index[a["kerze"]].day == 1 for a in sperren)


def test_trailing_stopp_rueckt_nach_und_gilt_ab_folgekerze():
    zeilen = flach(2) + [(100, 120, 100, 119), (119, 119, 108, 110)] + flach(1, 110)
    e = Simulator(300, OHNE).lauf(kerzen(zeilen), einmal(Order("a", 1, 0.01, 0.05, trailing=0.05)))
    t = e.trades[0]
    assert t["grund"] == "STOPP" and t["bis"] == 3 and t["ausstieg"] == pytest.approx(114.0)


def test_zeitausstieg():
    df = kerzen(flach(10))
    e = Simulator(300, OHNE).lauf(df, einmal(Order("a", 1, 0.01, 0.05, max_kerzen=3)))
    assert e.trades[0]["grund"] == "ZEIT" and e.trades[0]["von"] == 1 and e.trades[0]["bis"] == 3


def test_funding_long_zahlt_short_erhaelt():
    df = kerzen(flach(5))
    f = pd.Series(0.001, index=df.index)
    s_l, s_s = Simulator(300, OHNE), Simulator(300, OHNE)
    e_l = s_l.lauf(df, einmal(Order("a", 1, 0.01, 0.05)), funding=f)
    e_s = s_s.lauf(df, einmal(Order("a", -1, 0.01, 0.05)), funding=f)
    nominal = 0.01 * 300 / 5.0 * 100
    assert e_l.funding == pytest.approx(-4 * nominal * 0.001) and e_s.funding == pytest.approx(4 * nominal * 0.001)
    assert e_l.konto.iloc[-1] == pytest.approx(300 + e_l.funding)


def test_kosten_ohne_kursbewegung():
    df = kerzen(flach(5))
    k = Kosten()
    e = Simulator(300, k).lauf(df, einmal(Order("a", 1, 0.01, 0.05, max_kerzen=2)))
    t = e.trades[0]
    assert t["ergebnis"] < 0 and t["gebuehren"] > 0
    assert e.konto.iloc[-1] == pytest.approx(300 + t["ergebnis"])


def test_kein_vorgriff():
    rng = np.random.default_rng(0)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.02, 300)))
    o = np.r_[100, c[:-1]]
    df1 = kerzen(list(zip(o, np.maximum(o, c) * 1.01, np.minimum(o, c) * 0.99, c)))
    df2 = df1.copy()
    df2.iloc[200:] *= 1.5
    gesehen = []

    def strat(k):
        gesehen.append(len(k["kerzen"]) == k["t"] + 1)
        sma = k["kerzen"]["close"].rolling(10).mean().iloc[-1]
        if np.isnan(sma):
            return []
        s = 1 if k["kerzen"]["close"].iloc[-1] > sma else -1
        return [Order(f"{k['t']}", s, 0.005, 0.03, ziel=0.06, trailing=0.04, hebel=2, max_kerzen=5)]

    lim = Limits(max_brutto_hebel=10, max_risiko_offen=0.05, max_positionen=8, kill_drawdown=0.9, tagesverlust=0.9)
    e1 = Simulator(300, Kosten(), lim).lauf(df1, strat)
    e2 = Simulator(300, Kosten(), lim).lauf(df2, strat)
    assert all(gesehen)
    pd.testing.assert_series_equal(e1.konto.iloc[:199], e2.konto.iloc[:199])
    assert len(e1.trades) > 20
    assert e1.konto.equals(Simulator(300, Kosten(), lim).lauf(df1, strat).konto)


def test_ungueltige_daten():
    df = kerzen(flach(3))
    df.iloc[1, 0] = np.nan
    with pytest.raises(ValueError):
        Simulator().lauf(df, lambda k: [])
    with pytest.raises(ValueError):
        Simulator().lauf(kerzen(flach(3)).iloc[::-1], lambda k: [])


def test_datenausfall_keine_neuen_orders_stopps_bleiben():
    df = kerzen(flach(3) + [(100, 100, 90, 92)] + flach(2, 92))
    immer = lambda k: [Order(f"o{k['t']}", 1, 0.01, 0.05)] if not k["positionen"] else []
    sim = Simulator(300, OHNE, datenausfall=lambda t: t >= 1)
    e = sim.lauf(df, immer)
    assert [t["id"] for t in e.trades] == ["o0"] and e.trades[0]["grund"] == "STOPP"
    assert sum(x["ereignis"] == "DATENAUSFALL_KEINE_NEUEN_ORDERS" for x in e.ereignisse) == 5


def _strat_zufall(k):
    c = k["kerzen"]["close"]
    if len(c) < 10:
        return []
    s = 1 if c.iloc[-1] > c.iloc[-10:].mean() else -1
    return [Order(f"{k['t']}", s, 0.005, 0.03, ziel=0.06, trailing=0.04, hebel=2, max_kerzen=5)]


def _df_zufall(n=200, seed=3):
    rng = np.random.default_rng(seed)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.02, n)))
    o = np.r_[100, c[:-1]]
    return kerzen(list(zip(o, np.maximum(o, c) * 1.01, np.minimum(o, c) * 0.99, c)))


def test_wiederanlauf_ergibt_dasselbe_wie_durchlauf():
    import json
    df = _df_zufall()
    lim = Limits(max_brutto_hebel=10, max_risiko_offen=0.05, max_positionen=8, kill_drawdown=0.9, tagesverlust=0.9)
    f = pd.Series(0.0001, index=df.index)
    ganz = Simulator(300, Kosten(), lim).lauf(df, _strat_zufall, funding=f)
    sim = Simulator(300, Kosten(), lim)
    sim.lauf(df.iloc[:120], _strat_zufall, funding=f)
    gespeichert = json.loads(json.dumps(sim.zustand()))           # wie in einer Datei
    neu = Simulator.aus_zustand(gespeichert, Kosten(), lim)
    neu.lauf(df.iloc[:120], _strat_zufall, funding=f)              # Wiederholung derselben Kerzen: nichts passiert
    e = neu.lauf(df, _strat_zufall, funding=f)
    pd.testing.assert_series_equal(e.konto, ganz.konto, check_freq=False)
    assert e.trades == ganz.trades and e.ablehnungen == ganz.ablehnungen and len(ganz.trades) > 10


def test_zustand_mit_anderen_limits_oder_daten_abgelehnt():
    df = _df_zufall(50)
    sim = Simulator(300, Kosten(), Limits())
    sim.lauf(df, _strat_zufall)
    with pytest.raises(ValueError, match="Limits"):
        Simulator.aus_zustand(sim.zustand(), Kosten(), Limits(kill_drawdown=0.5))
    with pytest.raises(ValueError, match="beginnen"):
        Simulator.aus_zustand(sim.zustand(), Kosten(), Limits()).lauf(df.iloc[1:], _strat_zufall)


def test_schliessen_zur_naechsten_eroeffnung():
    df = kerzen(flach(2) + [(100, 101, 99, 105), (106, 107, 104, 104)] + flach(1, 104))
    def strat(k):
        return {0: [Order("a", 1, 0.01, 0.05)], 2: [Schliessen("a"), Schliessen("gibt-es-nicht")]}.get(k["t"], [])
    e = Simulator(300, OHNE).lauf(df, strat)
    t = e.trades[0]
    assert t["grund"] == "SIGNAL" and t["bis"] == 3 and t["ausstieg"] == pytest.approx(106)
    assert t["ergebnis"] == pytest.approx(0.6 * 6)


def test_zustand_mit_wartender_schliessung():
    import json
    df = kerzen(flach(6))
    strat = lambda k: {0: [Order("a", 1, 0.01, 0.05)], 2: [Schliessen("a")]}.get(k["t"], [])
    sim = Simulator(300, OHNE)
    sim.lauf(df.iloc[:3], strat)
    neu = Simulator.aus_zustand(json.loads(json.dumps(sim.zustand())), OHNE, Limits())
    e = neu.lauf(df, strat)
    assert e.trades[0]["grund"] == "SIGNAL" and e.trades[0]["bis"] == 3


def test_risiko_ab_marktkurs_erfasst_buchgewinne():
    df = kerzen(flach(2) + flach(3, 200.0))
    e = Simulator(300, OHNE).lauf(df, einmal(Order("a", 1, 0.01, 0.05)))   # Einstieg 100, Stopp 95, Menge 0,6
    assert e.risiko_offen.iloc[1] == pytest.approx(0.01) and e.risiko_markt.iloc[1] == pytest.approx(0.01)
    assert e.risiko_offen.iloc[-1] == pytest.approx(3.0 / 360)                 # vom Einstieg aus unverändert
    assert e.risiko_markt.iloc[-1] == pytest.approx(0.6 * (200 - 95) / 360)    # Abgabe des Buchgewinns bis Stopp


def test_alter_zustand_ohne_marktrisiko_laedt():
    import json
    df = kerzen(flach(4))
    sim = Simulator(300, OHNE)
    sim.lauf(df.iloc[:2], einmal(Order("a", 1, 0.01, 0.05)))
    d = json.loads(json.dumps(sim.zustand()))
    d["lauf"]["verlauf"] = [x[:4] for x in d["lauf"]["verlauf"]]          # Zustand aus der Zeit vor dieser Kennzahl
    e = Simulator.aus_zustand(d, OHNE, Limits()).lauf(df, einmal(Order("a", 1, 0.01, 0.05)))
    assert e.risiko_markt.iloc[:2].isna().all() and e.risiko_markt.iloc[2:].notna().all()
