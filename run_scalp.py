"""Nachtbetrieb / Schwankungshandel (nur Simulation, Spielgeld): prüft den Kurs jede Minute und handelt kleine
Schwankungen auf dem normalen Konto und dem Hebel-Konto. Läuft als Schleife in einem GitHub-Actions-Job.
Grenzen unverändert: höchstens 5 % je Trade, 50 % Anteil, Notbremse 30 %, Hebel-Stopp und Liquidation wie bisher."""

import csv
import datetime as dt
import json
import os
import subprocess
import sys
import time

from config import CONFIG
from core.margin_account import MarginAccount
from core.scalp import MOVE_MAIN, hebel_tick, main_tick
from core.short_account import ShortAccount
from run_leverage import JOURNAL as HJ, TRADES as HT, signal as hebel_signal
from run_short import JOURNAL as SJ, MAX_DD, TRADES as ST, _append, current_price, target_position

TICK_S = int(os.environ.get("TICK_SECONDS", "60"))
LOOP_MIN = float(os.environ.get("LOOP_MINUTES", "335"))
SAVE_EVERY_S = 600


def _load(path, default):
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else default


def _dump(path, obj):
    tmp = path + ".tmp"
    json.dump(obj, open(tmp, "w", encoding="utf-8"), default=str)
    os.replace(tmp, path)


def run_loop(paper, get_price, get_candles, now_fn=lambda: dt.datetime.now(dt.timezone.utc),
             sleep=time.sleep, minutes=LOOP_MIN, tick=TICK_S, on_hour=None, on_save=None):
    sdir, hdir = os.path.join(paper, "short"), os.path.join(paper, "hebel")
    os.makedirs(sdir, exist_ok=True)
    os.makedirs(hdir, exist_ok=True)
    start = now_fn()
    acc = ShortAccount(CONFIG.START_CAPITAL, CONFIG.FEE_RATE, CONFIG.SLIPPAGE_RATE)
    sst = _load(os.path.join(sdir, "state.json"), {})
    if sst.get("account"):
        acc.load_dict(sst["account"])
    peak = sst.get("peak", CONFIG.START_CAPITAL)
    hacc = MarginAccount(CONFIG.START_CAPITAL)
    hst = {"consec_losses": 0, "cooldown_until": 0.0, "peak": CONFIG.START_CAPITAL}
    hst.update(_load(os.path.join(hdir, "state.json"), {}))
    if hst.get("account"):
        hacc.load_dict(hst["account"])
    last_ts = sst.get("last_ts") or start.timestamp()
    hour, want, sig, last_save, n_hour = None, 0.0, 0, start.timestamp(), [0, 0]
    while True:
        now = now_fn()
        if (now - start).total_seconds() > minutes * 60:
            break
        price = get_price()
        if price:
            ts = now.timestamp()
            stamp = now.strftime("%Y-%m-%d %H:%M")
            if hour != now.hour:                                   # neue Stunde: Signal neu, Protokollzeile
                if hour is not None:
                    _journal(sdir, hdir, now, price, acc, hacc, want, n_hour)
                hour, n_hour = now.hour, [0, 0]
                candles = get_candles()
                closed = candles.iloc[:-1]
                want = target_position(closed)
                sig = hebel_signal(closed)
                if on_hour:
                    on_hour()
            acc.charge_funding(price, days=min(1.0, max(0.0, (ts - last_ts) / 86400)))
            hacc.charge_borrow(max(0.0, (ts - last_ts) / 86400))
            last_ts = ts
            eq = acc.equity(price)
            peak = max(peak, eq)
            killed = eq < peak * (1 - MAX_DD)
            for t in main_tick(acc, sst, price, 0.0 if killed else want, MOVE_MAIN, stamp):
                n_hour[0] += 1
                _append(os.path.join(sdir, "trades.csv"), ST, {
                    "date": stamp, "side": t["side"], "qty_btc": f"{t['qty']:.8f}", "price": f"{t['price']:.2f}",
                    "value_eur": f"{t['value']:.2f}", "fee_eur": f"{t['fee']:.2f}"})
            for e in hebel_tick(hacc, hst, price, sig, stamp, now_ts=ts):
                n_hour[1] += 1
                _append(os.path.join(hdir, "trades.csv"), HT, {
                    "zeit_utc": e["when"], "aktion": e["action"], "seite": e["side"], "kurs": f"{e['price']:.2f}",
                    "nominal_eur": f"{e['notional']:.2f}", "margin_eur": f"{e['margin']:.2f}",
                    "gebuehr_eur": f"{e['fee']:.2f}", "ergebnis_eur": f"{e['pnl']:.2f}", "grund": e.get("why", "Trendsignal")})
            sst.update({"last_run": now.strftime("%Y-%m-%d %H:%M"), "last_ts": ts, "account": acc.to_dict(), "peak": peak,
                        "day": str(now.date())})
            _dump(os.path.join(sdir, "state.json"), sst)
            hst["peak"] = max(hst.get("peak", 0), hacc.equity(price))
            hst["last_ts"] = ts
            hst["account"] = hacc.to_dict()
            _dump(os.path.join(hdir, "state.json"), hst)
            if on_save and ts - last_save >= SAVE_EVERY_S:
                on_save()
                last_save = ts
        sleep(tick)
    if price:
        _journal(sdir, hdir, now_fn(), price, acc, hacc, want, n_hour)


def _journal(sdir, hdir, now, price, acc, hacc, want, n_hour):
    stamp = now.strftime("%Y-%m-%d %H:00")
    _append(os.path.join(sdir, "journal.csv"), SJ, {
        "date": stamp, "price": f"{price:.2f}", "equity": f"{acc.equity(price):.2f}",
        "position": f"{acc.position(price):.4f}", "target": f"{want:.4f}",
        "action": f"{n_hour[0]}x" if n_hour[0] else "HOLD",
        "funding_total": f"{acc.funding_paid:.2f}", "fees_total": f"{acc.fees_paid:.2f}"})
    p = hacc.pos
    pos = "keine" if not p else f"{'Long' if p['side'] == 1 else 'Short'} {p['qty'] * price:.0f} EUR"
    _append(os.path.join(hdir, "journal.csv"), HJ, {
        "zeit_utc": stamp, "kurs": f"{price:.2f}", "kontostand": f"{hacc.equity(price):.2f}", "position": pos,
        "aktion": f"{n_hour[1]} Trades" if n_hour[1] else "HOLD",
        "gebuehren_total": f"{hacc.fees_paid:.2f}", "leihgebuehr_total": f"{hacc.borrow_paid:.2f}"})


def main():
    from core.data import fetch_candles
    import run_observer
    paper = os.environ.get("PAPER_DIR", "paper")

    def save():
        try:
            subprocess.run(["bash", "scripts/save_state.sh"], check=False, timeout=120)
        except Exception as e:          # Speichern darf die Schleife nicht beenden
            print("Speichern fehlgeschlagen:", e)

    def hour_job():
        try:
            run_observer.main()
        except Exception as e:
            print("Beobachter-Fehler:", e)

    run_loop(paper, current_price, lambda: fetch_candles(CONFIG.MARKET, "1d", 800, include_open=True),
             on_hour=hour_job, on_save=save)
    return 0


if __name__ == "__main__":
    sys.exit(main())
