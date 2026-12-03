"""Aktiv-Konto (Spielgeld, Experiment): handelt stündlich nach kurzfristigem
Trend (Kurs über 24h- über 72h-Durchschnitt = Zielanteil 50 %, sonst 0 %).
Pro Stunde höchstens 5 % des Kontos bewegen, echte Gebühren werden mitgerechnet.
Start: python run_active.py (Zustand in PAPER_DIR/aktiv)"""

import csv
import datetime as dt
import os

from config import CONFIG
from core.data import fetch_candles
from core.paper_account import PaperAccount
from core.state import load_state, save_state

TARGET = 0.5
STEP = 0.05
MAX_DD = 0.30
JOURNAL = ["zeit_utc", "kurs", "wunschanteil", "anteil_danach", "aktion", "kontostand"]
TRADES = ["zeit_utc", "seite", "menge_btc", "kurs", "wert_eur", "gebuehr_eur"]


def desired_target(closes, peak, equity):
    if peak > 0 and equity < peak * (1 - MAX_DD):
        return 0.0
    ma24, ma72 = closes.iloc[-24:].mean(), closes.iloc[-72:].mean()
    return TARGET if closes.iloc[-1] > ma24 > ma72 else 0.0


def step_active(candles, hour, active_dir):
    """candles: Stundenkerzen, letzte = laufende. Gibt dict mit Ergebnis zurück."""
    os.makedirs(active_dir, exist_ok=True)
    if len(candles) < 80:
        return {"status": "zu wenig Daten"}
    closed, price = candles.iloc[:-1], float(candles["open"].iloc[-1])
    spath = os.path.join(active_dir, "state.json")
    state = load_state(spath)
    acc = PaperAccount(CONFIG.START_CAPITAL, fee=CONFIG.FEE_RATE, slippage=CONFIG.SLIPPAGE_RATE)
    peak = CONFIG.START_CAPITAL
    if state:
        if state.get("last_run") == hour:
            return {"status": "schon gelaufen"}
        acc.load_dict(state["account"])
        peak = state.get("peak", peak)
    eq = acc.equity(price)
    peak = max(peak, eq)
    want = desired_target(closed["close"].astype(float), peak, eq)
    cur = acc.exposure(price)
    target = min(max(want, cur - STEP), cur + STEP)      # höchstens 5 % pro Stunde
    trade = acc.rebalance(target, price, hour) if abs(target - cur) > 0.002 else None
    after = acc.exposure(price)
    _append(os.path.join(active_dir, "journal.csv"), JOURNAL, {
        "zeit_utc": hour, "kurs": f"{price:.2f}", "wunschanteil": f"{want:.2f}",
        "anteil_danach": f"{after:.4f}", "aktion": trade["side"] if trade else "HOLD",
        "kontostand": f"{acc.equity(price):.2f}"})
    if trade:
        _append(os.path.join(active_dir, "trades.csv"), TRADES, {
            "zeit_utc": hour, "seite": trade["side"], "menge_btc": f"{trade['qty']:.8f}",
            "kurs": f"{trade['price']:.2f}", "wert_eur": f"{trade['value']:.2f}",
            "gebuehr_eur": f"{trade['fee']:.2f}"})
    save_state(spath, {"version": 1, "last_run": hour, "account": acc.to_dict(),
                       "risk": {}, "peak": peak})
    return {"status": "ok", "trade": trade, "equity": acc.equity(price)}


def _append(path, fields, row):
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fields)
        if new:
            w.writeheader()
        w.writerow(row)


def main():
    paper = os.environ.get("PAPER_DIR", "paper")
    candles = fetch_candles("BTC-EUR", "1h", 300, include_open=True)
    hour = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:00")
    print(step_active(candles, hour, os.path.join(paper, "aktiv")))


if __name__ == "__main__":
    main()
