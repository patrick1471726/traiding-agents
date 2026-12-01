"""
Tages-Bot: verbindet Trend-Agent, Volatilitäts-Agent und Risiko-Agent.

Dieselbe Klasse wird im Backtest und im Paper-Trading benutzt, damit beide
nach denselben Regeln arbeiten.
"""

from agents.brake_agents import combined_series, make_brakes
from agents.risk_agent import RiskAgent
from agents.trend_agent import TrendAgent
from agents.volatility_agent import VolatilityAgent
from config import CONFIG


def make_risk_agent(cfg=CONFIG, **overrides):
    params = dict(
        max_exposure=cfg.BOT_MAX_EXPOSURE,
        max_drawdown=cfg.BOT_MAX_DRAWDOWN,
        max_daily_loss=cfg.MAX_DAILY_LOSS_PERCENT,
        rebalance_band=cfg.BOT_REBALANCE_BAND,
        min_order_eur=cfg.MIN_ORDER_EUR,
        max_data_age_days=cfg.BOT_MAX_DATA_AGE_DAYS,
        max_buy_step=cfg.BOT_MAX_BUY_STEP,
        max_sell_step=cfg.BOT_MAX_SELL_STEP,
    )
    params.update(overrides)
    return RiskAgent(**params)


class TradingBot:

    def __init__(self, trend=None, volatility=None, risk=None,
                 window=None, cfg=CONFIG, brakes=None):
        self.trend = trend or TrendAgent()
        self.volatility = volatility or VolatilityAgent(cfg.BOT_TARGET_VOL)
        self.risk = risk or make_risk_agent(cfg)
        self.window = window if window is not None else cfg.BOT_WINDOW
        self.brakes = (make_brakes(cfg.BOT_BRAKES) if brakes is None
                       else brakes)

    def desired(self, closed):
        """Gewünschte Quote (0..1) aus den abgeschlossenen Tageskerzen."""
        window = closed if self.window is None else closed.iloc[-self.window:]
        trend = self.trend.decide(window)
        scale = self.volatility.scale(window)
        brake = float(combined_series(self.brakes, window).iloc[-1])
        return {"exposure": trend["exposure"] * scale * brake,
                "trend": trend, "vol_scale": scale, "brake": brake}

    def act(self, desired, price, today, data_date, account,
            llm_multiplier=1.0, now=None):
        equity = account.equity(price)
        exposure_before = account.exposure(price)
        decision = self.risk.review(desired, equity, exposure_before,
                                    today, data_date, llm_multiplier)
        trade = None
        if decision.trade:
            trade = account.rebalance(decision.target, price,
                                      now if now is not None else today)
        return {"decision": decision, "trade": trade, "equity": equity,
                "exposure_before": exposure_before}

    def step(self, closed, price, today, account, llm_multiplier=1.0):
        desired = self.desired(closed)
        out = self.act(desired["exposure"], price, today,
                       closed.index[-1].date(), account, llm_multiplier)
        out["desired"] = desired
        return out
