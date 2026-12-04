"""H-009 Teil F mit künstlichen Daten: Tageswert, Signal, Zustände, Episoden, Erfassung ohne Netz, Trennung.
Es werden keine echten Funding-Daten verwendet und keine Verbindungen aufgebaut."""

import ast
import datetime as dt
import io
import json
import math
import os
import re

import numpy as np
import pandas as pd
import pytest

from forschung.code import funding_berechnung as B
from forschung.code import funding_erfassung as E

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ms(text):
    return int(pd.Timestamp(text, tz="UTC").timestamp() * 1000)


def tag_abr(tag, h, rate, fehlt=()):
    t0 = pd.Timestamp(tag, tz="UTC")
    out = []
    for k in range(24 // h):
        t = t0 + pd.Timedelta(hours=h * k)
        if t.strftime("%H:%M") not in fehlt:
            out.append((int(t.timestamp() * 1000), rate))
    return out


# ---------- Tageswert ----------

def test_tageswert_vergleichbar_ueber_intervalle():
    a = B.tageswerte(tag_abr("2027-01-01", 8, 0.0001), ["2027-01-01"])
    b = B.tageswerte(tag_abr("2027-01-02", 4, 0.00005), ["2027-01-02"], {"2027-01-02": 4})
    c = B.tageswerte(tag_abr("2027-01-03", 1, 0.0000125), ["2027-01-03"], {"2027-01-03": 1})
    for d in (a, b, c):
        assert d["vollstaendig"].iloc[0]
        assert d["F"].iloc[0] == pytest.approx(0.0003)        # Basiswert je Tag bei jedem Intervall


def test_fehlende_abrechnung_ist_nan_nicht_null():
    d = B.tageswerte(tag_abr("2027-01-01", 8, 0.0001, fehlt=("08:00",)), ["2027-01-01", "2027-01-02"])
    assert not d.loc["2027-01-01", "vollstaendig"] and math.isnan(d.loc["2027-01-01", "F"])
    assert d.loc["2027-01-01", "n"] == 2
    assert math.isnan(d.loc["2027-01-02", "F"]) and d.loc["2027-01-02", "n"] == 0   # Tag ganz ohne Daten


def test_zuordnung_nominalzeit_und_doppelte():
    abr = tag_abr("2027-01-01", 8, 0.0001)
    abr.append((ms("2027-01-02 00:00:00.004"), 0.0002))         # gehört zum 02.01., nicht zum 01.01.
    abr.append((abr[0][0], 0.0009))                             # doppelt mit anderem Wert: erster gilt
    d = B.tageswerte(abr, ["2027-01-01", "2027-01-02"])
    assert d.loc["2027-01-01", "F"] == pytest.approx(0.0003) and d.loc["2027-01-01", "doppelt"]
    assert d.loc["2027-01-02", "n"] == 1 and math.isnan(d.loc["2027-01-02", "F"])


def test_intervallwechsel_am_tag_ist_fehlend_und_abweichung_wird_erkannt():
    t = ["00:00", "08:00", "12:00", "16:00", "20:00"]
    abr = [(ms(f"2027-01-01 {x}"), 0.0001) for x in t]
    assert math.isnan(B.tageswerte(abr, ["2027-01-01"])["F"].iloc[0])
    d = B.tageswerte(tag_abr("2027-01-05", 4, 0.00005), ["2027-01-05"])      # erwartet 8 h, beobachtet 4 h
    assert d["vollstaendig"].iloc[0] and d["abweichung"].iloc[0] and d["intervall"].iloc[0] == 4


# ---------- Signal ----------

def _F(werte, start="2027-01-01"):
    return pd.Series(werte, index=pd.date_range(start, periods=len(werte), freq="D"))


def test_beispielrechnung_teilung_durch_gueltige_tage():
    """Fenster mit 27 gültigen Tagen: 20 × 0,0003 und 7 × 0,0015, 3 fehlend.
    Richtig: 0,0165 ÷ 27 = 0,000611 > 0,0006 → erhöht. Falsch wäre ÷ 30 = 0,00055 (normal)."""
    w = [0.0003] * 20 + [0.0015] * 7 + [np.nan] * 3
    S = B.signal(_F(w))
    t = pd.Timestamp("2027-01-31")                                # Tag 31 sieht genau die Tage 1–30
    assert S[t] == pytest.approx(0.0165 / 27)
    assert S[t] != pytest.approx(0.0165 / 30)
    assert B.zustand(S)[t] == "erhoeht"


def test_weniger_als_27_gueltige_tage_kein_signal():
    w = [0.0003] * 26 + [np.nan] * 4
    S = B.signal(_F(w))
    assert math.isnan(S[pd.Timestamp("2027-01-31")]) and B.zustand(S)[pd.Timestamp("2027-01-31")] is None


def test_fehlende_indextage_zaehlen_als_fehlend():
    F = _F([0.0003] * 30).drop(pd.Timestamp("2027-01-10")).drop(pd.Timestamp("2027-01-11"))
    S = B.signal(F)
    assert S[pd.Timestamp("2027-01-31")] == pytest.approx(0.0003)          # 28 gültige, Mittel unverändert


def test_signal_ohne_vorgriff():
    rng = np.random.default_rng(1)
    F = _F(rng.normal(0.0003, 0.0004, 200))
    S = B.signal(F)
    t = pd.Timestamp("2027-04-01")
    G = F.copy()
    G[G.index >= t] = 0.05                                         # alles ab Tag t verändert
    S2 = B.signal(G)
    pd.testing.assert_series_equal(S[S.index <= t], S2[S2.index <= t])
    assert math.isnan(S.iloc[29]) and not math.isnan(S.iloc[30])  # erst ab dem 31. Tag (volles Fenster)


def test_schwellen_streng():
    S = pd.Series([0.0006, 0.00060001, 0.0, -1e-9, np.nan])
    assert list(B.zustand(S)) == ["normal", "erhoeht", "normal", "negativ", None]


# ---------- Episoden ----------

def _Z(folge):
    return pd.Series(folge, index=pd.date_range("2027-01-01", periods=len(folge), freq="D"), dtype=object)


def test_episoden_trennung_30_definierte_tage():
    assert len(B.episoden(_Z(["erhoeht"] * 5 + ["normal"] * 30 + ["erhoeht"] * 5))) == 2
    assert len(B.episoden(_Z(["erhoeht"] * 5 + ["normal"] * 29 + ["erhoeht"] * 5))) == 1
    mit_luecke = ["erhoeht"] * 5 + ["normal"] * 25 + [None] * 5 + ["erhoeht"] * 5   # 30 Tage, davon 5 ohne Zustand
    assert len(B.episoden(_Z(mit_luecke))) == 1


# ---------- Erfassung ohne Netz ----------

class _Antwort(io.BytesIO):
    def __init__(self, status, daten):
        super().__init__(daten)
        self.status = status

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class _Netz:
    def __init__(self):
        self.urls = []

    def __call__(self, req, timeout=None):
        assert req.get_method() == "GET"
        self.urls.append(req.full_url)
        if req.full_url.endswith("/fapi/v1/time"):
            return _Antwort(200, json.dumps({"serverTime": 1_800_000_000_000}).encode())
        return _Antwort(200, b"[]" if "fundingRate" in req.full_url else b"{}")


def test_verbindungstest_nur_ping_und_time():
    n = _Netz()
    erg = E.verbindungstest(oeffnen=n, jetzt_ms=1_800_000_000_000)
    assert erg["ok"]
    assert [u.split("binance.com")[1] for u in n.urls] == ["/fapi/v1/ping", "/fapi/v1/time"]


def test_nicht_aktiviert_keine_erfassung(tmp_path):
    assert E.BEOBACHTUNGSBEGINN is None
    with pytest.raises(SystemExit):
        E.erfassen(dt.date(2026, 12, 6), str(tmp_path), E.BEOBACHTUNGSBEGINN, dt.date(2026, 12, 7), oeffnen=_Netz())


def test_keine_historie_und_grenzen():
    b = dt.date(2026, 12, 10)
    for tag, heute in [(dt.date(2026, 12, 9), dt.date(2026, 12, 11)),     # vor Beobachtungsbeginn
                       (dt.date(2029, 12, 5), dt.date(2029, 12, 6)),      # nach Ende
                       (dt.date(2026, 12, 11), dt.date(2026, 12, 11)),    # Tag nicht abgeschlossen
                       (dt.date(2026, 12, 10), dt.date(2026, 12, 25))]:   # mehr als 14 Tage zurück
        with pytest.raises(SystemExit):
            E.pruefe_tag(tag, heute, b)
    with pytest.raises(SystemExit):
        E.pruefe_tag(dt.date(2026, 12, 5), dt.date(2026, 12, 6), dt.date(2026, 12, 4))   # Beginn zu früh
    a, _ = E.abfragefenster(b, b)
    assert a == ms("2026-12-10 00:00")                            # erster Tag: nichts vor Beginn


def test_erfassung_schreibt_nur_neu_und_nur_erlaubte_endpunkte(tmp_path):
    n = _Netz()
    b = dt.date(2026, 12, 10)
    meta = E.erfassen(dt.date(2026, 12, 11), str(tmp_path), b, dt.date(2026, 12, 12), oeffnen=n)
    assert sorted(os.listdir(tmp_path / "2026-12-11")) == ["fundingInfo.json", "fundingRate.json", "meta.json"]
    assert meta["fenster_ms"] == [ms("2026-12-10 23:30"), ms("2026-12-12 00:30") - 1]
    assert all("symbol=BTCUSDT" in u for u in n.urls if "fundingRate" in u)
    with pytest.raises(SystemExit):
        E.erfassen(dt.date(2026, 12, 11), str(tmp_path), b, dt.date(2026, 12, 12), oeffnen=n)
    with pytest.raises(ValueError):
        E.holen("/fapi/v1/order", oeffnen=n)


# ---------- Trennung von Bot, Paper, Live, Risiko und Orders ----------

def _importe(pfad):
    baum = ast.parse(open(pfad, encoding="utf-8").read())
    mods = set()
    for k in ast.walk(baum):
        if isinstance(k, ast.Import):
            mods |= {a.name.split(".")[0] for a in k.names}
        elif isinstance(k, ast.ImportFrom):
            mods.add((k.module or "").split(".")[0])
    return mods


def test_funding_code_importiert_nichts_aus_dem_projekt():
    erf = _importe(os.path.join(WURZEL, "forschung/code/funding_erfassung.py"))
    ber = _importe(os.path.join(WURZEL, "forschung/code/funding_berechnung.py"))
    assert erf <= {"datetime", "hashlib", "json", "os", "sys", "urllib"}
    assert ber <= {"math", "pandas"}


def test_funding_code_ohne_order_und_kontobezug():
    for f in ("funding_erfassung.py", "funding_berechnung.py"):
        txt = open(os.path.join(WURZEL, "forschung/code", f), encoding="utf-8").read().lower()
        for wort in ("bitvavo", "paperaccount", "rebalance", "api_key", "apikey", "secret", "signature",
                     "x-mbx-apikey", "method=\"post\"", "/order", "create_order", "place_order"):
            assert wort not in txt, (f, wort)
    assert E.ERLAUBT == {"/fapi/v1/ping", "/fapi/v1/time", "/fapi/v1/fundingRate", "/fapi/v1/fundingInfo"}


def test_bot_paper_live_kennen_funding_beobachtung_nicht():
    namen = ("funding_erfassung", "funding_berechnung", "daten-funding", "workflows_entwurf")
    pfade = [os.path.join(WURZEL, "config.py")]
    for ordner in ("core", "agents", ".github/workflows"):
        for wurzel, _, dateien in os.walk(os.path.join(WURZEL, ordner)):
            pfade += [os.path.join(wurzel, d) for d in dateien if d.endswith((".py", ".yml", ".yaml"))]
    pfade += [os.path.join(WURZEL, d) for d in os.listdir(WURZEL) if d.endswith(".py")]
    for p in pfade:
        txt = open(p, encoding="utf-8").read()
        for n in namen:
            assert n not in txt, (p, n)


def test_workflow_entwurf_inaktiv_und_eng():
    pfad = os.path.join(WURZEL, "forschung/workflows_entwurf/funding.yml")
    assert not os.path.exists(os.path.join(WURZEL, ".github/workflows/funding.yml"))     # nicht aktiv
    txt = open(pfad, encoding="utf-8").read()
    pushes = re.findall(r"git push[^\n]*", txt)
    assert pushes == ['git push "$REPO" HEAD:refs/heads/daten-funding']                  # einziges Ziel
    for verboten in ("--force", "-f ", "secrets.", "paper-state", "run_paper", "config.py", "core/", "agents/",
                     "pull_request", "issues:", "actions: write", "traiding-agents", "repository:",
                     "setup-python"):
        assert verboten not in txt, verboten
    assert "persist-credentials: false" in txt and "python3 -I funding_erfassung.py" in txt
    benutzt = set(re.findall(r"uses:\s*([\w.-]+/[\w.-]+)@", txt))
    assert benutzt == {"actions/checkout", "actions/upload-artifact", "actions/download-artifact"}   # nur GitHub-eigene
    yaml = pytest.importorskip("yaml")
    w = yaml.safe_load(txt)
    assert w["permissions"] == {}                                                          # Grundsatz: keine Rechte
    trig = w[True] if True in w else w["on"]                                              # YAML 1.1: 'on' → True
    assert set(trig) == {"schedule", "workflow_dispatch"}
    jobs = w["jobs"]
    assert jobs["abruf"]["permissions"] == {"contents": "read"}                            # Netzwerkcode ohne Schreibrecht
    assert jobs["ablage"]["permissions"] == {"contents": "write"}
    abruf = [s for s in jobs["abruf"]["steps"] if "funding_erfassung" in (s.get("run") or "")]
    assert len(abruf) == 1 and "GH_TOKEN" not in (abruf[0].get("env") or {})
    assert "github.token" not in json.dumps(jobs["abruf"])
    ablage = jobs["ablage"]["steps"]
    assert not any("checkout" in (s.get("uses") or "") for s in ablage)                   # kein Projektcode mit Token
    assert not any("python" in (s.get("run") or "") for s in ablage)
    token = [s for s in ablage if "GH_TOKEN" in (s.get("env") or {})]
    assert len(token) == 1 and "git push" in token[0]["run"]
