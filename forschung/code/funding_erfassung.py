"""H-009 Teil F: tägliche Erfassung der Binance-BTCUSDT-Funding-Abrechnungen (nur Lesen, öffentliche Endpunkte).

ENTWURF. Nicht aktiviert. Nur Standardbibliothek, keine Importe aus dem Projekt (core/, agents/, config.py), kein
API-Schlüssel, keine Orders. Festlegung: forschung/hypothesen/H-009_ergaenzung_funding.md (Fassung 3).

Modi (Umgebungsvariable MODUS):
- verbindungstest: nur GET /fapi/v1/ping und GET /fapi/v1/time. Keine Funding-Daten, keine Ablage.
- erfassung: Abrechnungen eines abgeschlossenen UTC-Tages (Standard: gestern) nach OUT/<tag>/. Nur möglich, wenn
  BEOBACHTUNGSBEGINN gesetzt ist. Das geschieht erst mit der Aktivierung, per eigenem Commit.
"""

import datetime as dt
import hashlib
import json
import os
import sys
import urllib.parse
import urllib.request

BASIS = "https://fapi.binance.com"
SYMBOL = "BTCUSDT"
FRUEHESTENS = dt.date(2026, 12, 5)
ENDE = dt.date(2029, 12, 4)
NACHHOLEN_TAGE = 14
BEOBACHTUNGSBEGINN = None          # wird erst bei der Aktivierung eingetragen (>= FRUEHESTENS); bis dahin keine Erfassung
ERLAUBT = {"/fapi/v1/ping", "/fapi/v1/time", "/fapi/v1/fundingRate", "/fapi/v1/fundingInfo"}
RAND = dt.timedelta(minutes=30)


def _ms(t):
    return int(t.replace(tzinfo=dt.timezone.utc).timestamp() * 1000)


def abfragefenster(tag, beginn):
    """[max(tag 00:00 − 30 min; beginn 00:00), tag+1 00:30) in ms. Nichts vor dem Beobachtungsbeginn."""
    t0 = dt.datetime.combine(tag, dt.time()) - RAND
    b0 = dt.datetime.combine(beginn, dt.time())
    t1 = dt.datetime.combine(tag + dt.timedelta(days=1), dt.time()) + RAND
    return _ms(max(t0, b0)), _ms(t1) - 1


def pruefe_tag(tag, heute, beginn):
    if beginn is None:
        sys.exit("ABBRUCH: BEOBACHTUNGSBEGINN nicht gesetzt (nicht aktiviert)")
    if beginn < FRUEHESTENS:
        sys.exit("ABBRUCH: Beobachtungsbeginn vor dem 05.12.2026")
    if tag < beginn:
        sys.exit(f"ABBRUCH: {tag} liegt vor dem Beobachtungsbeginn {beginn} (keine Historie)")
    if tag > ENDE:
        sys.exit(f"ABBRUCH: {tag} liegt nach dem Ende {ENDE}")
    if tag >= heute:
        sys.exit(f"ABBRUCH: {tag} ist noch nicht abgeschlossen")
    if (heute - tag).days > NACHHOLEN_TAGE:
        sys.exit(f"ABBRUCH: {tag} liegt mehr als {NACHHOLEN_TAGE} Tage zurück")


def holen(pfad, params=None, oeffnen=urllib.request.urlopen):
    if pfad not in ERLAUBT:
        raise ValueError(f"Endpunkt nicht erlaubt: {pfad}")
    url = BASIS + pfad + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, method="GET", headers={"User-Agent": "research-client"})
    with oeffnen(req, timeout=30) as r:
        roh = r.read()
        return r.status, roh


def verbindungstest(oeffnen=urllib.request.urlopen, jetzt_ms=None):
    s1, _ = holen("/fapi/v1/ping", oeffnen=oeffnen)
    s2, roh = holen("/fapi/v1/time", oeffnen=oeffnen)
    server = json.loads(roh).get("serverTime") if s2 == 200 else None
    jetzt = jetzt_ms if jetzt_ms is not None else int(dt.datetime.now(dt.timezone.utc).timestamp() * 1000)
    ok = s1 == 200 and s2 == 200 and server is not None and abs(server - jetzt) < 60_000
    return {"ping": s1, "time": s2, "serverzeit_abweichung_ms": None if server is None else server - jetzt, "ok": ok}


def erfassen(tag, out, beginn, heute, lauf="", oeffnen=urllib.request.urlopen):
    pruefe_tag(tag, heute, beginn)
    ziel = os.path.join(out, tag.isoformat())
    if os.path.exists(ziel):
        sys.exit(f"ABBRUCH: {ziel} existiert (kein Überschreiben)")
    a, b = abfragefenster(tag, beginn)
    s1, fr = holen("/fapi/v1/fundingRate", {"symbol": SYMBOL, "startTime": a, "endTime": b}, oeffnen)
    s2, fi = holen("/fapi/v1/fundingInfo", None, oeffnen)
    if s1 != 200:
        sys.exit(f"ABBRUCH: fundingRate HTTP {s1}")
    os.makedirs(ziel)
    open(os.path.join(ziel, "fundingRate.json"), "wb").write(fr)
    if s2 == 200:
        open(os.path.join(ziel, "fundingInfo.json"), "wb").write(fi)
    meta = {"tag": tag.isoformat(), "symbol": SYMBOL, "fenster_ms": [a, b], "lauf": lauf,
            "abgerufen_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "nachgeholt": (heute - tag).days > 1,
            "fundingInfo_http": s2, "sha256": {"fundingRate.json": hashlib.sha256(fr).hexdigest(),
                                                "fundingInfo.json": hashlib.sha256(fi).hexdigest() if s2 == 200 else None}}
    json.dump(meta, open(os.path.join(ziel, "meta.json"), "w"), indent=1)
    return meta


def main():
    modus = os.environ.get("MODUS", "verbindungstest")
    if modus == "verbindungstest":
        erg = verbindungstest()
        print(json.dumps(erg))
        return 0 if erg["ok"] else 1
    if modus != "erfassung":
        sys.exit(f"ABBRUCH: unbekannter Modus {modus}")
    heute = dt.datetime.now(dt.timezone.utc).date()
    tag = dt.date.fromisoformat(os.environ["TAG"]) if os.environ.get("TAG") else heute - dt.timedelta(days=1)
    print(json.dumps(erfassen(tag, os.environ.get("OUT", "funding_out"), BEOBACHTUNGSBEGINN, heute,
                              os.environ.get("GITHUB_RUN_ID", ""))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
