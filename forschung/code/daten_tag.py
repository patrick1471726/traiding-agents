"""Abruf von Tageskerzen (Bitstamp, nur Lesen) für Prüfrahmen P2. Stufe A: ausschließlich BTC/USD.
Start: PAIR=btcusd OUT=forschung_daten python -m forschung.code.daten_tag
Weitere Werte (ETH, LTC, XRP) sind erst nach eigener Freigabe (H-003 Stufe B) erlaubt und hier gesperrt."""

import datetime as dt
import hashlib
import json
import os
import sys

ERLAUBT = {"btcusd"}                     # Stufe A. Erweiterung nur nach Freigabe von Stufe B.


def main():
    pair = os.environ.get("PAIR", "btcusd")
    if pair not in ERLAUBT:
        sys.exit(f"ABBRUCH: {pair} ist nicht freigegeben (erlaubt: {sorted(ERLAUBT)})")
    from core.data_history import fetch_history_daily
    out = os.environ.get("OUT", "forschung_daten")
    os.makedirs(out, exist_ok=True)
    df = fetch_history_daily(pair, start="2011-08-01")
    path = os.path.join(out, f"{pair}_1d.csv")
    df.to_csv(path, float_format="%.8f")
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    meta = {"paar": pair, "quelle": "Bitstamp /api/v2/ohlc, step 86400", "abgerufen_utc": dt.datetime.utcnow().isoformat(),
            "kerzen": len(df), "erste": str(df.index[0]), "letzte": str(df.index[-1]), "sha256_csv": sha,
            "hinweis": "nur abgeschlossene Tageskerzen; laufende Kerze verworfen"}
    json.dump(meta, open(os.path.join(out, f"{pair}_1d.json"), "w"), indent=1)
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
