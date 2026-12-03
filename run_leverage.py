"""Hebel-Konto (Spielgeld, Experiment, Hebel 10). Eigener Zustand in PAPER_DIR/hebel.
Strategie: Trendrichtung (Long/Short) aus den Tages-Trendregeln, Einstieg nur ohne offene Position.
Risiko: Margin je Trade 5 % des Kontos, Verlust je Trade also höchstens 5 %. Nachlaufender Stopp 4 %
vom besten Kurs (Liquidation läge bei 8,5 %). Nach Verlusten sinkt die Margin (halbiert ab 2 Verlusten in Folge,
mindestens 1 %), nach einem Gewinn wieder 5 %. KEINE Verdopplung nach Verlusten. Pause 24 h nach einem Stopp.
Prüft jede neue Stundenkerze mit Hoch und Tief, damit Stopp und Liquidation nicht übersehen werden."""

import csv
import datetime as dt
import json
import os

from agents.trend_agent import MIN_HISTORY, TrendAgent
from config import CONFIG
from core.margin_account import LEVERAGE, MarginAccount

MARGIN_SHARE = 0.05
MIN_SHARE = 0.01
TRAIL = 0.04
COOLDOWN_H = 24
LONG_AT, SHORT_AT = 0.6, 0.4
TARGET_EUR = 12000.0
JOURNAL = ["zeit_utc", "kurs", "kontostand", "position", "aktion", "gebuehren_total", "leihgebuehr_total"]
TRADES = ["zeit_utc", "aktion", "seite", "kurs", "nominal_eur", "margin_eur", "gebuehr_eur", "ergebnis_eur", "grund"]


def signal(daily_closed):
    """+1 Long, -1 Short, 0 nichts. Aus dem Stimmenanteil der Trendregeln."""
    if len(daily_closed) < MIN_HISTORY:
        return 0
    v = float(TrendAgent().exposure_series(daily_closed).iloc[-1])
    return 1 if v >= LONG_AT else -1 if v <= SHORT_AT else 0


def margin_share(consec_losses):
    return MARGIN_SHARE if consec_losses < 2 else max(MIN_SHARE, MARGIN_SHARE / (2 ** (consec_losses - 1)))


def manage_candle(acc, c, ts):
    """Eine abgeschlossene Stundenkerze (open, high, low): Stopp oder Liquidation prüfen. Gibt Trade oder None."""
    p = acc.pos
    if not p:
        return None
    s, o, hi, lo = p["side"], c["open"], c["high"], c["low"]
    adverse = lo if s == 1 else hi
    stop = p["best"] * (1 - s * TRAIL)
    liq = acc.liq_price()
    hit_stop = adverse <= stop if s == 1 else adverse >= stop
    hit_liq = adverse <= liq if s == 1 else adverse >= liq
    if hit_stop or hit_liq:
        fill = min(o, stop) if s == 1 else max(o, stop)       # Lücke: Eröffnung statt Stopp
        beyond_liq = fill <= liq if s == 1 else fill >= liq
        why = "LIQUIDATION" if (beyond_liq or (hit_liq and not hit_stop)) else "STOPP"
        return acc.close(liq if why == "LIQUIDATION" else fill, why, ts)
    fav = hi if s == 1 else lo
    p["best"] = max(p["best"], fav) if s == 1 else min(p["best"], fav)
    return None


def step(daily, hourly, price, now, hdir):
    """daily: Tageskerzen (letzte = heutige laufende); hourly: Stundenkerzen (letzte = laufende)."""
    os.makedirs(hdir, exist_ok=True)
    spath = os.path.join(hdir, "state.json")
    acc = MarginAccount(CONFIG.START_CAPITAL)
    st = {"last_ts": None, "consec_losses": 0, "cooldown_until": 0.0, "peak": CONFIG.START_CAPITAL}
    if os.path.exists(spath):
        st.update(json.load(open(spath, encoding="utf-8")))
        acc.load_dict(st["account"])
    now_ts = now.timestamp()
    events = []
    closed = hourly.iloc[:-1]
    last = st["last_ts"]
    for ts, row in closed.iterrows():
        t = ts.timestamp()
        if last is not None and t <= last:
            continue
        last = t
        if acc.pos and t <= acc.pos.get("opened_ts", 0):
            continue                      # Kerze, in der die Position eröffnet wurde: Hoch/Tief vor dem Einstieg zählt nicht
        acc.charge_borrow(1 / 24)
        ev = manage_candle(acc, row, ts.strftime("%Y-%m-%d %H:%M"))
        if ev:
            events.append(ev)
            if ev["pnl"] < 0:
                st["consec_losses"] += 1
                if ev["why"] in ("STOPP", "LIQUIDATION"):
                    st["cooldown_until"] = t + COOLDOWN_H * 3600
            else:
                st["consec_losses"] = 0
    st["last_ts"] = last
    eq = acc.equity(price)
    st["peak"] = max(st["peak"], eq)
    if not acc.pos and now_ts >= st["cooldown_until"] and eq > 1.0:
        sig = signal(daily.iloc[:-1])
        if sig:
            m = eq * margin_share(st["consec_losses"])
            ev = acc.open(sig, min(m, acc.cash * 0.95), price, now.strftime("%Y-%m-%d %H:%M"))
            if ev:
                events.append(ev)
                acc.pos["best"] = acc.pos["entry"]
                acc.pos["opened_ts"] = now_ts
    stamp = now.strftime("%Y-%m-%d %H:00")
    pos = "keine" if not acc.pos else f"{'Long' if acc.pos['side'] == 1 else 'Short'} {acc.pos['qty'] * price:.0f} EUR"
    _append(os.path.join(hdir, "journal.csv"), JOURNAL, {
        "zeit_utc": stamp, "kurs": f"{price:.2f}", "kontostand": f"{acc.equity(price):.2f}", "position": pos,
        "aktion": "+".join(e["action"] + " " + e["side"] for e in events) or "HOLD",
        "gebuehren_total": f"{acc.fees_paid:.2f}", "leihgebuehr_total": f"{acc.borrow_paid:.2f}"})
    for e in events:
        _append(os.path.join(hdir, "trades.csv"), TRADES, {
            "zeit_utc": e["when"], "aktion": e["action"], "seite": e["side"], "kurs": f"{e['price']:.2f}",
            "nominal_eur": f"{e['notional']:.2f}", "margin_eur": f"{e['margin']:.2f}", "gebuehr_eur": f"{e['fee']:.2f}",
            "ergebnis_eur": f"{e['pnl']:.2f}", "grund": e.get("why", "Trendsignal")})
    st["account"] = acc.to_dict()
    tmp = spath + ".tmp"
    json.dump(st, open(tmp, "w", encoding="utf-8"), default=str)
    os.replace(tmp, spath)
    return {"status": "ok", "events": events, "equity": acc.equity(price)}


def _append(path, fields, row):
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fields)
        if new:
            w.writeheader()
        w.writerow(row)


def main():
    from core.data import fetch_candles
    from run_short import current_price
    paper = os.environ.get("PAPER_DIR", "paper")
    daily = fetch_candles(CONFIG.MARKET, "1d", 800, include_open=True)
    hourly = fetch_candles(CONFIG.MARKET, "1h", 60, include_open=True)
    now = dt.datetime.now(dt.timezone.utc)
    price = current_price() or float(hourly["open"].iloc[-1])
    print(step(daily, hourly, price, now, os.path.join(paper, "hebel")))


if __name__ == "__main__":
    main()
