from dataclasses import dataclass
from typing import Optional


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

    # ---- Tages-Bot (Trend-Ensemble) ----
    # Höchstanteil des Kontos, der in Bitcoin stecken darf
    BOT_MAX_EXPOSURE: float = 0.50
    # Zielschwankung für die Volatilitäts-Skalierung (jährlich)
    BOT_TARGET_VOL: float = 0.5
    # Notbremse: Verlust vom Höchststand, danach alles verkaufen und sperren
    BOT_MAX_DRAWDOWN: float = 0.30
    # Erst handeln, wenn sich der Zielanteil um mindestens so viel ändert
    BOT_REBALANCE_BAND: float = 0.05
    # Höchstgröße einer einzelnen Kauforder als Anteil des Kontos (None = aus)
    BOT_MAX_BUY_STEP: float = 0.05
    # Höchstgröße einer normalen Verkaufsorder (die Notbremse verkauft immer alles)
    BOT_MAX_SELL_STEP: float = 0.05
    # Kursdaten dürfen höchstens so viele Tage alt sein
    BOT_MAX_DATA_AGE_DAYS: int = 2
    # Anzahl abgeschlossener Tageskerzen, die der Bot betrachtet
    # Wie viele abgeschlossene Tageskerzen der Bot einbezieht (None = alle verfügbaren)
    BOT_WINDOW: Optional[int] = None
    # So viele Tageskerzen höchstens vom Markt holen (alle Bitvavo-Daten)
    BOT_FETCH_DAYS: int = 6000

    # Claude-Agents (nur als Bremse, standardmäßig aus)
    # Aktive Bremsen-Agenten: Auswahl aus 'shock', 'volspike', 'drawdown'
    BOT_BRAKES: tuple = ("shock",)
    USE_LLM_AGENTS: bool = False
    CLAUDE_MODEL: str = "claude-sonnet-5-5"


CONFIG = TradingConfig()
