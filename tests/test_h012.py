"""H-012: nur künstliche Kurse. Auswahl der Paare, Einschlussregeln, Prüfsummen, Sperre für BTC/ETH/LTC/XRP,
kein Vorgriff, deterministischer Ablauf der Auswertung."""

import hashlib
import json

import numpy as np
import pandas as pd
import pytest

from forschung.code import daten_h012 as D
from forschung.code import h012_auswertung as H


def kurse(seed=0, start="2020-06-01", ende="2026-12-06", vol=0.04, trend=True):
    idx = pd.date_range(start, ende, freq="D", tz="UTC")
    rng = np.random.default_rng(seed)
    mu = np.zeros(len(idx))
    if trend:
        m = []
        while len(m) < len(idx):
            m += [0.004] * 120 + [-0.005] * 80
        mu = np.array(m[:len(idx)])
    c = 2.0 * np.exp(np.cumsum(mu + rng.normal(0, vol, len(idx))))
    o = np.r_[c[0], c[:-1]]
    return pd.DataFrame({"open": o, "high": np.maximum(o, c) * 1.01, "low": np.minimum(o, c) * 0.99, "close": c,
                         "volume": 1.0}, index=idx)


def test_auswahl_schliesst_gesperrte_und_stablecoins_aus():
    info = [{"url_symbol": s, "trading": "Enabled"} for s in
            ("btcusd", "ethusd", "ltcusd", "xrpusd", "usdcusd", "paxgusd", "eurusd", "solusd", "adausd", "soleur",
             "btcrlusd", "ethrlusd", "xrprlusd")]
    info.append({"url_symbol": "dogeusd", "trading": "Disabled"})
    assert D.auswahl(info) == ["adausd", "solusd"]


def test_einschlussregeln():
    assert H.pruefe(kurse())[0]
    assert not H.pruefe(kurse(start="2021-06-01"))[0]                        # Vorlauf zu kurz
    flach = kurse(vol=0.001, trend=False)
    assert "Stablecoin" in H.pruefe(flach)[1]
    luecken = kurse().drop(pd.date_range("2023-01-01", periods=60, freq="D", tz="UTC"))
    assert "fehlende" in H.pruefe(luecken)[1]


def test_lade_ordner_prueft_summe_und_sperre(tmp_path):
    df = kurse()
    df.to_csv(tmp_path / "solusd_1d.csv")
    sha = hashlib.sha256((tmp_path / "solusd_1d.csv").read_bytes()).hexdigest()
    meta = {"abgerufen_utc": "x", "fehler": {}, "dateien": {"solusd": {"sha256": sha}}}
    (tmp_path / "h012_meta.json").write_text(json.dumps(meta))
    _, d = H.lade_ordner(str(tmp_path))
    assert list(d) == ["solusd"]
    meta["dateien"]["solusd"]["sha256"] = "0" * 64
    (tmp_path / "h012_meta.json").write_text(json.dumps(meta))
    with pytest.raises(SystemExit, match="Prüfsumme"):
        H.lade_ordner(str(tmp_path))
    meta["dateien"] = {"ethusd": {"sha256": sha}}
    (tmp_path / "h012_meta.json").write_text(json.dumps(meta))
    with pytest.raises(SystemExit, match="gesperrt"):
        H.lade_ordner(str(tmp_path))


def test_kein_vorgriff_und_schnitt_am_ende():
    df1 = kurse(1)
    df2 = df1.copy()
    df2.loc[df2.index >= pd.Timestamp("2024-06-01", tz="UTC"), ["open", "high", "low", "close"]] *= 3.0
    a1, _ = H.je_wert(df1)
    a2, _ = H.je_wert(df2)
    bis = pd.Timestamp("2024-05-31", tz="UTC")
    pd.testing.assert_series_equal(a1["r"].loc[:bis], a2["r"].loc[:bis])
    assert a1["r"].index[-1] == H.ENDE and a1["r"].index[0] == H.START


def test_zu_wenige_werte():
    assert H.auswerten({f"x{i}usd": kurse(i) for i in range(3)}, n_boot=99)["urteil"] == "nicht ausreichend bewertbar"


def test_auswertung_deterministisch():
    daten = {f"x{i}usd": kurse(i) for i in range(5)}
    daten["stabusd"] = kurse(9, vol=0.001, trend=False)
    e1 = H.auswerten(daten, n_boot=199)
    e2 = H.auswerten(daten, n_boot=199)
    assert json.dumps(e1, default=str) == json.dumps(e2, default=str)
    assert len(e1["eingeschlossen"]) == 5 and "stabusd" in e1["ausgeschlossen"]
    assert e1["gepoolt"]["A"]["tage"] == H.TAGE
    assert e1["urteil"] in ("bestanden (historisch, unabhängig)", "nicht bestanden",
                            "nicht bestanden (Richtung wie BTC, nicht signifikant)", "nicht bestanden (Robustheit)")


class _Resp:
    def __init__(self, d):
        self.d = d

    def raise_for_status(self):
        pass

    def json(self):
        return self.d


class _FakeBitstamp:
    """Paare-Info und Tageskerzen ab 2020-01-01; zeichnet jeden abgefragten Pfad auf."""
    def __init__(self):
        self.pfade = []
        self.t0 = int(pd.Timestamp("2020-01-01", tz="UTC").timestamp())

    def get(self, url, params=None, timeout=None):
        self.pfade.append(url)
        if url.endswith("trading-pairs-info/"):
            return _Resp([{"url_symbol": s, "trading": "Enabled"} for s in ("btcusd", "ethusd", "solusd", "usdtusd")])
        start = max(params["start"], self.t0)
        ende = self.t0 + 1500 * 86400
        rows = [{"timestamp": t, "open": 1, "high": 1.1, "low": 0.9, "close": 1.05, "volume": 1}
                for t in range(start, min(ende, start + params["limit"] * 86400), 86400)]
        return _Resp({"data": {"ohlc": rows}})


def test_abruf_laedt_nur_zugelassene_paare(tmp_path, monkeypatch):
    import core.data_history as DH
    monkeypatch.setattr(DH.time, "sleep", lambda s: None)
    api = _FakeBitstamp()
    D.main(session=api, out=str(tmp_path))
    meta = json.loads((tmp_path / "h012_meta.json").read_text())
    assert meta["auswahl"] == ["solusd"] and list(meta["dateien"]) == ["solusd"]
    assert not any(("btcusd" in p or "ethusd" in p) and "ohlc" in p for p in api.pfade)
    sha = hashlib.sha256((tmp_path / "solusd_1d.csv").read_bytes()).hexdigest()
    assert meta["dateien"]["solusd"]["sha256"] == sha
