"""Gesamtsystem live (nur Simulation, Spielgeld): EIN Konto, Long und Short, Hebel 10.
Jede Minute: Position überwachen (nachgezogener Stop-Loss, Ziel); alle 5 Minuten Ausstieg, wenn das Signal dreht. Alle 15 Minuten: Agenten -> Decision Engine -> Risk Gate.
Jeder Trade hat Stop-Loss und eine Begründung (decisions.csv). Zustand in PAPER_DIR/system."""

import csv
import datetime as dt
import json
import os
import subprocess
import sys
import time

from config import CONFIG
from core import risk_gate as rg
from core.system_account import SystemAccount
from core.system_live import analyse, load_params, plan_trade

TICK_S = int(os.environ.get("TICK_SECONDS", "60"))
LOOP_MIN = float(os.environ.get("LOOP_MINUTES", "335"))
SAVE_EVERY_S = 600
JOURNAL = ["zeit_utc", "kurs", "kontostand", "position", "aktion", "gebuehren_total", "leihgebuehr_total"]
TRADES = ["zeit_utc", "aktion", "seite", "kurs", "nominal_eur", "margin_eur", "gebuehr_eur", "ergebnis_eur", "grund"]
DECISIONS = ["zeit_utc", "kurs", "entscheidung", "score", "bias", "konflikt", "regime", "stop", "ziel", "risiko_eur",
             "grund", "begruendung"]


def _append(path, fields, row):
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fields)
        if new:
            w.writeheader()
        w.writerow(row)


def _dump(path, obj):
    tmp = path + ".tmp"
    json.dump(obj, open(tmp, "w", encoding="utf-8"), default=str)
    os.replace(tmp, path)


def _trade_row(e):
    return {"zeit_utc": e["when"], "aktion": e["action"], "seite": e["side"], "kurs": f"{e['price']:.2f}",
            "nominal_eur": f"{e['notional']:.2f}", "margin_eur": f"{e['margin']:.2f}", "gebuehr_eur": f"{e['fee']:.2f}",
            "ergebnis_eur": f"{e['pnl']:.2f}", "grund": e.get("why", e.get("grund", "Signal"))}


def tf_bias(ops, now):
    """Je Zeiteinheit: Mittel der Meinungen von Technik, Struktur und Volumen -> bullisch / bärisch / neutral."""
    rows = []
    for tf in ("1m", "5m", "15m", "30m", "1h", "4h", "1d"):
        v = [o.value for t, o in ops if t == tf and o.agent in ("technical", "structure", "flow")]
        w = sum(v) / len(v) if v else 0.0
        rows.append({"zeitebene": tf, "wert": round(w, 2),
                     "urteil": "bullisch" if w > 0.1 else "bärisch" if w < -0.1 else "neutral"})
    return {"zeit": now.strftime("%Y-%m-%dT%H:%M:00Z"), "rows": rows}


