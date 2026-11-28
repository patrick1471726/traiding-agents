from dataclasses import dataclass


@dataclass(frozen=True)
class TradingConfig:

    # Markt
    MARKET: str = "BTC-EUR"

    # Konto
    START_CAPITAL: float = 300.00

    # Risiko pro Trade: 1 % des Kontos (bei 300 EUR = 3 EUR)
    RISK_PER_TRADE_PERCENT: float = 0.01

    # Stop-Abstand = ATR_STOP_MULTIPLIER x ATR
    ATR_STOP_MULTIPLIER: float = 2.0

    # Obergrenze der Positionsgröße (Anteil am Konto)
    MAX_POSITION_PERCENT: float = 0.50

    # Nur Bitcoin -> eine Position reicht
    MAX_OPEN_POSITIONS: int = 1

    # Mindestordergröße in EUR (bitte bei Bitvavo prüfen)
    MIN_ORDER_EUR: float = 5.0

    # Verlustgrenzen
    MAX_DAILY_LOSS_PERCENT: float = 0.02
    MAX_DRAWDOWN_PERCENT: float = 0.10

    # Bitvavo: bis zu 0,25 % pro Order (Höchstwert)
    FEE_RATE: float = 0.0025
    SLIPPAGE_RATE: float = 0.0005

    MAX_LEVERAGE: float = 1.0

    ALLOW_LONG: bool = True
    ALLOW_SHORT: bool = False

    PAPER_TRADING: bool = True
    LIVE_TRADING: bool = False


CONFIG = TradingConfig()
