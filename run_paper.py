"""
Täglicher Paper-Trading-Lauf (kein echtes Geld, keine Börsenorders).
Start: python run_paper.py     (Ordner per Umgebungsvariable PAPER_DIR)
"""

import csv
import datetime as dt
import json
import os
import sys

from config import CONFIG
from core.bot import TradingBot
from core.paper_account import PaperAccount
from core.state import VERSION, load_state, save_state

TRADE_FIELDS = ["date", "side", "qty_btc", "price", "value_eur", "fee_eur",
                "cash_after", "btc_after"]
JOURNAL_FIELDS = ["date", "price", "equity", "exposure_before",
                  "exposure_after", "desired", "vol_scale", "action",
                  "reasons", "kill_switch", "llm_multiplier"]


MAX_OPEN_JUMP = 0.25      # Eröffnung heute vs. Schluss gestern
MAX_MISSING_DAYS = 2      # fehlende Tageskerzen in den letzten CHECK_DAYS Tagen
CHECK_DAYS = 400


def sanity_problem(closed, price, today):
    """Gibt einen Text zurück, wenn die Daten nicht vertrauenswürdig sind
    (dann wird nicht gehandelt), sonst None."""
    if closed.index[-1].date() != today - dt.timedelta(days=1):
        return "gestrige Kerze fehlt"
    recent = closed.iloc[-CHECK_DAYS:]
    span = (recent.index[-1] - recent.index[0]).days + 1
    if span - len(recent) > MAX_MISSING_DAYS:
        return f"{span - len(recent)} Tageskerzen fehlen im Fenster"
    last = float(closed["close"].iloc[-1])
    if not (price > 0) or abs(price / last - 1) > MAX_OPEN_JUMP:
        return f"Kurssprung {price / last - 1:+.0%} zum Vortag"
    return None


def _log_skip(paper_dir, today, problem):
    """Übersprungene Tage sichtbar machen (kein Handel, Zustand bleibt)."""
    with open(os.path.join(paper_dir, "WARNUNGEN.txt"), "a", encoding="utf-8") as f:
        f.write(f"{today}: {problem}\n")


