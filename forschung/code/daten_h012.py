"""H-012: einmaliger Abruf von Bitstamp-Tageskerzen aller zugelassenen USD-Paare (nur Lesen, öffentliche Endpunkte).

Festlegung: forschung/hypothesen/H-012_strategie_a_altcoins.md (Abschnitt 2). BTC, ETH, LTC und XRP werden nie abgerufen.
Start: OUT=forschung_daten python -m forschung.code.daten_h012
"""

import datetime as dt
import hashlib
import json
import os
import sys

NIE = {"btc", "eth", "ltc", "xrp"}
AUSSCHLUSS = {"usdc", "usdt", "pax", "pyusd", "gusd", "dai", "tusd", "busd", "fdusd", "usds", "rlusd", "eurc", "eurt",
              "eurr", "paxg", "xaut", "eur", "gbp", "chf", "jpy", "aud", "cad"}
PAARE_URL = "https://www.bitstamp.net/api/v2/trading-pairs-info/"


def auswahl(info):
    """Paare mit Endung usd, Status Enabled, ohne gesperrte und ausgeschlossene Basiswerte. Sortiert."""
    out = []
    for p in info:
        s = str(p.get("url_symbol", ""))
        if not s.endswith("usd") or p.get("trading") != "Enabled":
            continue
        basis = s[:-3]
        if basis in NIE or basis in AUSSCHLUSS or not basis:
            continue
        if any(basis.startswith(n) for n in NIE):   # z. B. btcrl/ethrl/xrprl (gegen RLUSD notiert), Nachtrag 05.12.2026
            continue
        out.append(s)
    return sorted(set(out))


def main(session=None, out=None):
    import requests
    from core.data_history import fetch_history_daily
    session = session or requests.Session()
    out = out or os.environ.get("OUT", "forschung_daten")
    os.makedirs(out, exist_ok=True)
    info = session.get(PAARE_URL, timeout=30).json()
    paare = auswahl(info)
    if any(p[:-3] in NIE for p in paare):
        sys.exit("ABBRUCH: gesperrter Wert in der Auswahl")
    meta = {"quelle": "Bitstamp /api/v2/ohlc, step 86400", "abgerufen_utc": dt.datetime.utcnow().isoformat(),
            "paare_gefunden": len(info), "auswahl": paare, "dateien": {}, "fehler": {}}
    for p in paare:
        try:
            df = fetch_history_daily(p, start="2011-08-01", session=session)
        except Exception as e:                      # ein Paar mit Fehler wird berichtet, nicht still übergangen
            meta["fehler"][p] = repr(e)[:300]
            continue
        if len(df) == 0:
            meta["fehler"][p] = "keine Kerzen"
            continue
        pfad = os.path.join(out, f"{p}_1d.csv")
        df.to_csv(pfad, float_format="%.10g")
        meta["dateien"][p] = {"sha256": hashlib.sha256(open(pfad, "rb").read()).hexdigest(), "kerzen": len(df),
                              "erste": str(df.index[0]), "letzte": str(df.index[-1])}
    json.dump(meta, open(os.path.join(out, "h012_meta.json"), "w"), indent=1)
    print(json.dumps({k: meta[k] for k in ("paare_gefunden", "auswahl", "fehler")}, indent=1))


if __name__ == "__main__":
    main()
