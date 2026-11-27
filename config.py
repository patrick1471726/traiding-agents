
from dataclasses import dataclass


@dataclass(frozen=True)
class TradingConfig:

    START_CAPITAL: float = 300.00

    MAX_POSITION_PERCENT: float = 0.10

    MAX_OPEN_POSITIONS: int = 3

    TRAILING_RISK_PERCENT: float = 0.10

    MAX_DAILY_LOSS_PERCENT: float = 0.02

    MAX_DRAWDOWN_PERCENT: float = 0.10

    FEE_RATE: float = 0.0005

    SLIPPAGE_RATE: float = 0.0005

    MAX_LEVERAGE: float = 1.0

    ALLOW_LONG: bool = True

    ALLOW_SHORT: bool = True

    PAPER_TRADING: bool = True

    LIVE_TRADING: bool = False


CONFIG = TradingConfig()
