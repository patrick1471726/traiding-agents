"""H-009 Generalprobe der Endauswertung (nur künstliche Kurse, keine Netzverbindung).

Prüft den ganzen Weg, den die Auswertung 2029 nimmt: Bitstamp-Antwort -> core.data_history.fetch_history_daily ->
CSV wie forschung/code/daten_tag.py (float_format %.8f) -> h009_auswertung.main(). Ziel: Formatfehler heute finden,
nicht erst 2029. Die Ergebnisdatei wird nur in tmp_path geschrieben. Zufalls- und Bootstrap-Zahl sind verkleinert;
die Pfad-Prüfsumme der Kalibrierung greift nur bei der vollen Zahl (siehe auswerten)."""

import json

import numpy as np
import pandas as pd
import pytest

from core import data_history as DH
from forschung.code import h009_auswertung as AW

JETZT = int(pd.Timestamp("2029-12-05 12:00", tz="UTC").timestamp())   # Kerze 05.12.2029 läuft noch


class _Resp:
    def __init__(self, d):
        self.d = d

    def raise_for_status(self):
        pass

    def json(self):
        return self.d


class _Bitstamp:
    """Tageskerzen 13.09.2011 bis 05.12.2029 im Antwortformat von /api/v2/ohlc (Zahlen als Text)."""
    def __init__(self, seed=7):
        idx = pd.date_range("2011-09-13", "2029-12-05", freq="D", tz="UTC")
        rng = np.random.default_rng(seed)
        c = 5.0 * np.exp(np.cumsum(rng.standard_t(4, len(idx)) * 0.025 + 0.002))
        o = np.r_[c[0], c[:-1]]
        self.zeilen = {int(t.timestamp()): {"timestamp": str(int(t.timestamp())), "open": f"{a:.2f}",
                                            "high": f"{max(a, b) * 1.01:.2f}", "low": f"{min(a, b) * 0.99:.2f}",
                                            "close": f"{b:.2f}", "volume": "12.5"}
                       for t, a, b in zip(idx, o, c)}

    def get(self, url, params=None, timeout=None):
        assert url.endswith("/btcusd/")
        s, n = params["start"], params["limit"]
        return _Resp({"data": {"pair": "BTC/USD", "ohlc": [v for t, v in sorted(self.zeilen.items())
                                                            if s <= t < s + n * params["step"]]}})


def test_generalprobe_endauswertung(tmp_path, monkeypatch):
    df = DH.fetch_history_daily("btcusd", start="2011-08-01", session=_Bitstamp(), now_s=JETZT, pause=0)
    assert df.index[-1] == AW.ENDE                       # laufende Kerze 05.12.2029 verworfen
    pfad = tmp_path / "btcusd_1d.csv"
    df.to_csv(pfad, float_format="%.8f")                  # wie daten_tag.py
    ziel = tmp_path / "ergebnis.json"
    monkeypatch.setenv("BTC_FILE", str(pfad))
    monkeypatch.setattr(AW, "ZIEL", str(ziel))
    echt = AW.auswerten
    monkeypatch.setattr(AW, "auswerten", lambda d, k: echt(d, k, n_zufall=19, n_boot=99))
    assert AW.main() == 0
    e = json.loads(ziel.read_text())
    assert len(e["datei_sha256"]) == 64 and e["huerden"][0]["huerde"] == "V-1"
    assert isinstance(e["status"], str) and e["status"]
    with pytest.raises(SystemExit, match="kein Überschreiben"):
        AW.main()


def test_generalprobe_zwischenstand_2027():
    df = DH.fetch_history_daily("btcusd", session=_Bitstamp(),
                                now_s=int(pd.Timestamp("2027-12-05 08:00", tz="UTC").timestamp()), pause=0)
    z = AW.zwischenstand(df, pd.Timestamp("2027-12-04", tz="UTC"))
    assert z["kerzen"] == z["kalendertage"] == 365
