"""
Backtest des Tages-Bots mit demselben Code wie im Paper-Trading.

Ablauf je Tag t: Entscheidung nur aus Kerzen bis t-1, Ausführung zum
Eröffnungskurs von Tag t, Bewertung des Kontos zum Schlusskurs von t.
"""

import math

import numpy as np
import pandas as pd

from agents.trend_agent import MIN_HISTORY
from config import CONFIG
from core.bot import TradingBot, make_risk_agent
from core.paper_account import PaperAccount
from core.research import ERAS, HOLDOUT, metrics, slice_period

PERIODS = {**ERAS, "gesamt": ("1900-01-01", "2100-01-01"),
           "Prüfung": HOLDOUT}


def desired_exposures(df, bot=None, start=MIN_HISTORY):
    """Gewünschte Quote je Tag (NaN, solange zu wenig Daten vorliegen)."""
    bot = bot or TradingBot()
    values = np.full(len(df), np.nan)
    if bot.window is None:
        # Alle Daten bis gestern: die Indikatoren sind rein rückwärtsgerichtet,
        # daher reicht eine Berechnung über die ganze Reihe (Wert von Tag i-1).
        from agents.brake_agents import combined_series
        series = (bot.trend.exposure_series(df)
                  * bot.volatility.scale_series(df)
                  * combined_series(bot.brakes, df)).to_numpy()
        values[start:] = series[start - 1:len(df) - 1]
        return pd.Series(values, index=df.index)
    for i in range(start, len(df)):
        values[i] = bot.desired(df.iloc[max(0, i - bot.window):i])["exposure"]
    return pd.Series(values, index=df.index)


def run_bot_backtest(df, desired, risk_overrides=None, start_capital=None,
                     cfg=CONFIG):
    bot = TradingBot(risk=make_risk_agent(cfg, **(risk_overrides or {})),
                     cfg=cfg)
    account = PaperAccount(start_capital or cfg.START_CAPITAL,
                           fee=cfg.FEE_RATE, slippage=cfg.SLIPPAGE_RATE)
    equity, trades, kill_day = [], [], None
    for i in range(len(df)):
        ts = df.index[i]
        if not math.isnan(desired.iloc[i]):
            out = bot.act(desired.iloc[i], float(df["open"].iloc[i]),
                          ts.date(), df.index[i - 1].date(), account,
                          now=ts)
            if out["trade"]:
                trades.append(out["trade"])
            if out["decision"].kill_switch and kill_day is None:
                kill_day = ts
        equity.append(account.equity(float(df["close"].iloc[i])))
    return {"equity": pd.Series(equity, index=df.index), "trades": trades,
            "kill_day": kill_day, "fees": account.fees_paid}


def period_metrics(equity):
    returns = equity.pct_change().dropna()
    return {label: metrics(slice_period(returns, period))
            for label, period in PERIODS.items()}


def first_trade_day(desired):
    idx = desired.first_valid_index()
    return idx


def format_bot_report(df, desired, grid, chosen_note=""):
    """grid: Liste von dicts mit f, trend(natural), constant(natural), real."""
    start = desired.first_valid_index()
    lines = [f"Bot-Daten: {df.index[0].date()} bis {df.index[-1].date()}; "
             f"Bot startet am {start.date()} (Einarbeitung der Indikatoren)",
             f"Kosten: Gebühr {CONFIG.FEE_RATE * 100:.2f} % + "
             f"Slippage {CONFIG.SLIPPAGE_RATE * 100:.2f} % je Order; "
             f"Band {CONFIG.BOT_REBALANCE_BAND * 100:.0f} %; "
             f"Zielvolatilität {CONFIG.BOT_TARGET_VOL * 100:.0f} %",
             "Rückgang = größter Verlust vom Höchststand (Tagesschlusskurse), "
             "ohne Notbremse gemessen"]
    for period in ("gesamt", "Prüfung"):
        lines.append(f"\n--- Zeitraum {period} ---")
        lines.append(f"{'Anteil f':>8} | {'TREND-BOT: Rendite/J':>20} "
                     f"{'Rückgang':>9} {'Calmar':>7} | "
                     f"{'KONSTANT f: Rendite/J':>21} {'Rückgang':>9} "
                     f"{'Calmar':>7}")
        for g in grid:
            a, b = g["trend"][period], g["constant"][period]
            if not a or not b:
                continue
            lines.append(
                f"{g['f']:>8.2f} | {a['cagr'] * 100:>19.1f}% "
                f"{a['max_dd'] * 100:>8.0f}% {a['calmar']:>7.2f} | "
                f"{b['cagr'] * 100:>20.1f}% {b['max_dd'] * 100:>8.0f}% "
                f"{b['calmar']:>7.2f}")
    lines.append("\n--- Mit Notbremse und Handelskosten (Trend-Bot) ---")
    lines.append(f"{'Anteil f':>8} | {'Trades':>6} {'Gebühren':>9} "
                 f"{'Notbremse':>12} {'Endkapital':>11}")
    for g in grid:
        real = g["real"]
        kd = real["kill_day"].date() if real["kill_day"] is not None else "nie"
        lines.append(f"{g['f']:>8.2f} | {len(real['trades']):>6} "
                     f"{real['fees']:>8.2f} {str(kd):>12} "
                     f"{real['equity'].iloc[-1]:>11.2f}")
    if chosen_note:
        lines.append("\n" + chosen_note)
    return "\n".join(lines) + "\n"
