"""
Kursdaten von Bitvavo (öffentliche Schnittstelle, kein Schlüssel nötig).

Endpunkt: GET https://api.bitvavo.com/v2/{markt}/candles
Antwort: Liste von [timestamp_ms, open, high, low, close, volume],
         neueste Kerze zuerst, höchstens 1440 Kerzen pro Abfrage.
"""

import logging
import time

import pandas as pd

log = logging.getLogger(__name__)

BASE_URL = "https://api.bitvavo.com/v2"
MAX_LIMIT = 1440

INTERVAL_MS = {
    "1m": 60_000,
    "5m": 300_000,
    "15m": 900_000,
    "30m": 1_800_000,
    "1h": 3_600_000,
    "2h": 7_200_000,
    "4h": 14_400_000,
    "6h": 21_600_000,
    "8h": 28_800_000,
    "12h": 43_200_000,
    "1d": 86_400_000,
}

COLUMNS = ["open", "high", "low", "close", "volume"]


def parse_candles(raw):
    """Wandelt die Rohdaten in einen DataFrame (älteste Kerze zuerst)."""
    if not isinstance(raw, list):
        raise RuntimeError(f"Unerwartete Antwort von Bitvavo: {raw!r}")
    rows = [
        (int(c[0]), float(c[1]), float(c[2]), float(c[3]),
         float(c[4]), float(c[5]))
        for c in raw
    ]
    df = pd.DataFrame(rows, columns=["ts"] + COLUMNS)
    df = df.drop_duplicates("ts").sort_values("ts")
    df.index = pd.to_datetime(df.pop("ts"), unit="ms", utc=True)
    df.index.name = "time"
    return df


def validate_candles(df, interval):
    """Prüft die Daten streng. Gibt die Zahl fehlender Kerzen zurück."""
    if df.empty:
        raise ValueError("Keine Kerzen erhalten")
    if list(df.columns) != COLUMNS:
        raise ValueError("Spalten fehlen")
    if not df.index.is_monotonic_increasing or df.index.has_duplicates:
        raise ValueError("Zeitstempel nicht eindeutig/aufsteigend")
    if not (df.to_numpy() == df.to_numpy()).all():
        raise ValueError("NaN in den Kursdaten")
    if (df[["open", "high", "low", "close"]] <= 0).any().any():
        raise ValueError("Preise müssen positiv sein")
    if (df["volume"] < 0).any():
        raise ValueError("Volumen darf nicht negativ sein")
    if (df["high"] < df[["open", "close", "low"]].max(axis=1)).any():
        raise ValueError("Ungültiges Kerzen-Hoch")
    if (df["low"] > df[["open", "close", "high"]].min(axis=1)).any():
        raise ValueError("Ungültiges Kerzen-Tief")

    step = INTERVAL_MS[interval]
    span = (df.index[-1] - df.index[0]).total_seconds() * 1000
    gaps = int(round(span / step)) + 1 - len(df)
    if gaps > 0:
        log.warning("%d fehlende Kerzen (Zeiträume ohne Handel)", gaps)
    return gaps


def _get_json(session, url, params, retries=3):
    for attempt in range(retries):
        resp = session.get(url, params=params, timeout=15)
        if resp.status_code == 429:           # zu viele Anfragen
            time.sleep(2 * (attempt + 1))
            continue
        resp.raise_for_status()
        return resp.json()
    raise RuntimeError("Bitvavo: zu viele Anfragen (429)")


def fetch_candles(market="BTC-EUR", interval="1h", total=1000,
                  session=None, now_ms=None, pause=0.15, max_pages=500,
                  include_open=False):
    """Holt die letzten `total` ABGESCHLOSSENEN Kerzen (älteste zuerst).
    Mit include_open=True bleibt die laufende Kerze als letzte Zeile erhalten
    (ihr Eröffnungskurs ist bekannt, die übrigen Werte noch nicht endgültig)."""
    if interval not in INTERVAL_MS:
        raise ValueError(f"Unbekanntes Intervall: {interval}")
    if session is None:
        import requests
        session = requests.Session()
    now_ms = int(time.time() * 1000) if now_ms is None else now_ms
    step = INTERVAL_MS[interval]

    target = total + 1            # +1 als Reserve für die laufende Kerze
    rows = {}
    end = None
    for _ in range(max_pages):
        need = target - len(rows)
        if need <= 0:
            break
        params = {"interval": interval, "limit": min(MAX_LIMIT, need)}
        if end is not None:
            params["end"] = end
        data = _get_json(session, f"{BASE_URL}/{market}/candles", params)
        if not isinstance(data, list):
            raise RuntimeError(f"Unerwartete Antwort von Bitvavo: {data!r}")
        if not data:
            break
        new = 0
        for candle in data:
            ts = int(candle[0])
            if ts not in rows:
                rows[ts] = candle
                new += 1
        if new == 0:
            break
        end = min(int(c[0]) for c in data)
        if pause:
            time.sleep(pause)

    df = parse_candles(list(rows.values()))
    # Zeitstempel in ms (unabhängig von der pandas-Zeitauflösung)
    ts_ms = (df.index - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta(
        milliseconds=1
    )
    if not include_open:
        df = df[ts_ms + step <= now_ms]
    df = df.iloc[-total:]
    validate_candles(df, interval)
    return df