def run_loop(paper, get_price, get_df15, get_df1d, get_fng, now_fn=lambda: dt.datetime.now(dt.timezone.utc),
             sleep=time.sleep, minutes=LOOP_MIN, tick=TICK_S, on_save=None, params=None, get_df1m=None):
    sdir = os.path.join(paper, "system")
    os.makedirs(sdir, exist_ok=True)
    params = params or load_params()
    spath = os.path.join(sdir, "state.json")
    st = {"peak": CONFIG.START_CAPITAL, "consec_losses": 0, "last_loss_ts": 0.0, "day": None,
          "day_equity": CONFIG.START_CAPITAL, "last_bucket": None, "last_ts": None, "hour": None}
    acc = SystemAccount(CONFIG.START_CAPITAL)
    if os.path.exists(spath):
        saved = json.load(open(spath, encoding="utf-8"))
        st.update({k: v for k, v in saved.items() if k != "account"})
        acc.load_dict(saved["account"])
    start, last_save, d1d, d1d_ts, price, fng = now_fn(), now_fn().timestamp(), None, 0.0, None, None
    while (now_fn() - start).total_seconds() <= minutes * 60:
        now = now_fn()
        ts = now.timestamp()
        stamp = now.strftime("%Y-%m-%d %H:%M")
        price = get_price()
        if price:
            if st["last_ts"]:
                acc.charge_borrow(min(1.0, max(0.0, (ts - st["last_ts"]) / 86400)))
            st["last_ts"] = ts
            day = str(now.date())
            if st["day"] != day:
                st["day"], st["day_equity"] = day, acc.equity(price)
            ev = acc.check(price, ts, stamp)
            if ev:
                _append(os.path.join(sdir, "trades.csv"), TRADES, _trade_row(ev))
                if ev["pnl"] < 0:
                    st["consec_losses"] += 1
                    st["last_loss_ts"] = ts
                else:
                    st["consec_losses"] = 0
            eq = acc.equity(price)
            st["peak"] = max(st["peak"], eq)
            bucket = int(ts // 300)                                   # Auswertung alle 5 Minuten (1m/5m brauchen den schnelleren Takt)
            if st["last_bucket"] != bucket:
                st["last_bucket"] = bucket
                try:
                    if d1d is None or ts - d1d_ts > 3600:
                        d1d, d1d_ts, fng = get_df1d(), ts, get_fng()
                    df15 = get_df15()
                    df1m = get_df1m() if get_df1m else None
                    ops, atr = analyse(df15, d1d, fng, df1m=df1m)
                    _dump(os.path.join(sdir, "timeframes.json"), tf_bias(ops, now))
                    msl = (ts - st["last_loss_ts"]) / 60 if st["last_loss_ts"] else 1e9
                    d, stop, tp, g = plan_trade(ops, atr, price, params, eq, st["day_equity"], st["peak"],
                                                st["consec_losses"], msl, open_positions=1 if acc.pos else 0)
                    ev = acc.signal_exit(d.score, params["threshold"], price, stamp)
                    if ev:
                        _append(os.path.join(sdir, "trades.csv"), TRADES, _trade_row(ev))
                        st["consec_losses"] = st["consec_losses"] + 1 if ev["pnl"] < 0 else 0
                        if ev["pnl"] < 0:
                            st["last_loss_ts"] = ts
                        eq = acc.equity(price)
                    if acc.pos:
                        d.no_trade = d.no_trade or "Position offen"
                    traded = False
                    if d.direction and g and g.approved and not acc.pos:
                        e = acc.open_trade(d.direction, g, price, stop, tp, stamp, params["max_hold"] * 900,
                                           "Signal " + f"{d.score:+.2f}")
                        if e:
                            e["grund"] = f"Signal {d.score:+.2f} ({d.regime})"
                            _append(os.path.join(sdir, "trades.csv"), TRADES, _trade_row(e))
                            traded = True
                    if traded or now.minute < 5:                       # Entscheidungen mit Begründung; Kein-Trade stündlich
                        _append(os.path.join(sdir, "decisions.csv"), DECISIONS, {
                            "zeit_utc": stamp, "kurs": f"{price:.2f}",
                            "entscheidung": ("LONG" if d.direction == 1 else "SHORT") if traded else "KEIN TRADE",
                            "score": f"{d.score:.3f}", "bias": f"{d.bias:.3f}", "konflikt": f"{d.conflict:.2f}",
                            "regime": d.regime, "stop": f"{stop:.2f}" if (traded and stop) else "",
                            "ziel": f"{tp:.2f}" if (traded and tp) else "",
                            "risiko_eur": f"{g.risk_eur:.2f}" if (traded and g) else "",
                            "grund": "" if traded else d.no_trade,
                            "begruendung": " | ".join(((g.reasons if traded and g else []) + d.reasons)[:6])})
                except Exception as exc:                                # Fehler stoppt nur diese Runde, nie den Handel auf alten Daten
                    print("Analyse-Fehler:", exc)
            if st["hour"] != now.hour:
                st["hour"] = now.hour
                p = acc.pos
                pos = "keine" if not p else f"{'Long' if p['side'] == 1 else 'Short'} {p['qty'] * price:.0f} EUR"
                _append(os.path.join(sdir, "journal.csv"), JOURNAL, {
                    "zeit_utc": now.strftime("%Y-%m-%d %H:00"), "kurs": f"{price:.2f}", "kontostand": f"{eq:.2f}",
                    "position": pos, "aktion": "HOLD", "gebuehren_total": f"{acc.fees_paid:.2f}",
                    "leihgebuehr_total": f"{acc.borrow_paid:.2f}"})
            st["account"] = acc.to_dict()
            _dump(spath, st)
            if on_save and ts - last_save >= SAVE_EVERY_S:
                on_save()
                last_save = ts
        sleep(tick)
    return st


def main():
    from core.data import fetch_candles
    from run_short import current_price
    paper = os.environ.get("PAPER_DIR", "paper")

    def fng():
        try:
            import requests
            r = requests.get("https://api.alternative.me/fng/", timeout=15)
            return float(r.json()["data"][0]["value"])
        except Exception:
            return None

    def save():
        try:
            subprocess.run(["bash", "scripts/save_state.sh"], check=False, timeout=120)
        except Exception as e:
            print("Speichern fehlgeschlagen:", e)

    run_loop(paper, current_price, lambda: fetch_candles(CONFIG.MARKET, "15m", 3500),
             lambda: fetch_candles(CONFIG.MARKET, "1d", 800), fng, on_save=save,
             get_df1m=lambda: fetch_candles(CONFIG.MARKET, "1m", 1500))
    return 0


if __name__ == "__main__":
    sys.exit(main())
