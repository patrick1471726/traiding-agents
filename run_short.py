"""Short-Konto (Spielgeld, Experiment): Long bei Aufwärtstrend, Short bei Abwärtstrend.
Zielposition = (2*Trendanteil-1) x Volatilitätsskalierung, begrenzt auf +-50 %,
höchstens 5 % des Kontos pro Tag bewegen. Zustand in PAPER_DIR/short."""

import csv
import json
import os

from agents.trend_agent import MIN_HISTORY, TrendAgent
from agents.volatility_agent import VolatilityAgent
from config import CONFIG
from core.short_account import ShortAccount

LIMIT, STEP, MAX_DD = 0.5, 0.05, 0.30
JOURNAL = ["date", "price", "equity", "position", "target", "action", "funding_total", "fees_total"]
TRADES = ["date", "side", "qty_btc", "price", "value_eur", "fee_eur"]


def target_position(closed):
    votes = TrendAgent().exposure_series(closed).iloc[-1]
    scale = VolatilityAgent(CONFIG.BOT_TARGET_VOL).scale_series(closed).iloc[-1]
    return max(-LIMIT, min(LIMIT, float((2 * votes - 1) * scale)))


def run_short_once(candles, today, short_dir):
    """candles: Tageskerzen, letzte Zeile = heutige (laufende) Kerze."""
    if candles.index[-1].date() != today:
        return {"status": "keine heutige Kerze"}
    closed, price = candles.iloc[:-1], float(candles["open"].iloc[-1])
    if len(closed) < MIN_HISTORY:
        return {"status": "zu wenig Daten"}
    os.makedirs(short_dir, exist_ok=True)
    spath = os.path.join(short_dir, "state.json")
    acc, peak = ShortAccount(CONFIG.START_CAPITAL, CONFIG.FEE_RATE, CONFIG.SLIPPAGE_RATE), CONFIG.START_CAPITAL
    if os.path.exists(spath):
        st = json.load(open(spath, encoding="utf-8"))
        if st.get("last_run") == str(today):
            return {"status": "heute schon gelaufen"}
        acc.load_dict(st["account"])
        peak = st.get("peak", peak)
    acc.charge_funding(price)
    eq = acc.equity(price)
    peak = max(peak, eq)
    want = 0.0 if eq < peak * (1 - MAX_DD) else target_position(closed)
    cur = acc.position(price)
    target = min(max(want, cur - STEP), cur + STEP)
    trade = acc.rebalance(target, price, today) if abs(target - cur) > 0.002 else None
    _append(os.path.join(short_dir, "journal.csv"), JOURNAL, {
        "date": str(today), "price": f"{price:.2f}", "equity": f"{acc.equity(price):.2f}",
        "position": f"{acc.position(price):.4f}", "target": f"{want:.4f}",
        "action": trade["side"] if trade else "HOLD",
        "funding_total": f"{acc.funding_paid:.2f}", "fees_total": f"{acc.fees_paid:.2f}"})
    if trade:
        _append(os.path.join(short_dir, "trades.csv"), TRADES, {
            "date": str(today), "side": trade["side"], "qty_btc": f"{trade['qty']:.8f}",
            "price": f"{trade['price']:.2f}", "value_eur": f"{trade['value']:.2f}",
            "fee_eur": f"{trade['fee']:.2f}"})
    tmp = spath + ".tmp"
    json.dump({"last_run": str(today), "account": acc.to_dict(), "peak": peak},
              open(tmp, "w", encoding="utf-8"))
    os.replace(tmp, spath)
    return {"status": "ok", "trade": trade, "equity": acc.equity(price), "position": acc.position(price)}


def _append(path, fields, row):
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fields)
        if new:
            w.writeheader()
        w.writerow(row)
