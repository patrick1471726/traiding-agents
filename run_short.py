"""Short-Konto (Spielgeld, Experiment): Long bei Aufwärtstrend, Short bei Abwärtstrend.
Zielposition = (2*Trendanteil-1) x Volatilitätsskalierung, begrenzt auf +-50 %,
höchstens 5 % des Kontos pro TRADE, beliebig viele Trades pro Tag (Lauf stündlich).
Das Signal kommt aus den abgeschlossenen Tageskerzen, der Preis ist der aktuelle Kurs.
Zustand in PAPER_DIR/short."""

import csv
import datetime as dt
import json
import os

from agents.trend_agent import MIN_HISTORY, TrendAgent
from agents.volatility_agent import VolatilityAgent
from config import CONFIG
from core.short_account import ShortAccount

LIMIT, STEP, MAX_DD = 0.5, 0.05, 0.30
TRADES_PER_DAY = 24        # Wunsch des Nutzers: jeden Tag 24 Trades (je Trade höchstens STEP)
MAX_CATCH_UP = 3           # verpasste Stunden (GitHub-Verzögerung) höchstens so viele je Lauf nachholen
JOURNAL = ["date", "price", "equity", "position", "target", "action", "funding_total", "fees_total"]
TRADES = ["date", "side", "qty_btc", "price", "value_eur", "fee_eur"]


def target_position(closed):
    votes = TrendAgent().exposure_series(closed).iloc[-1]
    scale = VolatilityAgent(CONFIG.BOT_TARGET_VOL).scale_series(closed).iloc[-1]
    return max(-LIMIT, min(LIMIT, float((2 * votes - 1) * scale)))


def _stamp(now):
    return now.strftime("%Y-%m-%d %H:00") if isinstance(now, dt.datetime) else str(now)


def run_short_once(candles, now, short_dir, price=None):
    """candles: Tageskerzen, letzte Zeile = heutige (laufende) Kerze.
    now: datetime (stündlicher Lauf) oder date. price: aktueller Kurs (sonst Tages-Eröffnung)."""
    today = now.date() if isinstance(now, dt.datetime) else now
    if candles.index[-1].date() != today:
        return {"status": "keine heutige Kerze"}
    closed = candles.iloc[:-1]
    price = float(price) if price else float(candles["open"].iloc[-1])
    stamp = _stamp(now)
    if len(closed) < MIN_HISTORY:
        return {"status": "zu wenig Daten"}
    os.makedirs(short_dir, exist_ok=True)
    spath = os.path.join(short_dir, "state.json")
    acc, peak = ShortAccount(CONFIG.START_CAPITAL, CONFIG.FEE_RATE, CONFIG.SLIPPAGE_RATE), CONFIG.START_CAPITAL
    if os.path.exists(spath):
        st = json.load(open(spath, encoding="utf-8"))
        if st.get("last_run") == stamp:
            return {"status": "heute schon gelaufen"}
        acc.load_dict(st["account"])
        peak = st.get("peak", peak)
        last_ts = st.get("last_ts")
        day_trades = st.get("day_trades", 0) if st.get("day") == str(today) else 0
    else:
        last_ts = None
        day_trades = 0
    ts = now.timestamp() if isinstance(now, dt.datetime) else None
    if ts and last_ts:
        acc.charge_funding(price, days=min(1.0, max(0.0, (ts - last_ts) / 86400)))
    elif ts is None:
        acc.charge_funding(price)
    eq = acc.equity(price)
    peak = max(peak, eq)
    want = 0.0 if eq < peak * (1 - MAX_DD) else target_position(closed)
    killed = eq < peak * (1 - MAX_DD)
    # stündlicher Lauf: jeden Tag TRADES_PER_DAY Trades (eine pro UTC-Stunde, verpasste nachholen)
    if isinstance(now, dt.datetime):
        wanted = max(1, min(MAX_CATCH_UP, min(TRADES_PER_DAY, now.hour + 1) - day_trades))
        if day_trades >= TRADES_PER_DAY:
            wanted = 0
    else:
        wanted = 1
    done = []
    for _ in range(wanted):
        cur = acc.position(price)
        if abs(want - cur) > 0.002:
            target = min(max(want, cur - STEP), cur + STEP)          # in Richtung Signal
        elif isinstance(now, dt.datetime) and not killed:
            # Ziel erreicht: ein 5-%-Schritt weg vom Ziel (Richtung weniger Risiko), nächster Schritt zurück
            away = cur + STEP if want < 0 else cur - STEP
            target = away if (day_trades + len(done)) % 2 == 0 else want
            target = min(max(target, -LIMIT), LIMIT)
        else:
            target = cur
        if abs(target - cur) <= 0.002:
            break
        t = acc.rebalance(target, price, stamp)
        if t is None:
            break
        done.append(t)
        _append(os.path.join(short_dir, "trades.csv"), TRADES, {
            "date": stamp, "side": t["side"], "qty_btc": f"{t['qty']:.8f}",
            "price": f"{t['price']:.2f}", "value_eur": f"{t['value']:.2f}",
            "fee_eur": f"{t['fee']:.2f}"})
    trade = done[-1] if done else None
    day_trades += len(done)
    _append(os.path.join(short_dir, "journal.csv"), JOURNAL, {
        "date": stamp, "price": f"{price:.2f}", "equity": f"{acc.equity(price):.2f}",
        "position": f"{acc.position(price):.4f}", "target": f"{want:.4f}",
        "action": (f"{len(done)}x " + done[-1]["side"]) if done else "HOLD",
        "funding_total": f"{acc.funding_paid:.2f}", "fees_total": f"{acc.fees_paid:.2f}"})
    tmp = spath + ".tmp"
    json.dump({"last_run": stamp, "last_ts": ts, "account": acc.to_dict(), "peak": peak,
               "day": str(today), "day_trades": day_trades},
              open(tmp, "w", encoding="utf-8"))
    os.replace(tmp, spath)
    return {"status": "ok", "trade": trade, "trades": done, "equity": acc.equity(price), "position": acc.position(price)}


def _append(path, fields, row):
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fields)
        if new:
            w.writeheader()
        w.writerow(row)


def current_price(session=None):
    """Aktueller Kurs von Bitvavo; None, wenn nicht erreichbar."""
    try:
        import requests
        r = (session or requests).get("https://api.bitvavo.com/v2/ticker/price",
                                      params={"market": CONFIG.MARKET}, timeout=20)
        r.raise_for_status()
        return float(r.json()["price"])
    except Exception:
        return None


def main():
    from core.data import fetch_candles
    paper_dir = os.environ.get("PAPER_DIR", "paper")
    candles = fetch_candles(CONFIG.MARKET, "1d", 800, include_open=True)
    now = dt.datetime.now(dt.timezone.utc)
    price = current_price()
    print(run_short_once(candles, now, os.path.join(paper_dir, "short"), price))


if __name__ == "__main__":
    main()