def _last_date(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        rows = list(csv.reader(f))
    return rows[-1][0] if len(rows) > 1 else None


def run_once(candles, today, paper_dir, llm_agent=None, cfg=CONFIG, bot=None):
    """candles: Tageskerzen, letzte Zeile = heutige (laufende) Kerze.
    Gibt ein dict mit dem Ergebnis zurück."""
    if cfg.LIVE_TRADING or not cfg.PAPER_TRADING:
        raise RuntimeError("Dieses Skript ist nur für Paper Trading erlaubt")
    if candles.index[-1].date() != today:
        return {"status": "keine heutige Kerze", "traded": False}
    closed, price = candles.iloc[:-1], float(candles["open"].iloc[-1])

    path = os.path.join(paper_dir, "state.json")
    state = load_state(path)
    bot = bot or TradingBot(cfg=cfg)
    account = PaperAccount(cfg.START_CAPITAL, fee=cfg.FEE_RATE,
                           slippage=cfg.SLIPPAGE_RATE)
    if state:
        if state.get("last_run") == str(today):
            return {"status": "heute schon gelaufen", "traded": False}
        account.load_dict(state["account"])
        bot.risk.load_dict(state["risk"])

    if len(closed) < 250:
        return {"status": "zu wenig Daten", "traded": False}
    problem = sanity_problem(closed, price, today)
    if problem:
        _log_skip(paper_dir, today, problem)
        return {"status": f"keine Aktion: {problem}", "traded": False}

    desired = bot.desired(closed)
    multiplier = 1.0
    if llm_agent is not None:
        multiplier = llm_agent.multiplier({
            "trend_exposure": desired["trend"]["exposure"],
            "vol_scale": desired["vol_scale"],
            "ret_7d": float(closed["close"].iloc[-1] / closed["close"].iloc[-8] - 1),
            "ret_30d": float(closed["close"].iloc[-1] / closed["close"].iloc[-31] - 1)})
    out = bot.act(desired["exposure"], price, today, closed.index[-1].date(),
                  account, multiplier, now=str(today))
    d = out["decision"]
    after = account.exposure(price)

    row = {"date": str(today), "price": f"{price:.2f}",
           "equity": f"{account.equity(price):.2f}",
           "exposure_before": f"{out['exposure_before']:.4f}",
           "exposure_after": f"{after:.4f}",
           "desired": f"{desired['exposure']:.4f}",
           "vol_scale": f"{desired['vol_scale']:.4f}",
           "action": out["trade"]["side"] if out["trade"] else "HOLD",
           "reasons": "; ".join(d.reasons + (
               [f"Claude: {llm_agent.last}"] if llm_agent is not None else [])),
           "kill_switch": d.kill_switch, "llm_multiplier": multiplier}
    jpath = os.path.join(paper_dir, "journal.csv")
    new_file = not os.path.exists(jpath)
    if _last_date(jpath) != str(today):
        with open(jpath, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=JOURNAL_FIELDS)
            if new_file:
                w.writeheader()
            w.writerow(row)
    if out["trade"] and _last_date(os.path.join(paper_dir, "trades.csv")) != str(today):
        t = out["trade"]
        tpath = os.path.join(paper_dir, "trades.csv")
        new_trades = not os.path.exists(tpath)
        with open(tpath, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=TRADE_FIELDS)
            if new_trades:
                w.writeheader()
            w.writerow({"date": str(today), "side": t["side"],
                        "qty_btc": f"{t['qty']:.8f}",
                        "price": f"{t['price']:.2f}",
                        "value_eur": f"{t['value']:.2f}",
                        "fee_eur": f"{t['fee']:.2f}",
                        "cash_after": f"{account.cash:.2f}",
                        "btc_after": f"{account.btc:.8f}"})
    with open(os.path.join(paper_dir, "REPORT.md"), "w", encoding="utf-8") as f:
        f.write(report(row, account, cfg))
    # Zustand ZULETZT: erst wenn alles andere geschrieben ist, gilt der Lauf als erledigt
    save_state(path, {"version": VERSION, "last_run": str(today),
                      "account": account.to_dict(), "risk": bot.risk.to_dict()})
    return {"status": "ok", "traded": out["trade"] is not None, "row": row}


def report(row, account, cfg):
    start = cfg.START_CAPITAL
    eq = float(row["equity"])
    return (f"# Paper-Trading Stand {row['date']}\n\n"
            f"- Eigenkapital: {eq:.2f} EUR (Start {start:.0f} EUR, "
            f"{(eq / start - 1) * 100:+.2f} %)\n"
            f"- Bitcoin-Anteil: {row['exposure_after']} "
            f"(Wunsch Trend x Vola: {row['desired']})\n"
            f"- Aktion heute: {row['action']} ({row['reasons']})\n"
            f"- Notbremse: {row['kill_switch']}\n"
            f"- Gebühren bisher: {account.fees_paid:.2f} EUR, "
            f"Trades: {account.trade_count}\n\n"
            "Nur Simulation. Keine Anlageberatung.\n")


def main():
    from core.data import fetch_candles
    paper_dir = os.environ.get("PAPER_DIR", "paper")
    os.makedirs(paper_dir, exist_ok=True)
    candles = fetch_candles(CONFIG.MARKET, "1d", CONFIG.BOT_FETCH_DAYS,
                            include_open=True)
    llm = None
    if CONFIG.USE_LLM_AGENTS and os.environ.get("ANTHROPIC_API_KEY"):
        from agents.llm_agents import ClaudeRiskAgent
        llm = ClaudeRiskAgent(model=CONFIG.CLAUDE_MODEL, enabled=True)
    elif CONFIG.USE_LLM_AGENTS:
        print("Hinweis: Claude-Agent an, aber kein ANTHROPIC_API_KEY gesetzt: "
              "läuft ohne (Faktor 1.0)")
    today = dt.datetime.now(dt.timezone.utc).date()
    result = run_once(candles, today, paper_dir, llm)
    print(json.dumps(result, indent=1, default=str))
    # Zweites Demo-Konto mit schnellerem Trend-Agenten (eigener Zustand)
    from agents.trend_agent import FAST_MEMBERS, TrendAgent
    fast_dir = os.path.join(paper_dir, "schnell")
    os.makedirs(fast_dir, exist_ok=True)
    fast_bot = TradingBot(trend=TrendAgent(FAST_MEMBERS))
    fast = run_once(candles, today, fast_dir, None, CONFIG, fast_bot)
    print("SCHNELL-KONTO:", json.dumps(fast, indent=1, default=str))
    # Drittes Demo-Konto: Long/Short (Short nur simuliert)
    from run_short import run_short_once
    try:
        print("SHORT-KONTO:", run_short_once(candles, today, os.path.join(paper_dir, "short")))
    except Exception as exc:     # Experiment darf das Hauptkonto nie stören
        print("SHORT-KONTO Fehler:", exc)
    return 0


if __name__ == "__main__":
    sys.exit(main())
