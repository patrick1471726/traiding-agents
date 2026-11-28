"""
Backtest: spielt die Strategie Kerze für Kerze auf historischen Daten durch,
mit denselben Bausteinen wie der spätere Paper-Handel
(ExecutionAgent, Portfolio, TrailingStopAgent, Risikomodul).

Strategie (Long-only, eine Position):
- Filter: Schlusskurs der höheren Zeitrahmen über deren EMA (nur abgeschlossene
  höhere Kerzen, kein Blick in die Zukunft)
- Einstieg: Schlusskurs bricht über das Hoch der letzten N Kerzen
  -> Kauf zum Eröffnungskurs der NÄCHSTEN Kerze
- Stop: 2 x ATR unter dem Einstieg, wird nachgezogen (Trailing),
  mit Break-even-Regel
"""

import contextlib
import io
from dataclasses import dataclass
from types import SimpleNamespace

import pandas as pd

from config import CONFIG
from core.execution import ExecutionAgent
from core.indicators import atr, donchian_high, ema
from core.portfolio import Portfolio
from core.trailing_stop import TrailingStopAgent


@dataclass(frozen=True)
class StrategyParams:
    breakout_period: int = 20
    atr_period: int = 14
    filter_ema_period: int = 50


def trend_filter(higher_df, exec_index, ema_period):
    """True, wenn im höheren Zeitrahmen der Schlusskurs über der EMA lag.
    Verwendet pro Kerze nur die zuletzt ABGESCHLOSSENE höhere Kerze."""
    average = ema(higher_df["close"], ema_period)
    state = (higher_df["close"] > average).astype(float).where(average.notna())
    # Der Wert einer höheren Kerze ist erst ab Beginn der nächsten bekannt.
    state = state.shift(1)
    aligned = state.reindex(exec_index, method="ffill")
    return aligned == 1.0


def run_backtest(df, filters=(), params=None, trailing=None):
    params = params or StrategyParams()

    average_true_range = atr(df, params.atr_period)
    breakout_level = donchian_high(df, params.breakout_period)

    allowed = pd.Series(True, index=df.index)
    for higher_df in filters:
        allowed &= trend_filter(higher_df, df.index, params.filter_ema_period)

    signal = (
        (df["close"] > breakout_level) & allowed & average_true_range.notna()
    ).to_numpy()
    atr_values = average_true_range.to_numpy()

    o = df["open"].to_numpy()
    h = df["high"].to_numpy()
    l = df["low"].to_numpy()
    c = df["close"].to_numpy()
    times = df.index

    portfolio = Portfolio()
    execution = ExecutionAgent(portfolio)
    if trailing is None:
        # Break-even-Puffer deckt Gebühren und Slippage für Kauf und Verkauf
        trailing = TrailingStopAgent(
            breakeven_trigger=1.0,
            breakeven_buffer_pct=2 * (CONFIG.FEE_RATE + CONFIG.SLIPPAGE_RATE),
        )

    trades = []
    equity = []
    pending_atr = None
    position = None
    entry_time = None

    def close(price, ts, reason):
        nonlocal position
        execution.close_position(position, price, reason)
        trades.append({
            "entry_time": entry_time,
            "exit_time": ts,
            "entry": position.entry,
            "exit": price,
            "pnl": portfolio.history[-1]["pnl"],
            "reason": reason,
        })
        position = None

    with contextlib.redirect_stdout(io.StringIO()):     # Ausgaben unterdrücken
        for i in range(len(df)):
            ts = times[i]

            # Tagesbeginn: Eigenkapital zum Eröffnungskurs
            execution.risk.update(portfolio.equity({"LONG": o[i]}), ts.date())

            # Einstieg aus dem Signal der Vorkerze
            if pending_atr is not None and position is None:
                if execution.open_position(
                    "LONG", o[i], pending_atr, now=ts.to_pydatetime()
                ):
                    position = portfolio.positions[0]
                    entry_time = ts
                pending_atr = None

            # Stop prüfen und nachziehen
            if position is not None:
                candle = SimpleNamespace(
                    open=o[i], high=h[i], low=l[i], close=c[i]
                )
                exit_price = trailing.update(position, candle)
                if exit_price is not None:
                    close(exit_price, ts, "STOP")

            equity_now = portfolio.equity({"LONG": c[i]})
            execution.risk.update(equity_now, ts.date())
            equity.append(equity_now)

            # Neues Signal zum Schluss dieser Kerze -> Kauf bei der nächsten
            if position is None and signal[i]:
                pending_atr = atr_values[i]

        if position is not None:
            close(c[-1], times[-1], "END")
            equity[-1] = portfolio.cash

    equity = pd.Series(equity, index=df.index)
    return {
        "stats": compute_stats(equity, trades, df),
        "trades": trades,
        "equity": equity,
    }


def compute_stats(equity, trades, df):
    start = CONFIG.START_CAPITAL
    wins = [t["pnl"] for t in trades if t["pnl"] > 0]
    losses = [t["pnl"] for t in trades if t["pnl"] <= 0]

    peak = equity.cummax()
    max_drawdown = float(((peak - equity) / peak).max()) if len(equity) else 0.0

    per_year = {}
    previous = start
    for year, group in equity.groupby(equity.index.year):
        per_year[int(year)] = float(group.iloc[-1] / previous - 1)
        previous = float(group.iloc[-1])

    gross_loss = -sum(losses)
    return {
        "trades": len(trades),
        "win_rate": len(wins) / len(trades) if trades else 0.0,
        "profit_factor": (sum(wins) / gross_loss) if gross_loss > 0 else None,
        "final_equity": float(equity.iloc[-1]),
        "total_return": float(equity.iloc[-1] / start - 1),
        "max_drawdown": max_drawdown,
        "buy_and_hold": float(df["close"].iloc[-1] / df["close"].iloc[0] - 1),
        "per_year": per_year,
    }


def format_report(name, result):
    s = result["stats"]
    pf = "-" if s["profit_factor"] is None else f"{s['profit_factor']:.2f}"
    years = ", ".join(f"{y}: {r * 100:+.1f} %" for y, r in s["per_year"].items())
    return (
        f"=== {name} ===\n"
        f"Trades: {s['trades']}   Trefferquote: {s['win_rate'] * 100:.0f} %   "
        f"Profit-Faktor: {pf}\n"
        f"Endkapital: {s['final_equity']:.2f} EUR   "
        f"Rendite: {s['total_return'] * 100:+.1f} %\n"
        f"Maximaler Rückgang: {s['max_drawdown'] * 100:.1f} %\n"
        f"Zum Vergleich Kaufen und Halten: {s['buy_and_hold'] * 100:+.1f} %\n"
        f"Pro Jahr: {years}\n"
    )
