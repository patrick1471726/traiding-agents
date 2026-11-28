"""
Lange Kurshistorie (Tageskerzen) von Bitstamp, BTC/USD ab etwa 2011.

Endpunkt: GET https://www.bitstamp.net/api/v2/ohlc/btcusd/
Parameter: step (Sekunden), limit (max. 1000), start (Unix-Sekunden)
Antwort:   {"data": {"ohlc": [{"timestamp", "open", "high", "low",
            "close", "volume"} ...]}}

Hinweis: Die frühen Jahre haben sehr wenig Handel und große Ausschläge.
"""

import logging
import time

import pandas as pd

log = logging.getLogger(__name__)

BASE_URL = "https://www.bitstamp.net/api/v2/ohlc"
STEP = 86_400
LIMIT = 1000
COLUMNS = ["open", "high", "low", "close", "volume"]


def parse_bitstamp(rows):
    if not rows:
        return pd.DataFrame(columns=COLUMNS)
    df = pd.DataFrame(
        [(int(r["timestamp"]), float(r["open"]), float(r["high"]),
          float(r["low"]), float(r["close"]), float(r["volume"]))
         for r in rows],
        columns=["ts"] + COLUMNS,
    )
    df = df.drop_duplicates("ts").sort_values("ts")
    df.index = pd.to_datetime(df.pop("ts"), unit="s", utc=True)
    df.index.name = "time"
    return df


def clean_candles(df, max_repair_share=0.01):
    """Entfernt Unbrauchbares, glättet kleine Fehler. Gibt (df, Anzahl) zurück.

    - Zeilen mit Preis <= 0 oder NaN werden entfernt.
    - High/Low werden so korrigiert, dass sie Open und Close einschließen.
    Zu viele Korrekturen deuten auf ein Datenproblem -> Fehler."""
    before = len(df)
    prices = ["open", "high", "low", "close"]
    df = df.replace([float("inf"), float("-inf")], float("nan")).dropna()
    df = df[(df[prices] > 0).all(axis=1) & (df["volume"] >= 0)]
    high = df[["open", "high", "low", "close"]].max(axis=1)
    low = df[["open", "high", "low", "close"]].min(axis=1)
    repaired = int(((high != df["high"]) | (low != df["low"])).sum())
    removed = before - len(df)
    if (repaired + removed) > max_repair_share * max(before, 1):
        raise ValueError(
            f"Zu viele fehlerhafte Kerzen ({repaired} korrigiert, "
            f"{removed} entfernt von {before})")
    df = df.assign(high=high, low=low)
    if repaired or removed:
        log.warning("%d Kerzen korrigiert, %d entfernt", repaired, removed)
    return df, repaired + removed


def fetch_history_daily(pair="btcusd", start="2011-08-01", session=None,
                        now_s=None, pause=0.3, max_empty=40, max_pages=200):
    """Alle abgeschlossenen Tageskerzen ab `start` (älteste zuerst)."""
    if session is None:
        import requests
        session = requests.Session()
    now_s = int(time.time()) if now_s is None else now_s
    cursor = int(pd.Timestamp(start, tz="UTC").timestamp())

    rows, empty_in_a_row = {}, 0
    for _ in range(max_pages):
        if cursor >= now_s:
            break
        resp = session.get(
            f"{BASE_URL}/{pair}/",
            params={"step": STEP, "limit": LIMIT, "start": cursor},
            timeout=20,
        )
        resp.raise_for_status()
        payload = resp.json()
        try:
            data = payload["data"]["ohlc"]
        except (KeyError, TypeError):
            raise RuntimeError(f"Unerwartete Antwort von Bitstamp: {payload!r}")

        if not data:
            empty_in_a_row += 1
            if empty_in_a_row > max_empty:
                break
            cursor += LIMIT * STEP          # leeres Fenster überspringen
            continue
        empty_in_a_row = 0
        for r in data:
            rows[int(r["timestamp"])] = r
        cursor = max(int(r["timestamp"]) for r in data) + STEP
        if pause:
            time.sleep(pause)

    df = parse_bitstamp(list(rows.values()))
    if df.empty:
        raise RuntimeError("Keine Daten erhalten")
    ts_s = (df.index - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta(
        seconds=1)
    df = df[ts_s + STEP <= now_s]           # laufende Tageskerze verwerfen
    df, _ = clean_candles(df)
    return df
